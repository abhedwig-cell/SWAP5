! Local finite-canopy closure only. Never calls Richards or a heat-column solve.
! All material properties, allocation, phase inversion and ledgers remain native.
module mod_operational_b2_canopy_closure
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_canopy_interval
 use mod_b2_phase_canopy
 use mod_b2_phase_coordinate
 use mod_b2_canopy_demand_comparison
 use mod_b2_air_condensate_export,only:decode_b2_condensate_coordinate,observe_b2_condensate_enthalpy
 use mod_pure_water_phase31,only:PW31_LIQUID_CP
 implicit none
 private
 type,public::operational_canopy_closure_info_t
  integer::evaluations=0,iterations=0,status=1,surface_status=0,phase_status=0,stage=0
  integer::surface_iterations=0,seed_attempts=0,seed_accepts=0
  real(real64)::energy_residual_j_m2=0,coordinate=0
  logical::observable_certificate=.false.
 end type
 public::trial_operational_canopy_closure
contains
 subroutine trial_operational_canopy_closure(p,canopy_base,r,y,canopy,available, &
  captured_forcing,energy_tolerance_j_m2,information)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_phase_pool_state_t),intent(in)::canopy_base
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(out)::y
  type(b2_phase_canopy_result_t),intent(out)::canopy
  logical,intent(out)::available
  type(b2_phase_pool_forcing_t),optional,intent(in)::captured_forcing
  real(real64),optional,intent(in)::energy_tolerance_j_m2
  type(operational_canopy_closure_info_t),optional,intent(out)::information
  type(operational_canopy_closure_info_t)::info
  type(b2_surface_request_t)::request
  type(b2_surface_result_t)::current,next,warm_surface
  type(b2_phase_canopy_result_t)::current_pool,next_pool
  type(b2_phase_pool_forcing_t)::input,cf,next_cf
  type(b2_phase_coordinate_t)::c,next_c
  real(real64)::eta,next_eta,lo,hi,hc,hv,t,chi,mass,heat,next_heat,residual,next_residual,tolerance
  real(real64)::positive_eta,negative_eta,positive_f,negative_f,fraction,alpha,exchange
  integer::status,it,line
  logical::ok,have_positive,have_negative,improved,seed_ready
  y=b2_surface_result_t();canopy=b2_phase_canopy_result_t();available=.false.
  info=operational_canopy_closure_info_t()
  seed_ready=.false.
  if(present(information))information=info
  if(.not.ieee_is_finite(r%seconds).or.r%seconds<=0)return
  if(.not.r%caloric_mode.or..not.r%caloric_inputs_available)return
  if(.not.allocated(r%root_donor_c))return
  tolerance=1d-5*r%seconds ! Same W/m2 accuracy as the existing shared solver.
  if(present(energy_tolerance_j_m2))tolerance=energy_tolerance_j_m2
  if(.not.ieee_is_finite(tolerance).or.tolerance<=0)return
  mass=canopy_base%water%liquid+canopy_base%water%ice
  if(.not.ieee_is_finite(mass).or.mass<0)return
  if(r%storage_mm/=mass)return
  request=r
  request%air_phase_parameters=p
  request%saturation_model=2;request%dew_model=1;request%air_condensate_export=.true.
  request%canopy_water_temperature0_c=canopy_base%water%temperature
  if(r%lai==0)then
   ! Structural absence, not an epsilon leaf/capacity or invented reservoir.
   if(mass/=0.or.r%canopy_capacity_mm/=0.or.r%cover/=0)return
   request%canopy_phase_active=.false.
   call trial_b2_shared_surface(request,current)
   info%evaluations=1
   if(.not.current%produced)then
    call finish();return
   endif
   input=b2_phase_pool_forcing_t()
   call trial_b2_surface_phase_pool(p,canopy_base,input,current_pool%phase)
   if(.not.current_pool%phase%produced)then
    call finish();return
   endif
   current_pool%produced=.true.;current_pool%status=0
   current_pool%allocation%status=B2_CANOPY_OK
   y=current;canopy=current_pool;available=.true.;info%status=0
   call finish();return
  endif
  if(r%canopy_capacity_mm<=0.or.mass>r%canopy_capacity_mm)return
  input=b2_phase_pool_forcing_t()
  if(present(captured_forcing))then
   input=captured_forcing
   ! This port is caught precipitation only; other material streams are the
   ! CURRENT actual dry-leaf receipt, never stale caller guesses.
   if(any([input%infiltration,input%exfiltration,input%vapor_export,input%heat_j_m2, &
     input%material_liquid_in,input%material_ice_in]/=0))return
  else
   input%rain=r%cover*r%rain_mm;input%rain_c=r%rain_temperature_c
   ! No snow temperature exists in the shared request: never invent one.
   if(r%canopy_phase_precip_mm/=input%rain)return
  endif
  if(any(.not.ieee_is_finite([input%rain,input%snow,input%rain_c,input%snow_c])))return
  if(min(input%rain,input%snow)<0)return
  if(input%rain+input%snow/=r%canopy_phase_precip_mm)return
  request%canopy_phase_active=.true.
  call observe_b2_condensate_enthalpy(p,p%phase%tmin,1d0,hc,hv,status)
  if(status/=0)return
  lo=hc/PW31_LIQUID_CP
  call observe_b2_condensate_enthalpy(p,p%phase%tmax,0d0,hc,hv,status)
  if(status/=0)return
  hi=hc/PW31_LIQUID_CP
  chi=0
  if(mass>0)chi=canopy_base%water%ice/mass
  if(mass==0.and.canopy_base%water%temperature<0)chi=1
  call observe_b2_condensate_enthalpy(p,canopy_base%water%temperature,chi,hc,hv,status)
  if(status/=0)return
  eta=hc/PW31_LIQUID_CP
  have_positive=.false.;have_negative=.false.
  call evaluate(eta,current,current_pool,cf,c,heat,residual,ok)
  if(.not.ok)then
   chi=merge(1d0,0d0,r%air_c<0)
   call observe_b2_condensate_enthalpy(p,r%air_c,chi,hc,hv,status)
   if(status/=0)then
    call finish();return
   endif
   eta=hc/PW31_LIQUID_CP
   call evaluate(eta,current,current_pool,cf,c,heat,residual,ok)
   if(.not.ok)then
    call finish();return
   endif
  endif
  do it=1,32
   info%iterations=it;info%energy_residual_j_m2=residual;info%coordinate=eta
   if(abs(residual)<=tolerance)then
    call certify(current,current_pool,heat,ok)
    if(ok)then
     available=.true.;y=current;canopy=current_pool;info%status=0
     call finish();return
    endif
   endif
   call record(eta,residual)
   if(have_positive.and.have_negative)then
    fraction=positive_f/(positive_f-negative_f)
    ! Bracket safeguard affects only the next numerical coordinate.
    fraction=max(.05d0,min(.95d0,fraction))
    next_eta=positive_eta+fraction*(negative_eta-positive_eta)
   else
    next_c=c
    exchange=r%rb
    if(r%dynamic_transfer)exchange=current%transfer%rb
    if(exchange<=0)then
     call finish();return
    endif
    exchange=r%seconds*current%mean_wet_fraction*r%air_density*1005d0/exchange
    call advance_b2_phase_coordinate(p,canopy_base,cf,heat,residual,exchange,next_c,ok)
    if(.not.ok)then
     call finish();return
    endif
    chi=next_c%ice_fraction
    if(next_c%temperature_mode)chi=merge(1d0,0d0,next_c%temperature<0)
    call observe_b2_condensate_enthalpy(p,next_c%temperature,chi,hc,hv,status)
    if(status/=0)then
     call finish();return
    endif
    next_eta=hc/PW31_LIQUID_CP
   endif
   if(next_eta<lo.or.next_eta>hi.or.next_eta==eta)then
    call finish();return
   endif
   improved=.false.;alpha=1
   do line=1,8
    call evaluate(eta+alpha*(next_eta-eta),next,next_pool,next_cf,next_c,next_heat,next_residual,ok)
    if(ok)then
     call record(eta+alpha*(next_eta-eta),next_residual)
     if(abs(next_residual)<abs(residual).or.(have_positive.and.have_negative))then
      improved=.true.;exit
     endif
    endif
    alpha=alpha/2
   enddo
   if(.not.improved)then
    call finish();return
   endif
   ! Keep the existing phase-coordinate secant history across successful local
   ! points; evaluate decodes the new phase but must not erase that history.
   ! Phase changes reset it. This is numerical workspace, never model history.
   next_c%previous_temperature=c%temperature
   next_c%previous_residual=residual
   next_c%secant_ready=next_c%temperature_mode.and.c%temperature_mode.and. &
    next_c%temperature*c%temperature>=0
   eta=eta+alpha*(next_eta-eta)
   current=next;current_pool=next_pool;cf=next_cf;c=next_c;heat=next_heat;residual=next_residual
  enddo
  call finish()
 contains
  subroutine finish()
   if(present(information))information=info
  end subroutine
  subroutine record(x,f)
   real(real64),intent(in)::x,f
   if(f>0)then
    positive_eta=x;positive_f=f;have_positive=.true.
   elseif(f<0)then
    negative_eta=x;negative_f=f;have_negative=.true.
   endif
  end subroutine
  subroutine evaluate(x,surface,pool,forcing,coordinate,q,f,valid)
   real(real64),intent(in)::x
   type(b2_surface_result_t),intent(out)::surface
   type(b2_phase_canopy_result_t),intent(out)::pool
   type(b2_phase_pool_forcing_t),intent(out)::forcing
   type(b2_phase_coordinate_t),intent(out)::coordinate
   real(real64),intent(out)::q,f
   logical,intent(out)::valid
   type(b2_surface_request_t)::local
   type(b2_canopy_interval_result_t)::allocation
   real(real64)::tt,xx,enthalpy
   integer::st
   valid=.false.;q=0;f=0
   if(info%evaluations>=64)return
   if(.not.ieee_is_finite(x).or.x<lo.or.x>hi)return
   call decode_b2_condensate_coordinate(p,x,tt,xx,enthalpy,st)
   if(st/=0)return
   coordinate=b2_phase_coordinate_t()
   coordinate%temperature=tt;coordinate%temperature_mode=tt/=0;coordinate%ice_fraction=xx
   local=request;local%canopy_temperature_c=tt;local%canopy_ice=tt<0.or.xx>0
   info%evaluations=info%evaluations+1
   if(seed_ready)then
    call trial_b2_shared_surface_from_previous(local,warm_surface,surface)
   else
    call trial_b2_shared_surface(local,surface)
   endif
   info%surface_iterations=info%surface_iterations+surface%iterations
   if(surface%previous_seed_attempted)info%seed_attempts=info%seed_attempts+1
   if(surface%previous_seed_accepted)info%seed_accepts=info%seed_accepts+1
   if(surface%produced)then
    warm_surface=surface;seed_ready=.true.
   endif
   info%stage=1;info%surface_status=surface%status
   if(.not.surface%produced)return
   call trial_b2_canopy_signed_interval(local%storage_mm,local%canopy_phase_precip_mm, &
    surface%canopy_potential_vapor_mm,min(0d0,surface%dry_potential_vapor_mm),local%canopy_capacity_mm,allocation)
   info%stage=2;info%phase_status=allocation%status
   if(allocation%status/=B2_CANOPY_OK)return
   forcing=input
   forcing%vapor_export=allocation%wet_vapor_mm;forcing%vapor_donor_c=surface%temperature(4)
   forcing%material_liquid_in=surface%dry_condensate_liquid_mm
   forcing%material_ice_in=surface%dry_condensate_ice_mm
   forcing%material_liquid_c=surface%temperature(2);forcing%material_ice_c=surface%temperature(2)
   call materialize_b2_phase_coordinate(p,canopy_base,forcing,coordinate,q,valid)
   info%stage=3
   if(.not.valid)return
   call trial_b2_phase_canopy(p,canopy_base,local%canopy_capacity_mm,input%rain,input%snow, &
    input%rain_c,input%snow_c,forcing%vapor_donor_c,surface%canopy_potential_vapor_mm,q,pool, &
    min(0d0,surface%dry_potential_vapor_mm),surface%dry_condensate_liquid_mm, &
    surface%dry_condensate_ice_mm,surface%temperature(2))
   valid=pool%produced
   info%stage=4;info%phase_status=pool%status
   if(.not.valid)return
   if(pool%allocation%storage_end_mm/=surface%storage_end_mm.or. &
      pool%allocation%mean_wet_fraction/=surface%mean_wet_fraction)then
    valid=.false.;return
   endif
   if(pool%phase%candidate%water%liquid+pool%phase%candidate%water%ice==0) &
    pool%phase%candidate%water%temperature=tt ! Empty hint, no fictitious stock/Cp.
   f=r%seconds*surface%canopy_nonadvective_w_m2-q
   valid=ieee_is_finite(f)
  end subroutine
  subroutine certify(surface,pool,q,valid)
   type(b2_surface_result_t),intent(inout)::surface
   type(b2_phase_canopy_result_t),intent(in)::pool
   real(real64),intent(in)::q
   logical,intent(out)::valid
   type(b2_surface_request_t)::local
   type(b2_surface_result_t)::fresh
   type(b2_canopy_demand_comparison_t)::original,comparison
   real(real64)::mass_error,energy_error
   valid=.false.
   if(info%evaluations>=64)return
   local=request;local%canopy_temperature_c=pool%phase%candidate%water%temperature
   local%canopy_ice=pool%phase%candidate%water%ice>0.or.local%canopy_temperature_c<0
   info%evaluations=info%evaluations+1
   call trial_b2_shared_surface_from_previous(local,surface,fresh)
   info%surface_iterations=info%surface_iterations+fresh%iterations
   if(fresh%previous_seed_attempted)info%seed_attempts=info%seed_attempts+1
   if(fresh%previous_seed_accepted)info%seed_accepts=info%seed_accepts+1
   if(.not.fresh%produced)return
   if(abs(r%seconds*fresh%canopy_nonadvective_w_m2-q)>tolerance)return
   call compare_b2_phase_canopy_demands(p,canopy_base,r%canopy_capacity_mm,input%rain,input%snow, &
    input%rain_c,input%snow_c,surface%temperature(4),surface%canopy_potential_vapor_mm, &
    surface%canopy_potential_vapor_mm,q,original,min(0d0,surface%dry_potential_vapor_mm), &
    surface%dry_condensate_liquid_mm,surface%dry_condensate_ice_mm,surface%temperature(2))
   if(.not.original%comparison_valid)return
   if(any(original%current%phase%caloric%m1/=pool%phase%caloric%m1).or. &
      any(original%current%phase%caloric%source_out/=pool%phase%caloric%source_out).or. &
      any(original%current%phase%caloric%source_in/=pool%phase%caloric%source_in))return
   call compare_b2_phase_canopy_demands(p,canopy_base,r%canopy_capacity_mm,input%rain,input%snow, &
    input%rain_c,input%snow_c,fresh%temperature(4),surface%canopy_potential_vapor_mm, &
    fresh%canopy_potential_vapor_mm,q,comparison,min(0d0,fresh%dry_potential_vapor_mm), &
    fresh%dry_condensate_liquid_mm,fresh%dry_condensate_ice_mm,fresh%temperature(2))
   if(.not.comparison%comparison_valid)return
   mass_error=max(maxval(abs(comparison%water_difference_mm)), &
    maxval(abs(comparison%water_mm(:,2)-original%water_mm(:,2))))
   energy_error=real(max(maxval(abs(comparison%energy_difference_j_m2)), &
    maxval(abs(comparison%energy_j_m2(:,2)-original%energy_j_m2(:,2)))),real64)
   mass_error=max(mass_error,maxval(abs([fresh%soil_mm-surface%soil_mm, &
    fresh%interception_mm-surface%interception_mm,fresh%dew_mm-surface%dew_mm, &
    fresh%transpiration_mm-surface%transpiration_mm,fresh%potential_transpiration_mm-surface%potential_transpiration_mm, &
    fresh%reference_vapor_mm-surface%reference_vapor_mm,fresh%condensate_air_mm-surface%condensate_air_mm])))
   if(.not.allocated(fresh%root_sink_cm_day).or..not.allocated(surface%root_sink_cm_day))return
   if(size(fresh%root_sink_cm_day)/=size(surface%root_sink_cm_day))return
   mass_error=max(mass_error,maxval(abs(fresh%root_sink_cm_day-surface%root_sink_cm_day))*r%seconds/8640d0)
   energy_error=max(energy_error,r%seconds*max(maxval(abs(fresh%component_rn_w_m2-surface%component_rn_w_m2)), &
    maxval(abs(fresh%component_h_w_m2-surface%component_h_w_m2)), &
    maxval(abs(fresh%vapor_surface_w_m2-surface%vapor_surface_w_m2)), &
    abs(fresh%vapor_air_w_m2-surface%vapor_air_w_m2), &
    abs(fresh%root_liquid_w_m2-surface%root_liquid_w_m2),abs(fresh%condensate_air_w_m2-surface%condensate_air_w_m2)))
   ! Existing native canopy allocation guard, never a water/Cp floor.
   if(mass_error>1d-12.or.energy_error>tolerance)return
   info%observable_certificate=.true.
   info%energy_residual_j_m2=r%seconds*fresh%canopy_nonadvective_w_m2-q
   surface=fresh;valid=.true.
  end subroutine
 end subroutine
end module
