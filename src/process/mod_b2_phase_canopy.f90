! Finite water-equivalent interception: original analytic quadrature plus PW31.
! Overflow carries the actual equilibrium liquid/ice mixture and its enthalpy.
module mod_b2_phase_canopy
 use iso_fortran_env,only:real64
 use mod_b2_canopy_interval
 use mod_b2_surface_phase_pool
 use mod_phase_energy13
 implicit none
 private
 type,public::b2_phase_canopy_result_t
  logical::produced=.false.
  integer::status=1
  type(b2_canopy_interval_result_t)::allocation
  type(b2_phase_pool_result_t)::phase
  real(real64)::liquid_throughfall=0,ice_throughfall=0
 end type
 public::trial_b2_phase_canopy
contains
 subroutine trial_b2_phase_canopy(parameters,base,capacity,rain,snow,rain_c,snow_c,vapor_donor_c,demand,heat,out)
  type(b2_phase_pool_parameters_t),intent(in)::parameters
  type(b2_phase_pool_state_t),intent(in)::base
  real(real64),intent(in)::capacity,rain,snow,rain_c,snow_c,vapor_donor_c,demand,heat
  type(b2_phase_canopy_result_t),intent(out)::out
  type(b2_phase_pool_parameters_t)::p
  type(b2_phase_pool_forcing_t)::f
  real(real64)::m,ratio,overflow
  out=b2_phase_canopy_result_t()
  call trial_b2_canopy_interval(base%water%liquid+base%water%ice,rain+snow,demand,capacity,out%allocation)
  if(out%allocation%status/=B2_CANOPY_OK)return
  p=parameters;p%retention=0;p%pond_capacity=huge(1d0)/100
  f%rain=rain;f%snow=snow;f%rain_c=rain_c;f%snow_c=snow_c;f%vapor_donor_c=vapor_donor_c
  f%vapor_export=out%allocation%evaporation_mm-out%allocation%dew_mm;f%heat_j_m2=heat
  m=base%water%liquid+base%water%ice+rain+snow-f%vapor_export
  if(m==0.and.heat==0)then
   call initialize_b2_pool_caloric(out%phase%caloric,p)
   call evaluate_phase_energy13(out%phase%caloric,out%phase%ledger)
   out%phase%produced=out%phase%ledger%admissible;out%phase%status=B2_POOL_OK
  else
   call trial_b2_surface_phase_pool(p,base,f,out%phase)
  endif
  out%status=out%phase%status
  if(.not.out%phase%produced)return
  overflow=out%allocation%overflow_mm
  ratio=0;if(m>0)ratio=overflow/m
  out%liquid_throughfall=out%phase%candidate%water%liquid*ratio
  out%ice_throughfall=out%phase%candidate%water%ice*ratio
  out%phase%candidate%water%liquid=out%phase%candidate%water%liquid-out%liquid_throughfall
  out%phase%candidate%water%ice=out%phase%candidate%water%ice-out%ice_throughfall
  out%phase%candidate%snow_ice=out%phase%candidate%snow_ice*(1-ratio)
  out%phase%caloric%m1(1,1)=out%phase%candidate%water%liquid
  out%phase%caloric%m1(3,1)=out%phase%candidate%water%ice
  out%phase%caloric%source_out(1,1)=out%phase%caloric%source_out(1,1)+out%liquid_throughfall
  out%phase%caloric%source_out(3,1)=out%phase%caloric%source_out(3,1)+out%ice_throughfall
  call evaluate_phase_energy13(out%phase%caloric,out%phase%ledger)
  out%phase%produced=out%phase%ledger%admissible;out%produced=out%phase%produced
  if(.not.out%produced)return
  if(abs(out%phase%candidate%water%liquid+out%phase%candidate%water%ice-out%allocation%storage_end_mm)>1d-12)then
   out%produced=.false.;return
  endif
  out%status=0
 end subroutine
end module
