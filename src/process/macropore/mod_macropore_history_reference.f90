module mod_macropore_history_reference
  use,intrinsic::iso_fortran_env,only:int64,real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_continuation_state,only:macropore_material_history_t
  use mod_macropore_material_reference,only:macropore_wall_geometry_epoch_t, &
    macropore_material_reference_increment_t,evaluate_material_reference_increment
  implicit none
  private
  type,public::macropore_history_reference_config_t
    integer(int64)::physics_identity=0,source_rule_identity=0
    real(real64),allocatable::theta_s(:),theta_r(:),sorptivity_max(:),sorptivity_alpha(:)
    real(real64),allocatable::height_cm(:),diameter_cm(:),nominal_wall_fraction(:,:)
    real(real64),allocatable::source_nodes(:),source_weights(:)
  end type
  type,public::macropore_history_reference_result_t
    logical::valid=.false.,constant_geometry=.false.
    integer::status=0,work_used=0,source_queries=0,geometry_queries=0
    real(real64)::reference=0,error_allowance=0
  end type
  public::evaluate_history_reference
contains
  subroutine evaluate_history_reference(history,config,node,query_day,absolute_tolerance,result,work_limit,frame_indices)
    type(macropore_material_history_t),intent(in)::history
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node
    real(real64),intent(in)::query_day,absolute_tolerance
    type(macropore_history_reference_result_t),intent(out)::result
    integer,intent(in),optional::work_limit
    integer,intent(in),optional::frame_indices(:)
    integer,allocatable::frames(:)
    real(real64),allocatable::parts(:),part_errors(:)
    integer::n,nd,nq,nf,i,j,id,index,previous,limit,source_count,npieces,depth,span,scan,scan_count
    real(real64)::height,normal,Cfixed,t,elapsed,duration,width,u,age_at_anchor,birth_fraction,deficit,S0
    real(real64)::accumulated,errors,source_tolerance,initial_theta
    logical::constant,available
    result=macropore_history_reference_result_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000)return
    if(.not.history%ready())return
    n=history%num_nodes;nd=history%num_domains
    if(node<1.or.node>n)return
    if(history%activation_epoch(node)==0)then
      result%status=3;return
    endif
    if(config%physics_identity/=history%physics_identity.or.config%source_rule_identity/=history%source_rule_identity)return
    if(.not.all(ieee_is_finite([query_day,absolute_tolerance])))return
    if(query_day<history%activation_begin_day(node).or.query_day>history%accepted_day.or.absolute_tolerance<=0)return
    if(.not.allocated(config%theta_s).or..not.allocated(config%theta_r).or. &
       .not.allocated(config%sorptivity_max).or..not.allocated(config%sorptivity_alpha).or. &
       .not.allocated(config%height_cm).or..not.allocated(config%diameter_cm).or. &
       .not.allocated(config%nominal_wall_fraction).or..not.allocated(config%source_nodes).or. &
       .not.allocated(config%source_weights))return
    if(size(config%theta_s)/=n.or.size(config%theta_r)/=n.or.size(config%sorptivity_max)/=n.or. &
       size(config%sorptivity_alpha)/=n.or.size(config%height_cm)/=n.or.size(config%diameter_cm)/=n)return
    if(any(shape(config%nominal_wall_fraction)/=[nd,n]))return
    nq=size(config%source_nodes)
    if(nq<1.or.nq>64.or.size(config%source_weights)/=nq)return
    if(.not.all(ieee_is_finite(config%theta_s)).or..not.all(ieee_is_finite(config%theta_r)).or. &
       .not.all(ieee_is_finite(config%sorptivity_max)).or..not.all(ieee_is_finite(config%sorptivity_alpha)).or. &
       .not.all(ieee_is_finite(config%height_cm)).or..not.all(ieee_is_finite(config%diameter_cm)).or. &
       .not.all(ieee_is_finite(config%nominal_wall_fraction)).or..not.all(ieee_is_finite(config%source_nodes)).or. &
       .not.all(ieee_is_finite(config%source_weights)))return
    if(any(config%theta_s<=config%theta_r).or.any(config%theta_r<0).or.any(config%theta_s>1).or. &
       any(config%sorptivity_max<0).or.any(config%sorptivity_alpha<=0).or.any(config%height_cm<=0).or. &
       any(config%diameter_cm<=0).or.any(config%nominal_wall_fraction<0).or.any(config%nominal_wall_fraction>1))return
    if(any(abs(config%source_nodes)>=1).or.any(config%source_weights<=0))return
    if(abs(sum(config%source_weights)-2)>32*nq*epsilon(1d0))return
    do i=2,nq
      if(config%source_nodes(i)<=config%source_nodes(i-1))return
    enddo
    height=config%height_cm(node);normal=config%theta_s(node)-config%theta_r(node)
    if(sum(config%nominal_wall_fraction(:,node))>1+4*epsilon(1d0))return
    if(history%matrix_reference_volume_cm(node)>height)return
    if(query_day==history%activation_begin_day(node))then
      result%valid=.true.;result%status=1;return
    endif
    allocate(frames(size(history%frames)));nf=0;previous=0;constant=.true.;source_count=0
    t=history%activation_begin_day(node)
    scan_count=size(history%frames)
    if(present(frame_indices))scan_count=size(frame_indices)
    do scan=1,scan_count
      if(.not.tick())return
      i=scan
      if(present(frame_indices))i=frame_indices(scan)
      if(i<1.or.i>size(history%frames))return
      associate(f=>history%frames(i))
        if(f%node/=node.or.f%activation_epoch/=history%activation_epoch(node))then
          if(present(frame_indices))return
          cycle
        endif
        if(f%begin_day/=t)return
        if(min(f%theta_begin,f%theta_end)<config%theta_r(node).or. &
           max(f%theta_begin,f%theta_end)>config%theta_s(node))return
        if(any(f%wet_lower_begin_cm/=0).or.any(f%wet_lower_end_cm/=0).or. &
           any(f%wet_upper_begin_cm>height).or.any(f%wet_upper_end_cm>height))return
        ! This source recipe is the already-qualified growing, surviving
        ! contact representation. Drying/death/saturation need event epochs;
        ! they are refused here rather than silently treated as growth.
        if(any(f%wet_upper_end_cm<f%wet_upper_begin_cm))return
        if(max(sum(f%capacity_begin_cm),sum(f%capacity_end_cm))>=height)return
        if(previous==0)then
          Cfixed=sum(f%capacity_begin_cm);initial_theta=f%theta_begin
          source_count=count(f%wet_upper_begin_cm>0)
        else
          if(f%theta_begin/=history%frames(previous)%theta_end)return
          if(any(f%wet_upper_begin_cm/=history%frames(previous)%wet_upper_end_cm))return
          if(any(f%capacity_begin_cm/=history%frames(previous)%capacity_end_cm))return
        endif
        constant=constant.and.sum(f%capacity_begin_cm)==Cfixed.and.sum(f%capacity_end_cm)==Cfixed
        nf=nf+1;frames(nf)=i;previous=i;t=f%end_day
        if(f%begin_day<query_day)source_count=source_count+nq*count(f%wet_upper_end_cm>f%wet_upper_begin_cm)
      end associate
    enddo
    if(nf==0.or.t/=history%accepted_day)return
    result%constant_geometry=constant
    if(source_count==0)then
      result%valid=.true.;result%status=1;return
    endif
    source_tolerance=absolute_tolerance/(real(source_count,real64)*max(1,nf))
    allocate(parts(limit),part_errors(limit));npieces=0
    accumulated=0;errors=0
    ! Inherited contact starts absorption at activation, preserving physical
    ! wet births in the separate owned patch records. It is not a new wetting.
    S0=config%sorptivity_max(node)*((config%theta_s(node)-initial_theta)/normal)**config%sorptivity_alpha(node)
    do id=1,nd
      width=history%frames(frames(1))%wet_upper_begin_cm(id)
      if(width==0)cycle
      call contribution(id,history%activation_begin_day(node),0d0,S0,width,available)
      if(.not.available)return
    enddo
    do index=1,nf
      i=frames(index)
      associate(f=>history%frames(i))
        if(query_day<=f%begin_day)exit
        duration=f%end_day-f%begin_day;elapsed=min(query_day,f%end_day)-f%begin_day
        do id=1,nd
          width=(f%wet_upper_end_cm(id)-f%wet_upper_begin_cm(id))*elapsed/duration
          if(width==0)cycle
          do j=1,nq
            u=(config%source_nodes(j)+1)/2
            age_at_anchor=elapsed*u*u;birth_fraction=(elapsed/duration)*(1-u*u)
            deficit=(config%theta_s(node)-f%theta_begin)+ &
              ((config%theta_s(node)-f%theta_end)-(config%theta_s(node)-f%theta_begin))*birth_fraction
            S0=config%sorptivity_max(node)*(deficit/normal)**config%sorptivity_alpha(node)
            call contribution(id,min(query_day,f%end_day),age_at_anchor,S0, &
              width*config%source_weights(j)*u,available)
            if(.not.available)return
          enddo
        enddo
      end associate
    enddo
    accumulated=positive_pair_sum(parts,1,npieces);errors=positive_pair_sum(part_errors,1,npieces)
    if(.not.all(ieee_is_finite([accumulated,errors])))return
    depth=0;span=1
    do while(span<npieces)
      span=2*span;depth=depth+1
    enddo
    errors=errors+(32d0+4d0*depth)*epsilon(1d0)*abs(accumulated)
    result%error_allowance=errors
    if(errors>absolute_tolerance)then
      result%status=4;return
    endif
    result%reference=accumulated;result%valid=.true.;result%status=1
  contains
    logical function tick() result(yes)
      result%work_used=result%work_used+1;yes=result%work_used<=limit
      if(.not.yes)result%status=2
    end function
    subroutine contribution(domain,anchor,birth_age_at_anchor,seed,length,ok)
      integer,intent(in)::domain
      real(real64),intent(in)::anchor,birth_age_at_anchor,seed,length
      logical,intent(out)::ok
      type(macropore_wall_geometry_epoch_t)::epoch
      type(macropore_material_reference_increment_t)::r
      real(real64)::age0,age1,a0,first_fraction,last_fraction,C0,C1,piece_end,amount
      integer::q,k,remaining
      ok=.false.
      if(.not.tick())return
      result%source_queries=result%source_queries+1
      if(seed==0.or.length==0.or.config%nominal_wall_fraction(domain,node)==0)then
        ok=.true.;return
      endif
      if(constant)then
        age1=(query_day-anchor)+birth_age_at_anchor
        if(age1<0)return
        amount=(4*config%nominal_wall_fraction(domain,node)/config%diameter_cm(node))*sqrt(1-Cfixed/height)* &
          seed*length/history%matrix_reference_volume_cm(node)*sqrt(age1)
        npieces=npieces+1;parts(npieces)=amount;part_errors(npieces)=32*epsilon(1d0)*abs(amount)
        ok=.true.;return
      endif
      do q=1,nf
        k=frames(q)
        associate(g=>history%frames(k))
          if(g%begin_day>=query_day)exit
          if(.not.tick())return
          result%geometry_queries=result%geometry_queries+1
          piece_end=min(query_day,g%end_day)
          age0=(g%begin_day-anchor)+birth_age_at_anchor
          age1=(piece_end-anchor)+birth_age_at_anchor
          if(age1<=0)cycle
          a0=max(0d0,age0)
          first_fraction=max(0d0,-age0)/(g%end_day-g%begin_day)
          last_fraction=(piece_end-g%begin_day)/(g%end_day-g%begin_day)
          C0=sum(g%capacity_begin_cm);C1=sum(g%capacity_end_cm)
          ! Shift this affine geometry piece into cohort-age coordinates.
          ! No rounded absolute birth date is formed, even for young material.
          epoch%begin_day=a0;epoch%end_day=age1
          epoch%volume_begin_cm=(1-first_fraction)*C0+first_fraction*C1
          epoch%volume_end_cm=(1-last_fraction)*C0+last_fraction*C1
          epoch%height_cm=height;epoch%diameter_cm=config%diameter_cm(node)
          epoch%nominal_wall_fraction=config%nominal_wall_fraction(domain,node)
          epoch%matrix_reference_fraction=history%matrix_reference_volume_cm(node)/height
          remaining=limit-result%work_used
          if(remaining==0)then
            result%work_used=result%work_used+1;result%status=2;return
          endif
          call evaluate_material_reference_increment(epoch,0d0,seed,length,a0,age1,source_tolerance,r,remaining)
          result%work_used=result%work_used+r%work_used
          if(.not.r%valid)then
            result%status=r%status;return
          endif
          npieces=npieces+1;parts(npieces)=r%increment;part_errors(npieces)=r%analytic_remainder+r%roundoff_allowance
        end associate
      enddo
      ok=.true.
    end subroutine contribution
  end subroutine evaluate_history_reference

  recursive pure function positive_pair_sum(values,first,last) result(total)
    real(real64),intent(in)::values(:)
    integer,intent(in)::first,last
    real(real64)::total
    integer::middle
    if(last<first)then
      total=0
    else if(first==last)then
      total=values(first)
    else
      middle=first+(last-first)/2
      total=positive_pair_sum(values,first,middle)+positive_pair_sum(values,middle+1,last)
    endif
  end function positive_pair_sum
end module mod_macropore_history_reference
