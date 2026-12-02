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
  implicit none
  private
  type,public::arrival_location_report_t
    logical::valid=.false.,unique_boundary_root=.false.
    ! A unique endpoint equation is not yet a full trajectory/order proof.
    logical::trajectory_ordering_proven=.false.
    integer::status=3,work_used=0,iterations=0,root_work=0,pressure_solves=0
    character(48)::stage='input-contract'
    real(real64)::begin_day=0,end_day=0,previous_day=0,residual=0,previous_residual=0,water_margin=0
    type(arrival_preparation_report_t)::preparation
  end type
  public::locate_static_prefix_arrival
contains
  subroutine locate_static_prefix_arrival(request,accepted,geometry,config,inflow,shape,parallel,x,w,saturated, &
      prepared,report,work_limit)
    type(soil_water_solve_request_t),intent(in)::request
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_geometry_result_t),intent(in)::geometry
    type(macropore_history_reference_config_t),intent(in)::config
    real(real64),intent(in)::inflow,shape(:),parallel(:),x(:),w(:)
    type(signed_saturated_config_t),intent(in)::saturated
    type(arrival_preparation_t),intent(out)::prepared
    type(arrival_location_report_t),intent(out)::report
    integer,intent(in),optional::work_limit
    type(arrival_preparation_t)::local
    type(soil_water_solve_request_t)::terminal
    type(arrival_source_result_t)::source,upper
    real(real64)::theta(2),k(2),c(2),dk(2),inc(2),h(2),base_k,area,conductance,drop,begin,dmass
    real(real64)::oldwet,capacity,height,lo,hi,mid,rl,rh,rm,wet,hs,age0,alpha,gamma,A,phi_upper,qmin,margin
    real(real64)::intercept,at_one,darcy_min
    integer::limit,used,it
    logical::ok,alive
    prepared=arrival_preparation_t();report=arrival_location_report_t();limit=20000;used=0;alive=.true.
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
    report%stage='lower-bound'
    call value(lo,rl,wet,hs,source)
    if(.not.alive)return
    report%stage='upper-bound'
    call value(hi,rh,wet,hs,upper)
    if(.not.alive)return
    if(rl<=0.or.rh>=0)then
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
    gamma=4*sqrt(1-capacity/height)/config%diameter_cm(1)
    A=gamma*config%sorptivity_max(1)/(config%theta_s(1)-config%theta_r(1))**alpha
    phi_upper=A*upper%reference**alpha/(2*sqrt(age0))*(1+128*epsilon(1d0))
    margin=qmin-(hi-begin)*oldwet*phi_upper/(2*age0)
    if(.not.ieee_is_finite(margin).or.margin<=0.or.hi-begin>=2*(alpha-.5d0)*age0/alpha)return
    report%stage='boundary-root'
    do it=1,64
      report%iterations=it
      if(hi-lo<=spacing(lo))exit
      mid=lo+(hi-lo)/2
      if(mid==lo.or.mid==hi)exit
      call value(mid,rm,wet,hs,source)
      if(.not.alive)return
      if(rm>0)then
        lo=mid;rl=rm
      else
        hi=mid;rh=rm
      endif
    enddo
    if(it>64)return
    call value(hi,rh,wet,hs,source)
    if(.not.alive.or.abs(rh)>2d-15)return
    report%root_work=used;report%stage='prepare-terminal-left-closed-right'
    terminal=request;terminal%step_duration=hi-begin
    call prepare_static_prefix_arrival(terminal,accepted,geometry,config,inflow,shape,parallel,x,w,saturated,used, &
      local,report%preparation,limit)
    report%work_used=report%preparation%work_used
    if(.not.report%preparation%valid)then
      report%status=report%preparation%status;report%stage=report%preparation%stage;return
    endif
    prepared=local;report%valid=.true.;report%status=1;report%stage='located-prepared-not-published'
    report%unique_boundary_root=.true.;report%begin_day=begin;report%end_day=hi;report%previous_day=lo
    report%residual=rh;report%previous_residual=rl;report%water_margin=margin;report%iterations=it
  contains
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
    subroutine value(day,res,z,lower_head,s)
      real(real64),intent(in)::day
      real(real64),intent(out)::res,z,lower_head
      type(arrival_source_result_t),intent(out)::s
      real(real64)::dt,a0,a1,lower_rate
      integer::remaining
      logical::valid
      res=0;z=0;lower_head=0;s=arrival_source_result_t()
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
      remaining=limit-used
      if(remaining<=0)then
        valid=charge(1);return
      endif
      call evaluate_arrival_front_source(accepted,config,1,day,z,saturated%horizontal_conductivity(1),shape(1),x,w,s,remaining)
      used=used+s%work_used;report%work_used=used
      if(.not.s%valid)then
        alive=.false.;report%status=s%status;report%stage=s%stage;return
      endif
      lower_rate=conductance*(lower_head-drop)
      res=dmass-dt*(lower_rate+s%rate)
    end subroutine
  end subroutine
end module
