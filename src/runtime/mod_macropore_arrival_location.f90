! Selected native boundary-root owner. No kernel/FMR publication is implied.
module mod_macropore_arrival_location
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_soil_water_solver_contract
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_ppa_wu05a5_multi_domain_process,only:macropore_geometry_result_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_arrival_source
  use mod_macropore_arrival_preparation
  use mod_macropore_signed_saturated_exchange
  use mod_macropore_material_age_cache,only:material_age_cache_build_t
  use mod_b110_source_sink_provider,only:b110_source_sink_provider_t
  use mod_b110_default_mvg_provider,only:b110_default_mvg_provider_t
  implicit none
  private
  type,public::arrival_location_report_t
    logical::valid=.false.,unique_boundary_root=.false.
    ! A unique endpoint equation is not yet a full trajectory/order proof.
    logical::trajectory_ordering_proven=.false.
    logical::grown_prefix=.false.
    integer::two_sided_source_queries=0
    integer::enclosed_source_queries=0,uncertain_sign_fallbacks=0
    real(real64)::maximum_sign_error=0,last_evaluation_day=0,last_evaluation_residual=0,last_evaluation_error=0
    integer::status=3,work_used=0,iterations=0,root_work=0,pressure_solves=0
    character(48)::stage='input-contract'
    real(real64)::begin_day=0,end_day=0,previous_day=0,residual=0,previous_residual=0,water_margin=0
    type(arrival_preparation_report_t)::preparation
  end type
  public::locate_static_prefix_arrival
