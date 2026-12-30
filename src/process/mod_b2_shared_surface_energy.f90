! Experimental shared-air, massless warm surfaces. No production dispatch.
module mod_b2_shared_surface_energy
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_canopy_interval
 use mod_b2_surface_phase_pool,only:b2_phase_pool_parameters_t
 use mod_b2_air_condensate_export
 use mod_b2_saturation_vapor
 use mod_restricted_surface_evaporation
 use mod_root_water_uptake_process
 use mod_process_hydraulic_view,only:process_hydraulic_view_t
 use mod_b2_atmospheric_transfer
 use mod_b2_vegetation_root_composition
 implicit none
 private
 integer,parameter,public::B2_ENERGY_OK=0,B2_ENERGY_INPUT=1,B2_ENERGY_DOMAIN=2,B2_ENERGY_SOLVE=3
 real(real64),parameter::sigma=5.670374419d-8,cp=1005d0,lv=2.45d6
 real(real64),parameter,public::B2_LIQUID_CP=4180d0,B2_VAPOR_CP=1819d0,B2_LATENT_REF=2501000d0
 type,public::b2_surface_request_t
  real(real64)::seconds=0,air_c=0,pressure_pa=101325,air_q=0,air_density=1.2d0
  real(real64)::sw_down=0,lw_down=0,cover=0,lai=0,canopy_capacity_mm=0,storage_mm=0,rain_mm=0
  real(real64)::ra=0,rb=0,rf=0,stomatal=0
  logical::dynamic_transfer=.false.
  integer::saturation_model=B2_SAT_LEGACY,dew_model=0
  logical::air_condensate_export=.false.
  type(b2_phase_pool_parameters_t),allocatable::air_phase_parameters
  ! Numerical execution option only: default retains the original root API.
  logical::prepare_root_environment=.false.
  ! Numerical acceleration, local to one solve; no accepted-state history.
  logical::prepare_transfer_geometry=.false.
  ! Numerical execution control only; true retains the original bisections.
  logical::reduced_bisection_reference=.false.
  type(b2_transfer_parameters_t)::transfer_parameters
  ! Explicit ground pool owns water/ice enthalpy, infiltration and runoff.
  ! In this mode row3 prescribes its trial temperature, not a fictitious heat
  ! capacity at the 0 C latent plateau. Outer composition closes pool energy.
  logical::ground_phase_active=.false.,ground_ice=.false.,ground_bare_soil=.false.
  ! Explicit declared phase envelope; original callers retain [-50,50] C.
  ! This bounded research extension never enlarges the MK10 vapor-law domain.
  real(real64)::phase_temperature_bounds_c(2)=[-50d0,50d0]
  real(real64)::ground_temperature_c=0,ground_vapor_capacity_mm=0
  real(real64)::ground_albedo=.15d0,ground_emissivity=.98d0
  logical::canopy_phase_active=.false.,canopy_ice=.false.
  real(real64)::canopy_temperature_c=0,canopy_phase_precip_mm=0
  ! G = conductance*(Tskin - intercept); eliminate the native heat system first.
  real(real64)::heat_conductance=0,heat_intercept_c=0,hydraulic_capacity_mm=0
  logical::caloric_mode=.false.,caloric_inputs_available=.false.
  real(real64)::canopy_water_temperature0_c=0,rain_temperature_c=0
  real(real64)::top_liquid_slope_w_m2_k=0,top_liquid_intercept_w_m2=0
  real(real64),allocatable::root_donor_c(:)
  type(boesten_evaporation_parameters_t)::boesten_parameters
  type(boesten_evaporation_state_t)::boesten_state
  type(root_water_uptake_parameters_t)::root_parameters
  type(root_water_uptake_request_t)::root_request
  type(b2_vegetation_root_configuration_t),allocatable::root_configuration
  type(process_hydraulic_view_t)::hydraulic
  logical::experimental_enabled=.false.,frost=.false.,snow=.false.,ponding=.false.
 end type
 type,public::b2_surface_result_t
  integer::status=B2_ENERGY_INPUT,iterations=0
  integer::reduced_probe_evaluations=0
  logical::previous_seed_attempted=.false.,previous_seed_accepted=.false.
  integer::previous_seed_fallback_reason=0
  logical::produced=.false.
  real(real64)::temperature(4)=0,node_q=0,residual(5)=0
  real(real64)::rn=0,h=0,le=0,g=0,energy_residual=0
  real(real64)::component_h_w_m2(3)=0,component_rn_w_m2(3)=0
  real(real64)::component_le_w_m2(3)=0
  real(real64)::interception_mm=0,dew_mm=0,soil_mm=0,transpiration_mm=0,potential_transpiration_mm=0
  real(real64)::net_rain_mm=0,storage_end_mm=0,mean_wet_fraction=0,canopy_water_residual_mm=0
  logical::caloric_mode=.false.
  real(real64)::canopy_water_storage_change_j_m2=0,canopy_water_temperature1_c=0
  real(real64)::vapor_surface_w_m2(3)=0,vapor_air_w_m2=0,root_liquid_w_m2=0
  real(real64)::rain_canopy_w_m2=0,rain_soil_w_m2=0,overflow_liquid_w_m2=0,top_liquid_w_m2=0
  real(real64)::surface_sensible_w_m2=0,atmospheric_vapor_mm=0
  real(real64)::reference_vapor_mm=0,condensate_air_mm=0,condensate_air_w_m2=0
  real(real64)::condensate_air_liquid_mm=0,condensate_air_ice_mm=0,condensate_air_specific_j_kg=0
  integer::air_condensation_branch=0,air_phase_class=0
  type(b2_air_condensate_result_t)::air_condensate
  real(real64),allocatable::root_sink_cm_day(:)
  type(b2_vegetation_root_diagnostics_t)::root_diagnostics
  type(boesten_evaporation_state_t)::boesten_candidate
  type(b2_transfer_result_t)::transfer
  real(real64)::ground_nonadvective_w_m2=0,ground_unclosed_w_m2=0
  real(real64)::ground_potential_vapor_mm=0
  real(real64)::canopy_nonadvective_w_m2=0,canopy_unclosed_w_m2=0
  real(real64)::canopy_potential_vapor_mm=0,canopy_overflow_mm=0
  real(real64)::dry_potential_vapor_mm=0,dry_condensation_mm=0
  real(real64)::dry_condensate_liquid_mm=0,dry_condensate_ice_mm=0,dry_condensate_specific_j_kg=0
  integer::dry_condensation_branch=0,dry_phase_class=0
  logical::ground_phase_active=.false.,canopy_phase_active=.false.
  ! Output-only failed-Newton diagnosis, never an accepted physical result.
  integer::solver_reason=0,solver_iterations=0
  integer::solver_attempt=1
  integer::solver_one_sided_columns=0
  real(real64)::solver_last_x(5)=0,solver_last_residual(5)=0,solver_last_temperature(4)=0
  real(real64)::solver_last_step(5)=0,solver_last_candidate(5)=0
 end type
 type::surface_scalar_bracket_t
  real(real64)::lo=0,hi=0,flo=0,fhi=0,wlo=0,whi=0
  integer::last=0
  logical::reference=.false.
 end type
 public::trial_b2_shared_surface,trace_b2_saturated_air_reduction,trace_b2_clear_air_reduction
 public::trial_b2_shared_surface_from_previous
