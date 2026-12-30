! Conditional phase/material interface; no atmospheric or interval acceptance.
module mod_b2_zero_end_phase_throughflow
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_surface_phase_pool
 use mod_b2_phase_trial_bounds,only:bound_b2_phase_trial_heat
 use mod_phase_energy13,only:observe_specific_enthalpy_phase_energy13,PE_OK
 implicit none
 private
 integer,parameter,public::B2_ZF_OK=0,B2_ZF_INPUT=1,B2_ZF_NATIVE=2,B2_ZF_ENDPOINT=3
 type,public::b2_zero_end_throughflow_t
  logical::available=.false.
  integer::status=B2_ZF_INPUT
  type(b2_phase_pool_result_t)::native
  real(real64)::required_heat_j_m2=0,liquid_out_mm=0,ice_converted_mm=0,snow_melted_mm=0
  real(real64)::temperature_c=0
  real(real128)::incoming_enthalpy_j_m2=0,outgoing_enthalpy_j_m2=0
 end type
 public::trial_b2_zero_end_phase_throughflow
contains
 subroutine trial_b2_zero_end_phase_throughflow(p,base,incoming,temperature_c,accepted_pond_cm,trial_pond_cm,out)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_phase_pool_state_t),intent(in)::base
  type(b2_phase_pool_forcing_t),intent(in)::incoming
  real(real64),intent(in)::temperature_c,accepted_pond_cm,trial_pond_cm
  type(b2_zero_end_throughflow_t),intent(out)::out
  type(b2_phase_pool_forcing_t)::f
  real(real128)::mass,h
  real(real64)::lower,upper,q
  logical::ok
  integer::i,st
  out=b2_zero_end_throughflow_t()
  if(.not.ieee_is_finite(p%phase%tmax))return
  if(any(.not.ieee_is_finite([temperature_c,accepted_pond_cm,trial_pond_cm,base%water%liquid, &
   base%water%ice,base%water%temperature,base%snow_ice,incoming%rain,incoming%snow,incoming%rain_c, &
   incoming%snow_c,incoming%material_liquid_in,incoming%material_ice_in,incoming%material_liquid_c, &
   incoming%material_ice_c,incoming%infiltration,incoming%exfiltration,incoming%soil_donor_c, &
   incoming%vapor_export,incoming%vapor_donor_c,incoming%heat_j_m2])))return
  if(temperature_c<=0.or.temperature_c>p%phase%tmax)return
  if(base%water%liquid/=0.or.base%water%ice/=0.or.base%snow_ice/=0)return
  if(accepted_pond_cm/=0.or.trial_pond_cm/=0)return
  ! Soil exchange is a distinct RAW Richards/Darcian interface. This map
  ! neither consumes soil vapor nor invents countercirculating infiltration.
  if(incoming%infiltration/=0.or.incoming%exfiltration/=0.or.incoming%vapor_export/=0)return
  if(incoming%heat_j_m2/=0)return
  if(min(incoming%rain,incoming%snow,incoming%material_liquid_in,incoming%material_ice_in)<0)return
  mass=real(incoming%rain,real128)+incoming%snow+incoming%material_liquid_in+incoming%material_ice_in
  if(mass<=0.or.mass>real(huge(1d0),real128))return
  f=incoming
  call bound_b2_phase_trial_heat(p,base,f,lower,upper,ok,temperature_c,q)
  if(.not.ok)return
  f%heat_j_m2=q;f%infiltration=real(mass,real64)
  out%status=B2_ZF_NATIVE
  call trial_b2_surface_phase_pool(p,base,f,out%native)
  if(.not.out%native%produced)return
  out%status=B2_ZF_ENDPOINT
  if(.not.out%native%ledger%admissible)return
  if(out%native%candidate%water%liquid/=0.or.out%native%candidate%water%ice/=0.or. &
   out%native%candidate%snow_ice/=0.or.out%native%pond_liquid/=0.or.out%native%runoff/=0)return
  if(out%native%candidate%water%temperature<=0)return
  if(out%native%infiltration/=f%infiltration)return
  if(any(out%native%caloric%m1/=0))return
  out%required_heat_j_m2=q;out%liquid_out_mm=out%native%infiltration
  out%ice_converted_mm=out%native%caloric%transfer(3,1,1)
  out%snow_melted_mm=incoming%snow-out%native%candidate%snow_ice
  out%temperature_c=out%native%candidate%water%temperature
  do i=1,3
   call observe_specific_enthalpy_phase_energy13(out%native%caloric,i,out%native%caloric%source_t(i,1),.true.,h,st)
   if(st/=PE_OK)return
   out%incoming_enthalpy_j_m2=out%incoming_enthalpy_j_m2+real(out%native%caloric%source_in(i,1),real128)*h
   call observe_specific_enthalpy_phase_energy13(out%native%caloric,i,out%temperature_c,.true.,h,st)
   if(st/=PE_OK)return
   out%outgoing_enthalpy_j_m2=out%outgoing_enthalpy_j_m2+real(out%native%caloric%source_out(i,1),real128)*h
  enddo
  out%status=B2_ZF_OK;out%available=.true.
 end subroutine
end module