contains
  subroutine locate_static_prefix_arrival(request,accepted,geometry,config,inflow,shape,parallel,x,w,saturated, &
      prepared,report,work_limit,enclose_past_excess,past_excess_policy)
    type(soil_water_solve_request_t),intent(in)::request
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_geometry_result_t),intent(in)::geometry
    type(macropore_history_reference_config_t),intent(in)::config
    real(real64),intent(in)::inflow,shape(:),parallel(:),x(:),w(:)
    type(signed_saturated_config_t),intent(in)::saturated
    type(arrival_preparation_t),intent(out)::prepared
    type(arrival_location_report_t),intent(out)::report
    integer,intent(in),optional::work_limit
    logical,intent(in),optional::enclose_past_excess
    integer,intent(in),optional::past_excess_policy
    integer::policy_kind,last_receipt_policy
    logical::bounded_policy,last_receipt_bounded
    type(arrival_preparation_t)::local
    type(soil_water_solve_request_t)::terminal
    type(arrival_source_result_t)::source,upper
    type(grown_arrival_context_t)::grown_context
    type(arrival_source_evaluation_t)::final_source_evaluation
    type(material_age_cache_build_t)::context_report
    real(real64)::theta(2),k(2),c(2),dk(2),inc(2),h(2),base_k,area,conductance,drop,begin,dmass
    real(real64)::oldwet,capacity,height,lo,hi,mid,rl,rh,rm,wet,hs,age0,alpha,gamma,A,phi_upper,qmin,margin
    real(real64)::intercept,at_one,darcy_min
    real(real64)::point,rpoint,radicand,curve_a,curve_ab,deficit,hmin
    integer::limit,used,it
    logical::ok,alive,grown,closed
    type(arrival_source_bound_t)::lower_source_bound
    real(real64)::certified_lower_day,last_receipt_day
    integer::last_receipt_work
    logical::lower_is_bound,bounded,upper_sign_proven
    prepared=arrival_preparation_t();report=arrival_location_report_t();limit=20000;used=0;alive=.true.
    call resolve_arrival_source_policy(enclose_past_excess,past_excess_policy,policy_kind,ok)
    if(.not.ok)return
    bounded_policy=policy_kind/=ARRIVAL_SOURCE_ORIGINAL
    last_receipt_bounded=.false.;last_receipt_policy=ARRIVAL_SOURCE_ORIGINAL
    grown=.false.;lower_is_bound=.false.;certified_lower_day=0;upper_sign_proven=.false.
    last_receipt_day=0;last_receipt_work=-1
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or..not.accepted%ready())return
    if(accepted%num_nodes/=2.or.accepted%num_domains/=1.or..not.allocated(accepted%material_history))return
    if(.not.geometry%valid.or.geometry%num_nodes/=2.or.geometry%num_domains/=1.or.geometry%top_node/=1)return
    if(accepted%material_history%activation_epoch(1)<=0.or.accepted%material_history%activation_epoch(2)/=0)return
    call validate_soil_water_request(request,ok)
    if(.not.ok.or..not.associated(request%evaluation%constitutive))return
    if(request%parameters%active_nodes/=2.or.request%base_state%active_nodes/=2)return
    if(.not.allocated(request%physical%matrix_area_fraction))return
    if(size(shape)/=2.or.size(parallel)/=2)return
    if(.not.allocated(config%theta_s).or..not.allocated(config%height_cm).or..not.allocated(config%diameter_cm))return
    if(size(config%theta_s)/=2.or.size(config%height_cm)/=2.or.size(config%diameter_cm)/=2)return
    if(.not.allocated(config%sorptivity_alpha).or..not.allocated(config%sorptivity_max).or..not.allocated(config%theta_r))return
    if(size(config%sorptivity_alpha)/=2.or.size(config%sorptivity_max)/=2.or.size(config%theta_r)/=2)return
    if(saturated%swsep/=0.or..not.allocated(saturated%horizontal_conductivity).or. &
       .not.allocated(saturated%wet_wall_conductance))return
    if(size(saturated%horizontal_conductivity)/=2.or.size(saturated%wet_wall_conductance)/=2)return
    if(any(request%physical%matrix_area_fraction/=request%physical%matrix_area_fraction(1)))return
    if(any(config%height_cm/=request%parameters%dz).or.any(config%height_cm/=config%height_cm(1)))return
    height=config%height_cm(1);drop=request%parameters%z(1)-request%parameters%z(2)
    if(height<=0.or.drop/=height.or.request%parameters%node_distance(2)/=drop)return
    if(any(request%physical%matrix_area_fraction*request%parameters%dz/= &
       accepted%material_history%matrix_reference_volume_cm))return
    if(any(accepted%volume_domain_cp<=0).or.accepted%water_domain_cp(1,2)/=accepted%volume_domain_cp(1,2))return
    if(.not.ieee_is_finite(inflow).or.inflow<=0.or.request%step_duration<=0)return
    if(request%base_state%pressure_head(1)>=0.or.request%base_state%pressure_head(2)<0)return
    if(request%base_state%water_content(1)>=config%theta_s(1).or. &
       request%base_state%water_content(2)/=config%theta_s(2))return
    if(.not.charge(2))return
    call request%evaluation%constitutive%evaluate(request%base_state%pressure_head,theta,k,c,dk)
    if(any(theta/=request%base_state%water_content).or.any(k/=k(1)).or.any(k<=0))return
    area=request%physical%matrix_area_fraction(1);base_k=k(1);conductance=area*base_k/drop
    h=[0d0,request%base_state%pressure_head(2)]
    if(.not.charge(2))return
    call request%evaluation%constitutive%evaluate(h,theta,k,c,dk)
    if(any(theta/=config%theta_s).or.any(k/=base_k))return
    if(.not.charge(2))return
    call request%evaluation%constitutive%evaluate_water_content_increment(h,request%base_state%pressure_head,theta, &
      request%base_state%water_content,inc)
    if(any(.not.ieee_is_finite(inc)))return
    dmass=sum(accepted%material_history%matrix_reference_volume_cm*inc)
    if(dmass<=0.or.inc(2)/=0)return
    begin=accepted%material_history%accepted_day
    capacity=accepted%volume_domain_cp(1,1);oldwet=accepted%water_domain_cp(1,1)/capacity*height
    lo=begin+dmass/inflow
    if(lo-begin<dmass/inflow)lo=nearest(lo,1d0)
    hi=begin+request%step_duration
    if(.not.ieee_is_finite(hi).or.hi<=lo)return
    report%stage='upper-bound'
    call value(hi,rh,wet,hs,upper,try_upper_bound=.true.)
    if(.not.alive)return
    if(upper_sign_proven.or.rh>=0)then
      report%stage='boundary-root-not-bracketed';return
    endif
    ! A positive inequality can seed the bracket, but never supplies a
    ! reported physical residual or replaces the final actual source query.
    report%stage='lower-bound'
    bounded=.false.
    if(grown)call lower_sign_bound(lo,rl,wet,hs,bounded)
    if(.not.alive)return
    if(bounded)then
      lower_is_bound=.true.;certified_lower_day=lo
    else
      call value(lo,rl,wet,hs,source)
      if(.not.alive)return
    endif
    if(rl<=0)then
      report%stage='boundary-root-not-bracketed';return
    endif
    report%stage='water-derivative-bound'
    if(.not.charge(4))return
    call evaluate_signed_saturated_exchange(0d0,drop+oldwet,height,height,config%diameter_cm(2),shape(2), &
      saturated%horizontal_conductivity(2),saturated%wet_wall_conductance(2),0,intercept,ok)
    if(.not.ok)return
    call evaluate_signed_saturated_exchange(1d0,drop+oldwet,height,height,config%diameter_cm(2),shape(2), &
      saturated%horizontal_conductivity(2),saturated%wet_wall_conductance(2),0,at_one,ok)
    if(.not.ok)return
    hs=(conductance*drop+intercept)/(conductance+(intercept-at_one))
    report%pressure_solves=report%pressure_solves+1
    call evaluate_signed_saturated_exchange(0d0,oldwet,height,oldwet,config%diameter_cm(1),shape(1), &
      saturated%horizontal_conductivity(1),saturated%wet_wall_conductance(1),0,darcy_min,ok)
    if(.not.ok)return
    qmin=(conductance*(hs-drop)+darcy_min)*(1-128*epsilon(1d0))
    age0=begin-accepted%material_history%activation_begin_day(1);alpha=config%sorptivity_alpha(1)
    if(age0<=0.or.alpha<=.5d0.or.alpha>=1)return
    if(grown)then
      ! The valid grown source has certified every positive chronological
      ! clock Q endpoint and the pending normalized P1. Its context pins all
      ! those coefficients to this exact origin/configuration/horizon.
      ! For each past physical birth, dt*Phi and dt*Darcy increase with dt.
      ! For pending fraction r, gap/sqrt(dt) is nondecreasing: completed
      ! roots give sqrt(a/dt+1)-sqrt(a/dt+r), and the pending term is a
      ! positive normalized source difference times width(dt). Hence
      ! dt*width*max(Phi,Darcy) is nondecreasing on the fixed r interval.
      ! The lower affine SAT row supplies the strict positive derivative.
      if(intercept-at_one<=0.or.upper%p1_end<=0)return
      if(lower_is_bound)then
        if(lower_source_bound%p1_end<=0)return
      else
        if(source%p1_end<=0)return
      endif
      margin=conductance*(hs-drop)*(1-256*epsilon(1d0))
      if(.not.ieee_is_finite(margin).or.margin<=0)return
    else
      gamma=4*sqrt(1-capacity/height)/config%diameter_cm(1)
      A=gamma*config%sorptivity_max(1)/(config%theta_s(1)-config%theta_r(1))**alpha
      phi_upper=A*upper%reference**alpha/(2*sqrt(age0))*(1+128*epsilon(1d0))
      margin=qmin-(hi-begin)*oldwet*phi_upper/(2*age0)
      if(.not.ieee_is_finite(margin).or.margin<=0.or.hi-begin>=2*(alpha-.5d0)*age0/alpha)return
    endif
    report%stage='boundary-root'
    do it=1,64
      report%iterations=it
      if(hi-lo<=spacing(lo))exit
      mid=lo+(hi-lo)/2
      if(mid==lo.or.mid==hi)exit
      call value(mid,rm,wet,hs,source)
      if(.not.alive)return
      if(grown)then
        call adjacent_bracket(mid,rm,closed)
        if(.not.alive)return
        if(closed)exit
        radicand=rm*rm-rl*rh;point=mid
        if(radicand>0)point=mid+(mid-lo)*rm/sqrt(radicand)
        if(point>lo.and.point<hi.and.point/=mid)then
          call value(point,rpoint,wet,hs,source)
          if(.not.alive)return
          call adjacent_bracket(point,rpoint,closed)
          if(.not.alive)return
          if(closed)exit
          if(rm*rpoint<0)then
            if(mid<point)then
              lo=mid;rl=rm;hi=point;rh=rpoint
            else
              lo=point;rl=rpoint;hi=mid;rh=rm
            endif
          else if(rl*rpoint<0)then
            hi=point;rh=rpoint
          else
            lo=point;rl=rpoint
          endif
          cycle
        endif
      endif
      if(rm>0)then
        lo=mid;rl=rm
      else
        hi=mid;rh=rm
      endif
    enddo
    if(it>64)return
    if(lower_is_bound.and.lo==certified_lower_day)then
      call value(lo,rl,wet,hs,source)
      if(.not.alive)return
      lower_is_bound=.false.
      if(rl<=0)then
        report%stage='lower-bound-not-confirmed';return
      endif
    endif
    ! If the last actual adjacent query is the final negative endpoint,
    ! its fresh source already owns the exact current paid prefix. No source
    ! or owner operation intervened. Consumption still rebinds every input.
    if(.not.(grown.and.final_source_evaluation%ready().and.last_receipt_day==hi.and.last_receipt_work==used))then
      call value(hi,rh,wet,hs,source,capture=.true.)
    endif
    if(.not.alive.or.abs(rh)>2d-15)return
    if(grown)then
      if(rl<=0.or.rh>=0.or.hi-lo>spacing(lo))return
    endif
    report%root_work=used;report%stage='prepare-terminal-left-closed-right'
    terminal=request;terminal%step_duration=hi-begin
    if(grown)then
      call prepare_static_prefix_arrival(terminal,accepted,geometry,config,inflow,shape,parallel,x,w,saturated,used, &
        local,report%preparation,limit,grown_context,final_source_evaluation,last_receipt_bounded,last_receipt_policy)
    else
      call prepare_static_prefix_arrival(terminal,accepted,geometry,config,inflow,shape,parallel,x,w,saturated,used, &
        local,report%preparation,limit)
    endif
    report%work_used=report%preparation%work_used
    if(.not.report%preparation%valid)then
      report%status=report%preparation%status;report%stage=report%preparation%stage;return
    endif
    prepared=local;report%valid=.true.;report%status=1;report%stage='located-prepared-not-published'
    report%unique_boundary_root=.true.;report%begin_day=begin;report%end_day=hi;report%previous_day=lo
    report%residual=rh;report%previous_residual=rl;report%water_margin=margin;report%iterations=it
  contains
    subroutine lower_sign_bound(day,res,z,lower_head,certified)
      real(real64),intent(in)::day
      real(real64),intent(out)::res,z,lower_head
      logical,intent(out)::certified
      real(real64)::dt,a0,a1,bound_face_rate,fp,padding
      integer::remaining
      logical::valid
      certified=.false.;res=0;z=0;lower_head=0
      if(.not.charge(4))return
      dt=day-begin
      z=(accepted%water_domain_cp(1,1)+(dt*inflow-dmass))/capacity*height
      if(z<oldwet.or.z>=height)return
      call evaluate_signed_saturated_exchange(0d0,drop+z,height,height,config%diameter_cm(2),shape(2), &
        saturated%horizontal_conductivity(2),saturated%wet_wall_conductance(2),0,a0,valid)
      if(.not.valid)return
      call evaluate_signed_saturated_exchange(1d0,drop+z,height,height,config%diameter_cm(2),shape(2), &
        saturated%horizontal_conductivity(2),saturated%wet_wall_conductance(2),0,a1,valid)
      if(.not.valid)return
      lower_head=(conductance*drop+a0)/(conductance+(a0-a1))
      report%pressure_solves=report%pressure_solves+1;remaining=limit-used
      if(remaining<=0)then
        valid=charge(1);return
      endif
      call bound_grown_arrival_front_source(accepted,config,1,day,z,saturated%horizontal_conductivity(1), &
        shape(1),x,w,grown_context,lower_source_bound,remaining)
      used=used+lower_source_bound%work_used;report%work_used=used
      if(.not.lower_source_bound%valid)then
        if(lower_source_bound%status==2)then
          alive=.false.;report%status=2;report%stage=lower_source_bound%stage
        endif
        return
      endif
      bound_face_rate=conductance*(lower_head-drop)
      fp=(1024+64*real(size(x),real64)+16*real(size(config%source_nodes),real64)+ &
        4*real(size(accepted%material_history%frames),real64))*epsilon(1d0)
      padding=fp*(abs(dmass)+dt*(abs(bound_face_rate)+lower_source_bound%rate_upper))
      res=dmass-dt*(max(bound_face_rate,0d0)+lower_source_bound%rate_upper)-padding
      certified=ieee_is_finite(res).and.res>0
    end subroutine
    subroutine adjacent_bracket(time,residual,done)
      real(real64),intent(in)::time,residual
      logical,intent(out)::done
      real(real64)::neighbor,rf,nwet,nh,current,current_residual
      integer::step
      type(arrival_source_result_t)::neighbor_source
      done=.false.
      if(residual==0.or.abs(residual)>4*margin*spacing(time))return
      ! A near-root point can be more than one native time from the signed
      ! bracket. Check at most four successive neighbors before returning to
      ! safeguarded Ridder. Every new source query uses the same work counter;
      ! only actual opposite signs at adjacent native days close the bracket.
      current=time;current_residual=residual
      do step=1,4
        neighbor=nearest(current,sign(1d0,current_residual))
        if(neighbor<lo.or.neighbor>hi)return
        if(neighbor==lo)then
          if(lower_is_bound.and.lo==certified_lower_day)then
            call value(lo,rl,nwet,nh,neighbor_source)
            if(.not.alive)return
            lower_is_bound=.false.
            if(rl<=0)then
              alive=.false.;report%stage='lower-bound-not-confirmed';return
            endif
          endif
          rf=rl
        else if(neighbor==hi)then
          rf=rh
        else
          call value(neighbor,rf,nwet,nh,neighbor_source,capture=.true.)
          if(.not.alive)return
        endif
        if(rf*current_residual<0)then
          if(current_residual>0)then
            lo=current;rl=current_residual;hi=neighbor;rh=rf
          else
            lo=neighbor;rl=rf;hi=current;rh=current_residual
          endif
          done=.true.;return
        endif
        if(rf==0)return
        current=neighbor;current_residual=rf
      enddo
    end subroutine
    subroutine grown_family_binding()
      ! Bind the all-family source-free/Ksat/rational statements before a
      ! grown root is certified. Endpoint zero samples alone cannot do this.
      report%stage='grown-family-binding'
      if(request%numerical%conductivity_implicit_mode/=0.or.request%numerical%conductivity_mean_method/=1)return
      if(any(config%nominal_wall_fraction/=1d0))return
      if(associated(request%evaluation%root_sink).or.associated(request%evaluation%dynamic_top_boundary))return
      if(associated(request%evaluation%source_sink))then
        select type(s=>request%evaluation%source_sink)
        type is(b110_source_sink_provider_t)
          if(s%active_nodes/=2.or.s%drainage_levels<1)return
          if(.not.associated(s%drainage_flux_by_level).or..not.associated(s%subsurface_irrigation_source).or. &
             .not.associated(s%root_extraction_sink))return
          if(.not.charge(2*(s%drainage_levels+2)))return
          if(any(s%drainage_flux_by_level/=0).or.any(s%subsurface_irrigation_source/=0).or. &
             any(s%root_extraction_sink/=0))return
        class default
          return
        end select
      endif
      if(.not.charge(2))return
      select type(p=>request%evaluation%constitutive)
      type is(b110_default_mvg_provider_t)
        if(.not.associated(p%parameters))return
        if(p%parameters%active_nodes/=2.or..not.allocated(p%parameters%cofgen))return
        if(size(p%parameters%cofgen,1)<42.or.size(p%parameters%cofgen,2)/=2)return
        if(p%parameters%elastic_storage_active.or.p%parameters%ksatexm_extension_enabled.or. &
           p%parameters%conductivity_power_tail_enabled.or.p%parameters%continuous_saturation_conductivity)return
        if(p%parameters%cofgen(9,1)>-1d-2)return
        curve_a=p%parameters%cofgen(41,1);curve_ab=p%parameters%cofgen(42,1)
        deficit=config%theta_s(1)-request%base_state%water_content(1)
        if(deficit<=0.or.curve_ab<=0.or.curve_ab+curve_a*deficit<=0)return
        hmin=min(request%base_state%pressure_head(1),-deficit/(curve_ab+curve_a*deficit))
        if(hmin<p%parameters%cofgen(9,1).or.hmin<1.05d0*p%parameters%cofgen(9,1))return
        if(any(p%parameters%cofgen(3,:)/=base_k))return
      class default
        return
      end select
      grown=.true.;report%grown_prefix=.true.
    end subroutine
    logical function charge(amount) result(yes)
      integer,intent(in)::amount
      yes=amount<=limit-used
      if(yes)then
        used=used+amount
      else
        used=limit+1;alive=.false.;report%status=2;report%stage='work-limit'
      endif
      report%work_used=used
    end function
    real(real64) function residual_error(dt,lower_rate,lower_head,s) result(error)
      real(real64),intent(in)::dt,lower_rate,lower_head
      type(arrival_source_result_t),intent(in)::s
      ! Conditional basic-operation allowance on the native fixed-input
      ! residual, separate from the physical source evaluation uncertainty.
      error=dt*s%rate_error+128*epsilon(1d0)*(abs(dmass)+ &
        dt*(abs(lower_rate)+abs(s%rate)+abs(conductance)*(abs(lower_head)+abs(drop))))
    end function
    subroutine value(day,res,z,lower_head,s,capture,try_upper_bound)
      real(real64),intent(in)::day
      real(real64),intent(out)::res,z,lower_head
      type(arrival_source_result_t),intent(out)::s
      logical,intent(in),optional::capture,try_upper_bound
      real(real64)::dt,a0,a1,lower_rate,sign_error
      logical::actual_bounded
      integer::actual_policy
      integer::remaining
      logical::valid,mint,try_bound,positive
      res=0;z=0;lower_head=0;s=arrival_source_result_t();actual_bounded=bounded_policy;actual_policy=policy_kind
      if(.not.charge(4))return
      dt=day-begin
      ! Preserve the native inventory addition order used by the stock owner.
      z=(accepted%water_domain_cp(1,1)+(dt*inflow-dmass))/capacity*height
      if(z<oldwet.or.z>=height)then
        alive=.false.;report%stage='receding-or-full-upper-pool';return
      endif
      call evaluate_signed_saturated_exchange(0d0,drop+z,height,height,config%diameter_cm(2),shape(2), &
        saturated%horizontal_conductivity(2),saturated%wet_wall_conductance(2),0,a0,valid)
      if(.not.valid)then
        alive=.false.;return
      endif
      call evaluate_signed_saturated_exchange(1d0,drop+z,height,height,config%diameter_cm(2),shape(2), &
        saturated%horizontal_conductivity(2),saturated%wet_wall_conductance(2),0,a1,valid)
      if(.not.valid)then
        alive=.false.;return
      endif
      lower_head=(conductance*drop+a0)/(conductance+(a0-a1))
      report%pressure_solves=report%pressure_solves+1
      if(bounded_policy)then
        if(.not.charge(2))return
      endif
      remaining=limit-used
      if(remaining<=0)then
        valid=charge(1);return
      endif
      try_bound=.false.
      if(present(try_upper_bound))try_bound=try_upper_bound
      mint=.false.
      if(present(capture))mint=capture
      if(grown.and.mint)then
        call mint_arrival_source_evaluation(request,accepted,config,grown_context,1,day,z, &
          saturated%horizontal_conductivity(1),shape(1),x,w,used,limit,s,final_source_evaluation,actual_bounded,actual_policy)
      else if(grown)then
        call evaluate_grown_arrival_front_source(accepted,config,1,day,z,saturated%horizontal_conductivity(1),shape(1), &
          x,w,s,remaining,grown_context,actual_bounded,actual_policy)
      else
        call evaluate_arrival_front_source(accepted,config,1,day,z,saturated%horizontal_conductivity(1),shape(1),x,w,s,remaining)
      endif
      used=used+s%work_used;report%work_used=used
      if(.not.s%valid.and..not.grown.and.s%stage=='static-prefix-contract')then
        ! The rejected static preflight remains charged; this is not a new
        ! physical budget. Prepare one exact read-only grown context.
        remaining=limit-used
        if(remaining<=0)then
          valid=charge(1);return
        endif
        call prepare_grown_arrival_context(accepted,config,1,begin+request%step_duration,grown_context,context_report,remaining, &
          bound_only=try_bound)
        used=used+context_report%work_used;report%work_used=used
        if(.not.context_report%valid)then
          alive=.false.;report%status=context_report%status;report%stage='grown-context-prepare';return
        endif
        call grown_family_binding()
        if(.not.grown)then
          alive=.false.;return
        endif
        ! A conservative residual lower bound may disprove the necessary
        ! strict negative upper-bracket sign. It is not a measured source or
        ! a root-absence proof. Final/neighbor source queries never use it.
        if(try_bound)then
          call lower_sign_bound(day,res,z,lower_head,positive)
          if(.not.alive)return
          if(positive)then
            upper_sign_proven=.true.;s=arrival_source_result_t();return
          endif
          ! Complete the same paid immutable root preparation. The original
          ! raw-history extraction and endpoint derivatives are not repeated.
          ! All fresh revisits, polynomial and birth-plan work stay charged.
          remaining=limit-used
          if(remaining<=0)then
            valid=charge(1);return
          endif
          call complete_grown_arrival_context(grown_context,context_report,remaining, &
            retain_exact_prefix=policy_kind==ARRIVAL_SOURCE_TWO_SIDED)
          used=used+context_report%work_used;report%work_used=used
          if(.not.context_report%valid)then
            alive=.false.;report%status=context_report%status;report%stage='grown-context-complete';return
          endif
        endif
        remaining=limit-used
        if(remaining<=0)then
          valid=charge(1);return
        endif
        call evaluate_grown_arrival_front_source(accepted,config,1,day,z,saturated%horizontal_conductivity(1),shape(1), &
          x,w,s,remaining,grown_context,actual_bounded,actual_policy)
        used=used+s%work_used;report%work_used=used
      endif
      if(.not.s%valid)then
        alive=.false.;report%status=s%status;report%stage=s%stage;return
      endif
      lower_rate=conductance*(lower_head-drop)
      res=dmass-dt*(lower_rate+s%rate)
      if(bounded_policy.and.grown)then
        if(s%enclosed_supports>0)report%enclosed_source_queries=report%enclosed_source_queries+1
        if(s%two_sided_supports>0)report%two_sided_source_queries=report%two_sided_source_queries+1
        sign_error=residual_error(dt,lower_rate,lower_head,s)
        report%maximum_sign_error=max(report%maximum_sign_error,sign_error)
        report%last_evaluation_day=day;report%last_evaluation_residual=res;report%last_evaluation_error=sign_error
        if(.not.ieee_is_finite(sign_error))then
          alive=.false.;report%stage='boundary-sign-error-not-finite';return
        endif
        if(abs(res)<=sign_error)then
          ! One original query at this exact day, charged to the same prefix.
          ! An interval overlapping zero supplies no signed bracket endpoint.
          report%uncertain_sign_fallbacks=report%uncertain_sign_fallbacks+1
          actual_bounded=.false.;actual_policy=ARRIVAL_SOURCE_ORIGINAL
          if(.not.charge(2))return
          remaining=limit-used
          if(remaining<=0)then
            valid=charge(1);return
          endif
          if(mint)then
            call mint_arrival_source_evaluation(request,accepted,config,grown_context,1,day,z, &
              saturated%horizontal_conductivity(1),shape(1),x,w,used,limit,s,final_source_evaluation,.false.,ARRIVAL_SOURCE_ORIGINAL)
          else
            call evaluate_grown_arrival_front_source(accepted,config,1,day,z,saturated%horizontal_conductivity(1), &
              shape(1),x,w,s,remaining,grown_context,.false.,ARRIVAL_SOURCE_ORIGINAL)
          endif
          used=used+s%work_used;report%work_used=used
          if(.not.s%valid)then
            alive=.false.;report%status=s%status;report%stage=s%stage;return
          endif
          res=dmass-dt*(lower_rate+s%rate)
          sign_error=residual_error(dt,lower_rate,lower_head,s)
          if(.not.ieee_is_finite(sign_error).or.abs(res)<=sign_error)then
            alive=.false.;report%stage='boundary-source-sign-uncertain';return
          endif
        endif
      endif
      if(grown.and.mint.and.final_source_evaluation%ready())then
        last_receipt_day=day;last_receipt_work=used;last_receipt_bounded=actual_bounded;last_receipt_policy=actual_policy
      endif
    end subroutine
  end subroutine
end module
