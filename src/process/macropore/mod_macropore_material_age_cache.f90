module mod_macropore_material_age_cache
  use,intrinsic::iso_fortran_env,only:int64,real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite,ieee_next_after
  implicit none
  private
  integer,parameter::max_degree=64
  type,public::material_age_cache_t
    private
    logical::valid=.false.
    integer(int64)::physics=0,source=0,lineage=0,revision=-1
    integer(int64)::activation_epoch=0
    integer::owner_node=0
    real(real64)::begin_day=0,end_day=0,power=0,half_width=0,midpoint=0,error=0
    real(real64)::begin_value=0,end_value=0,begin_error=0,end_error=0
    logical::mean_valid=.false.
    logical::positive_roots_only=.false.
    real(real64)::absolute_tolerance=0,mean_absolute_tolerance=0
    real(real64)::raw_derivative_begin=0,raw_derivative_end=0,raw_curvature_begin=0
    real(real64)::mean_error=0,derivative_lower=0,derivative_upper=0,negative_curvature_upper=0
    real(real64),allocatable::polynomial(:),recent_ages(:),recent_weights(:)
  contains
    procedure::ready=>age_cache_ready
    procedure::matches=>age_cache_matches
    procedure::error_bound=>age_cache_error_bound
    procedure::mean_error_bound=>age_cache_mean_error_bound
    procedure::clock_bounds=>age_cache_clock_bounds
  end type
  type,public::material_age_cache_build_t
    logical::valid=.false.
    integer::status=0,work_used=0,degree=0,recent_count=0,approximate_count=0
    real(real64)::analytic_remainder=0,roundoff_allowance=0
  end type
  type,public::material_age_cache_value_t
    logical::valid=.false.
    integer::status=0,work_used=0
    real(real64)::value=0,lower=0,upper=0,error_allowance=0
  end type
  public::build_material_age_cache,evaluate_material_age_cache,evaluate_material_age_cache_mean,complete_material_age_cache
