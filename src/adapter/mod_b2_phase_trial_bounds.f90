! Safeguards only: canonical E13 enthalpies bound native PW31 trial heat.
module mod_b2_phase_trial_bounds
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_surface_phase_pool
 use mod_phase_energy13
 implicit none
 private
 public::bound_b2_phase_trial_heat
contains
 subroutine bound_b2_phase_trial_heat(p,s,f,lower,upper,available,temperature,heat_at_temperature,ice_fraction,supply_deficit)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_phase_pool_state_t),intent(in)::s
  type(b2_phase_pool_forcing_t),intent(in)::f
  real(real64),intent(out)::lower,upper
  logical,intent(out)::available
  real(real64),intent(in),optional::temperature
  real(real64),intent(out),optional::heat_at_temperature
  real(real64),intent(in),optional::ice_fraction
  logical,intent(out),optional::supply_deficit
  type(phase_energy13_request_t)::r
  type(phase_energy13_result_t)::ledger
  real(real128)::incoming,mass,ev,dep,total
  integer::status
  integer::phase
  available=.false.;lower=0;upper=0
  if(present(supply_deficit))supply_deficit=.false.
  call initialize_b2_pool_caloric(r,p)
  call evaluate_phase_energy13(r,ledger)
  if(.not.ledger%admissible)return
  ev=max(0d0,f%vapor_export);dep=max(0d0,-f%vapor_export)
  total=real(s%water%liquid,real128)+s%water%ice+f%rain+f%snow+f%exfiltration+dep
  if(f%material_liquid_in>0)total=total+f%material_liquid_in
  if(f%material_ice_in>0)total=total+f%material_ice_in
  mass=total-ev
  if(abs(mass)<=8*real(spacing(real(total,real64)),real128))mass=0
  if(mass<0)then
   if(present(supply_deficit))supply_deficit=.true.
   return
  endif
  incoming=real(s%water%liquid,real128)*h(1,s%water%temperature)+ &
   real(s%water%ice,real128)*h(3,s%water%temperature)+real(f%rain,real128)*h(1,f%rain_c)+ &
   real(f%snow,real128)*h(3,f%snow_c)+real(f%exfiltration,real128)*h(1,f%soil_donor_c)+dep*h(2,f%vapor_donor_c)
  if(f%material_liquid_in>0)incoming=incoming+real(f%material_liquid_in,real128)*h(1,f%material_liquid_c)
  if(f%material_ice_in>0)incoming=incoming+real(f%material_ice_in,real128)*h(3,f%material_ice_c)
  lower=real(mass*h(3,p%phase%tmin)+ev*h(2,p%phase%tmin)-incoming,real64)
  upper=real(mass*h(1,p%phase%tmax)+ev*h(2,p%phase%tmax)-incoming,real64)
  available=ieee_is_finite(lower).and.ieee_is_finite(upper).and.lower<=upper
  if(present(temperature).and.present(heat_at_temperature))then
   available=available.and.ieee_is_finite(temperature)
   if(.not.available)return
   if(temperature<p%phase%tmin.or.temperature>p%phase%tmax)then
    available=.false.;return
   endif
   phase=1
   if(temperature<0)phase=3
   heat_at_temperature=real(mass*h(phase,temperature)+ev*h(2,temperature)-incoming,real64)
   if(present(ice_fraction))then
    if(temperature/=0.or..not.ieee_is_finite(ice_fraction))then
     available=.false.;return
    endif
    if(ice_fraction<0.or.ice_fraction>1)then
     available=.false.;return
    endif
    heat_at_temperature=real(mass*((1-real(ice_fraction,real128))*h(1,0d0)+ &
     real(ice_fraction,real128)*h(3,0d0))+ev*h(2,0d0)-incoming,real64)
   endif
  endif
 contains
  real(real128) function h(phase,t)result(value)
   integer,intent(in)::phase
   real(real64),intent(in)::t
   call observe_specific_enthalpy_phase_energy13(r,phase,t,.true.,value,status)
   if(status/=PE_OK)value=huge(1.0_real128)
  end function
 end subroutine
end module
