! One-sided theta_s source preparation for static and explicitly grown prefixes.
! This module does not publish an event, close history, or replace HeadCalc.
module mod_macropore_arrival_source
  use,intrinsic::iso_fortran_env,only:real64,int64
  use,intrinsic::iso_c_binding,only:c_double
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_two_sided_excess,only:two_sided_excess_report_t,enclose_two_sided_past_excess
  use mod_macropore_excess_enclosure,only:excess_enclosure_result_t,enclose_positive_past_excess
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t, &
    macropore_history_reference_result_t,evaluate_history_reference
  use mod_macropore_history_prefix_cache,only:build_history_prefix_age_cache
  use mod_macropore_material_age_cache,only:material_age_cache_t,material_age_cache_build_t, &
    material_age_cache_value_t,evaluate_material_age_cache,evaluate_material_age_cache_mean,complete_material_age_cache
  implicit none
  private
  type,public::arrival_source_result_t
    logical::valid=.false.,whole_young_phi=.false.,no_growth=.false.
    integer::status=3,work_used=0,cut_iterations=0
    character(40)::stage='input-contract'
    real(real64)::reference=0,rate=0,darcy=0,old_excess=0,young_excess=0,cut=0
    real(real64)::p1_end=0,p2_eta=0,p2_end=0,mean_lower=0,negative_curvature=0,cut_margin=0
    real(real64)::mean_at_fraction=0
    real(real64)::past_excess=0,rate_error=0,past_crossing_margin=huge(1d0),mean_error=0
    integer::enclosed_supports=0,two_sided_supports=0
    integer::past_darcy_certified=0
    real(real64)::past_darcy_margin=huge(1d0)
  end type
  ! An inequality for bracket construction, never a measured physical source.
  type,public::arrival_source_bound_t
    logical::valid=.false.
    integer::status=3,work_used=0
    character(40)::stage='bound-input-contract'
    real(real64)::rate_upper=0,reference_upper=0,initial_upper=0,past_upper=0,young_upper=0
    real(real64)::chronological_derivative_upper=0,p1_end=0
  end type
  type,public::grown_arrival_context_t
    private
    logical::valid=.false.
    integer::owner_node=0
    real(real64)::end_day=0
    type(macropore_continuation_state_t)::origin
    type(macropore_history_reference_config_t)::config
    type(material_age_cache_t)::prefix
    integer,allocatable::birth_frames(:)
    real(real64),allocatable::birth_amplitude(:,:),birth_age(:,:)
    real(real64)::birth_geometry=0,initial_birth_amplitude=0
    logical::past_slope_ready=.false.
    real(real64),allocatable::birth_slope_upper(:)
  contains
    procedure,public::birth_reference=>evaluate_planned_birth_reference
  end type
  integer,parameter,public::ARRIVAL_SOURCE_ORIGINAL=0,ARRIVAL_SOURCE_ONE_SIDED=1,ARRIVAL_SOURCE_TWO_SIDED=2
  public::resolve_arrival_source_policy
  public::evaluate_arrival_front_source
  public::evaluate_grown_arrival_front_source
  public::prepare_grown_arrival_context
  public::complete_grown_arrival_context
  public::same_grown_arrival_context_binding
  public::bound_grown_arrival_front_source
  interface
    function c_log1p(x) bind(C,name='log1p') result(y)
      import::c_double
      real(c_double),value::x
      real(c_double)::y
    end function
    function c_expm1(x) bind(C,name='expm1') result(y)
      import::c_double
      real(c_double),value::x
      real(c_double)::y
    end function
  end interface