contains
 ! Illinois weighted secant with strict native sign brackets. Only interpolation
 ! weights are modified; true endpoint residuals and admission gates are not.
 ! Invalid/rounded interpolation falls back to the original midpoint. The
 ! reference control executes the original bisection arithmetic exactly.
 function scalar_bracket(lo,hi,flo,fhi,reference)result(b)
  real(real64),intent(in)::lo,hi,flo,fhi
  logical,intent(in)::reference
  type(surface_scalar_bracket_t)::b
  b%lo=lo;b%hi=hi;b%flo=flo;b%fhi=fhi;b%wlo=flo;b%whi=fhi;b%reference=reference
 end function
 real(real64) function scalar_probe(b)result(x)
  type(surface_scalar_bracket_t),intent(in)::b
  real(real64)::scale,fraction,candidate,denominator
  x=(b%lo+b%hi)/2
  if(b%reference)return
  scale=max(abs(b%wlo),abs(b%whi));if(scale==0)return
  denominator=b%whi/scale-b%wlo/scale;if(denominator==0)return
  fraction=-(b%wlo/scale)/denominator
  if(fraction<=0.or.fraction>=1)return
  candidate=b%lo+(b%hi-b%lo)*fraction
  if(.not.ieee_is_finite(candidate))return
  if(candidate<=b%lo.or.candidate>=b%hi)return
  x=candidate
 end function
 subroutine scalar_advance(b,x,fx)
  type(surface_scalar_bracket_t),intent(inout)::b
  real(real64),intent(in)::x,fx
  if((b%flo<=0.and.fx<=0).or.(b%flo>=0.and.fx>=0))then
   b%lo=x;b%flo=fx;b%wlo=fx
   if(b%last==1)then
    b%whi=b%whi/2
   else
    b%whi=b%fhi
   endif
   b%last=1
  else
   b%hi=x;b%fhi=fx;b%whi=fx
   if(b%last==2)then
    b%wlo=b%wlo/2
   else
    b%wlo=b%flo
   endif
   b%last=2
  endif
 end subroutine
 ! A previous PRODUCED trial supplies numerical coordinates only. No material
 ! inventory, root flux, transfer coefficient or accepted state is reused.
 ! The caller owns/reset this hint within one immutable seasonal interval.
 subroutine trial_b2_shared_surface_from_previous(r,previous_success,y)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(in)::previous_success
  type(b2_surface_result_t),intent(out)::y
  real(real64)::seed(5)
  integer::dry_branch,air_branch,reason
  logical::usable
  usable=previous_success%produced.and.previous_success%status==B2_ENERGY_OK
  usable=usable.and.all(ieee_is_finite(previous_success%temperature)).and.ieee_is_finite(previous_success%node_q)
  dry_branch=0;air_branch=0
  if(usable)then
   seed(:4)=previous_success%temperature;seed(5)=1000*previous_success%node_q
   if(r%lai==0)seed(:2)=previous_success%temperature(4)
   if(r%canopy_phase_active)seed(1)=r%canopy_temperature_c
   if(r%ground_phase_active)seed(3)=r%ground_temperature_c
   if(r%dew_model==1.and.r%lai>0)then
    dry_branch=previous_success%dry_condensation_branch
    if(dry_branch/=1.and.dry_branch/=2)usable=.false.
    if(dry_branch==2)then
     if(.not.allocated(r%air_phase_parameters))usable=.false.
     ! Keep the actual native mixed-phase enthalpy atT=0, not a phase guess
     ! inferred from its temperature. The existing trial owns all decoding.
     seed(2)=previous_success%dry_condensate_specific_j_kg/B2_LIQUID_CP
    endif
   endif
   if(r%air_condensate_export)then
    air_branch=1
    if(previous_success%condensate_air_mm>0)then
     air_branch=2
     if(.not.allocated(r%air_phase_parameters))usable=.false.
     seed(4)=previous_success%condensate_air_specific_j_kg/B2_LIQUID_CP
    endif
   endif
   usable=usable.and.all(ieee_is_finite(seed))
  endif
  if(usable)then
   call trial_b2_shared_surface(r,y,initial_guess=seed,dry_condensation_branch=dry_branch,air_condensation_branch=air_branch)
   if(y%produced)then
    y%previous_seed_attempted=.true.;y%previous_seed_accepted=.true.;return
   endif
   reason=y%solver_reason
   ! An inadmissible branch/guess never becomes an accepted result. Re-enter
   ! the original complete branch enumeration and every original certificate.
   call trial_b2_shared_surface(r,y)
   y%previous_seed_attempted=.true.;y%previous_seed_fallback_reason=reason
  else
   call trial_b2_shared_surface(r,y)
  endif
 end subroutine
 pure elemental real(real64) function liquid_h(t) result(h)
  real(real64),intent(in)::t
  h=B2_LIQUID_CP*t
 end function
 pure elemental real(real64) function vapor_h(t) result(h)
  real(real64),intent(in)::t
  h=B2_LATENT_REF+B2_VAPOR_CP*t
 end function
 pure real(real64) function vapor_transfer(e,ts,tn) result(v)
  real(real64),intent(in)::e,ts,tn
  if(e>=0)then
   v=e*vapor_h(ts)
  else
   v=e*vapor_h(tn)
  endif
 end function
 real(real64) function qsat(r,t) result(q)
  type(b2_surface_request_t),intent(in)::r
  real(real64),intent(in)::t
  integer::status
  call b2_saturation_specific_humidity(r%saturation_model,t,r%pressure_pa,.false.,q,status)
  if(status/=B2_SAT_OK)q=-1
 end function
 real(real64) function ice_qsat(r,t)result(q)
  type(b2_surface_request_t),intent(in)::r
  real(real64),intent(in)::t
  integer::status
  call b2_saturation_specific_humidity(r%saturation_model,t,r%pressure_pa,.true.,q,status)
  if(status/=B2_SAT_OK)q=-1
 end function
 real(real64) function ground_qsat(r,t)result(q)
  type(b2_surface_request_t),intent(in)::r
  real(real64),intent(in)::t
  q=qsat(r,t)
  if(r%ground_phase_active.and.r%ground_ice.and.t<0)then
   q=ice_qsat(r,t)
  endif
 end function
 real(real64) function node_qsat(r,t)result(q)
  type(b2_surface_request_t),intent(in)::r
  real(real64),intent(in)::t
  ! Mode1 isolates the empirical-fit change with the historical liquid node.
  ! Mode2 explicitly assumes PW31 equilibrium ice below its native 0C datum.
  q=qsat(r,t)
  if(r%saturation_model==B2_SAT_PW31.and.t<0)q=ice_qsat(r,t)
 end function
 subroutine radiation(r,t,f,rw,rd,rs,rn)
  type(b2_surface_request_t),intent(in)::r
  real(real64),intent(in)::t(3),f
  real(real64),intent(out)::rw,rd,rs,rn
  real(real64)::fs,fl,re,tr,a,down,up,sc,ss,su,b(3),bc,cw,cd,sl,lu
  fs=1-exp(-.4875d0*r%lai);fl=1-exp(-.5d0*r%lai)
  re=fs*.15d0;tr=1-fs;a=fs*.85d0
  down=tr*r%sw_down/(1-re*r%ground_albedo);up=r%ground_albedo*down
  sc=a*(r%sw_down+up);ss=(1-r%ground_albedo)*down;su=re*r%sw_down+tr*up
  b=sigma*(t+273.15d0)**4;bc=f*b(1)+(1-f)*b(2)
  re=fl*.02d0;tr=1-fl;a=fl*.98d0
  down=(tr*r%lw_down+re*r%ground_emissivity*b(3)+a*bc)/(1-re*(1-r%ground_emissivity))
  up=r%ground_emissivity*b(3)+(1-r%ground_emissivity)*down
  cw=a*(r%lw_down+up-2*b(1));cd=a*(r%lw_down+up-2*b(2))
  sl=r%ground_emissivity*(down-b(3));lu=re*r%lw_down+tr*up+a*bc
  rw=sc+cw;rd=sc+cd;rs=ss+sl;rn=r%sw_down-su+r%lw_down-lu
 end subroutine
 subroutine conditional_wet_temperature(r,x,f,soil,t,ok,rb,rf)
  type(b2_surface_request_t),intent(in)::r
  real(real64),intent(in)::x(5),f,rb,rf
  logical,intent(in)::soil
  real(real64),intent(out)::t
  logical,intent(out)::ok
  real(real64)::lo,hi,rl,rh,rm
  integer::i
  lo=-50;hi=65
  if(r%saturation_model/=B2_SAT_LEGACY)hi=min(hi,nearest(B2_MK_LIQUID_MAX_K,-1d0)-273.15d0)
  rl=balance(lo);rh=balance(hi);ok=rl*rh<=0
  if(.not.ok)return
  do i=1,48
   t=(lo+hi)/2;rm=balance(t)
   if(rm>0)then
    lo=t
   else
    hi=t
   endif
  enddo
 contains
  real(real64) function balance(v)result(bal)
   real(real64),intent(in)::v
   real(real64)::t3(3),rw,rd,rs,rn,resist,root_temperature
   integer::j
   t3=x(1:3)
   if(soil)then
    t3(3)=v;resist=rf
   else
    t3(2)=v;resist=rb+r%stomatal
   endif
   call radiation(r,t3,f,rw,rd,rs,rn)
   if(soil)then
    bal=rs-r%air_density*cp*(v-x(4))/rf-lv*r%air_density*(qsat(r,v)-x(5)/1000)/resist &
       -r%heat_conductance*(v-r%heat_intercept_c)
   else
    bal=rd-r%air_density*cp*(v-x(4))/rb-lv*r%air_density*(qsat(r,v)-x(5)/1000)/resist
   endif
   if(r%caloric_mode)then
    ! Counterfactual potential only: saturated transfer with local liquid donor.
    ! This flux is never added to the actual component energy ledger.
    if(soil)then
     bal=rs-r%air_density*cp*(v-x(4))/rf &
       -(vapor_h(v)-liquid_h(v))*r%air_density*(qsat(r,v)-x(5)/1000)/resist &
       -r%heat_conductance*(v-r%heat_intercept_c)
    else
     root_temperature=r%air_c
     if(allocated(r%root_configuration))then
      root_temperature=sum((r%root_configuration%root_cumulative_fraction(2:)- &
       r%root_configuration%root_cumulative_fraction(:size(r%root_configuration%root_cumulative_fraction)-1))* &
       r%root_donor_c(:r%root_configuration%rooted_nodes))
     else if(r%root_request%rooted_nodes>0)then
      root_temperature=0
      do j=1,r%root_request%rooted_nodes
       root_temperature=root_temperature+(r%root_request%cumulative_root_fraction(j+1)- &
        r%root_request%cumulative_root_fraction(j))*r%root_donor_c(j)
      enddo
     endif
     bal=rd-r%air_density*cp*(v-x(4))/rb &
       -(vapor_h(v)-liquid_h(root_temperature))*r%air_density*(qsat(r,v)-x(5)/1000)/resist
    endif
   endif
  end function
 end subroutine
 subroutine evaluate(r,coordinate,y,root_environment,topology,dry_branch,air_branch,transfer_geometry)
  type(b2_surface_request_t),intent(in)::r
  type(b2_root_environment_t),intent(in)::root_environment
  type(b2_transfer_geometry_t),optional,intent(in)::transfer_geometry
  real(real64),intent(in)::coordinate(5)
  real(real64)::x(5),ec0,ec,hc,chi,hv_unused,dry_gradient,air_hc,air_chi,c_air
  type(b2_surface_result_t),intent(out)::y
  type(b2_canopy_interval_result_t)::can
  type(boesten_evaporation_forcing_t)::bf
  type(boesten_evaporation_result_t)::br
  type(root_water_uptake_request_t)::rr
  type(root_water_uptake_flux_result_t)::root
  type(root_water_uptake_diagnostics_t)::diag
  integer,intent(in)::topology,dry_branch,air_branch
  real(real64)::ra,rb,rf,ew,ed,es,hw,hd,hs,rw,rd,rs,f,tswet,tdwet,ep,soilpot,ha,ea,dryle
  real(real64)::vw,vd,vs,va,uc,rc,rsrain,over,rootheat,fl,wetagg,dryagg,soilagg,canopy_precip,latent_correction
  logical::ok,bare
  integer::root_status,saturation_status,j
  real(real64)::saturation_check
  y=b2_surface_result_t();y%status=B2_ENERGY_DOMAIN
  x=coordinate;ec0=0;ec=0;hc=0;chi=0;dry_gradient=0;air_hc=0;air_chi=0;c_air=0
  if(air_branch==2)then
   call decode_b2_condensate_coordinate(r%air_phase_parameters,coordinate(4),x(4),air_chi,air_hc,root_status)
   if(root_status/=0)return
   x(5)=1000*node_qsat(r,x(4))
   if(x(5)<0)return
  endif
  if(r%dew_model==1.and.dry_branch==2)then
   call decode_b2_condensate_coordinate(r%air_phase_parameters,coordinate(2),x(2),chi,hc,root_status)
   if(root_status/=0)return
  endif
  bare=r%lai==0;ra=r%ra;rb=r%rb;rf=r%rf
  ! All graph temperatures use the SAME selected liquid/ice family. Invalid
  ! published-domain evaluations are refused, never extrapolated or clipped.
  do j=1,4
   if(j==2)cycle
   call b2_saturation_specific_humidity(r%saturation_model,x(j),r%pressure_pa,.false., &
    saturation_check,saturation_status)
   if(saturation_status/=B2_SAT_OK)return
  enddo
  if(r%dynamic_transfer)then
   call trial_b2_atmospheric_transfer(r%transfer_parameters,r%air_c,r%air_q,x(4),x(5)/1000,y%transfer,transfer_geometry)
   if(y%transfer%status/=B2_TRANSFER_OK)return
   ra=y%transfer%ra;rb=y%transfer%rb;rf=y%transfer%rf
  endif
  ew=0;ep=0;ed=0;tdwet=x(4)
  can=b2_canopy_interval_result_t()
  canopy_precip=r%cover*r%rain_mm
  if(r%canopy_phase_active)canopy_precip=r%canopy_phase_precip_mm
  if(.not.bare)then
   ew=r%air_density*(qsat(r,x(1))-x(5)/1000)/rb
   if(r%canopy_phase_active.and.r%canopy_ice.and.x(1)<0) &
    ew=r%air_density*(ice_qsat(r,x(1))-x(5)/1000)/rb
   if(r%dew_model==1)then
    call b2_saturation_specific_humidity(r%saturation_model,x(2),r%pressure_pa,x(2)<0,saturation_check,saturation_status)
    if(saturation_status/=B2_SAT_OK)return
    dry_gradient=r%air_density*(saturation_check-x(5)/1000)/rb
    if(dry_branch==2)ec0=min(0d0,dry_gradient)
    call trial_b2_canopy_signed_interval(r%storage_mm,canopy_precip,ew*r%seconds,ec0*r%seconds, &
     r%canopy_capacity_mm,can)
   else
    call trial_b2_canopy_interval(r%storage_mm,canopy_precip,ew*r%seconds,r%canopy_capacity_mm,can)
   endif
   if(can%status/=B2_CANOPY_OK)return
   ! Counterfactual smooth continuations are diagnostic ONLY; trial never
   ! emits a produced physical result for a nonzero topology argument.
   if(topology==1.and.ew<0)then
    call trial_b2_canopy_signed_interval(r%storage_mm,canopy_precip,ew*r%seconds,0d0,r%canopy_capacity_mm,can)
    if(can%status/=B2_CANOPY_OK)return
   elseif(topology==2.and.ew>=0)then
    can%mean_wet_fraction=1
    can%evaporation_mm=ew*r%seconds;can%dew_mm=0
    can%storage_end_mm=r%storage_mm+canopy_precip-can%evaporation_mm
    can%overflow_mm=0
   endif
  endif
  f=can%mean_wet_fraction;ec=(1-f)*ec0
  y%dry_potential_vapor_mm=dry_gradient*r%seconds
  y%dry_condensation_mm=can%dry_condensation_mm
  y%dry_condensate_liquid_mm=can%dry_condensation_mm*(1-chi)
  y%dry_condensate_ice_mm=can%dry_condensation_mm*chi
  y%dry_condensate_specific_j_kg=hc;y%dry_condensation_branch=dry_branch
  if(chi==1)y%dry_phase_class=1
  if(chi>0.and.chi<1)y%dry_phase_class=2
  call radiation(r,x(1:3),f,rw,rd,rs,y%rn)
  rr=r%root_request;rr%potential_transpiration=0
  if(.not.bare)then
   call conditional_wet_temperature(r,x,f,.false.,tdwet,ok,rb,rf)
   if(.not.ok)return
   ep=max(0d0,r%air_density*(qsat(r,tdwet)-x(5)/1000)/(rb+r%stomatal))
   rr%potential_transpiration=(1-f)*ep*8640d0
   if(allocated(r%root_configuration))then
    if(r%prepare_root_environment)then
     call evaluate_b2_vegetation_roots(r%root_configuration,r%hydraulic,r%root_donor_c, &
      rr%potential_transpiration,root,root_status,diagnostics=y%root_diagnostics,environment=root_environment)
    else
     call evaluate_b2_vegetation_roots(r%root_configuration,r%hydraulic,r%root_donor_c, &
      rr%potential_transpiration,root,root_status,diagnostics=y%root_diagnostics)
    endif
    if(root_status/=B2_ROOT_OK)return
   else
    call evaluate_macro_feddes_drought_uptake(r%root_parameters,r%hydraulic,rr,root,diag)
    if(diag%status/=ROOT_UPTAKE_OK)return
   endif
   ed=root%actual_uptake_total/8640d0
  else
   allocate(root%root_extraction_sink(r%hydraulic%active_nodes));root%root_extraction_sink=0
  endif
  y%root_sink_cm_day=root%root_extraction_sink
  y%potential_transpiration_mm=rr%potential_transpiration*r%seconds/8640d0
  y%transpiration_mm=ed*r%seconds
  y%net_rain_mm=(1-r%cover)*r%rain_mm+can%overflow_mm
  if(r%ground_phase_active)then
   es=r%air_density*(ground_qsat(r,x(3))-x(5)/1000)/rf
   y%ground_potential_vapor_mm=es*r%seconds
   es=min(es,r%ground_vapor_capacity_mm/r%seconds)
   br%candidate_state=r%boesten_state
   if(r%ground_bare_soil)then
    ! Prescribed-temperature frozen soil: its native thermal/phase owner is
    ! external, so the saturated potential uses THAT same trial temperature.
    bf%potential_bare_soil_evaporation=max(0d0,y%ground_potential_vapor_mm/r%seconds)*8640d0
    bf%wetting_rate=y%net_rain_mm/r%seconds*8640d0
    call evaluate_boesten_evaporation_reduction(r%boesten_parameters,r%boesten_state,bf,r%seconds/86400d0,br)
    if(br%status/=BOESTEN_EVAP_AVAILABLE)return
    es=min(es,br%empirical_bare_soil_evaporation_demand/8640d0)
   endif
  else
   call conditional_wet_temperature(r,x,f,.true.,tswet,ok,rb,rf)
   if(.not.ok)return
   soilpot=max(0d0,r%air_density*(qsat(r,tswet)-x(5)/1000)/rf)
   bf%potential_bare_soil_evaporation=soilpot*8640d0
   bf%wetting_rate=y%net_rain_mm/r%seconds*8640d0
   call evaluate_boesten_evaporation_reduction(r%boesten_parameters,r%boesten_state,bf,r%seconds/86400d0,br)
   if(br%status/=BOESTEN_EVAP_AVAILABLE)return
   es=r%air_density*(qsat(r,x(3))-x(5)/1000)/rf
   y%ground_potential_vapor_mm=es*r%seconds
   ! Signed soil dew bypasses nonnegative empirical/hydraulic evaporation limits.
   es=min(es,br%empirical_bare_soil_evaporation_demand/8640d0,r%hydraulic_capacity_mm/r%seconds)
  endif
  hw=0;hd=0
  if(.not.bare)then
   hw=r%air_density*cp*(x(1)-x(4))/rb
   hd=r%air_density*cp*(x(2)-x(4))/rb
  endif
  hs=r%air_density*cp*(x(3)-x(4))/rf
  y%component_h_w_m2=[f*hw,(1-f)*hd,hs]
  y%component_rn_w_m2=[f*rw,(1-f)*rd,rs]
  ha=r%air_density*cp*(x(4)-r%air_c)/ra
  ea=r%air_density*(x(5)/1000-r%air_q)/ra
  if(air_branch==2)c_air=f*ew+ed+ec+es-ea
  y%reference_vapor_mm=ea*r%seconds;y%air_condensation_branch=air_branch
  if(air_chi==1)y%air_phase_class=1
  if(air_chi>0.and.air_chi<1)y%air_phase_class=2
  y%condensate_air_mm=c_air*r%seconds;y%condensate_air_w_m2=c_air*air_hc
  y%condensate_air_liquid_mm=y%condensate_air_mm*(1-air_chi)
  y%condensate_air_ice_mm=y%condensate_air_mm*air_chi;y%condensate_air_specific_j_kg=air_hc
  y%h=f*hw+(1-f)*hd+hs;y%le=lv*(f*ew+ed+es)
  y%component_le_w_m2=lv*[f*ew,ed,es]
  y%g=r%heat_conductance*(x(3)-r%heat_intercept_c)
  y%residual(1)=rw-hw-lv*ew
  if(1-f>1d-8)then
   dryle=lv*ed/(1-f);y%residual(2)=rd-hd-dryle
  else
   y%residual(2)=x(2)-tdwet
  endif
  y%residual(3)=rs-hs-lv*es-y%g
  y%residual(4)=y%h-ha;y%residual(5)=lv*(f*ew+ed+es-ea)
  y%energy_residual=y%rn-y%h-y%le-y%g
  y%temperature=x(1:4);y%node_q=x(5)/1000;y%mean_wet_fraction=f
  y%interception_mm=can%evaporation_mm;y%dew_mm=can%dew_mm;y%storage_end_mm=can%storage_end_mm
  y%soil_mm=es*r%seconds;y%boesten_candidate=br%candidate_state
  y%canopy_water_residual_mm=r%storage_mm+canopy_precip+can%dew_mm-can%evaporation_mm-can%overflow_mm-can%storage_end_mm
  y%canopy_potential_vapor_mm=ew*r%seconds;y%canopy_overflow_mm=can%overflow_mm
  y%canopy_water_temperature1_c=x(1)
  if(r%caloric_mode)then
   vw=vapor_transfer(f*ew,x(1),x(4));vd=vapor_transfer(ed,x(2),x(4));vs=vapor_transfer(es,x(3),x(4))
   if(r%dew_model==1)vd=vd+ec*vapor_h(x(4))
   va=vapor_transfer(ea,x(4),r%air_c)
   rootheat=sum(root%root_extraction_sink*liquid_h(r%root_donor_c))/8640d0
   rc=r%cover*r%rain_mm*liquid_h(r%rain_temperature_c)/r%seconds
   over=can%overflow_mm*liquid_h(x(1))/r%seconds
   rsrain=(1-r%cover)*r%rain_mm*liquid_h(r%rain_temperature_c)/r%seconds+over
   uc=B2_LIQUID_CP*(can%storage_end_mm*x(1)-r%storage_mm*r%canopy_water_temperature0_c)/r%seconds
   ! An explicitly bound PW31 canopy pool owns its stock and rain/snow/overflow
   ! material enthalpy. Do not retain a second fictitious warm-liquid ledger.
   if(r%canopy_phase_active)then
    rc=0;over=0;uc=0
    rsrain=(1-r%cover)*r%rain_mm*liquid_h(r%rain_temperature_c)/r%seconds
   endif
   fl=r%top_liquid_slope_w_m2_k*x(3)+r%top_liquid_intercept_w_m2
   wetagg=f*(rw-hw)+rc-over-vw-uc
   dryagg=(1-f)*(rd-hd)+rootheat-vd+ec*hc
   soilagg=rs-hs-y%g+rsrain-fl-vs
   if(f>1d-8.or.r%storage_mm>0.or.r%rain_mm>0)then
    y%residual(1)=wetagg/max(f,1d-4)
   else
    y%residual(1)=rw-hw-vapor_transfer(ew,x(1),x(4))+ew*liquid_h(x(1))
   endif
   if(1-f>1d-8)y%residual(2)=dryagg/(1-f)
   y%residual(3)=soilagg
   y%residual(4)=f*hw+(1-f)*hd+hs+vw+vd+vs-ha-va-c_air*air_hc
   y%residual(5)=lv*(f*ew+ed+ec+es-ea-c_air)
   y%h=ha
   y%le=(vapor_h(x(1))-liquid_h(x(1)))*f*ew+(vapor_h(x(2))-liquid_h(x(2)))*ed &
    +(vapor_h(x(3))-liquid_h(x(3)))*es
   y%component_le_w_m2=[(vapor_h(x(1))-liquid_h(x(1)))*f*ew, &
    (vapor_h(x(2))-liquid_h(x(2)))*ed,(vapor_h(x(3))-liquid_h(x(3)))*es]
   if(r%dew_model==1)then
    y%component_le_w_m2(2)=y%component_le_w_m2(2)+(vapor_h(x(2))-hc)*ec
    y%le=y%le+(vapor_h(x(2))-hc)*ec
   endif
   y%energy_residual=y%rn-ha-va-y%g-fl+rootheat+rc+rsrain-over-uc-c_air*air_hc
   y%caloric_mode=.true.;y%canopy_water_storage_change_j_m2=uc*r%seconds
   y%vapor_surface_w_m2=[vw,vd,vs];y%vapor_air_w_m2=va;y%root_liquid_w_m2=rootheat
   y%rain_canopy_w_m2=rc;y%rain_soil_w_m2=rsrain;y%overflow_liquid_w_m2=over;y%top_liquid_w_m2=fl
   y%surface_sensible_w_m2=f*hw+(1-f)*hd+hs;y%atmospheric_vapor_mm=ea*r%seconds
  endif
  if(bare)then
   ! Inactive leaf temperatures are algebraic copies of the air node, with no
   ! leaf radiation, heat, vapor, rain interception or root-water demand.
   y%residual(1)=x(1)-x(4);y%residual(2)=x(2)-x(4)
   y%canopy_water_temperature1_c=0
  endif
  y%ground_nonadvective_w_m2=rs-hs
  y%ground_unclosed_w_m2=y%residual(3)
  y%canopy_nonadvective_w_m2=f*(rw-hw)
  y%canopy_unclosed_w_m2=f*(rw-hw)-y%vapor_surface_w_m2(1)
  y%ground_phase_active=r%ground_phase_active;y%canopy_phase_active=r%canopy_phase_active
  if(r%canopy_phase_active)then
   y%residual(1)=x(1)-r%canopy_temperature_c
   if(r%canopy_ice.and.x(1)<0)then
    latent_correction=(liquid_h(x(1))-(-333580d0+2100d0*x(1)))*f*ew
    y%le=y%le+latent_correction;y%component_le_w_m2(1)=y%component_le_w_m2(1)+latent_correction
   endif
  endif
  if(r%ground_phase_active)then
   y%residual(3)=x(3)-r%ground_temperature_c
   if(r%caloric_mode.and.r%ground_ice.and.x(3)<0.and..not.r%ground_bare_soil)then
    ! Diagnostic latent heat of sublimation; actual vapor enthalpy in the air
    ! node and pool ledger is already vapor_h(Tdonor), never added twice.
    latent_correction=(liquid_h(x(3))-(-333580d0+2100d0*x(3)))*es
    y%le=y%le+latent_correction;y%component_le_w_m2(3)=y%component_le_w_m2(3)+latent_correction
   endif
  endif
  y%status=B2_ENERGY_OK
 end subroutine
 recursive subroutine trial_b2_shared_surface(r,y,reference_prescribed_newton,diagnostics_unit,frozen_transfer_jacobian,initial_guess,diagnostic_canopy_topology,dry_condensation_branch,air_condensation_branch,reduced_search_enabled,clear_regime_retry,dry_complementarity_retry,opposite_dry_branch_retry,saturated_regime_retry)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(out)::y
  ! Same physical equations with the former all-coordinate FD Newton route.
  ! Retained solely as an explicit numerical control, never a phase owner.
  logical,optional,intent(in)::reference_prescribed_newton
  integer,optional,intent(in)::diagnostics_unit
  logical,optional,intent(in)::frozen_transfer_jacobian,reduced_search_enabled
  ! Numerical routing control only. False retains the former direct reason9
  ! refusal after the ordinary clear/fog searches; no physical gate changes.
  logical,optional,intent(in)::clear_regime_retry,dry_complementarity_retry,opposite_dry_branch_retry,saturated_regime_retry
  real(real64),optional,intent(in)::initial_guess(5)
  integer,optional,intent(in)::diagnostic_canopy_topology,dry_condensation_branch,air_condensation_branch
  type(b2_surface_result_t)::base,plus,minus,candidate,retry
  type(b2_surface_request_t)::linearized_request
  type(root_water_uptake_request_t)::probe
  type(root_water_uptake_flux_result_t)::probe_flux
  type(root_water_uptake_diagnostics_t)::probe_diagnostic
  ! Trial-local immutable environment only. Oxygen does not depend on leaf
  ! potential demand, but actual native uptake does and is evaluated afresh.
  type(b2_root_environment_t)::root_environment
  type(b2_transfer_geometry_t),allocatable::transfer_geometry
  integer::transfer_geometry_status
  real(real64)::x(5),xp(5),xm(5),a(5,6),delta(5),norm,scale,pivot,factor,tmp(6)
  integer::it,j,k,m,back,root_status,nroot,one_sided,topology,dry_branch,branch_status,air_branch
  real(real64)::branch_seed(5),branch_hc,branch_hv,branch_chi
  logical::candidate_range,allow_reduced,enable_clear_retry,enable_dry_retry,enable_opposite_retry,enable_saturated_retry
  integer::regime_reason
  logical::bare,fixed(5),use_reference,use_frozen,in_hull,plus_same,minus_same,base_dew
  y=b2_surface_result_t()
  allow_reduced=.true.
  if(present(reduced_search_enabled))allow_reduced=reduced_search_enabled
  enable_clear_retry=.true.
  if(present(clear_regime_retry))enable_clear_retry=clear_regime_retry
  enable_dry_retry=.true.
  if(present(dry_complementarity_retry))enable_dry_retry=dry_complementarity_retry
  enable_opposite_retry=.true.
  if(present(opposite_dry_branch_retry))enable_opposite_retry=opposite_dry_branch_retry
  enable_saturated_retry=.true.
  if(present(saturated_regime_retry))enable_saturated_retry=saturated_regime_retry
  if(present(reference_prescribed_newton))then
   if(reference_prescribed_newton)then
    enable_clear_retry=.false.;enable_dry_retry=.false.;enable_opposite_retry=.false.;enable_saturated_retry=.false.
   endif
  endif
  if(present(frozen_transfer_jacobian))then
   if(frozen_transfer_jacobian)then
    enable_clear_retry=.false.;enable_dry_retry=.false.;enable_opposite_retry=.false.;enable_saturated_retry=.false.
   endif
  endif
  if(.not.r%experimental_enabled)return
  if(r%saturation_model<B2_SAT_LEGACY.or.r%saturation_model>B2_SAT_PW31)return
  air_branch=0
  if(present(air_condensation_branch))air_branch=air_condensation_branch
  if(r%air_condensate_export)then
   if(r%saturation_model/=B2_SAT_PW31.or..not.r%caloric_mode.or..not.allocated(r%air_phase_parameters))return
   if(air_branch==0)then
    call trial_b2_shared_surface(r,retry,diagnostics_unit=diagnostics_unit,air_condensation_branch=1,initial_guess=initial_guess,reduced_search_enabled=allow_reduced)
    if(retry%produced)then
     y=retry;return
    endif
    branch_seed=retry%solver_last_x
    if(retry%solver_iterations>0)then
     branch_seed(2)=retry%solver_last_temperature(2)
     branch_chi=merge(1d0,0d0,retry%solver_last_temperature(4)<0)
     call observe_b2_condensate_enthalpy(r%air_phase_parameters,retry%solver_last_temperature(4), &
      branch_chi,branch_hc,branch_hv,branch_status)
    else
     branch_seed=r%air_c;branch_seed(5)=1000*r%air_q
     branch_chi=merge(1d0,0d0,r%air_c<0)
     call observe_b2_condensate_enthalpy(r%air_phase_parameters,r%air_c,branch_chi,branch_hc,branch_hv,branch_status)
    endif
    if(branch_status/=0)return
    branch_seed(4)=branch_hc/B2_LIQUID_CP
    call trial_b2_shared_surface(r,y,diagnostics_unit=diagnostics_unit,initial_guess=branch_seed,air_condensation_branch=2,reduced_search_enabled=allow_reduced)
    ! A small-energy but wrong dry sign (7), or active fog C<=0 (9), is
    ! inadmissible. Neither proves
    ! the clear graph has no root: the ordinary clear Newton search may have
    ! stopped on another branch before its reduced safeguard was reached.
    ! Search that SAME clear graph; only its original complete native trial
    ! may return produced. No C clipping, saturation or budget relaxation.
    if(.not.y%produced.and.((y%solver_reason==9.and.enable_clear_retry).or. &
     (y%solver_reason==7.and.enable_dry_retry)).and.allow_reduced.and. &
     r%ground_phase_active.and.(r%canopy_phase_active.or.r%lai==0))then
     regime_reason=y%solver_reason
     do j=1,2
      if(j==2.and.(r%dew_model/=1.or.r%lai==0))exit
      call reduced_saturated_air_trial(r,j,y%solver_last_temperature,retry,diagnostics_unit,clear_air=.true.)
      if(present(diagnostics_unit))write(diagnostics_unit,*)'CLEAR_REGIME_RETRY_RESULT',j, &
       retry%produced,retry%status,retry%solver_reason,retry%temperature,retry%condensate_air_mm,retry%residual
      if(retry%produced)then
       y=retry;y%solver_attempt=5
       if(regime_reason==7)y%solver_attempt=6
       return
      endif
     enddo
     ! All original searches have failed. A warm dry2 point with positive
     ! gradient has ec0=0. Use its decoded point only as a numerical seed;
     ! full dry1 root uptake/transpiration equations are recomputed. Equation
     ! equivalence holds only for the zero-uptake component fixture.
     ! Never accept the inadmissible dry2 branch itself.
     if(enable_opposite_retry.and.retry%solver_reason==7.and.retry%dry_condensation_branch==2.and. &
      retry%air_condensation_branch==1.and.retry%temperature(2)>0.and.retry%dry_potential_vapor_mm>0.and. &
      retry%mean_wet_fraction<1.and.retry%dry_condensate_liquid_mm==0.and.retry%dry_condensate_ice_mm==0)then
      branch_seed=retry%solver_last_x;branch_seed(2)=retry%temperature(2)
      call trial_b2_shared_surface(r,candidate,initial_guess=branch_seed,dry_condensation_branch=1, &
       air_condensation_branch=1,reduced_search_enabled=.false.,opposite_dry_branch_retry=.false.)
      if(present(diagnostics_unit))write(diagnostics_unit,*)'CLEAR_OPPOSITE_DRY_RECERTIFICATION', &
       candidate%produced,candidate%status,candidate%solver_reason,candidate%temperature,candidate%node_q, &
       candidate%dry_potential_vapor_mm,candidate%condensate_air_mm,candidate%residual
      if(candidate%produced)then
       y=candidate;y%solver_attempt=7;y%reduced_probe_evaluations=y%reduced_probe_evaluations+retry%reduced_probe_evaluations
       return
      endif
     endif
     ! Direct post-convergence sign refusal can bypass failed()'s reduced
     ! saturated search. Only after every former route has failed, enumerate
     ! the SAME saturated native graphs exactly as the read-only diagnostic.
     if(enable_saturated_retry)then
      do j=1,2
       if(j==2.and.(r%dew_model/=1.or.r%lai==0))exit
       call reduced_saturated_air_trial(r,j,y%solver_last_temperature,candidate,diagnostics_unit)
       if(present(diagnostics_unit))write(diagnostics_unit,*)'SATURATED_REGIME_RETRY_RESULT',j, &
        candidate%produced,candidate%status,candidate%solver_reason,candidate%temperature,candidate%condensate_air_mm,candidate%residual
       if(candidate%produced)then
        y=candidate;y%solver_attempt=8
        return
       endif
      enddo
     endif
    endif
    return
   endif
  elseif(air_branch/=0)then
   return
  endif
  if(air_branch<0.or.air_branch>2)return
  if(r%dew_model<0.or.r%dew_model>1)return
  if(present(diagnostic_canopy_topology))then
   if((r%dew_model==1.or.r%air_condensate_export).and.diagnostic_canopy_topology/=0)return
  endif
  dry_branch=0
  if(present(dry_condensation_branch))dry_branch=dry_condensation_branch
  if(r%dew_model==1.and.r%lai>0)then
   if(.not.r%caloric_mode.or..not.r%canopy_phase_active.or..not.allocated(r%air_phase_parameters))return
   if(dry_branch==0)then
    call trial_b2_shared_surface(r,retry,diagnostics_unit=diagnostics_unit,dry_condensation_branch=1,air_condensation_branch=air_branch,initial_guess=initial_guess,reduced_search_enabled=allow_reduced)
    if(retry%produced)then
     y=retry;return
    endif
    branch_seed=retry%solver_last_x
    if(retry%solver_iterations==0.and.retry%solver_reason/=7)then
     branch_seed=r%air_c;branch_seed(5)=1000*r%air_q
    endif
    branch_chi=merge(1d0,0d0,branch_seed(2)<0)
    call observe_b2_condensate_enthalpy(r%air_phase_parameters,branch_seed(2),branch_chi,branch_hc,branch_hv,branch_status)
    if(branch_status/=0)return
    branch_seed(2)=branch_hc/B2_LIQUID_CP
    call trial_b2_shared_surface(r,y,diagnostics_unit=diagnostics_unit,initial_guess=branch_seed,dry_condensation_branch=2,air_condensation_branch=air_branch,reduced_search_enabled=allow_reduced)
    return
   endif
  endif

  y%status=B2_ENERGY_DOMAIN
  if((r%frost.or.r%snow.or.r%ponding).and..not.r%ground_phase_active)return
  y%status=B2_ENERGY_INPUT
  if(.not.all(ieee_is_finite([r%seconds,r%air_c,r%pressure_pa,r%air_q,r%air_density,r%sw_down,r%lw_down, &
   r%cover,r%lai,r%canopy_capacity_mm,r%storage_mm,r%rain_mm,r%ra,r%rb,r%rf,r%stomatal, &
   r%heat_conductance,r%heat_intercept_c,r%hydraulic_capacity_mm])))return
  if(r%seconds<=0.or.r%pressure_pa<60000.or.r%pressure_pa>110000.or.r%air_q<0.or.r%air_q>.05d0)return
  if(r%air_c>50.or.r%air_density<=0.or.r%sw_down<0.or.r%lw_down<0)return
  if(r%air_c<0.and..not.(r%ground_phase_active.or.r%canopy_phase_active))return
  if(r%air_c< -50)return
  if(.not.all(ieee_is_finite([r%ground_albedo,r%ground_emissivity])))return
  if(r%ground_albedo<0.or.r%ground_albedo>1.or.r%ground_emissivity<=0.or.r%ground_emissivity>1)return
  if(.not.all(ieee_is_finite(r%phase_temperature_bounds_c)))return
  if(r%phase_temperature_bounds_c(1)<-50.or.r%phase_temperature_bounds_c(1)>=0.or. &
   r%phase_temperature_bounds_c(2)<=0.or.r%phase_temperature_bounds_c(2)>58)return
  if(r%ground_phase_active)then
   if(.not.r%caloric_mode)return
   if(.not.all(ieee_is_finite([r%ground_temperature_c,r%ground_vapor_capacity_mm])))return
   if(r%ground_temperature_c<r%phase_temperature_bounds_c(1).or. &
    r%ground_temperature_c>r%phase_temperature_bounds_c(2).or.r%ground_vapor_capacity_mm<0)return
   if(r%ground_ice.and.r%ground_temperature_c>0)return
   if(.not.r%ground_ice.and.r%ground_temperature_c<0)return
  endif
  if(r%ground_bare_soil.and..not.r%ground_phase_active)return
  if(r%canopy_phase_active)then
   if(.not.r%caloric_mode.or.r%lai<=0)return
   if(.not.all(ieee_is_finite([r%canopy_temperature_c,r%canopy_phase_precip_mm])))return
   if(r%canopy_temperature_c<r%phase_temperature_bounds_c(1).or. &
    r%canopy_temperature_c>r%phase_temperature_bounds_c(2).or.r%canopy_phase_precip_mm<0)return
   if(r%canopy_ice.and.r%canopy_temperature_c>0)return
   ! An empty canopy has no liquid/ice reservoir. Its massless wet-potential
   ! probe may be subzero; use liquid qsat until the native phase owner creates
   ! a real deposit and rebinds canopy_ice. Never label zero inventory as ice.
   if(.not.r%canopy_ice.and.r%canopy_temperature_c<0.and. &
    r%storage_mm+r%canopy_phase_precip_mm>0)return
  endif
  if(r%cover<0.or.r%cover>1.or.r%lai<0.or.r%stomatal<0)return
  if(min(r%storage_mm,r%canopy_capacity_mm,r%rain_mm)<0)return
  bare=r%lai==0
  if(bare.and.(r%cover/=0.or.r%canopy_capacity_mm/=0.or.r%storage_mm/=0))return
  if(.not.r%dynamic_transfer.and.min(r%ra,r%rb,r%rf)<=0)return
  if(r%dynamic_transfer)then
   if(r%transfer_parameters%canopy_active.eqv.bare)return
   if(r%transfer_parameters%lai/=r%lai)return
  endif
  if(r%heat_conductance<0.or.r%hydraulic_capacity_mm<0)return
  if(r%caloric_mode)then
   if(.not.r%caloric_inputs_available.or..not.allocated(r%root_donor_c))return
   if(size(r%root_donor_c)/=r%hydraulic%active_nodes)return
   if(any(.not.ieee_is_finite(r%root_donor_c)))return
   if(any(r%root_donor_c<0).and..not.(r%ground_phase_active.or.r%canopy_phase_active))return
   if(any(r%root_donor_c< -50))return
   if(.not.all(ieee_is_finite([r%canopy_water_temperature0_c,r%rain_temperature_c, &
    r%top_liquid_slope_w_m2_k,r%top_liquid_intercept_w_m2])))return
   if(r%rain_temperature_c<0.and..not.(r%ground_phase_active.or.r%canopy_phase_active))return
   if(r%rain_temperature_c< -50)return
   ! An exactly absent canopy has no material inventory at this temperature.
   ! Its caller-owned massless hint may be subzero without a phase owner.
   if(r%canopy_water_temperature0_c<0.and..not.r%canopy_phase_active.and..not.bare)return
  endif
  if(.not.allocated(r%hydraulic%pressure_head).or..not.allocated(r%hydraulic%water_content))return
  if(any(.not.ieee_is_finite(r%hydraulic%pressure_head)).or.any(.not.ieee_is_finite(r%hydraulic%water_content)))return
  ! Validate the root CDF even if a completely wet canopy has zero dry demand.
  if(.not.bare)then
   probe=r%root_request;probe%potential_transpiration=1d-6
   if(allocated(r%root_configuration))then
    if(.not.allocated(r%root_donor_c))return
    nroot=r%root_configuration%rooted_nodes
    if(nroot<=0.or.nroot>r%hydraulic%active_nodes)return
    if(.not.allocated(r%root_configuration%root_cumulative_fraction))return
    if(size(r%root_configuration%root_cumulative_fraction)/=nroot+1)return
    if(any(.not.ieee_is_finite(r%root_configuration%root_cumulative_fraction)))return
    if(abs(r%root_configuration%root_cumulative_fraction(1))>1d-12.or. &
       abs(r%root_configuration%root_cumulative_fraction(nroot+1)-1)>1d-12)return
    if(any(r%root_configuration%root_cumulative_fraction(2:)< &
       r%root_configuration%root_cumulative_fraction(:nroot)))return
    if(r%prepare_root_environment)then
     call prepare_b2_root_environment(r%root_configuration,r%hydraulic,r%root_donor_c,root_environment,root_status)
     if(root_status/=B2_ROOT_OK)return
     call evaluate_b2_vegetation_roots(r%root_configuration,r%hydraulic,r%root_donor_c, &
      probe%potential_transpiration,probe_flux,root_status,environment=root_environment)
    else
     call evaluate_b2_vegetation_roots(r%root_configuration,r%hydraulic,r%root_donor_c, &
      probe%potential_transpiration,probe_flux,root_status)
    endif
    if(root_status/=B2_ROOT_OK)return
   else
    call evaluate_macro_feddes_drought_uptake(r%root_parameters,r%hydraulic,probe,probe_flux,probe_diagnostic)
    if(probe_diagnostic%status/=ROOT_UPTAKE_OK)return
   endif
  endif
  if(r%prepare_transfer_geometry.and.r%dynamic_transfer)then
   allocate(transfer_geometry)
   call prepare_b2_transfer_geometry(r%transfer_parameters,transfer_geometry,transfer_geometry_status)
   if(transfer_geometry_status/=B2_TRANSFER_OK)deallocate(transfer_geometry)
  endif
  x=[r%air_c,r%air_c,r%heat_intercept_c,r%air_c,r%air_q*1000]
  if(present(initial_guess))then
   if(any(.not.ieee_is_finite(initial_guess)))return
   candidate_range=.true.
   do j=1,4
    if(j==2.and.r%dew_model==1.and.dry_branch==2)cycle
    if(j==4.and.air_branch==2)cycle
    if(initial_guess(j)<=-50.or.initial_guess(j)>=65)candidate_range=.false.
   enddo
   if(.not.candidate_range.or.initial_guess(5)<=0.or.initial_guess(5)>=50)return
   x=initial_guess
  endif
  if(r%ground_phase_active)x(3)=r%ground_temperature_c
  if(r%canopy_phase_active)x(1)=r%canopy_temperature_c
  topology=0
  if(present(diagnostic_canopy_topology))topology=diagnostic_canopy_topology
  if(topology<0.or.topology>2)return
  use_reference=.false.
  if(present(reference_prescribed_newton))use_reference=reference_prescribed_newton
  use_frozen=.false.
  if(present(frozen_transfer_jacobian))use_frozen=frozen_transfer_jacobian
  use_frozen=use_frozen.and.r%dynamic_transfer
  fixed=.false.
  one_sided=0
  if(.not.use_reference)then
   fixed(1)=r%canopy_phase_active;fixed(3)=r%ground_phase_active
  endif
  if(air_branch==2)fixed(5)=.true.
  call project_fixed(x)
  do it=1,60
   call evaluate(r,x,base,root_environment,topology,dry_branch,air_branch,transfer_geometry)
   if(base%status==B2_ENERGY_OK)then
    if(r%dew_model==1.and.dry_branch==2)then
     if(base%temperature(2)<=-50.or.base%temperature(2)>=65)base%status=B2_ENERGY_DOMAIN
    endif
    if(air_branch==2)then
     if(base%temperature(4)<=-50.or.base%temperature(4)>=65)base%status=B2_ENERGY_DOMAIN
    endif
   endif
   if(base%status/=B2_ENERGY_OK)then
    y=base;call failed(1);return
   endif
   norm=maxval(abs(base%residual))
   if(present(diagnostics_unit))then
    write(diagnostics_unit,*)'SURFACE_NEWTON_AIR_COORDINATE',air_branch,base%temperature(4),base%condensate_air_mm
    write(diagnostics_unit,*)'SURFACE_NEWTON_DRY_COORDINATE',dry_branch,base%temperature(2),base%dry_condensate_specific_j_kg
    write(diagnostics_unit,*)'SURFACE_NEWTON_X',it,x
    write(diagnostics_unit,*)'SURFACE_NEWTON_RESIDUAL',it,base%residual
    write(diagnostics_unit,*)'SURFACE_NEWTON_FLUX',it,base%mean_wet_fraction,base%interception_mm, &
     base%dew_mm,base%soil_mm,base%transpiration_mm,base%transfer%ra,base%transfer%rb,base%transfer%rf
   endif
   if(norm<1d-5)then
    if(r%dew_model==1.and.r%lai>0)then
     if((dry_branch==1.and.base%dry_potential_vapor_mm<0.and.base%mean_wet_fraction<1).or. &
      (dry_branch==2.and.(base%dry_potential_vapor_mm>=0.or.base%mean_wet_fraction==1)))then
      y=base;y%status=B2_ENERGY_SOLVE;y%solver_reason=7;y%solver_last_x=x
      y%solver_last_residual=base%residual;y%solver_last_temperature=base%temperature;y%solver_iterations=it
      return
     endif
    endif
    if(topology/=0)then
     y=base;y%status=B2_ENERGY_SOLVE;y%produced=.false.
     y%solver_reason=6;y%solver_last_x=x;y%solver_last_residual=base%residual
     if(present(diagnostics_unit))write(diagnostics_unit,*)'SURFACE_TOPOLOGY_ROOT',topology,x, &
      base%canopy_potential_vapor_mm,base%mean_wet_fraction,base%residual
     return
    endif
    if(minval(base%temperature)<0.and..not.(r%ground_phase_active.or.r%canopy_phase_active))then
     y%status=B2_ENERGY_DOMAIN;return
    endif
    ! No canopy ice inventory is owned here. A cold dry massless leaf can be
    ! evaluated, but a subzero intercepted/deposited liquid store is refused.
    if(x(1)<0.and..not.r%canopy_phase_active.and. &
     (base%storage_end_mm>0.or.base%dew_mm>0.or.r%storage_mm>0.or.r%cover*r%rain_mm>0))then
     y%status=B2_ENERGY_DOMAIN;return
    endif
    ! No fog/supersaturated-air reservoir is represented in this closure.
    if(air_branch/=2.and.x(5)/1000>node_qsat(r,base%temperature(4))+1d-8)then
     y=base;y%status=B2_ENERGY_DOMAIN;y%solver_reason=8;y%solver_iterations=it
     y%solver_last_x=x;y%solver_last_residual=base%residual;y%solver_last_temperature=base%temperature
     ! A raw-small but supersaturated clear candidate is not an admitted root.
     ! Search the same clear graph before enumerating the fog regime. The
     ! original saturation check remains authoritative for every candidate.
     if(air_branch==1.and.allow_reduced)call failed(8)
     return
    endif
    if(air_branch==2)then
     if(base%condensate_air_mm<=0)then
      y=base;y%status=B2_ENERGY_SOLVE;y%solver_reason=9;y%solver_iterations=it
      y%solver_last_x=x;y%solver_last_residual=base%residual;y%solver_last_temperature=base%temperature
      return
     endif
     call trial_b2_air_condensate_export(r%air_phase_parameters,base%condensate_air_mm,base%temperature(4), &
      base%condensate_air_mm*(base%condensate_air_specific_j_kg-vapor_h(base%temperature(4))),base%air_condensate)
     if(.not.base%air_condensate%produced)then
      y=base;y%status=B2_ENERGY_DOMAIN;call failed(10);return
     endif
     branch_hc=base%condensate_air_w_m2-base%air_condensate%export_j_m2/r%seconds
     base%residual(4)=base%residual(4)+branch_hc;base%energy_residual=base%energy_residual+branch_hc
     base%condensate_air_w_m2=base%air_condensate%export_j_m2/r%seconds
     base%condensate_air_liquid_mm=base%air_condensate%liquid_mm
     base%condensate_air_ice_mm=base%air_condensate%ice_mm
     base%condensate_air_specific_j_kg=base%air_condensate%export_j_m2/base%condensate_air_mm
     if(maxval(abs(base%residual))>=1d-5)then
      y=base;y%status=B2_ENERGY_SOLVE;call failed(11);return
     endif
    endif
    y=base;y%iterations=it;y%produced=.true.;y%solver_one_sided_columns=one_sided
    if(use_frozen)y%solver_attempt=2
    return
   endif
   if(use_frozen)then
    ! Quasi-Newton preconditioner only: freeze CURRENT native transfer values
    ! for the Jacobian. Every base/candidate and convergence test still uses
    ! the original dynamic physical request and unchanged residual tolerance.
    linearized_request=r;linearized_request%dynamic_transfer=.false.
    linearized_request%ra=base%transfer%ra;linearized_request%rb=base%transfer%rb
    linearized_request%rf=base%transfer%rf
   endif
   do j=1,5
    ! A prescribed phase temperature is not a degree of freedom. Its exact
    ! constraint row fixes delta(j)=0; the other rows need no derivative in
    ! that direction. This also avoids sampling another saturation branch
    ! across a prescribed 0 C plateau merely to construct a Jacobian column.
    if(fixed(j))then
     a(:,j)=0;a(j,j)=1;cycle
    endif
    xp=x;xm=x;xp(j)=xp(j)+1d-4;xm(j)=xm(j)-1d-4
    call project_fixed(xp);call project_fixed(xm)
    if(use_frozen)then
     call evaluate(linearized_request,xp,plus,root_environment,topology,dry_branch,air_branch,transfer_geometry)
     call evaluate(linearized_request,xm,minus,root_environment,topology,dry_branch,air_branch,transfer_geometry)
    else
     call evaluate(r,xp,plus,root_environment,topology,dry_branch,air_branch,transfer_geometry);call evaluate(r,xm,minus,root_environment,topology,dry_branch,air_branch,transfer_geometry)
    endif
    base_dew=base%dew_mm>0
    plus_same=.false.;minus_same=.false.
    if(plus%status==0)plus_same=(plus%dew_mm>0).eqv.base_dew
    if(minus%status==0)minus_same=(minus%dew_mm>0).eqv.base_dew
    if(use_reference.or.topology/=0.or.r%dew_model==1)then
     plus_same=plus%status==0.and.minus%status==0;minus_same=plus_same
    endif
    if(r%dew_model==1.and.dry_branch==2.and..not.use_reference)then
     plus_same=.false.;minus_same=.false.
     if(plus%status==0)plus_same=plus%dry_phase_class==base%dry_phase_class
     if(minus%status==0)minus_same=minus%dry_phase_class==base%dry_phase_class
    endif
    if(air_branch==2.and..not.use_reference)then
     if(plus%status==0)plus_same=plus_same.and.plus%air_phase_class==base%air_phase_class
     if(minus%status==0)minus_same=minus_same.and.minus%air_phase_class==base%air_phase_class
    endif
    if(.not.plus_same.and..not.minus_same)then
     y%status=B2_ENERGY_SOLVE;call failed(2);return
    endif
    if(present(diagnostics_unit))write(diagnostics_unit,*)'SURFACE_NEWTON_ROOT_FD',it,j, &
     plus%potential_transpiration_mm,minus%potential_transpiration_mm, &
     plus%transpiration_mm,minus%transpiration_mm,plus%mean_wet_fraction,minus%mean_wet_fraction
    if(plus_same.and.minus_same)then
     a(:,j)=(plus%residual-minus%residual)/2d-4
    elseif(plus_same)then
     a(:,j)=(plus%residual-base%residual)/1d-4;one_sided=one_sided+1
     if(present(diagnostics_unit))write(diagnostics_unit,*)'SURFACE_NEWTON_ONE_SIDED',it,j,1
    else
     a(:,j)=(base%residual-minus%residual)/1d-4;one_sided=one_sided+1
     if(present(diagnostics_unit))write(diagnostics_unit,*)'SURFACE_NEWTON_ONE_SIDED',it,j,-1
    endif
   enddo
   a(:,6)=-base%residual
   ! Invertible numerical row operation removes the common vapor reference
   ! enthalpy from the node-energy row. Physical outputs/residuals stay intact.
   if(use_frozen.and.r%caloric_mode)a(4,:)=a(4,:)-B2_LATENT_REF/lv*a(5,:)
   if(present(diagnostics_unit))then
    do k=1,5
     write(diagnostics_unit,*)'SURFACE_NEWTON_JACOBIAN_ROW',it,k,a(k,:)
    enddo
   endif
   do k=1,5
    m=k-1+maxloc(abs(a(k:5,k)),dim=1);tmp=a(k,:);a(k,:)=a(m,:);a(m,:)=tmp
    pivot=a(k,k)
    if(abs(pivot)<1d-12)then
     y%status=B2_ENERGY_SOLVE;call failed(3);return
    endif
    a(k,k:6)=a(k,k:6)/pivot
    do j=k+1,5
     factor=a(j,k);a(j,k:6)=a(j,k:6)-factor*a(k,k:6)
    enddo
   enddo
   do k=5,1,-1
    delta(k)=a(k,6)-sum(a(k,k+1:5)*delta(k+1:5))
   enddo
   where(fixed)delta=0
   if(present(diagnostics_unit))write(diagnostics_unit,*)'SURFACE_NEWTON_STEP',it,delta
   scale=1
   do back=1,20
    xp=x+scale*delta
    call project_fixed(xp)
    in_hull=.true.
    ! At simultaneous moist-mass/enthalpy closure the air node is a positive
    ! weighted mean of atmospheric and CANDIDATE surface temperatures. This
    ! is diagnostic only: an intermediate mass residual need not satisfy it.
    if(use_frozen)in_hull=xp(4)>=min(r%air_c,minval(xp(1:3))).and. &
     xp(4)<=max(r%air_c,maxval(xp(1:3)))
    if(present(diagnostics_unit))then
     if(back<=2.or.back==20)write(diagnostics_unit,*)'SURFACE_NEWTON_LINE_X',it,back,in_hull,xp
    endif
    candidate_range=.true.
    do j=1,4
     if(j==2.and.r%dew_model==1.and.dry_branch==2)cycle
     if(j==4.and.air_branch==2)cycle
     if(xp(j)<=-50.or.xp(j)>=65)candidate_range=.false.
    enddo
    if(candidate_range.and.xp(5)>0.and.xp(5)<50)then
     call evaluate(r,xp,candidate,root_environment,topology,dry_branch,air_branch,transfer_geometry)
     if(candidate%status==B2_ENERGY_OK)then
      if(r%dew_model==1.and.dry_branch==2)then
       if(candidate%temperature(2)<=-50.or.candidate%temperature(2)>=65)candidate%status=B2_ENERGY_DOMAIN
      endif
      if(air_branch==2)then
       if(candidate%temperature(4)<=-50.or.candidate%temperature(4)>=65)candidate%status=B2_ENERGY_DOMAIN
      endif
     endif
     if(present(diagnostics_unit))then
      if(back<=2.or.back==20)write(diagnostics_unit,*)'SURFACE_NEWTON_LINE_RESIDUAL',it,back, &
       candidate%status,candidate%residual
      if(back<=2.or.back==20)write(diagnostics_unit,*)'SURFACE_NEWTON_LINE_ROOT',it,back, &
       candidate%potential_transpiration_mm,candidate%transpiration_mm,candidate%mean_wet_fraction
     endif
     if(candidate%status==0)then
      if(maxval(abs(candidate%residual))<norm)exit
     endif
    endif
    scale=scale/2
   enddo
   if(back>20)then
    y=b2_surface_result_t();y%status=B2_ENERGY_SOLVE;call failed(4);return
   endif
   x=xp
  enddo
  y=b2_surface_result_t();y%status=B2_ENERGY_SOLVE
  call failed(5)
 contains
  subroutine project_fixed(value)
   real(real64),intent(inout)::value(5)
   real(real64)::t,chi,hc
   integer::st
   if(fixed(1))value(1)=r%canopy_temperature_c
   if(fixed(3))value(3)=r%ground_temperature_c
   if(air_branch==2)then
    call decode_b2_condensate_coordinate(r%air_phase_parameters,value(4),t,chi,hc,st)
    if(st/=0)return
    value(5)=1000*node_qsat(r,t)
   endif
  end subroutine
  recursive subroutine failed(reason)
   integer,intent(in)::reason
   real(real64)::bounds(2),seed(5),fraction
   integer::side,seed_index
   y%solver_reason=reason;y%solver_iterations=it
   y%solver_one_sided_columns=one_sided
   if(use_frozen)y%solver_attempt=2
   y%solver_last_x=x;y%solver_last_residual=base%residual;y%solver_last_temperature=base%temperature
   if(reason==4)then
    y%solver_last_step=delta;y%solver_last_candidate=xp
   endif
   if(topology/=0)return
   if(r%dynamic_transfer.and..not.use_frozen.and..not.use_reference.and.reason/=1)then
    call trial_b2_shared_surface(r,retry,diagnostics_unit=diagnostics_unit, &
     frozen_transfer_jacobian=.true.,initial_guess=initial_guess,dry_condensation_branch=dry_branch,air_condensation_branch=air_branch,reduced_search_enabled=.false.)
    y=retry
    if(y%produced)return
   endif
   if(allow_reduced.and.(air_branch==1.or.air_branch==2).and..not.use_reference.and..not.use_frozen.and.reason/=1.and. &
    r%ground_phase_active.and.(r%canopy_phase_active.or.r%lai==0))then
    call reduced_saturated_air_trial(r,dry_branch,y%solver_last_temperature,retry,diagnostics_unit,clear_air=air_branch==1)
    if(retry%produced)then
     y=retry;y%solver_attempt=4;return
    endif
   endif
   if(r%dynamic_transfer.and..not.use_frozen.and..not.use_reference.and.reason/=1)then
    if(present(initial_guess))return
    ! A line-search cannot cross a merit barrier by making smaller steps.
    ! Restart only from bounded numerical guesses between actual atmospheric
    ! and prescribed donor temperatures. These are NOT material states. Every
    ! returned solution must pass the original full-dynamic residual/domain
    ! gates; no intermediate or frozen-conductance result is committed.
    bounds=r%air_c
    if(r%ground_phase_active)then
     bounds(1)=min(bounds(1),r%ground_temperature_c);bounds(2)=max(bounds(2),r%ground_temperature_c)
    endif
    if(r%canopy_phase_active)then
     bounds(1)=min(bounds(1),r%canopy_temperature_c);bounds(2)=max(bounds(2),r%canopy_temperature_c)
    endif
    do side=1,2
     if(bounds(side)==r%air_c)cycle
     do seed_index=1,4
      fraction=real(seed_index,real64)/4
      seed=r%air_c;seed(5)=r%air_q*1000
      seed(2)=r%air_c+fraction*(bounds(side)-r%air_c);seed(4)=seed(2)
      if(present(diagnostics_unit))write(diagnostics_unit,*)'SURFACE_NUMERICAL_SEED',side,seed_index,seed
      if(air_branch==2)then
       branch_chi=merge(1d0,0d0,seed(4)<0)
       call observe_b2_condensate_enthalpy(r%air_phase_parameters,seed(4),branch_chi,branch_hc,branch_hv,branch_status)
       if(branch_status/=0)cycle
       seed(4)=branch_hc/B2_LIQUID_CP
      endif
      if(r%dew_model==1.and.dry_branch==2)then
       branch_chi=merge(1d0,0d0,seed(2)<0)
       call observe_b2_condensate_enthalpy(r%air_phase_parameters,seed(2),branch_chi,branch_hc,branch_hv,branch_status)
       if(branch_status/=0)cycle
       seed(2)=branch_hc/B2_LIQUID_CP
      endif
      call trial_b2_shared_surface(r,retry,initial_guess=seed,dry_condensation_branch=dry_branch,air_condensation_branch=air_branch,reduced_search_enabled=.false.)
      if(retry%produced)then
       y=retry;y%solver_attempt=3;return
      endif
     enddo
    enddo
    y%solver_attempt=3
   endif
  end subroutine
 end subroutine
 ! Read-only native reduction of a phase-prescribed actual request. No
 ! approximate transport/root/energy equation and no accepted-state mutation.
 subroutine trace_b2_saturated_air_reduction(r,unit,reference_temperature)
  type(b2_surface_request_t),intent(in)::r
  integer,intent(in)::unit
  real(real64),intent(in)::reference_temperature(4)
  type(b2_surface_result_t)::root
  integer::branch
  if(.not.r%air_condensate_export.or.r%saturation_model/=B2_SAT_PW31)return
  if(.not.r%ground_phase_active)return
  if(.not.r%canopy_phase_active.and.r%lai/=0)return
  write(unit,'(a)')'SATURATED_NODE_REDUCTION_RESULT_FIELDS dry_branch produced status reason Twet_C Tdry_C '// &
   'Tskin_C Tnode_C raw_dry_potential_mm air_condensate_mm '// &
   'row1_C row2_W_m2_or_inactive_C row3_C row4_W_m2 row5_latent_scaled_W_m2'
  do branch=1,2
   if(branch==2.and.(r%dew_model/=1.or.r%lai==0))exit
   call reduced_saturated_air_trial(r,branch,reference_temperature,root,unit)
   write(unit,*)'SATURATED_NODE_REDUCTION_RESULT',branch,root%produced,root%status,root%solver_reason, &
    root%temperature,root%dry_potential_vapor_mm,root%condensate_air_mm,root%residual
   if(root%produced)return
  enddo
 end subroutine
 subroutine trace_b2_clear_air_reduction(r,unit,reference_temperature,result)
  type(b2_surface_request_t),intent(in)::r
  integer,intent(in)::unit
  real(real64),intent(in)::reference_temperature(4)
  type(b2_surface_result_t),optional,intent(out)::result
  type(b2_surface_result_t)::root
  integer::branch
  root=b2_surface_result_t()
  do branch=1,2
   if(branch==2.and.(r%dew_model/=1.or.r%lai==0))exit
   call reduced_saturated_air_trial(r,branch,reference_temperature,root,unit,clear_air=.true.)
   write(unit,*)'CLEAR_NODE_REDUCTION_RESULT',branch,root%produced,root%status,root%solver_reason, &
    root%temperature,root%dry_potential_vapor_mm,root%condensate_air_mm,root%residual
   if(root%produced)exit
  enddo
  if(present(result))result=root
 end subroutine
 subroutine reduced_saturated_air_trial(r,dry_branch,reference_temperature,root,unit,clear_air)
  type(b2_surface_request_t),intent(in)::r
  integer,intent(in)::dry_branch
  real(real64),intent(in)::reference_temperature(4)
  type(b2_surface_result_t),intent(out)::root
  integer,optional,intent(in)::unit
  logical,optional,intent(in)::clear_air
  type(b2_surface_request_t)::view
  type(b2_root_environment_t)::environment
  type(b2_transfer_geometry_t),allocatable::transfer_geometry
  type(b2_surface_result_t)::point,previous,middle
  type(surface_scalar_bracket_t)::node_bracket
  real(real64),parameter::offsets(15)=[-1d0,-.1d0,-.01d0,-.005d0,-.001d0,0d0, &
   .001d0,.003d0,.005d0,.01d0,.05d0,.1d0,.5d0,1d0,2d0]
  real(real64)::nodes(32),coordinate(5),previous_coordinate(5),mid_coordinate(5)
  real(real64)::lower_t,upper_t,hc,hv,chi,t,lo,hi,mid,swap,previous_node
  integer::count,i,j,k,st,air_mode,evaluations
  logical::ok,previous_ok,is_clear
  character(20)::label
  root=b2_surface_result_t();root%status=B2_ENERGY_SOLVE
  evaluations=0
  is_clear=.false.;if(present(clear_air))is_clear=clear_air
  air_mode=2;label='SATURATED_NODE'
  if(is_clear)then
   air_mode=1;label='CLEAR_NODE'
  endif
  if(.not.allocated(r%air_phase_parameters))return
  ! Recompute the SAME actual root law for each diagnostic candidate. There
  ! is no prepared-factor cache shared with the caller or another request.
  view=r;view%prepare_root_environment=.false.
  if(is_clear.and.r%lai>0.and.r%prepare_root_environment.and.allocated(r%root_configuration))then
   call prepare_b2_root_environment(r%root_configuration,r%hydraulic,r%root_donor_c,environment,st)
   if(st/=B2_ROOT_OK)return
   view%prepare_root_environment=.true.
  endif
  if(r%prepare_transfer_geometry.and.r%dynamic_transfer)then
   allocate(transfer_geometry)
   call prepare_b2_transfer_geometry(r%transfer_parameters,transfer_geometry,st)
   if(st/=B2_TRANSFER_OK)deallocate(transfer_geometry)
  endif
  lower_t=max(r%air_phase_parameters%phase%tmin,nearest(-50d0,1d0))
  upper_t=min(r%air_phase_parameters%phase%tmax,nearest(65d0,-1d0), &
   nearest(B2_MK_LIQUID_MAX_K,-1d0)-273.15d0)
  if(lower_t>=upper_t)return
  count=0
  call add_temperature(lower_t);call add_temperature(upper_t)
  call add_temperature(reference_temperature(4))
  call add_temperature(r%ground_temperature_c)
  if(r%canopy_phase_active)call add_temperature(r%canopy_temperature_c)
  do i=1,size(offsets)
   call add_temperature(r%air_c+offsets(i))
  enddo
  if(lower_t<=0.and.upper_t>=0)then
   do i=0,4
    call observe_b2_condensate_enthalpy(r%air_phase_parameters,0d0,real(i,real64)/4,hc,hv,st)
    if(st==0)call add_coordinate(hc/B2_LIQUID_CP)
   enddo
  endif
  do i=2,count
   swap=nodes(i);j=i-1
   do while(j>=1)
    if(nodes(j)<=swap)exit
    nodes(j+1)=nodes(j);j=j-1
   enddo
   nodes(j+1)=swap
  enddo
  if(present(unit))then
   write(unit,'(a)')trim(label)//'_POINT_FIELDS dry_branch node_hc_over_4180_Keq Tnode_C Tdry_C '// &
    'dry_row_W_m2_or_inactive_C node_row_W_m2 raw_dry_potential_mm air_condensate_mm '// &
    'ra_s_m rb_s_m rf_s_m inverse_Obukhov_1_m beta'
   write(unit,'(a)')trim(label)//'_BRACKET_FIELDS dry_branch lower_hc_over_4180_Keq upper_hc_over_4180_Keq '// &
    'lower_node_row_W_m2 upper_node_row_W_m2'
   write(unit,'(a)')trim(label)//'_CERTIFIED_ROOT_FIELDS dry_branch produced status reason Twet_C Tdry_C '// &
    'Tskin_C Tnode_C qnode_kg_kg raw_dry_potential_mm air_condensate_mm '// &
    'row1_C row2_W_m2_or_inactive_C row3_C row4_W_m2 row5_latent_scaled_W_m2'
   if(is_clear)write(unit,'(a)')'CLEAR_NODE_HUMIDITY_FIELDS dry_branch Tnode_C qnode_kg_kg '// &
    'dry_row_W_m2_or_inactive_C humidity_latent_scaled_W_m2'
  endif
  previous_ok=.false.
  do i=1,count
   call node_trial(nodes(i),point,coordinate,ok)
   if(ok)then
    if(present(unit))write(unit,*)trim(label)//'_POINT',dry_branch,nodes(i),point%temperature(4),point%temperature(2), &
     point%residual(2),point%residual(4),point%dry_potential_vapor_mm,point%condensate_air_mm, &
     point%transfer%ra,point%transfer%rb,point%transfer%rf,point%transfer%inv_obukhov_m,point%transfer%beta
    if(is_clear.and.present(unit))write(unit,*)'CLEAR_NODE_HUMIDITY',dry_branch,point%temperature(4), &
     point%node_q,point%residual(2),point%residual(5)
    if(previous_ok)then
     if((previous%residual(4)<=0.and.point%residual(4)>=0).or. &
      (previous%residual(4)>=0.and.point%residual(4)<=0))then
      lo=previous_node;hi=nodes(i)
      node_bracket=scalar_bracket(lo,hi,previous%residual(4),point%residual(4),r%reduced_bisection_reference)
      if(present(unit))write(unit,*)trim(label)//'_BRACKET',dry_branch,lo,hi,previous%residual(4),point%residual(4)
      do k=1,56
       mid=scalar_probe(node_bracket)
       call node_trial(mid,middle,mid_coordinate,ok)
       if(.not.ok)exit
       if(abs(middle%residual(4))<1d-7.or.mid==node_bracket%lo.or.mid==node_bracket%hi)exit
       call scalar_advance(node_bracket,mid,middle%residual(4))
      enddo
      if(ok)then
       ! Only the original full native trial/certificates can admit a root.
       call trial_b2_shared_surface(r,root,initial_guess=mid_coordinate, &
        dry_condensation_branch=dry_branch,air_condensation_branch=air_mode,reduced_search_enabled=.false.)
       root%reduced_probe_evaluations=evaluations
       if(present(unit))write(unit,*)trim(label)//'_CERTIFIED_ROOT',dry_branch,root%produced,root%status, &
        root%solver_reason,root%temperature,root%node_q,root%dry_potential_vapor_mm,root%condensate_air_mm,root%residual
       if(root%produced)return
      endif
     endif
    endif
    previous=point;previous_coordinate=coordinate;previous_ok=.true.;previous_node=nodes(i)
   else
    if(present(unit))write(unit,*)trim(label)//'_POINT_REFUSED',dry_branch,nodes(i)
    previous_ok=.false.
   endif
  enddo
 contains
  subroutine add_coordinate(value)
   real(real64),intent(in)::value
   if(count>0)then
    if(any(nodes(:count)==value))return
   endif
   count=count+1;nodes(count)=value
  end subroutine
  subroutine add_temperature(value)
   real(real64),intent(in)::value
   if(value<lower_t.or.value>upper_t)return
   chi=merge(1d0,0d0,value<0)
   call observe_b2_condensate_enthalpy(r%air_phase_parameters,value,chi,hc,hv,st)
   if(st==0)call add_coordinate(hc/B2_LIQUID_CP)
  end subroutine
  subroutine node_trial(node_coordinate,y,x,valid)
   real(real64),intent(in)::node_coordinate
   type(b2_surface_result_t),intent(out)::y
   real(real64),intent(out)::x(5)
   logical,intent(out)::valid
   type(b2_surface_result_t)::last,middle
   type(surface_scalar_bracket_t)::humidity_bracket
   real(real64)::qgrid(20),qref,qs,ql,qh,qm,lastq,temporary,lastx(5),mid_x(5)
   integer::nq,iq,jq,iteration,status
   logical::exists,last_ok
   if(.not.is_clear)then
    call dry_trial(node_coordinate,0d0,y,x,valid);return
   endif
   valid=.false.;y=b2_surface_result_t();x=0
   call decode_b2_condensate_coordinate(r%air_phase_parameters,node_coordinate,qs,chi,hc,status)
   if(status/=0)return
   qs=1000*node_qsat(r,qs);qref=1000*r%air_q
   nq=12
   qgrid(:nq)=[0d0,.1d0*qref,.5d0*qref,.9d0*qref,qref,1.1d0*qref,2*qref, &
    .5d0*qs,.9d0*qs,qs,1.1d0*qs,50d0]
   do iq=2,nq
    temporary=qgrid(iq);jq=iq-1
    do while(jq>=1)
     if(qgrid(jq)<=temporary)exit
     qgrid(jq+1)=qgrid(jq);jq=jq-1
    enddo
    qgrid(jq+1)=temporary
   enddo
   last_ok=.false.
   do iq=1,nq
    if(qgrid(iq)<0.or.qgrid(iq)>50)cycle
    call dry_trial(node_coordinate,qgrid(iq),middle,mid_x,exists)
    if(.not.exists)then
     last_ok=.false.;cycle
    endif
    if(last_ok)then
     if((last%residual(5)<=0.and.middle%residual(5)>=0).or. &
      (last%residual(5)>=0.and.middle%residual(5)<=0))then
      ql=lastq;qh=qgrid(iq)
      humidity_bracket=scalar_bracket(ql,qh,last%residual(5),middle%residual(5),r%reduced_bisection_reference)
      do iteration=1,56
       qm=scalar_probe(humidity_bracket)
       call dry_trial(node_coordinate,qm,y,x,exists)
       if(.not.exists)exit
       if(abs(y%residual(5))<1d-9.or.qm==humidity_bracket%lo.or.qm==humidity_bracket%hi)exit
       call scalar_advance(humidity_bracket,qm,y%residual(5))
      enddo
      if(exists)then
       valid=maxval(abs(y%residual([2,5])))<1d-5
       if(valid)return
      endif
     endif
    endif
    last=middle;lastx=mid_x;lastq=qgrid(iq);last_ok=.true.
   enddo
  end subroutine
  subroutine dry_trial(node_coordinate,qnode,y,x,valid)
   real(real64),intent(in)::node_coordinate
   real(real64),intent(in)::qnode
   type(b2_surface_result_t),intent(out)::y
   real(real64),intent(out)::x(5)
   logical,intent(out)::valid
   type(b2_surface_result_t)::left,right
   type(surface_scalar_bracket_t)::dry_bracket
   real(real64)::a,b,m,temperature,ice,h,unused
   integer::iteration,status
   valid=.false.;y=b2_surface_result_t();x=0
   call decode_b2_condensate_coordinate(r%air_phase_parameters,node_coordinate,temperature,ice,h,status)
   if(status/=0)return
   x=[r%canopy_temperature_c,temperature,r%ground_temperature_c,node_coordinate,1000*node_qsat(r,temperature)]
   if(is_clear)then
    x(4)=temperature;x(5)=qnode
   endif
   if(r%lai==0)then
    x(1)=temperature;x(2)=temperature
    evaluations=evaluations+1;call evaluate(view,x,y,environment,0,dry_branch,air_mode,transfer_geometry)
    valid=y%status==B2_ENERGY_OK;return
   endif
   a=lower_t;b=upper_t
   if(dry_branch==2)then
    call observe_b2_condensate_enthalpy(r%air_phase_parameters,a,1d0,h,unused,status)
    if(status/=0)return
    a=h/B2_LIQUID_CP
    call observe_b2_condensate_enthalpy(r%air_phase_parameters,b,0d0,h,unused,status)
    if(status/=0)return
    b=h/B2_LIQUID_CP
   endif
   x(2)=a;evaluations=evaluations+1;call evaluate(view,x,left,environment,0,dry_branch,air_mode,transfer_geometry)
   x(2)=b;evaluations=evaluations+1;call evaluate(view,x,right,environment,0,dry_branch,air_mode,transfer_geometry)
   if(left%status/=B2_ENERGY_OK.or.right%status/=B2_ENERGY_OK)return
   if((left%residual(2)>0.and.right%residual(2)>0).or. &
    (left%residual(2)<0.and.right%residual(2)<0))return
   dry_bracket=scalar_bracket(a,b,left%residual(2),right%residual(2),r%reduced_bisection_reference)
   do iteration=1,60
    m=scalar_probe(dry_bracket);x(2)=m
    evaluations=evaluations+1;call evaluate(view,x,y,environment,0,dry_branch,air_mode,transfer_geometry)
    if(y%status/=B2_ENERGY_OK)return
    if(abs(y%residual(2))<1d-9.or.m==dry_bracket%lo.or.m==dry_bracket%hi)exit
    call scalar_advance(dry_bracket,m,y%residual(2))
   enddo
   valid=abs(y%residual(2))<1d-5
  end subroutine
 end subroutine
end module