contains
  subroutine build_material_age_cache(ages_at_begin,weights,begin_day,end_day,power,absolute_tolerance, &
      physics,source,lineage,revision,owner_node,activation_epoch,cache,report,work_limit,mean_absolute_tolerance, &
      positive_roots_only)
    real(real64),intent(in)::ages_at_begin(:),weights(:),begin_day,end_day,power,absolute_tolerance
    integer(int64),intent(in)::physics,source,lineage,revision
    integer,intent(in)::owner_node
    integer(int64),intent(in)::activation_epoch
    type(material_age_cache_t),intent(out)::cache
    type(material_age_cache_build_t),intent(out)::report
    integer,intent(in),optional::work_limit
    real(real64),intent(in),optional::mean_absolute_tolerance
    logical,intent(in),optional::positive_roots_only
    call build_material_age_cache_core(ages_at_begin,weights,begin_day,end_day,power,absolute_tolerance, &
      physics,source,lineage,revision,owner_node,activation_epoch,cache,report,work_limit,mean_absolute_tolerance, &
      positive_roots_only)
  end subroutine

  subroutine complete_material_age_cache(cache,report,work_limit)
    type(material_age_cache_t),intent(inout)::cache
    type(material_age_cache_build_t),intent(out)::report
    integer,intent(in),optional::work_limit
    type(material_age_cache_t)::local
    integer::limit
    report=material_age_cache_build_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit==0)then
      report%status=2;report%work_used=1;return
    endif
    if(limit<1.or.limit>20000)return
    if(.not.cache%valid.or..not.cache%mean_valid.or..not.cache%positive_roots_only)return
    ! All inputs are read from this opaque immutable root preparation. Its
    ! raw derivative sums are distinct from the outward rounded bounds.
    call build_material_age_cache_core(cache%recent_ages,cache%recent_weights,cache%begin_day,cache%end_day, &
      cache%power,cache%absolute_tolerance,cache%physics,cache%source,cache%lineage,cache%revision, &
      cache%owner_node,cache%activation_epoch,local,report,limit,cache%mean_absolute_tolerance, &
      prepared_endpoints=cache)
    if(report%valid)cache=local
  end subroutine

  subroutine build_material_age_cache_core(ages_at_begin,weights,begin_day,end_day,power,absolute_tolerance, &
      physics,source,lineage,revision,owner_node,activation_epoch,cache,report,work_limit,mean_absolute_tolerance, &
      positive_roots_only,prepared_endpoints)
    real(real64),intent(in)::ages_at_begin(:),weights(:),begin_day,end_day,power,absolute_tolerance
    integer(int64),intent(in)::physics,source,lineage,revision
    integer,intent(in)::owner_node
    integer(int64),intent(in)::activation_epoch
    type(material_age_cache_t),intent(out)::cache
    type(material_age_cache_build_t),intent(out)::report
    integer,intent(in),optional::work_limit
    real(real64),intent(in),optional::mean_absolute_tolerance
    logical,intent(in),optional::positive_roots_only
    type(material_age_cache_t),intent(in),optional::prepared_endpoints
    logical::roots_only
    type(material_age_cache_t)::local
    real(real64),allocatable::terms(:,:),tails(:,:),at_begin(:),at_end(:),recent_max(:),ratios(:)
    real(real64)::half,mid_age,r,term,following,analytic,roundoff,sum_abs,depth_scale
    real(real64)::mean_analytic,mean_roundoff,mean_scale,deriv_begin,deriv_end,curvature_begin,margin_scale
    integer::limit,n,i,k,nfar,nrecent,chosen,depth,span
    report=material_age_cache_build_t();limit=20000
    roots_only=.false.
    if(present(positive_roots_only))roots_only=positive_roots_only
    if(roots_only.and..not.present(mean_absolute_tolerance))return
    if(present(work_limit))limit=work_limit
    n=size(weights)
    if(limit<1.or.limit>20000.or.n>20000.or.size(ages_at_begin)/=n)return
    if(min(physics,source,lineage)<=0.or.revision<0)return
    if(owner_node<=0.or.activation_epoch<=0)return
    if(.not.all(ieee_is_finite([begin_day,end_day,power,absolute_tolerance])))return
    if(begin_day<0.or.end_day<=begin_day.or.absolute_tolerance<=0)return
    if(power/=.5d0.and.power/=-.5d0)return
    if(present(mean_absolute_tolerance))then
      if(.not.ieee_is_finite(mean_absolute_tolerance).or.mean_absolute_tolerance<=0.or.power/=.5d0)return
    endif
    if(.not.all(ieee_is_finite(ages_at_begin)).or..not.all(ieee_is_finite(weights)))return
    if(any(ages_at_begin<0).or.any(weights<0))return
    if(power<0.and.any(ages_at_begin==0.and.weights>0))return
    if(present(mean_absolute_tolerance))then
      if(any(ages_at_begin==0.and.weights>0))return
    endif
    half=(end_day-begin_day)/2
    if(half<=0.or..not.ieee_is_finite(half))return
    allocate(terms(n,0:max_degree+1),tails(n,0:max_degree),at_begin(n),at_end(n),recent_max(n),ratios(n))
    allocate(local%recent_ages(n),local%recent_weights(n));terms=0;tails=0;at_begin=0;at_end=0;recent_max=0
    nfar=0;nrecent=0;deriv_begin=0;deriv_end=0;curvature_begin=0
    if(present(prepared_endpoints))then
      deriv_begin=prepared_endpoints%raw_derivative_begin
      deriv_end=prepared_endpoints%raw_derivative_end
      curvature_begin=prepared_endpoints%raw_curvature_begin
    endif
    do i=1,n
      report%work_used=report%work_used+1
      if(report%work_used>limit)then
        report%status=2;return
      endif
      if(weights(i)==0)cycle
      if(present(mean_absolute_tolerance).and..not.present(prepared_endpoints))then
        ! Three fresh endpoint derivative/curvature evaluations, charged in
        ! this same build budget. Legacy value-only builds do not do this work.
        if(.not.tick())return
        deriv_begin=deriv_begin+weights(i)/(2*sqrt(ages_at_begin(i)))
        if(.not.tick())return
        deriv_end=deriv_end+weights(i)/(2*sqrt(ages_at_begin(i)+(end_day-begin_day)))
        if(.not.tick())return
        curvature_begin=curvature_begin+weights(i)/(4*ages_at_begin(i)**1.5d0)
      endif
      if(power>0)then
        at_begin(i)=weights(i)*sqrt(ages_at_begin(i))
        at_end(i)=weights(i)*sqrt(ages_at_begin(i)+(end_day-begin_day))
      else
        at_begin(i)=weights(i)/sqrt(ages_at_begin(i))
        at_end(i)=weights(i)/sqrt(ages_at_begin(i)+(end_day-begin_day))
      endif
      if(roots_only.or.ages_at_begin(i)<half)then
        nrecent=nrecent+1;local%recent_ages(nrecent)=ages_at_begin(i);local%recent_weights(nrecent)=weights(i)
        recent_max(nrecent)=max(at_begin(i),at_end(i));cycle
      endif
      nfar=nfar+1;mid_age=ages_at_begin(i)+half;r=half/mid_age
      if(r>.5d0)return
      if(power>0)then
        term=weights(i)*sqrt(mid_age)
      else
        term=weights(i)/sqrt(mid_age)
      endif
      ratios(nfar)=r
      if(.not.tick())return
      terms(nfar,0)=term
      if(.not.tick())return
      following=term*power*r;terms(nfar,1)=following;tails(nfar,0)=abs(following)/(1-r)
    enddo
    report%recent_count=nrecent;report%approximate_count=nfar
    depth=0;span=1
    do while(span<max(n,nrecent,nfar))
      span=2*span;depth=depth+1
    enddo
    depth_scale=real(depth,real64)
    allocate(local%polynomial(0:max_degree));local%polynomial=0
    chosen=-1
    if(roots_only)then
      ! Explicit staging for an endpoint inequality: retain the original
      ! positive roots and use the existing exact-root fallback allowances
      ! below. No unused series coefficients are generated or charged.
      chosen=0;analytic=0;roundoff=0;mean_analytic=0;mean_roundoff=0
    else
    do k=0,max_degree
      if(.not.tick())return
      local%polynomial(k)=pair_sum(terms(:,k),1,nfar)
      analytic=pair_sum(tails(:,k),1,nfar)
      sum_abs=sum(abs(local%polynomial(:k)))
      roundoff=(64+8*real(k,real64)+4*depth_scale)*epsilon(1d0)*sum_abs+ &
        (32+4*depth_scale)*epsilon(1d0)*pair_sum(recent_max,1,nrecent)
      mean_analytic=0;mean_roundoff=0
      if(present(mean_absolute_tolerance))then
        ! Differentiate the positive geometric majorant of the discarded
        ! binomial tail. It bounds every divided difference, including lag0.
        do i=1,nfar
          if(.not.tick())return
          r=ratios(i)
          mean_analytic=mean_analytic+abs(terms(i,k+1))/half* &
            (real(k+1,real64)/(1-r)+r/(1-r)**2)
        enddo
        mean_scale=0
        do i=1,k
          if(.not.tick())return
          mean_scale=mean_scale+real(i,real64)*abs(local%polynomial(i))/half
        enddo
        ! Recent roots are evaluated by rationalized differences. Their
        ! maximum mean is bounded by the positive initial derivative.
        mean_roundoff=(256+16*real(k,real64)+8*depth_scale)*epsilon(1d0)*(mean_scale+deriv_begin)
      endif
      if(analytic+roundoff<=absolute_tolerance)then
        if(present(mean_absolute_tolerance))then
          if(mean_analytic+mean_roundoff<=mean_absolute_tolerance)then
            chosen=k;exit
          endif
        else
          chosen=k;exit
        endif
      endif
      ! This allowance grows with degree. Do not spend the remaining work on
      ! coefficients that cannot satisfy the requested arithmetic resolution.
      if(roundoff>absolute_tolerance)then
        report%status=3;return
      endif
      if(present(mean_absolute_tolerance))then
        if(mean_roundoff>mean_absolute_tolerance)then
          report%status=3;return
        endif
      endif
      if(k==max_degree)exit
      do i=1,nfar
        if(.not.tick())return
        r=ratios(i)
        following=terms(i,k+1)*(power-real(k+1,real64))/real(k+2,real64)*r
        terms(i,k+2)=following
        ! |c_(j+1)/c_j|<1 for both half powers. Each further
        ! absolute term ratio is <=r<=1/2 throughout |z|<=1.
        tails(i,k+1)=abs(following)/(1-r)
      enddo
    enddo
    endif
    if(chosen<0)then
      report%status=3;return
    endif
    if(present(mean_absolute_tolerance))then
      ! Keep exact positive roots when compression would visit at least as
      ! many represented terms per mean query. Already spent build work is
      ! retained; this changes neither source coefficients nor their rule.
      ! Value-only legacy cache selection remains unchanged.
      if(chosen+nrecent>=n)then
        chosen=0;nrecent=n;nfar=0
        local%polynomial=0
        local%recent_ages=ages_at_begin;local%recent_weights=weights
        analytic=0;mean_analytic=0
        roundoff=(64+4*depth_scale)*epsilon(1d0)*max(pair_sum(at_begin,1,n),pair_sum(at_end,1,n))
        mean_roundoff=(256+8*depth_scale)*epsilon(1d0)*deriv_begin
        if(roundoff>absolute_tolerance.or.mean_roundoff>mean_absolute_tolerance)then
          report%status=3;return
        endif
        report%recent_count=nrecent;report%approximate_count=nfar
      endif
    endif
    block
      real(real64),allocatable::retained(:)
      allocate(retained(0:chosen));retained=local%polynomial(:chosen)
      call move_alloc(retained,local%polynomial)
    end block
    local%recent_ages=local%recent_ages(:nrecent);local%recent_weights=local%recent_weights(:nrecent)
    local%physics=physics;local%source=source;local%lineage=lineage;local%revision=revision
    local%owner_node=owner_node;local%activation_epoch=activation_epoch
    local%begin_day=begin_day;local%end_day=end_day;local%midpoint=begin_day+half;local%half_width=half
    local%power=power;local%error=analytic+roundoff
    local%positive_roots_only=roots_only;local%absolute_tolerance=absolute_tolerance
    local%begin_value=pair_sum(at_begin,1,n);local%end_value=pair_sum(at_end,1,n)
    local%begin_error=(32+4*depth_scale)*epsilon(1d0)*abs(local%begin_value)
    local%end_error=(32+4*depth_scale)*epsilon(1d0)*abs(local%end_value)
    if(present(mean_absolute_tolerance))then
      local%mean_absolute_tolerance=mean_absolute_tolerance
      local%raw_derivative_begin=deriv_begin;local%raw_derivative_end=deriv_end
      local%raw_curvature_begin=curvature_begin
      ! Endpoint derivatives above use a positive sequential accumulation;
      ! its allowance must scale with source count, not merely tree depth.
      margin_scale=(128+8*depth_scale+2*real(n,real64))*epsilon(1d0)
      local%mean_error=mean_analytic+mean_roundoff
      local%derivative_lower=max(0d0,ieee_next_after(deriv_end*(1-margin_scale),-huge(1d0)))
      local%derivative_upper=ieee_next_after(deriv_begin*(1+margin_scale),huge(1d0))
      local%negative_curvature_upper=ieee_next_after(curvature_begin*(1+margin_scale),huge(1d0))
      if(.not.all(ieee_is_finite([local%mean_error,local%derivative_lower,local%derivative_upper, &
        local%negative_curvature_upper])))return
      local%mean_valid=.true.
    endif
    if(.not.all(ieee_is_finite([local%begin_value,local%end_value,local%error])))return
    local%valid=.true.;cache=local
    report%valid=.true.;report%status=1;report%degree=chosen
    report%analytic_remainder=analytic;report%roundoff_allowance=roundoff
  contains
    logical function tick() result(ok)
      ! Source visits, every generated individual series coefficient, and
      ! every aggregated polynomial coefficient all consume the shared cap.
      report%work_used=report%work_used+1;ok=report%work_used<=limit
      if(.not.ok)report%status=2
    end function tick
  end subroutine build_material_age_cache_core

  pure logical function age_cache_ready(self) result(ok)
    class(material_age_cache_t),intent(in)::self
    ok=self%valid
  end function

  pure real(real64) function age_cache_error_bound(self) result(bound)
    class(material_age_cache_t),intent(in)::self
    bound=huge(1d0)
    if(self%valid)bound=self%error
  end function

  pure real(real64) function age_cache_mean_error_bound(self) result(bound)
    class(material_age_cache_t),intent(in)::self
    bound=huge(1d0)
    if(self%valid.and.self%mean_valid)bound=self%mean_error
  end function

  pure subroutine age_cache_clock_bounds(self,lower,upper,negative_curvature,ok)
    class(material_age_cache_t),intent(in)::self
    real(real64),intent(out)::lower,upper,negative_curvature
    logical,intent(out)::ok
    lower=0;upper=0;negative_curvature=0;ok=self%valid.and.self%mean_valid
    if(.not.ok)return
    lower=self%derivative_lower;upper=self%derivative_upper;negative_curvature=self%negative_curvature_upper
  end subroutine

  pure logical function age_cache_matches(self,physics,source,lineage,revision,owner_node,activation_epoch, &
      begin_day,end_day,power) result(ok)
    class(material_age_cache_t),intent(in)::self
    integer(int64),intent(in)::physics,source,lineage,revision
    integer,intent(in)::owner_node
    integer(int64),intent(in)::activation_epoch
    real(real64),intent(in)::begin_day,end_day,power
    ok=self%valid.and.self%physics==physics.and.self%source==source.and.self%lineage==lineage.and. &
      self%revision==revision.and.self%owner_node==owner_node.and.self%activation_epoch==activation_epoch.and. &
      self%begin_day==begin_day.and.self%end_day==end_day.and.self%power==power
  end function

  subroutine evaluate_material_age_cache(cache,physics,source,lineage,revision,owner_node,activation_epoch, &
      query_day,result,work_limit)
    type(material_age_cache_t),intent(in)::cache
    integer(int64),intent(in)::physics,source,lineage,revision
    integer,intent(in)::owner_node
    integer(int64),intent(in)::activation_epoch
    real(real64),intent(in)::query_day
    type(material_age_cache_value_t),intent(out)::result
    integer,intent(in),optional::work_limit
    real(real64),allocatable::recent(:)
    real(real64)::value,z,error,elapsed
    integer::limit,i
    result=material_age_cache_value_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or..not.cache%valid)return
    if(cache%physics/=physics.or.cache%source/=source.or.cache%lineage/=lineage.or.cache%revision/=revision)return
    if(cache%owner_node/=owner_node.or.cache%activation_epoch/=activation_epoch)return
    if(.not.ieee_is_finite(query_day))return
    if(query_day<cache%begin_day.or.query_day>cache%end_day)return
    if(query_day==cache%begin_day.or.query_day==cache%end_day)then
      result%work_used=1
      if(query_day==cache%begin_day)then
        value=cache%begin_value;error=cache%begin_error
      else
        value=cache%end_value;error=cache%end_error
      endif
    else
      ! Relative coordinates avoid rounding an absolute midpoint back into a
      ! narrow interval. Each polynomial term is charged as kernel work.
      elapsed=query_day-cache%begin_day;z=(elapsed-cache%half_width)/cache%half_width
      value=0
      do i=ubound(cache%polynomial,1),0,-1
        if(.not.tick())return
        value=value*z+cache%polynomial(i)
      enddo
      allocate(recent(size(cache%recent_ages)))
      do i=1,size(recent)
        if(.not.tick())return
        if(cache%power>0)then
          recent(i)=cache%recent_weights(i)*sqrt(cache%recent_ages(i)+elapsed)
        else
          recent(i)=cache%recent_weights(i)/sqrt(cache%recent_ages(i)+elapsed)
        endif
      enddo
      value=value+pair_sum(recent,1,size(recent));error=cache%error
    endif
    if(.not.all(ieee_is_finite([value,error])).or.value<0)return
    result%value=value;result%error_allowance=error
    result%lower=max(0d0,ieee_next_after(value-error,-huge(value)))
    result%upper=ieee_next_after(value+error,huge(value));result%valid=.true.;result%status=1
  contains
    logical function tick() result(ok)
      result%work_used=result%work_used+1;ok=result%work_used<=limit
      if(.not.ok)result%status=2
    end function
  end subroutine evaluate_material_age_cache

  subroutine evaluate_material_age_cache_mean(cache,physics,source,lineage,revision,owner_node,activation_epoch, &
      query_day,lag_days,result,work_limit)
    type(material_age_cache_t),intent(in)::cache
    integer(int64),intent(in)::physics,source,lineage,revision,activation_epoch
    integer,intent(in)::owner_node
    real(real64),intent(in)::query_day,lag_days
    type(material_age_cache_value_t),intent(out)::result
    integer,intent(in),optional::work_limit
    real(real64),allocatable::recent(:)
    real(real64)::elapsed,left_elapsed,zright,zleft,at_left,difference,value,error
    integer::limit,i
    result=material_age_cache_value_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or..not.cache%valid.or..not.cache%mean_valid)return
    if(cache%physics/=physics.or.cache%source/=source.or.cache%lineage/=lineage.or.cache%revision/=revision)return
    if(cache%owner_node/=owner_node.or.cache%activation_epoch/=activation_epoch)return
    if(.not.all(ieee_is_finite([query_day,lag_days])))return
    if(query_day<cache%begin_day.or.query_day>cache%end_day.or.lag_days<0)return
    elapsed=query_day-cache%begin_day
    if(lag_days>elapsed)return
    left_elapsed=elapsed-lag_days
    zright=(elapsed-cache%half_width)/cache%half_width
    zleft=(left_elapsed-cache%half_width)/cache%half_width
    ! Simultaneous Horner divided difference. Never subtract two nearly
    ! equal clock values; at lag0 this is the polynomial derivative.
    if(.not.tick())return
    at_left=cache%polynomial(ubound(cache%polynomial,1));difference=0
    do i=ubound(cache%polynomial,1)-1,0,-1
      if(.not.tick())return
      difference=difference*zright+at_left
      at_left=at_left*zleft+cache%polynomial(i)
    enddo
    value=difference/cache%half_width
    allocate(recent(size(cache%recent_ages)))
    do i=1,size(recent)
      if(.not.tick())return
      if(cache%recent_weights(i)==0)then
        recent(i)=0;cycle
      endif
      recent(i)=cache%recent_weights(i)/(sqrt(cache%recent_ages(i)+elapsed)+ &
        sqrt(cache%recent_ages(i)+left_elapsed))
    enddo
    value=value+pair_sum(recent,1,size(recent));error=cache%mean_error
    if(.not.all(ieee_is_finite([value,error])).or.value<0)return
    result%value=value;result%error_allowance=error
    result%lower=max(0d0,ieee_next_after(value-error,-huge(value)))
    result%upper=ieee_next_after(value+error,huge(value));result%valid=.true.;result%status=1
  contains
    logical function tick() result(ok)
      result%work_used=result%work_used+1;ok=result%work_used<=limit
      if(.not.ok)result%status=2
    end function
  end subroutine evaluate_material_age_cache_mean

  recursive pure function pair_sum(values,first,last) result(total)
    real(real64),intent(in)::values(:)
    integer,intent(in)::first,last
    real(real64)::total
    integer::middle
    if(last<first)then
      total=0
    else if(first==last)then
      total=values(first)
    else
      middle=first+(last-first)/2;total=pair_sum(values,first,middle)+pair_sum(values,middle+1,last)
    endif
  end function
end module mod_macropore_material_age_cache