contains

  pure subroutine resolve_arrival_source_policy(enclose_past_excess,past_excess_policy,policy,ok)
    logical,intent(in),optional::enclose_past_excess
    integer,intent(in),optional::past_excess_policy
    integer,intent(out)::policy
    logical,intent(out)::ok
    policy=ARRIVAL_SOURCE_ORIGINAL;ok=.false.
    if(present(enclose_past_excess))then
      if(enclose_past_excess)policy=ARRIVAL_SOURCE_ONE_SIDED
    endif
    if(present(past_excess_policy))then
      if(past_excess_policy<ARRIVAL_SOURCE_ORIGINAL.or.past_excess_policy>ARRIVAL_SOURCE_TWO_SIDED)return
      if(present(enclose_past_excess))then
        if(enclose_past_excess.neqv.(past_excess_policy/=ARRIVAL_SOURCE_ORIGINAL))return
      endif
      policy=past_excess_policy
    endif
    ok=.true.
  end subroutine
  subroutine bound_grown_arrival_front_source(accepted,config,node,end_day,new_wet,kh,shape,flux_nodes,flux_weights, &
      context,result,work_limit)
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node
    real(real64),intent(in)::end_day,new_wet,kh,shape,flux_nodes(:),flux_weights(:)
    type(grown_arrival_context_t),intent(in)::context
    type(arrival_source_bound_t),intent(out)::result
    integer,intent(in),optional::work_limit
    type(material_age_cache_value_t)::prefix_value
    real(real64)::begin,dt,height,capacity,normal,alpha,gamma,A,Cbase,Dcoef,oldwet,pending,d0,d1,delta
    real(real64)::initial_width,initial_coefficient,earliest,span,width,u,y,q,seed,z,qa,qb,qscale,post,term,scale
    real(real64)::margin,Mhist,fp,time_pad,B,p0,p1,p1scale,seeds,part_bound,new_reference,Tnow,Terror,Tupper
    real(real64)::deriv_lower,deriv_upper,curvature,Meff,Mnew,phi,edge0,edge1,total_width,age_max
    integer::limit,first,last,i,j,nq
    logical::ok
    result=arrival_source_bound_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000)return
    if(.not.all(ieee_is_finite([end_day,new_wet,kh,shape])).or.kh<=0.or.shape<=0)return
    if(.not.tick())return
    if(.not.context_matches(context,accepted,config,node,end_day))return
    if(accepted%num_domains/=1)return
    nq=size(flux_nodes)
    if(nq<1.or.nq>64.or.size(flux_weights)/=nq)return
    if(.not.all(ieee_is_finite(flux_nodes)).or..not.all(ieee_is_finite(flux_weights)))return
    if(any(abs(flux_nodes)>=1).or.any(flux_weights<=0).or.abs(sum(flux_weights)-2)>32*nq*epsilon(1d0))return
    associate(h=>accepted%material_history)
      begin=h%accepted_day;dt=end_day-begin
      if(dt<=0.or.h%activation_epoch(node)<=0)return
      first=0;last=0;earliest=huge(1d0);total_width=0
      do i=1,size(h%frames)
        if(.not.tick())return
        if(h%frames(i)%node/=node.or.h%frames(i)%activation_epoch/=h%activation_epoch(node))cycle
        if(first==0)first=i
        last=i
        width=h%frames(i)%wet_upper_end_cm(1)-h%frames(i)%wet_upper_begin_cm(1)
        if(width<0)return
        if(width>0)earliest=min(earliest,h%frames(i)%begin_day)
        total_width=total_width+width
      enddo
      if(first==0.or.last<=first.or.total_width<=0.or.earliest<=h%activation_begin_day(node))return
      height=config%height_cm(node);capacity=sum(accepted%volume_domain_cp(:,node))
      oldwet=h%frames(last)%wet_upper_end_cm(1);pending=new_wet-oldwet
      if(pending<0.or.new_wet>height.or.capacity<=0.or.capacity>=height)return
      if(h%frames(last)%theta_end>=config%theta_s(node))return
      normal=config%theta_s(node)-config%theta_r(node);alpha=config%sorptivity_alpha(node)
      if(normal<=0.or.alpha<=.5d0.or.alpha>=1)return
      gamma=4*config%nominal_wall_fraction(1,node)/config%diameter_cm(node)*sqrt(1-capacity/height)
      if(gamma<=0)return
      A=gamma*config%sorptivity_max(node)/normal**alpha;Cbase=A/h%matrix_reference_volume_cm(node)
      Dcoef=8*shape*config%nominal_wall_fraction(1,node)*kh/config%diameter_cm(node)**2
      fp=(512+64*real(nq,real64)+16*real(size(config%source_nodes),real64)+ &
        4*real(size(h%frames),real64))*epsilon(1d0)
      initial_width=h%frames(first)%wet_upper_begin_cm(1)
      initial_coefficient=Cbase*(config%theta_s(node)-h%frames(first)%theta_begin)**alpha*initial_width
      if(initial_coefficient<=0)return
      Mhist=initial_coefficient/(2*sqrt(earliest-h%activation_begin_day(node)))
      result%stage='bound-chronological-envelope'
      ! Qprime has the sign of Delta: its remaining bracket is
      ! 2.5*d0+(alpha+1.5)*Delta*r*q > 0 for d0,d1>0, alpha in(.5,1).
      ! Cover both the affine partial frame and its frozen completed roots.
      do i=first,last
        if(.not.tick())return
        if(h%frames(i)%node/=node.or.h%frames(i)%activation_epoch/=h%activation_epoch(node))cycle
        associate(f=>h%frames(i))
          width=f%wet_upper_end_cm(1)-f%wet_upper_begin_cm(1)
          if(width==0)cycle
          span=f%end_day-f%begin_day;d0=config%theta_s(node)-f%theta_begin
          d1=config%theta_s(node)-f%theta_end;delta=d1-d0
          if(span<=0.or.min(d0,d1)<=0)return
          qa=0;qb=0;qscale=0;post=0
          do j=1,size(config%source_nodes)
            if(.not.tick())return
            u=(config%source_nodes(j)+1)/2;y=u*u;q=1-y;seed=config%source_weights(j)*y
            z=d0+delta*q
            if(z<=0)return
            qa=qa+seed*1.5d0*d0**alpha
            term=1.5d0*z**alpha;scale=alpha*delta*q*z**(alpha-1)
            qb=qb+seed*(term+scale);qscale=qscale+seed*(abs(term)+abs(scale))
            post=post+config%source_weights(j)*z**alpha/2
          enddo
          margin=128*epsilon(1d0)*(abs(qa)+qscale)
          if(min(qa,qb)<=margin)return
          Mhist=Mhist+Cbase*width/sqrt(span)*max(max(qa,qb)+margin,post)*(1+fp)
        end associate
      enddo
      Mhist=Mhist*(1+fp)
      if(.not.tick())return
      call context%prefix%clock_bounds(deriv_lower,deriv_upper,curvature,ok)
      if(.not.ok)return
      if(result%work_used>=limit)then
        ok=tick();return
      endif
      call evaluate_material_age_cache(context%prefix,h%physics_identity,h%source_rule_identity,h%lineage_id, &
        h%revision+1,node,h%activation_epoch(node),end_day,prefix_value,limit-result%work_used)
      result%work_used=result%work_used+prefix_value%work_used
      if(.not.prefix_value%valid)then
        result%status=prefix_value%status;return
      endif
      d0=config%theta_s(node)-h%frames(last)%theta_end
      B=Cbase*(pending/dt)*d0**alpha;p0=0;p1=0;p1scale=0;seeds=0;part_bound=0
      do j=1,size(config%source_nodes)
        if(.not.tick())return
        u=(config%source_nodes(j)+1)/2;y=u*u;q=1-y;seed=config%source_weights(j)*y
        p0=p0+seed*y**alpha;seeds=seeds+seed
        term=1.5d0*y**alpha;scale=-alpha*q*y**(alpha-1)
        p1=p1+seed*(term+scale);p1scale=p1scale+seed*(abs(term)+abs(scale))
        part_bound=part_bound+seed*(1.5d0+alpha*q*y**(alpha-1))
      enddo
      if(p1<=128*epsilon(1d0)*p1scale)return
      new_reference=B*dt**1.5d0*p0;Tnow=prefix_value%value+new_reference
      Terror=prefix_value%error_allowance+128*epsilon(1d0)*abs(Tnow);Tupper=(Tnow+Terror)*(1+fp)
      time_pad=8*epsilon(1d0)*max(1d0,abs(end_day))
      Meff=Mhist*(1+time_pad/dt)+(new_reference+Terror+256*epsilon(1d0)*Tupper)/dt
      age_max=end_day-earliest+time_pad
      phi=A*Meff**alpha*age_max**(alpha-.5d0)/2
      ! Factor2 bounds the actual positive sqrt(age) cut quadrature as well
      ! as the continuous wall integral: (hi-lo)*hi <= hi*hi-lo*lo.
      result%past_upper=2*total_width*phi
      phi=A*Tupper**alpha/(2*sqrt(end_day-h%activation_begin_day(node)))
      edge1=phi-Dcoef*(new_wet-initial_width);edge0=edge1-Dcoef*initial_width
      if(edge0>=0)then
        result%initial_upper=initial_width*(edge0+edge1)/2
      else if(edge1>0)then
        result%initial_upper=edge1*edge1/(2*Dcoef)
      endif
      Mnew=deriv_upper+1.5d0*B*sqrt(dt)*seeds+context%prefix%mean_error_bound()+ &
        128*epsilon(1d0)*(deriv_upper+B*sqrt(dt)*part_bound)
      ! Both pending integration maps have positive Jacobian<=2.
      result%young_upper=2*pending*A*Mnew**alpha*dt**(alpha-.5d0)
      result%rate_upper=(Dcoef*new_wet*new_wet/2+result%initial_upper+result%past_upper+result%young_upper)*(1+fp)
      result%reference_upper=Tupper;result%chronological_derivative_upper=Mhist;result%p1_end=p1
      if(.not.all(ieee_is_finite([result%rate_upper,Tupper,Mhist,p1])).or.result%rate_upper<0)return
      result%valid=.true.;result%status=1;result%stage='bound-not-physical-evaluation'
    end associate
  contains
    logical function tick() result(ok)
      result%work_used=result%work_used+1;ok=result%work_used<=limit
      if(.not.ok)result%status=2
    end function
  end subroutine
  subroutine prepare_grown_arrival_context(accepted,config,node,end_day,context,report,work_limit,bound_only)
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node
    real(real64),intent(in)::end_day
    type(grown_arrival_context_t),intent(out)::context
    type(material_age_cache_build_t),intent(out)::report
    integer,intent(in),optional::work_limit
    logical,intent(in),optional::bound_only
    logical::only_bound
    type(grown_arrival_context_t)::local
    integer::limit
    report=material_age_cache_build_t()
    only_bound=.false.
    if(present(bound_only))only_bound=bound_only
    call build_history_prefix_age_cache(accepted,config,node,end_day,.5d0,2d-15,local%prefix,report,work_limit, &
      mean_absolute_tolerance=1d-16,positive_roots_only=only_bound)
    if(.not.report%valid)return
    local%origin=accepted;local%config=config;local%owner_node=node;local%end_day=end_day
    if(only_bound)then
      ! This immutable context supports only the necessary sign inequality.
      ! An absent birth plan explicitly forbids physical source/receipt use.
      local%valid=.true.;context=local;return
    endif
    limit=20000
    if(present(work_limit))limit=work_limit
    call prepare_birth_reference_plan(local,report,limit)
    if(.not.report%valid)return
    call prepare_birth_derivative_plan(local,report,limit)
    if(.not.report%valid)return
    local%valid=.true.
    context=local
  end subroutine
  subroutine complete_grown_arrival_context(context,report,work_limit,retain_exact_prefix)
    type(grown_arrival_context_t),intent(inout)::context
    type(material_age_cache_build_t),intent(out)::report
    integer,intent(in),optional::work_limit
    logical,intent(in),optional::retain_exact_prefix
    logical::keep_exact,group_ready
    type(grown_arrival_context_t)::local
    integer::limit
    report=material_age_cache_build_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(.not.context%valid.or.allocated(context%birth_frames))return
    local=context
    keep_exact=.false.
    if(present(retain_exact_prefix))keep_exact=retain_exact_prefix
    if(keep_exact)then
      if(limit==0)then
        report%status=2;report%work_used=1;return
      endif
      if(limit<1.or.limit>20000)return
      ! Only a validated bound-only context can reach this branch. Its opaque
      ! prefix retains all original positive roots and exact-root allowances.
      ! Physical source capability still requires BOTH original birth plans.
      if(.not.local%prefix%ready())return
      report%valid=.true.;report%status=1
    else
      call complete_material_age_cache(local%prefix,report,limit)
    endif
    if(.not.report%valid)return
    call prepare_birth_reference_plan(local,report,limit)
    if(.not.report%valid)return
    group_ready=.false.
    if(keep_exact)then
      call try_group_birth_derivative_plan(local,report,limit,group_ready)
      if(.not.report%valid)return
    endif
    if(.not.group_ready)call prepare_birth_derivative_plan(local,report,limit)
    if(.not.report%valid)return
    ! A failed completion keeps the caller's original bound-only context;
    ! physical source capability is published only with the complete plans.
    context=local
  end subroutine

  subroutine try_group_birth_derivative_plan(context,report,limit,supported)
    use,intrinsic::iso_fortran_env,only:real128
    type(grown_arrival_context_t),intent(inout)::context
    type(material_age_cache_build_t),intent(inout)::report
    integer,intent(in)::limit
    logical,intent(out)::supported
    real(real64),allocatable::upper(:)
    real(real128),allocatable::mass(:),moment(:),amin(:),amax(:),ends(:)
    real(real64)::normal64,Cbase64
    real(real128)::alpha,eps,pad,seed,span,width,left,finish,previous_end,epoch
    real(real128)::d0,d1,delta,u,q,w,z,qa,qb,scale,post,term,variation,margin,own,value,amp,age,suffix
    real(real128)::older,latest,elapsed,mean,rho,bound,cmass,cmoment,cmin,cmax,shift
    integer::node,n,k,i,j,idx,first
    supported=.false.;node=context%owner_node;n=size(context%birth_frames)
    context%past_slope_ready=.false.
    if(.not.tick())return
    alpha=real(context%config%sorptivity_alpha(node),real128)
    if(.not.ieee_is_finite(alpha))return
    if(alpha<=.5_real128.or.alpha>=1._real128)return
    associate(h=>context%origin%material_history,cfg=>context%config)
      normal64=cfg%theta_s(node)-cfg%theta_r(node)
      Cbase64=context%birth_geometry*cfg%sorptivity_max(node)/normal64**cfg%sorptivity_alpha(node)/ &
        h%matrix_reference_volume_cm(node)
      if(.not.ieee_is_finite(Cbase64))return
      if(Cbase64<0)return
      seed=real(context%initial_birth_amplitude,real128);epoch=real(h%activation_begin_day(node),real128)
      if(.not.ieee_is_finite(seed))return
      if(seed<0)return
      allocate(upper(size(h%frames)));upper=0
      allocate(mass(n),moment(n),amin(n),amax(n),ends(n))
      eps=real(epsilon(1d0),real128);pad=(4096._real128+8._real128*20000._real128)*eps
      previous_end=-huge(1._real128);latest=0
      do k=1,n
        if(.not.tick())return
        i=context%birth_frames(k)
        associate(f=>h%frames(i))
          left=real(f%begin_day,real128);finish=real(f%end_day,real128)
          span=finish-left;width=real(f%wet_upper_end_cm(1),real128)-real(f%wet_upper_begin_cm(1),real128)
          if(span<=0.or.width<0.or.left<previous_end)return
          if(any(f%wet_lower_begin_cm/=0).or.any(f%wet_lower_end_cm/=0))return
          previous_end=finish
          older=latest;idx=k-2
          do while(idx>0)
            if(.not.tick())return
            if(mass(idx)>0)then
              elapsed=left-ends(idx);mean=moment(idx)/mass(idx)
              if(mean<amin(idx).or.mean>amax(idx).or.elapsed+amin(idx)<=0)return
              if(amax(idx)>amin(idx))then
                if(.not.tick())return
                rho=(mean-amin(idx))/(amax(idx)-amin(idx))
                ! x^(-1/2) is convex. The endpoint secant majorizes every
                ! positive frozen root in this chronological dyadic group.
                bound=mass(idx)*((1-rho)/(2*sqrt(elapsed+amin(idx)))+rho/(2*sqrt(elapsed+amax(idx))))
              else
                bound=mass(idx)/(2*sqrt(elapsed+amin(idx)))
              endif
              older=older+bound
            endif
            idx=idx-iand(idx,-idx)
          enddo
          if(width>0)then
            if(left<=epoch)return
            d0=real(cfg%theta_s(node)-f%theta_begin,real128)
            d1=real(cfg%theta_s(node)-f%theta_end,real128);delta=d1-d0
            if(d0<=0.or.d1<0)return
            qa=0;qb=0;scale=0;post=0
            do j=1,size(cfg%source_nodes)
              if(.not.tick())return
              u=real((cfg%source_nodes(j)+1d0)/2,real128);q=1-u*u;w=real(cfg%source_weights(j),real128)
              z=d0+delta*q
              if(z<=0.or.w<=0.or.u<=0.or.u>=1)return
              qa=qa+w*u*u*1.5_real128*d0**alpha
              term=1.5_real128*z**alpha;variation=alpha*delta*q*z**(alpha-1)
              qb=qb+w*u*u*(term+variation);scale=scale+w*u*u*(abs(term)+abs(variation))
              post=post+w*z**alpha/2
            enddo
            margin=128*eps*(abs(qa)+scale)
            if(min(qa,qb)<=margin)return
            own=real(Cbase64,real128)*width/sqrt(span)*max(max(qa,qb)+margin,post)
            if(.not.tick())return
            value=(seed/(2*sqrt(left-epoch))+own+older)*(1+pad)
            if(.not.ieee_is_finite(value).or.value<0.or.value>=real(huge(1d0),real128))return
            upper(i)=nearest(real(value,real64),1d0)
          endif
          cmass=0;cmoment=0;cmin=huge(1._real128);cmax=0;latest=0
          do j=1,size(cfg%source_nodes)
            if(.not.tick())return
            amp=real(context%birth_amplitude(j,k),real128);age=real(context%birth_age(j,k),real128)
            if(.not.ieee_is_finite(amp).or..not.ieee_is_finite(age))return
            if(amp<0)return
            if(amp==0)cycle
            if(age<=0)return
            cmass=cmass+amp;cmoment=cmoment+amp*age;cmin=min(cmin,age);cmax=max(cmax,age)
            latest=latest+amp/(2*sqrt(age))
          enddo
          first=k-iand(k,-k)+1;idx=k-1
          do while(idx>=first)
            if(.not.tick())return
            shift=finish-ends(idx)
            if(shift<0)return
            if(mass(idx)>0)then
              cmass=cmass+mass(idx);cmoment=cmoment+moment(idx)+mass(idx)*shift
              cmin=min(cmin,amin(idx)+shift);cmax=max(cmax,amax(idx)+shift)
            endif
            idx=idx-iand(idx,-idx)
          enddo
          if(.not.all(ieee_is_finite([cmass,cmoment,cmin,cmax,latest])))return
          mass(k)=cmass;moment(k)=cmoment;amin(k)=cmin;amax(k)=cmax;ends(k)=finish
        end associate
      enddo
      suffix=0
      do k=n,1,-1
        if(.not.tick())return
        i=context%birth_frames(k);suffix=max(suffix,real(upper(i),real128));upper(i)=real(suffix,real64)
      enddo
    end associate
    call move_alloc(upper,context%birth_slope_upper)
    context%past_slope_ready=.true.;supported=.true.
  contains
    logical function tick() result(ok)
      report%work_used=report%work_used+1;ok=report%work_used<=limit
      if(.not.ok)then
        report%valid=.false.;report%status=2
      endif
    end function
  end subroutine

  subroutine prepare_birth_derivative_plan(context,report,limit)
    type(grown_arrival_context_t),intent(inout)::context
    type(material_age_cache_build_t),intent(inout)::report
    integer,intent(in)::limit
    integer::node,k,l,i,j,old,n
    real(real64)::alpha,normal,Cbase,span,width,d0,d1,delta,u,q,seed,z,qa,qb,qscale,term,variation
    real(real64)::left,lag,value,margin,suffix,fp,post
    ! Optional scratch proof. Unsupported shapes retain the original source
    ! path. Work exhaustion is still a genuine shared-budget refusal.
    context%past_slope_ready=.false.;node=context%owner_node;n=size(context%birth_frames)
    alpha=context%config%sorptivity_alpha(node)
    if(alpha<=.5d0.or.alpha>=1)return
    associate(h=>context%origin%material_history,cfg=>context%config)
      allocate(context%birth_slope_upper(size(h%frames)));context%birth_slope_upper=0
      normal=cfg%theta_s(node)-cfg%theta_r(node)
      Cbase=context%birth_geometry*cfg%sorptivity_max(node)/normal**alpha/h%matrix_reference_volume_cm(node)
      do k=1,n
        if(.not.tick())return
        i=context%birth_frames(k)
        associate(f=>h%frames(i))
          span=f%end_day-f%begin_day;width=f%wet_upper_end_cm(1)-f%wet_upper_begin_cm(1)
          if(width==0)cycle
          if(width<0.or.span<=0.or.any(f%wet_lower_begin_cm/=0).or.any(f%wet_lower_end_cm/=0))return
          left=f%begin_day
          if(left<=h%activation_begin_day(node))return
          d0=cfg%theta_s(node)-f%theta_begin;d1=cfg%theta_s(node)-f%theta_end;delta=d1-d0
          if(d0<=0.or.d1<0)return
          qa=0;qb=0;qscale=0;post=0
          do j=1,size(cfg%source_nodes)
            if(.not.tick())return
            u=(cfg%source_nodes(j)+1)/2;q=1-u*u;seed=cfg%source_weights(j)*u*u;z=d0+delta*q
            if(z<=0)return
            qa=qa+seed*1.5d0*d0**alpha
            term=1.5d0*z**alpha;variation=alpha*delta*q*z**(alpha-1)
            qb=qb+seed*(term+variation);qscale=qscale+seed*(abs(term)+abs(variation))
            post=post+cfg%source_weights(j)*z**alpha/2
          enddo
          margin=128*epsilon(1d0)*(abs(qa)+qscale)
          if(min(qa,qb)<=margin)return
          value=context%initial_birth_amplitude/(2*sqrt(left-h%activation_begin_day(node)))+ &
            Cbase*width/sqrt(span)*max(max(qa,qb)+margin,post)
          ! Earlier completed positive roots decrease across this segment.
          ! Its own partial derivative is bounded by the Q endpoint maximum.
          ! Also cover the right frozen derivative and any no-growth gap.
          do l=1,k-1
            old=context%birth_frames(l)
            do j=1,size(cfg%source_nodes)
              if(context%birth_amplitude(j,l)==0)cycle
              if(.not.tick())return
              lag=left-h%frames(old)%end_day+context%birth_age(j,l)
              if(lag<=0)return
              value=value+context%birth_amplitude(j,l)/(2*sqrt(lag))
            enddo
          enddo
          fp=(2048+4*real(report%work_used,real64))*epsilon(1d0)
          value=value*(1+fp)
          if(.not.ieee_is_finite(value).or.value<0)return
          context%birth_slope_upper(i)=value
        end associate
      enddo
      suffix=0
      do k=n,1,-1
        if(.not.tick())return
        i=context%birth_frames(k);suffix=max(suffix,context%birth_slope_upper(i))
        context%birth_slope_upper(i)=suffix
      enddo
    end associate
    context%past_slope_ready=.true.
  contains
    logical function tick() result(ok)
      report%work_used=report%work_used+1;ok=report%work_used<=limit
      if(.not.ok)then
        report%valid=.false.;report%status=2
      endif
    end function
  end subroutine
  subroutine prepare_birth_reference_plan(context,report,limit)
    type(grown_arrival_context_t),intent(inout)::context
    type(material_age_cache_build_t),intent(inout)::report
    integer,intent(in)::limit
    integer::i,j,k,n,node,nq
    real(real64)::normal,alpha,smax,C,height,duration,width,u,deficit,seed,length
    report%valid=.false.;node=context%owner_node;n=0;nq=size(context%config%source_nodes)
    ! The successful prefix constructor has validated the full raw history,
    ! config and constant geometry. Its exact immutable owner is retained.
    if(context%origin%num_domains/=1)return
    associate(h=>context%origin%material_history,cfg=>context%config)
      allocate(context%birth_frames(size(h%frames)))
      do i=1,size(h%frames)
        if(.not.tick())return
        if(h%frames(i)%node/=node.or.h%frames(i)%activation_epoch/=h%activation_epoch(node))cycle
        n=n+1;context%birth_frames(n)=i
      enddo
      if(n<1)return
      context%birth_frames=context%birth_frames(:n)
      allocate(context%birth_amplitude(nq,n),context%birth_age(nq,n))
      context%birth_amplitude=0;context%birth_age=0
      normal=cfg%theta_s(node)-cfg%theta_r(node);alpha=cfg%sorptivity_alpha(node);smax=cfg%sorptivity_max(node)
      C=sum(h%frames(context%birth_frames(1))%capacity_begin_cm);height=cfg%height_cm(node)
      context%birth_geometry=(4*cfg%nominal_wall_fraction(1,node)/cfg%diameter_cm(node))*sqrt(1-C/height)
      if(.not.tick())return
      i=context%birth_frames(1)
      seed=smax*((cfg%theta_s(node)-h%frames(i)%theta_begin)/normal)**alpha
      context%initial_birth_amplitude=context%birth_geometry*seed*h%frames(i)%wet_upper_begin_cm(1)/ &
        h%matrix_reference_volume_cm(node)
      do k=1,n
        i=context%birth_frames(k)
        associate(f=>h%frames(i))
          duration=f%end_day-f%begin_day
          ! Retain the literal old full-frame multiply/divide order.
          width=(f%wet_upper_end_cm(1)-f%wet_upper_begin_cm(1))*duration/duration
          if(width==0)cycle
          do j=1,nq
            if(.not.tick())return
            u=(cfg%source_nodes(j)+1)/2
            context%birth_age(j,k)=duration*u*u
            deficit=(cfg%theta_s(node)-f%theta_begin)+ &
              ((cfg%theta_s(node)-f%theta_end)-(cfg%theta_s(node)-f%theta_begin))*(1-u*u)
            seed=smax*(deficit/normal)**alpha;length=width*cfg%source_weights(j)*u
            context%birth_amplitude(j,k)=context%birth_geometry*seed*length/h%matrix_reference_volume_cm(node)
          enddo
        end associate
      enddo
    end associate
    report%valid=.true.;report%status=1
  contains
    logical function tick() result(ok)
      report%work_used=report%work_used+1;ok=report%work_used<=limit
      if(.not.ok)report%status=2
    end function
  end subroutine
  subroutine evaluate_planned_birth_reference(context,query_day,result,limit)
    class(grown_arrival_context_t),intent(in)::context
    real(real64),intent(in)::query_day
    type(macropore_history_reference_result_t),intent(out)::result
    integer,intent(in)::limit
    real(real64),allocatable::parts(:),errors(:)
    real(real64)::duration,elapsed,width,u,age,deficit,seed,length,amplitude,amount
    integer::node,k,i,j,n,depth,span
    result=macropore_history_reference_result_t();node=context%owner_node;n=0
    if(.not.context%valid.or.limit<1.or.limit>20000.or..not.ieee_is_finite(query_day))return
    if(.not.allocated(context%birth_frames))return
    associate(h=>context%origin%material_history,cfg=>context%config)
      if(query_day<h%activation_begin_day(node).or.query_day>h%accepted_day)return
      allocate(parts(1+size(context%birth_amplitude)),errors(1+size(context%birth_amplitude)))
      if(.not.tick())return
      if(context%initial_birth_amplitude>0)then
        result%source_queries=result%source_queries+1
        amount=context%initial_birth_amplitude*sqrt(query_day-h%activation_begin_day(node))
        n=n+1;parts(n)=amount;errors(n)=32*epsilon(1d0)*abs(amount)
      endif
      do k=1,size(context%birth_frames)
        if(.not.tick())return
        i=context%birth_frames(k)
        associate(f=>h%frames(i))
          if(query_day<=f%begin_day)exit
          duration=f%end_day-f%begin_day;elapsed=min(query_day,f%end_day)-f%begin_day
          width=(f%wet_upper_end_cm(1)-f%wet_upper_begin_cm(1))*elapsed/duration
          if(width==0)cycle
          do j=1,size(cfg%source_nodes)
            if(.not.tick())return
            result%source_queries=result%source_queries+1
            if(query_day>=f%end_day)then
              age=(query_day-f%end_day)+context%birth_age(j,k)
              amplitude=context%birth_amplitude(j,k)
            else
              u=(cfg%source_nodes(j)+1)/2;age=elapsed*u*u
              deficit=(cfg%theta_s(node)-f%theta_begin)+ &
                ((cfg%theta_s(node)-f%theta_end)-(cfg%theta_s(node)-f%theta_begin))* &
                ((elapsed/duration)*(1-u*u))
              seed=cfg%sorptivity_max(node)*(deficit/(cfg%theta_s(node)-cfg%theta_r(node)))**cfg%sorptivity_alpha(node)
              length=width*cfg%source_weights(j)*u
              amplitude=context%birth_geometry*seed*length/h%matrix_reference_volume_cm(node)
            endif
            if(amplitude==0)cycle
            amount=amplitude*sqrt(age);n=n+1;parts(n)=amount;errors(n)=32*epsilon(1d0)*abs(amount)
          enddo
        end associate
      enddo
      result%reference=positive_sum(parts,1,n);result%error_allowance=positive_sum(errors,1,n)
      depth=0;span=1
      do while(span<n)
        span=2*span;depth=depth+1
      enddo
      result%error_allowance=result%error_allowance+(32d0+4d0*depth)*epsilon(1d0)*abs(result%reference)
      if(.not.all(ieee_is_finite([result%reference,result%error_allowance])))return
      if(result%error_allowance>2d-15)return
      result%valid=.true.;result%constant_geometry=.true.;result%status=1
    end associate
  contains
    logical function tick() result(ok)
      result%work_used=result%work_used+1;ok=result%work_used<=limit
      if(.not.ok)result%status=2
    end function
  end subroutine
  recursive pure function positive_sum(values,first,last) result(total)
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
      total=positive_sum(values,first,middle)+positive_sum(values,middle+1,last)
    endif
  end function
  logical function same_grown_arrival_context_binding(a,b,accepted,config,node,day) result(ok)
    type(grown_arrival_context_t),intent(in)::a,b
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node
    real(real64),intent(in)::day
    ok=.false.
    if(.not.a%valid.or..not.b%valid)return
    if(.not.allocated(a%birth_frames).or..not.allocated(b%birth_frames))return
    if(.not.same_vector([a%end_day],[b%end_day]))return
    if(.not.context_matches(a,accepted,config,node,day))return
    if(.not.context_matches(b,accepted,config,node,day))return
    ! These opaque immutable contexts share the exact deterministic
    ! constructor inputs; no accepted state is held by an external pointer.
    ok=.true.
  end function
  logical function context_matches(context,accepted,config,node,end_day) result(ok)
    type(grown_arrival_context_t),intent(in)::context
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node
    real(real64),intent(in)::end_day
    ok=.false.
    if(.not.context%valid.or.node/=context%owner_node.or..not.ieee_is_finite(end_day))return
    if(end_day<=context%origin%material_history%accepted_day.or.end_day>context%end_day)return
    if(.not.context%origin%same_values(accepted))return
    if(config%physics_identity/=context%config%physics_identity.or. &
       config%source_rule_identity/=context%config%source_rule_identity)return
    if(.not.allocated(config%theta_s).or..not.allocated(config%theta_r).or. &
       .not.allocated(config%sorptivity_max).or..not.allocated(config%sorptivity_alpha).or. &
       .not.allocated(config%height_cm).or..not.allocated(config%diameter_cm).or. &
       .not.allocated(config%nominal_wall_fraction).or..not.allocated(config%source_nodes).or. &
       .not.allocated(config%source_weights))return
    if(.not.same_vector(config%theta_s,context%config%theta_s).or. &
       .not.same_vector(config%theta_r,context%config%theta_r).or. &
       .not.same_vector(config%sorptivity_max,context%config%sorptivity_max).or. &
       .not.same_vector(config%sorptivity_alpha,context%config%sorptivity_alpha).or. &
       .not.same_vector(config%height_cm,context%config%height_cm).or. &
       .not.same_vector(config%diameter_cm,context%config%diameter_cm).or. &
       .not.same_vector(config%source_nodes,context%config%source_nodes).or. &
       .not.same_vector(config%source_weights,context%config%source_weights))return
    if(any(shape(config%nominal_wall_fraction)/=shape(context%config%nominal_wall_fraction)))return
    if(.not.same_vector(reshape(config%nominal_wall_fraction,[size(config%nominal_wall_fraction)]), &
       reshape(context%config%nominal_wall_fraction,[size(context%config%nominal_wall_fraction)])))return
    ok=.true.
  end function
  pure logical function same_vector(a,b) result(ok)
    real(real64),intent(in)::a(:),b(:)
    ok=.false.
    if(size(a)/=size(b))return
    ok=all(transfer(a,[0_int64],size(a))==transfer(b,[0_int64],size(b)))
  end function
  subroutine evaluate_grown_arrival_front_source(accepted,config,node,end_day,new_wet,kh,shape,flux_nodes,flux_weights, &
      result,work_limit,context,enclose_past_excess,past_excess_policy)
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node
    real(real64),intent(in)::end_day,new_wet,kh,shape,flux_nodes(:),flux_weights(:)
    type(arrival_source_result_t),intent(out)::result
    integer,intent(in),optional::work_limit
    type(grown_arrival_context_t),intent(in),optional::context
    logical,intent(in),optional::enclose_past_excess
    integer,intent(in),optional::past_excess_policy
    integer::policy_kind
    real(real64)::support_upper,support_error
    type(two_sided_excess_report_t)::two_sided_report
    logical::bounded_policy,ratio_ready
    type(excess_enclosure_result_t)::enclosure
    type(material_age_cache_t)::prefix
    type(material_age_cache_build_t)::built
    type(material_age_cache_value_t)::prefix_value,mean_value
    type(macropore_history_reference_result_t)::birth_value
    integer::limit,remaining,i,j,k,first,last,count,nq,it,idx
    real(real64)::begin,dt,age,age0,C,height,diam,normal,alpha,smax,gamma,A,Dcoef,oldwet,speed,d0,B
    real(real64)::p0,p1,p2,p2eta,round1,round2,eta,u,q,y,seed,term,scale,coefficient,initial_coefficient
    real(real64)::deriv_lower,deriv_upper,curvature,Tnow,Terror,mean_lower,bminus,margin,whole_lower
    real(real64)::initial_phi,edge0,edge1,initial_extra,past_extra,young_extra,rate_error,young_error
    real(real64)::past_begin,past_end,past_tau,past_speed,past_wet_end,past_base,past_clock_upper,past_gap_lower
    real(real64)::span,width,def0,def1,z,qa,qb,qscale,delta,v,L,clock_min,crossing_ratio,crossing_margin
    real(real64)::lo,hi,fl,fh,mid,fm,root,amount,cut,denominator,jacobian,x,mean_error,past_query_error
    real(real64)::part,part_scale,ratio,r,mu,mu_error,new_reference,phi_error,birth,cohort_age
    real(real64)::part_bound,uniform_mean_error,seed_sum,pending_clock_upper,domination_ratio
    logical::ok,alive,whole,dominated,young_boxed
    real(real64)::young_midpoint,young_allowance
    result=arrival_source_result_t();limit=20000;alive=.true.
    call resolve_arrival_source_policy(enclose_past_excess,past_excess_policy,policy_kind,ok)
    if(.not.ok)return
    bounded_policy=policy_kind/=ARRIVAL_SOURCE_ORIGINAL
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or..not.accepted%ready())return
    if(allocated(accepted%material_history))then
      if(accepted%material_history%schema==3)return
    endif
    if(.not.allocated(accepted%material_history).or.accepted%num_domains/=1)return
    if(node<1.or.node>accepted%num_nodes)return
    if(.not.all(ieee_is_finite([end_day,new_wet,kh,shape])).or.kh<=0.or.shape<=0)return
    nq=size(flux_nodes)
    if(nq<1.or.nq>64.or.size(flux_weights)/=nq)return
    if(.not.all(ieee_is_finite(flux_nodes)).or..not.all(ieee_is_finite(flux_weights)))return
    if(any(abs(flux_nodes)>=1).or.any(flux_weights<=0).or.abs(sum(flux_weights)-2)>32*nq*epsilon(1d0))return
    associate(h=>accepted%material_history)
      begin=h%accepted_day;dt=end_day-begin;age=end_day-h%activation_begin_day(node)
      if(h%activation_epoch(node)<=0.or.dt<=0)return
      result%stage='grown-prefix-clock'
      if(present(context))then
        result%stage='grown-context-contract'
        if(.not.tick())return
        if(.not.context_matches(context,accepted,config,node,end_day))return
        if(.not.allocated(context%birth_frames))return
        prefix=context%prefix
      else
        call build_history_prefix_age_cache(accepted,config,node,end_day,.5d0,2d-15,prefix,built,limit, &
          mean_absolute_tolerance=1d-16)
        result%work_used=built%work_used
        if(.not.built%valid)then
          if(built%status==2)result%status=2
          return
        endif
      endif
      first=0;last=0;count=0
      do i=1,size(h%frames)
        if(.not.tick())return
        if(h%frames(i)%node/=node.or.h%frames(i)%activation_epoch/=h%activation_epoch(node))cycle
        if(first==0)first=i
        last=i;count=count+1
      enddo
      result%stage='grown-prefix-contract'
      if(count<2)return
      height=config%height_cm(node);diam=config%diameter_cm(node);C=sum(accepted%volume_domain_cp(:,node))
      oldwet=h%frames(last)%wet_upper_end_cm(1)
      if(h%frames(last)%theta_end>=config%theta_s(node).or.new_wet<oldwet.or.new_wet>height)return
      if(abs(accepted%water_domain_cp(1,node)-C*oldwet/height)>2d-14)return
      normal=config%theta_s(node)-config%theta_r(node);alpha=config%sorptivity_alpha(node);smax=config%sorptivity_max(node)
      if(alpha<=.5d0.or.alpha>=1.or.C<=0.or.C>=height.or.diam<=0.or.normal<=0)return
      gamma=4*config%nominal_wall_fraction(1,node)/diam*sqrt(1-C/height)
      if(gamma<=0)return
      A=gamma*smax/normal**alpha;Dcoef=8*shape*config%nominal_wall_fraction(1,node)*kh/diam**2
      d0=config%theta_s(node)-h%frames(last)%theta_end;speed=(new_wet-oldwet)/dt
      B=gamma*smax*speed*d0**alpha/(h%matrix_reference_volume_cm(node)*normal**alpha)
      initial_coefficient=gamma*smax*((config%theta_s(node)-h%frames(first)%theta_begin)/normal)**alpha* &
        h%frames(first)%wet_upper_begin_cm(1)/h%matrix_reference_volume_cm(node)
      if(initial_coefficient<=0)return
      clock_min=initial_coefficient/(2*sqrt(age))*(1-128*epsilon(1d0))
      call prefix%clock_bounds(deriv_lower,deriv_upper,curvature,ok)
      if(.not.ok.or.clock_min<=0)return
      if(.not.room())return
      call evaluate_material_age_cache(prefix,h%physics_identity,h%source_rule_identity,h%lineage_id,h%revision+1, &
        node,h%activation_epoch(node),end_day,prefix_value,limit-result%work_used)
      result%work_used=result%work_used+prefix_value%work_used
      if(.not.prefix_value%valid)return
      p0=0;p1=0;p2=0;p2eta=0;round1=0;round2=0;part_bound=0;seed_sum=0;eta=.05d0
      do j=1,size(config%source_nodes)
        if(.not.tick())return
        u=(config%source_nodes(j)+1)/2;q=1-u*u;y=u*u;seed=config%source_weights(j)*u*u
        seed_sum=seed_sum+seed
        part_bound=part_bound+seed*(1.5d0+alpha*q*y**(alpha-1))
        p0=p0+seed*y**alpha
        term=seed*(1.5d0*y**alpha-alpha*q*y**(alpha-1));p1=p1+term;round1=round1+abs(term)
        term=seed*(.75d0*y**alpha-3*alpha*q*y**(alpha-1)+alpha*(alpha-1)*q*q*y**(alpha-2))
        p2=p2+term;round2=round2+abs(term)
        y=1-eta*q
        p2eta=p2eta+seed*(.75d0*y**alpha-3*alpha*eta*q*y**(alpha-1)+alpha*(alpha-1)*eta*eta*q*q*y**(alpha-2))
      enddo
      result%stage='grown-clock-positive'
      if(p1<=64*epsilon(1d0)*round1.or.p2eta<=128*epsilon(1d0))return
      new_reference=B*dt**1.5d0*p0
      Tnow=prefix_value%value+new_reference
      Terror=prefix_value%error_allowance+128*epsilon(1d0)*abs(Tnow)
      mean_lower=(deriv_lower+(2d0/3)*B*sqrt(dt)*(p1-64*epsilon(1d0)*round1))*(1-128*epsilon(1d0))
      bminus=(curvature+B*max(0d0,-p2+64*epsilon(1d0)*round2)/sqrt(eta*dt))*(1+128*epsilon(1d0))
      if(Tnow<=Terror.or.mean_lower<=0)return
      ! Uniform over every lag, not a maximum over sampled quadrature nodes.
      ! Each pending-source divided difference is bounded by the supremum
      ! absolute derivative of r^1.5*(1-r*q)^alpha on r in[0,1].
      uniform_mean_error=prefix%mean_error_bound()+128*epsilon(1d0)*(deriv_upper+B*sqrt(dt)*part_bound)
      ! For this pending affine theta_s frame Q decreases from its positive
      ! Q0. The inherited frozen-root derivative is bounded by the prefix.
      pending_clock_upper=(deriv_upper+1.5d0*B*sqrt(dt)*seed_sum)*(1+2048*epsilon(1d0))
      initial_phi=A*Tnow**alpha/(2*sqrt(age))
      edge1=initial_phi-Dcoef*(new_wet-h%frames(first)%wet_upper_begin_cm(1))
      edge0=edge1-Dcoef*h%frames(first)%wet_upper_begin_cm(1)
      initial_extra=0
      if(edge0>=0)then
        initial_extra=h%frames(first)%wet_upper_begin_cm(1)*(edge0+edge1)/2
      else if(edge1>0)then
        initial_extra=edge1*edge1/(2*Dcoef)
      endif
      rate_error=h%frames(first)%wet_upper_begin_cm(1)*A*alpha*(Tnow-Terror)**(alpha-1)*Terror/(2*sqrt(age))
      past_extra=0
      do idx=first,last
        if(h%frames(idx)%node/=node.or.h%frames(idx)%activation_epoch/=h%activation_epoch(node))cycle
        associate(f=>h%frames(idx))
          width=f%wet_upper_end_cm(1)-f%wet_upper_begin_cm(1)
          if(width==0)cycle
          result%stage='grown-past-clock-bound'
          past_begin=f%begin_day;past_end=f%end_day;span=past_end-past_begin
          past_tau=end_day-past_end;past_speed=width/span;past_wet_end=f%wet_upper_end_cm(1)
          past_base=new_wet-past_wet_end
          if(past_begin<=h%activation_begin_day(node).or.past_tau<=0)return
          if(present(context))then
            if(context%past_slope_ready)then
              result%stage='grown-past-darcy-bound'
              call strict_past_darcy_bound(idx,dominated,domination_ratio)
              if(result%status==2)return
              if(dominated)then
                result%past_darcy_certified=result%past_darcy_certified+1
                result%past_darcy_margin=min(result%past_darcy_margin,1-domination_ratio)
                cycle
              endif
              if(bounded_policy.and.ratio_ready.and.domination_ratio>=1)then
                if(.not.room())return
                if(policy_kind==ARRIVAL_SOURCE_TWO_SIDED)then
                  if(.not.tick())return
                  support_upper=max(context%birth_slope_upper(idx),pending_clock_upper)
                  support_error=(Terror+128*epsilon(1d0)/(1-128*epsilon(1d0))*(Tnow+Terror)+ &
                    support_upper*8*epsilon(1d0)*max(1d0,abs(end_day)))*(1+512*epsilon(1d0))
                  if(.not.room())return
                  call enclose_two_sided_past_excess(ratio_ready,clock_min,support_upper,support_error,A,alpha, &
                    past_speed,past_tau,span,past_base,Dcoef,flux_nodes,flux_weights,dt,size(h%frames), &
                    enclosure,two_sided_report,limit-result%work_used)
                  result%work_used=result%work_used+enclosure%work_used
                  if(enclosure%status==2)then
                    result%status=2;return
                  endif
                  if(enclosure%valid.and.enclosure%selected)then
                    past_extra=past_extra+enclosure%midpoint
                    rate_error=rate_error+enclosure%error
                    result%enclosed_supports=result%enclosed_supports+1
                    result%two_sided_supports=result%two_sided_supports+1
                    cycle
                  endif
                  if(.not.room())return
                endif
                call enclose_positive_past_excess(domination_ratio,ratio_ready,past_speed,past_tau,span,past_base, &
                  Dcoef,flux_weights,dt,size(h%frames),result%work_used,enclosure,limit-result%work_used)
                result%work_used=result%work_used+enclosure%work_used
                if(enclosure%status==2)then
                  result%status=2;return
                endif
                if(enclosure%valid.and.enclosure%selected)then
                  past_extra=past_extra+enclosure%midpoint
                  rate_error=rate_error+enclosure%error
                  result%enclosed_supports=result%enclosed_supports+1
                  cycle
                endif
              endif
              result%stage='grown-past-clock-bound'
            endif
          endif
          ! Upper derivative over this physical frame: inherited contact,
          ! all completed earlier roots, and its own monotone Q endpoint sum.
          past_clock_upper=initial_coefficient/(2*sqrt(past_begin-h%activation_begin_day(node)))
          do i=first,idx-1
            if(h%frames(i)%node/=node.or.h%frames(i)%activation_epoch/=h%activation_epoch(node))cycle
            if(h%frames(i)%wet_upper_end_cm(1)==h%frames(i)%wet_upper_begin_cm(1))cycle
            do j=1,size(config%source_nodes)
              if(.not.tick())return
              v=(config%source_nodes(j)+1)/2
              cohort_age=past_begin-h%frames(i)%end_day+(h%frames(i)%end_day-h%frames(i)%begin_day)*v*v
              def0=config%theta_s(node)-h%frames(i)%theta_begin;def1=config%theta_s(node)-h%frames(i)%theta_end
              z=def0+(def1-def0)*(1-v*v)
              coefficient=gamma*smax*(z/normal)**alpha*(h%frames(i)%wet_upper_end_cm(1)- &
                h%frames(i)%wet_upper_begin_cm(1))*config%source_weights(j)*v/h%matrix_reference_volume_cm(node)
              if(cohort_age<=0)return
              past_clock_upper=past_clock_upper+coefficient/(2*sqrt(cohort_age))
            enddo
          enddo
          def0=config%theta_s(node)-f%theta_begin;def1=config%theta_s(node)-f%theta_end
          if(min(def0,def1)<=0)return
          qa=0;qb=0;qscale=0;delta=def1-def0
          do j=1,size(config%source_nodes)
            if(.not.tick())return
            v=(config%source_nodes(j)+1)/2;q=1-v*v;seed=config%source_weights(j)*v*v;z=def0+delta*q
            if(z<=0)return
            qa=qa+seed*1.5d0*def0**alpha
            term=1.5d0*z**alpha;scale=alpha*delta*q*z**(alpha-1)
            qb=qb+seed*(term+scale);qscale=qscale+seed*(abs(term)+abs(scale))
          enddo
          margin=128*epsilon(1d0)*(abs(qa)+qscale)
          if(min(qa,qb)<=margin)return
          past_clock_upper=(past_clock_upper+gamma*smax/normal**alpha/h%matrix_reference_volume_cm(node)* &
            past_speed*sqrt(span)*(max(qa,qb)+margin))*(1+(128+2*real(result%work_used,real64))*epsilon(1d0))
          crossing_ratio=max(1d0,past_base/(past_speed*past_tau))*(1+128*epsilon(1d0))
          crossing_margin=2-crossing_ratio*max(0d0,2*alpha*past_clock_upper/clock_min-1)
          result%past_crossing_margin=min(result%past_crossing_margin,crossing_margin)
          ! At every zero, Gprime/(2D)=delta*(2alpha*Tbirthprime/(gap/u²)-1)-2*vold*u².
          ! gap/u²>=clock_min and delta/(vold*u²)<=crossing_ratio.
          ! A positive margin forbids every upward crossing or tangency.
          result%stage='grown-past-zero-crossing'
          if(crossing_margin<=128*epsilon(1d0))return
          if(.not.room())return
          if(present(context))then
            call context%birth_reference(past_end,birth_value,limit-result%work_used)
          else
            call evaluate_history_reference(h,config,node,past_end,2d-15,birth_value,limit-result%work_used)
          endif
          result%work_used=result%work_used+birth_value%work_used
          if(.not.birth_value%valid)return
          past_gap_lower=Tnow-birth_value%reference-Terror-birth_value%error_allowance
          if(past_gap_lower<=0)return
          ! Constant-geometry chronological queries have at most20000 positive
          ! pieces: (64+4*ceil(log2(20000)))*epsilon*Tbirth <=128*epsilon*Tnow.
          ! Add the full birth-time rounding allowance over this whole frame.
          past_query_error=128*epsilon(1d0)*(Tnow+Terror)+past_clock_upper*8*epsilon(1d0)*max(1d0,abs(end_day))
          lo=sqrt(past_tau);hi=sqrt(end_day-past_begin)
          fl=old_G(lo);fh=old_G(hi)
          if(.not.alive)return
          if(fl<=0)cycle
          root=hi
          if(fh<0)then
            call bracketed_cut(lo,hi,fl,fh,.true.,root)
            if(.not.alive)return
            if(root==0)return
          endif
          lo=sqrt(past_tau);amount=0
          do j=1,nq
            u=lo+(root-lo)*(flux_nodes(j)+1)/2;y=old_G(u)
            if(.not.alive)return
            amount=amount+(root-lo)*flux_weights(j)/2*max(y,0d0)
          enddo
          past_extra=past_extra+past_speed*amount
          if(past_gap_lower<=past_query_error)return
          phi_error=A*alpha*(past_gap_lower-past_query_error)**(alpha-1)*(Terror+past_query_error)
          rate_error=rate_error+past_speed*(sqrt(end_day-past_begin)-sqrt(past_tau))*phi_error+ &
            128*epsilon(1d0)*abs(past_speed*amount)
        end associate
      enddo
      result%stage='grown-young-cut'
      mean_error=uniform_mean_error;young_extra=0;cut=0;whole=.false.
      margin=2*Dcoef*speed*(3-2*alpha)-A*alpha*bminus*mean_lower**(alpha-1)*dt**(alpha-.5d0)
      whole_lower=A*mean_lower**alpha-2*Dcoef*speed*dt**((3-2*alpha)/2)
      if(speed>0)then
        lo=0;hi=sqrt(dt)
        if(whole_lower>=128*epsilon(1d0)*A*mean_lower**alpha)then
          whole=.true.;cut=hi
        else
          if(margin<=128*epsilon(1d0)*max(1d0,abs(2*Dcoef*speed*(3-2*alpha))))return
          fl=young_H(lo);fh=young_H(hi)
          if(.not.alive.or.fl<=0)return
          if(fh>=0)then
            whole=.true.;cut=hi
          else
            call bracketed_cut(lo,hi,fl,fh,.false.,cut)
            if(.not.alive)return
            if(cut==0)return
          endif
        endif
        young_boxed=.false.
        if(policy_kind==ARRIVAL_SOURCE_TWO_SIDED.and.whole)then
          call enclose_whole_young(young_midpoint,young_allowance,young_boxed)
          if(result%status==2)return
        endif
        if(young_boxed)then
          young_extra=young_midpoint;rate_error=rate_error+young_allowance
        else
        amount=0
        do j=1,nq
          x=(flux_nodes(j)+1)/2
          if(whole)then
            denominator=x*x+(1-x)**2;u=cut*x*x/denominator;jacobian=2*x*(1-x)/denominator**2
          else
            u=cut*x*x;jacobian=2*x
          endif
          y=young_H(u)
          if(.not.alive)return
          amount=amount+cut*flux_weights(j)*jacobian/2*u**(2*alpha)*max(y,0d0)
        enddo
        young_extra=speed*amount
        if(mean_error>=mean_lower)return
        young_error=speed*dt**(alpha+.5d0)/(2*alpha+1)*A*alpha*(mean_lower-mean_error)**(alpha-1)*mean_error
        rate_error=rate_error+young_error+128*epsilon(1d0)*abs(young_extra)
        endif
      endif
      result%stage='grown-final-source-gate'
      rate_error=rate_error+128*epsilon(1d0)*(abs(Dcoef*new_wet*new_wet/2)+abs(initial_extra)+ &
        abs(past_extra)+abs(young_extra))
      if(.not.all(ieee_is_finite([Tnow,past_extra,young_extra,rate_error])).or.dt*rate_error>2d-15)return
      result%reference=Tnow;result%darcy=Dcoef*new_wet*new_wet/2
      result%old_excess=initial_extra+past_extra;result%past_excess=past_extra;result%young_excess=young_extra
      result%rate=result%darcy+result%old_excess+young_extra;result%rate_error=rate_error
      result%cut=cut;result%whole_young_phi=whole;result%no_growth=speed==0
      result%p1_end=p1;result%p2_eta=p2eta;result%p2_end=p2
      result%mean_lower=mean_lower;result%negative_curvature=bminus;result%cut_margin=margin;result%mean_error=mean_error
      result%valid=.true.;result%status=1;result%stage='none'
    end associate
  contains
    subroutine enclose_whole_young(midpoint,error,boxed)
      use,intrinsic::iso_fortran_env,only:real128
      real(real64),intent(out)::midpoint,error
      logical,intent(out)::boxed
      real(real128)::eps,Mlo,Mhi,pad,root_age,power,Hmin,F,xc,den,jac,measure,lower,upper,amount_error
      real(real64)::lower64,upper64
      integer::qidx
      midpoint=0;error=0;boxed=.false.
      if(.not.all(ieee_is_finite([mean_lower,pending_clock_upper,uniform_mean_error,dt,speed,A,alpha,Dcoef])))return
      if(mean_lower<=0.or.pending_clock_upper<mean_lower.or.uniform_mean_error<0)return
      if(dt<=0.or.speed<=0.or.A<=0.or.Dcoef<=0.or.alpha<=.5d0.or.alpha>=1)return
      if(.not.tick())return
      eps=real(epsilon(1d0),real128)
      pad=512._real128*eps*max(real(mean_lower,real128),real(pending_clock_upper,real128))
      Mlo=max(0._real128,real(mean_lower,real128)-real(uniform_mean_error,real128)-pad)
      Mhi=real(pending_clock_upper,real128)+real(uniform_mean_error,real128)+pad
      root_age=sqrt(real(dt,real128));power=real(dt,real128)**(real(alpha,real128)+.5_real128)
      Hmin=real(A,real128)*Mlo**real(alpha,real128)- &
        2._real128*real(Dcoef,real128)*real(speed,real128)* &
        real(dt,real128)**((3._real128-2._real128*real(alpha,real128))/2._real128)
      if(Hmin<=0)return
      F=0
      do qidx=1,nq
        if(.not.tick())return
        xc=(real(flux_nodes(qidx),real128)+1._real128)/2._real128
        den=xc*xc+(1._real128-xc)**2;jac=2._real128*xc*(1._real128-xc)/den**2
        F=F+real(flux_weights(qidx),real128)/2._real128*(xc*xc/den)**(2._real128*real(alpha,real128))*jac
      enddo
      if(.not.tick())return
      measure=1._real128/(2._real128*real(alpha,real128)+1._real128)
      lower=real(speed,real128)*power*Hmin*min(F,measure)*(1._real128-2048._real128*eps)
      upper=real(speed,real128)*power*real(A,real128)*Mhi**real(alpha,real128)* &
        max(F,measure)*(1._real128+2048._real128*eps)
      if(.not.ieee_is_finite(lower).or..not.ieee_is_finite(upper).or.lower<0.or.upper<lower)return
      if(upper>=real(huge(1d0),real128))return
      lower64=max(0d0,nearest(real(lower,real64),-1d0));upper64=nearest(real(upper,real64),1d0)
      midpoint=real((real(lower64,real128)+real(upper64,real128))/2._real128,real64)
      error=max(midpoint-lower64,upper64-midpoint)+128*epsilon(1d0)*(abs(midpoint)+abs(upper64))
      amount_error=real(dt,real128)*(real(rate_error,real128)+real(error,real128))
      if(.not.ieee_is_finite(amount_error).or.amount_error>2.e-15_real128)then
        midpoint=0;error=0;return
      endif
      boxed=.true.
    end subroutine

    subroutine strict_past_darcy_bound(frame,certified,ratio_upper)
      integer,intent(in)::frame
      logical,intent(out)::certified
      real(real64),intent(out)::ratio_upper
      real(real64)::M,amin,amax,base_lower,time_pad,E,Meff,factor,beta,critical,points(3),den,fp,bound
      integer::k
      certified=.false.;ratio_upper=huge(1d0);ratio_ready=.false.
      if(.not.tick())return
      if(.not.present(context))return
      if(frame<1.or.frame>size(context%birth_slope_upper))return
      if(bounded_policy)then
        if(.not.allocated(context%birth_amplitude))return
        if(1+size(context%birth_amplitude)>20000)return
      endif
      M=max(context%birth_slope_upper(frame),pending_clock_upper)
      time_pad=8*epsilon(1d0)*max(1d0,abs(end_day))
      amin=past_tau-time_pad;amax=end_day-past_begin+time_pad
      base_lower=past_base-past_speed*time_pad
      if(amin<=0.or.amax<amin.or.past_speed<=0.or.M<0)return
      if(base_lower+past_speed*(amin-past_tau)<=0)return
      E=max(2d-15,Terror)+256*epsilon(1d0)*(Tnow+Terror)
      Meff=M+(E+M*time_pad)/amin;beta=alpha-.5d0
      if(.not.tick())return
      factor=A*Meff**alpha/(2*Dcoef)
      critical=beta*(base_lower-past_speed*past_tau)/((1-beta)*past_speed)
      points=[amin,max(amin,min(amax,critical)),amax];bound=0
      do k=1,3
        if(.not.tick())return
        den=base_lower+past_speed*(points(k)-past_tau)
        if(den<=0)return
        bound=max(bound,factor*points(k)**beta/den)
      enddo
      fp=(2048+4*real(result%work_used,real64))*epsilon(1d0)
      ratio_upper=bound*(1+fp)
      if(.not.ieee_is_finite(ratio_upper).or.ratio_upper<0)return
      ! UNKNOWN is not a physical refusal: the original positive-part proof
      ! remains mandatory unless the entire physical support is strictly dry
      ! of sorptivity excess, including all declared reference/time errors.
      ratio_ready=.true.
      certified=ratio_upper<1-fp
    end subroutine
    logical function tick() result(yes)
      result%work_used=result%work_used+1;yes=result%work_used<=limit
      if(.not.yes)result%status=2
    end function
    logical function room() result(yes)
      yes=result%work_used<limit
      if(.not.yes)then
        result%work_used=limit+1;result%status=2
      endif
    end function
    subroutine bracketed_cut(lower,upper,fleft,fright,past,cut_value)
      real(real64),intent(in)::lower,upper,fleft,fright
      logical,intent(in)::past
      real(real64),intent(out)::cut_value
      real(real64)::a0,a1,fa,fb,m,vm,radicand,point,vpoint
      integer::iteration
      a0=lower;a1=upper;fa=fleft;fb=fright;cut_value=0
      do iteration=1,64
        result%cut_iterations=max(result%cut_iterations,iteration)
        m=a0+(a1-a0)/2;vm=cut_function(m,past)
        if(.not.alive)return
        if(abs(vm)<=2d-20.or.a1-a0<=8*spacing(m))then
          cut_value=m;return
        endif
        radicand=vm*vm-fa*fb;point=m
        if(radicand>0)point=m+(m-a0)*vm/sqrt(radicand)
        if(point<=a0.or.point>=a1.or.point==m)then
          if(vm>0)then
            a0=m;fa=vm
          else
            a1=m;fb=vm
          endif
        else
          vpoint=cut_function(point,past)
          if(.not.alive)return
          if(abs(vpoint)<=2d-20)then
            cut_value=point;return
          endif
          if(vm*vpoint<0)then
            if(m<point)then
              a0=m;fa=vm;a1=point;fb=vpoint
            else
              a0=point;fa=vpoint;a1=m;fb=vm
            endif
          else if(fa*vpoint<0)then
            a1=point;fb=vpoint
          else
            a0=point;fa=vpoint
          endif
        endif
      enddo
    end subroutine
    function cut_function(x,past) result(value)
      real(real64),intent(in)::x
      logical,intent(in)::past
      real(real64)::value
      if(past)then
        value=old_G(x)
      else
        value=young_H(x)
      endif
    end function
    function old_G(root_age) result(value)
      real(real64),intent(in)::root_age
      real(real64)::value,Tbirth,gap,round_error
      value=0
      if(.not.tick())then
        alive=.false.;return
      endif
      birth=max(past_begin,min(past_end,end_day-root_age*root_age))
      if(.not.room())then
        alive=.false.;return
      endif
      if(present(context))then
        call context%birth_reference(birth,birth_value,limit-result%work_used)
      else
        call evaluate_history_reference(accepted%material_history,config,node,birth,2d-15,birth_value,limit-result%work_used)
      endif
      result%work_used=result%work_used+birth_value%work_used
      if(.not.birth_value%valid)then
        if(birth_value%status==2)result%status=2
        alive=.false.;return
      endif
      Tbirth=birth_value%reference
      round_error=birth_value%error_allowance+past_clock_upper*8*epsilon(1d0)*max(1d0,abs(end_day))
      if(round_error>past_query_error)then
        alive=.false.;return
      endif
      gap=Tnow-Tbirth
      if(gap<=Terror+round_error)then
        alive=.false.;return
      endif
      value=A*gap**alpha-2*root_age*Dcoef*(past_base+past_speed*(root_age*root_age-past_tau))
    end function
    function young_H(root_age) result(value)
      real(real64),intent(in)::root_age
      real(real64)::value,lag,s
      value=0
      if(.not.tick())then
        alive=.false.;return
      endif
      lag=min(dt,root_age*root_age);s=lag/dt
      if(.not.room())then
        alive=.false.;return
      endif
      associate(h=>accepted%material_history)
        call evaluate_material_age_cache_mean(prefix,h%physics_identity,h%source_rule_identity,h%lineage_id,h%revision+1, &
          node,h%activation_epoch(node),end_day,lag,mean_value,limit-result%work_used)
      end associate
      result%work_used=result%work_used+mean_value%work_used
      if(.not.mean_value%valid)then
        if(mean_value%status==2)result%status=2
        alive=.false.;return
      endif
      part=0;part_scale=0
      do k=1,size(config%source_nodes)
        if(.not.tick())then
          alive=.false.;return
        endif
        v=(config%source_nodes(k)+1)/2;q=1-v*v;seed=config%source_weights(k)*v**(2+2*alpha)
        if(s==0)then
          ratio=1.5d0-alpha*q/(v*v)
        else if(s==1)then
          ratio=1
        else
          r=1.5d0*c_log1p(-s)+alpha*c_log1p(s*q/(v*v));ratio=-c_expm1(r)/s
        endif
        part=part+seed*ratio;part_scale=part_scale+abs(seed*ratio)
      enddo
      mu=mean_value%value+B*sqrt(dt)*part
      mu_error=mean_value%error_allowance+128*epsilon(1d0)*(abs(mean_value%value)+B*sqrt(dt)*part_scale)
      if(mu_error>uniform_mean_error)then
        alive=.false.;return
      endif
      if(mu<=mu_error.or..not.ieee_is_finite(mu))then
        alive=.false.;return
      endif
      value=A*mu**alpha-2*Dcoef*speed*root_age**(3-2*alpha)
    end function
  end subroutine evaluate_grown_arrival_front_source
  subroutine evaluate_arrival_front_source(accepted,config,node,end_day,new_wet,kh,shape,flux_nodes,flux_weights, &
      result,work_limit,mean_fraction)
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node
    real(real64),intent(in)::end_day,new_wet,kh,shape,flux_nodes(:),flux_weights(:)
    type(arrival_source_result_t),intent(out)::result
    integer,intent(in),optional::work_limit
    real(real64),intent(in),optional::mean_fraction
    type(macropore_history_reference_result_t)::reference
    integer::limit,i,j,first,count,nq,it
    real(real64)::dt,age0,age,old_wet,C,matrix_volume,height,diam,normal,alpha,smax,gamma,A,Dcoef,d0,coefficient,B,speed
    real(real64)::p0,p1,p2,eta,p2eta,round1,round2,mean_min,bminus,margin,phi,edge0,edge1,old_extra
    real(real64)::x,y,q,u,seed,lo,hi,fl,fh,mid,fm,square,trial,ft,cut,amount,total_T,all_phi_lower
    real(real64)::last_mean
    real(real64)::map_denominator,map_derivative
    logical::alive
    result=arrival_source_result_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or..not.accepted%ready())return
    if(allocated(accepted%material_history))then
      if(accepted%material_history%schema==3)return
    endif
    if(present(mean_fraction))then
      if(.not.ieee_is_finite(mean_fraction))return
      if(mean_fraction<0.or.mean_fraction>1)return
    endif
    if(.not.allocated(accepted%material_history).or.accepted%num_domains/=1)return
    if(node<1.or.node>accepted%num_nodes)return
    if(any(.not.ieee_is_finite([end_day,new_wet,kh,shape])).or.kh<=0.or.shape<=0)return
    nq=size(flux_nodes)
    if(nq<1.or.nq>64.or.size(flux_weights)/=nq)return
    if(any(.not.ieee_is_finite(flux_nodes)).or.any(.not.ieee_is_finite(flux_weights)))return
    if(any(abs(flux_nodes)>=1).or.any(flux_weights<=0).or.abs(sum(flux_weights)-2)>32*nq*epsilon(1d0))return
    associate(h=>accepted%material_history)
      if(h%activation_epoch(node)==0.or.end_day<=h%accepted_day)return
      result%stage='accepted-reference'
      call evaluate_history_reference(h,config,node,h%accepted_day,2d-15,reference,limit)
      result%work_used=reference%work_used
      if(.not.reference%valid)then
        result%status=reference%status;return
      endif
      if(size(config%source_nodes)>64)return
      if(.not.reference%constant_geometry)return
      if(abs(reference%reference-h%common_reference(node))>max(reference%error_allowance, &
          16*epsilon(1d0)*abs(reference%reference)))return
      first=0;count=0
      do i=1,size(h%frames)
        if(.not.tick())return
        if(h%frames(i)%node/=node.or.h%frames(i)%activation_epoch/=h%activation_epoch(node))cycle
        first=i;count=count+1
      enddo
      result%stage='static-prefix-contract'
      if(count/=1)return
      associate(f=>h%frames(first))
        if(f%begin_day/=h%activation_begin_day(node).or.f%end_day/=h%accepted_day)return
        if(f%theta_begin/=f%theta_end.or.any(f%capacity_begin_cm/=f%capacity_end_cm))return
        if(any(f%wet_lower_begin_cm/=0).or.any(f%wet_lower_end_cm/=0))return
        if(any(f%wet_upper_begin_cm/=f%wet_upper_end_cm))return
        if(any(f%capacity_end_cm/=accepted%volume_domain_cp(:,node)))return
        old_wet=f%wet_upper_end_cm(1);height=config%height_cm(node);C=sum(f%capacity_end_cm)
        if(C<=0.or.C>=height.or.old_wet<=0.or.new_wet<old_wet.or.new_wet>height)return
        if(abs(accepted%water_domain_cp(1,node)-C*old_wet/height)>2d-14)return
        matrix_volume=h%matrix_reference_volume_cm(node);diam=config%diameter_cm(node)
        normal=config%theta_s(node)-config%theta_r(node);alpha=config%sorptivity_alpha(node)
        smax=config%sorptivity_max(node);d0=config%theta_s(node)-f%theta_end
        if(alpha<=.5d0.or.alpha>=1.or.d0<=0.or.matrix_volume<=0.or.diam<=0.or.normal<=0)return
        gamma=4*config%nominal_wall_fraction(1,node)/diam*sqrt(1-C/height)
        if(gamma<=0)return
        A=gamma*smax/normal**alpha;Dcoef=8*shape*config%nominal_wall_fraction(1,node)*kh/diam**2
        coefficient=gamma*smax*(d0/normal)**alpha*old_wet/matrix_volume
        age0=h%accepted_day-h%activation_begin_day(node);age=end_day-h%activation_begin_day(node)
        dt=end_day-h%accepted_day
        if(age0<=0.or.age<=age0.or.dt<=0)return
        speed=(new_wet-old_wet)/dt;B=gamma*smax*speed*d0**alpha/(matrix_volume*normal**alpha)
      end associate
    end associate
    if(.not.all(ieee_is_finite([A,Dcoef,coefficient,B,speed])))return
    p0=0;p1=0;p2=0;p2eta=0;round1=0;round2=0;eta=.05d0
    do j=1,size(config%source_nodes)
      if(.not.tick())return
      x=(config%source_nodes(j)+1)/2;q=1-x*x;seed=config%source_weights(j)*x*x
      p0=p0+seed*(x*x)**alpha
      y=x*x
      u=seed*(1.5d0*y**alpha-alpha*q*y**(alpha-1));p1=p1+u;round1=round1+abs(u)
      u=seed*(.75d0*y**alpha-3*alpha*q*y**(alpha-1)+alpha*(alpha-1)*q*q*y**(alpha-2))
      p2=p2+u;round2=round2+abs(u)
      y=1-eta*q
      p2eta=p2eta+seed*(.75d0*y**alpha-3*alpha*eta*q*y**(alpha-1)+ &
        alpha*(alpha-1)*eta*eta*q*q*y**(alpha-2))
    enddo
    result%stage='clock-derivative-bound'
    if(p1<=64*epsilon(1d0)*round1.or.p2eta<=128*epsilon(1d0))return
    mean_min=(coefficient/(2*sqrt(age))+(2d0/3)*B*sqrt(dt)*(p1-64*epsilon(1d0)*round1))* &
      (1-128*epsilon(1d0))
    bminus=(coefficient/(4*age0**1.5d0)+B*max(0d0,-p2+64*epsilon(1d0)*round2)/sqrt(eta*dt))* &
      (1+128*epsilon(1d0))
    if(mean_min<=0.or..not.all(ieee_is_finite([mean_min,bminus])))return
    total_T=coefficient*sqrt(age)+B*dt**1.5d0*p0
    phi=A*total_T**alpha/(2*sqrt(age));edge1=phi-Dcoef*(new_wet-old_wet);edge0=edge1-Dcoef*old_wet
    old_extra=0
    if(edge0>=0)then
      old_extra=old_wet*(edge0+edge1)/2
    else if(edge1>0)then
      old_extra=edge1*edge1/(2*Dcoef)
    endif
    cut=0;amount=0;alive=.true.
    margin=2*Dcoef*speed*(3-2*alpha)-A*alpha*bminus*mean_min**(alpha-1)*dt**(alpha-.5d0)
    all_phi_lower=A*mean_min**alpha-2*Dcoef*speed*dt**((3-2*alpha)/2)
    if(speed>0)then
      result%stage='weighted-cut-bound'
      if(all_phi_lower>=0)then
        cut=sqrt(dt);result%whole_young_phi=.true.
      else
        if(margin<=0)return
        lo=0;hi=sqrt(dt);fl=H(lo);fh=H(hi)
        if(.not.alive.or.fl<=0)return
        if(fh>=0)then
          cut=hi;result%whole_young_phi=.true.
        else
          do it=1,64
            result%cut_iterations=it
            mid=(lo+hi)/2;fm=H(mid)
            if(.not.alive)return
            if(abs(fm)<=2d-20.or.hi-lo<=8*spacing(mid))then
              cut=mid;exit
            endif
            square=fm*fm-fl*fh
            if(square<=0)return
            trial=mid+(mid-lo)*fm/sqrt(square)
            if(trial<=lo.or.trial>=hi)then
              if(fm>0)then
                lo=mid;fl=fm
              else
                hi=mid;fh=fm
              endif
              cycle
            endif
            ft=H(trial)
            if(.not.alive)return
            if(abs(ft)<=2d-20)then
              cut=trial;exit
            endif
            if(fm*ft<0)then
              if(mid<trial)then
                lo=mid;fl=fm;hi=trial;fh=ft
              else
                lo=trial;fl=ft;hi=mid;fh=fm
              endif
            else if(fl*ft<0)then
              hi=trial;fh=ft
            else
              lo=trial;fl=ft
            endif
          enddo
          if(cut==0)return
        endif
      endif
      result%stage='positive-young-quadrature'
      do j=1,nq
        x=(flux_nodes(j)+1)/2
        if(result%whole_young_phi)then
          ! Both endpoints need regularization when the positive interval
          ! reaches the frame begin: Tpartial has a 3/2 power there.
          map_denominator=x*x+(1-x)**2
          u=cut*x*x/map_denominator
          map_derivative=2*x*(1-x)/map_denominator**2
        else
          u=cut*x*x
        endif
        y=H(u)
        if(.not.alive)return
        if(result%whole_young_phi)then
          amount=amount+cut*flux_weights(j)*map_derivative/2*u**(2*alpha)*max(y,0d0)
        else
          amount=amount+cut*flux_weights(j)*x*u**(2*alpha)*max(y,0d0)
        endif
      enddo
    else
      result%no_growth=.true.
    endif
    if(present(mean_fraction))then
      y=H(sqrt(dt*mean_fraction))
      if(.not.alive)return
      result%mean_at_fraction=last_mean
    endif
    result%reference=total_T;result%darcy=Dcoef*new_wet*new_wet/2
    result%old_excess=old_extra;result%young_excess=speed*amount
    result%rate=result%darcy+old_extra+speed*amount
    result%cut=cut;result%p1_end=p1;result%p2_eta=p2eta;result%p2_end=p2
    result%mean_lower=mean_min;result%negative_curvature=bminus;result%cut_margin=margin
    if(.not.all(ieee_is_finite([result%reference,result%rate,result%cut])))return
    result%valid=.true.;result%status=1;result%stage='none'
  contains
    logical function tick() result(ok)
      result%work_used=result%work_used+1;ok=result%work_used<=limit
      if(.not.ok)result%status=2
    end function
    function H(root_age) result(value)
      real(real64),intent(in)::root_age
      real(real64)::value,s,r,v,qj,seedj,ratio,mean,part
      integer::k
      value=0
      if(.not.tick())then
        alive=.false.;return
      endif
      s=root_age*root_age/dt
      if(root_age==sqrt(dt))s=1
      if(s<0.or.s>1)then
        alive=.false.;return
      endif
      mean=coefficient/(sqrt(age)+sqrt(age-root_age*root_age));part=0
      do k=1,size(config%source_nodes)
        if(.not.tick())then
          alive=.false.;return
        endif
        v=(config%source_nodes(k)+1)/2;qj=1-v*v
        seedj=config%source_weights(k)*v**(2+2*alpha)
        if(s==0)then
          ratio=1.5d0-alpha*qj/(v*v)
        else if(s==1)then
          ratio=1
        else
          r=1.5d0*c_log1p(-s)+alpha*c_log1p(s*qj/(v*v))
          ratio=-c_expm1(r)/s
        endif
        part=part+seedj*ratio
      enddo
      mean=mean+B*sqrt(dt)*part
      if(.not.ieee_is_finite(mean).or.mean<=0)then
        alive=.false.;return
      endif
      last_mean=mean
      value=A*mean**alpha-2*Dcoef*speed*root_age**(3-2*alpha)
    end function
  end subroutine
end module mod_macropore_arrival_source
