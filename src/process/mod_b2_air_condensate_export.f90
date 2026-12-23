! Opt-in research stationary phase-export owner. No stock or ground capture.
! Native PW31 selects equilibrium phase; E13 owns all enthalpies and ledger.
module mod_b2_air_condensate_export
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_surface_phase_pool
 use mod_pure_water_phase31
 use mod_phase_energy13
 implicit none
 private
 type,public::b2_air_condensate_result_t
  logical::produced=.false.
  integer::status=1
  real(real64)::liquid_mm=0,ice_mm=0,temperature_c=0
  real(real64)::export_j_m2=0,vapor_in_j_m2=0
  type(b2_phase_pool_result_t)::phase
 end type
 public::trial_b2_air_condensate_export,observe_b2_condensate_enthalpy,decode_b2_condensate_coordinate
contains
 ! A unit-mass native material-property inversion; no model inventory exists.
 subroutine decode_b2_condensate_coordinate(p,coordinate,t,chi,hc,status)
  type(b2_phase_pool_parameters_t),intent(in)::p
  real(real64),intent(in)::coordinate
  real(real64),intent(out)::t,chi,hc
  integer,intent(out)::status
  type(pure_water31_state_t)::reference
  type(pure_water31_result_t)::native
  real(real64)::hv
  t=0;chi=0;hc=0;status=1
  if(.not.ieee_is_finite(coordinate))return
  if(abs(coordinate)>huge(coordinate)/PW31_LIQUID_CP)return
  reference%liquid=1
  call trial_pure_water31(p%phase,reference,coordinate*PW31_LIQUID_CP,.true.,native)
  if(.not.native%candidate_available)return
  t=native%candidate%temperature;chi=native%candidate%ice
  call observe_b2_condensate_enthalpy(p,t,chi,hc,hv,status)
 end subroutine
 subroutine observe_b2_condensate_enthalpy(p,t,ice_fraction,hc,hv,status)
  type(b2_phase_pool_parameters_t),intent(in)::p
  real(real64),intent(in)::t,ice_fraction
  real(real64),intent(out)::hc,hv
  integer,intent(out)::status
  type(phase_energy13_request_t)::q
  type(phase_energy13_result_t)::ledger
  real(real128)::hl128,hi128,hv128
  integer::st
  hc=0;hv=0;status=1
  if(any(.not.ieee_is_finite([t,ice_fraction])))return
  if(ice_fraction<0.or.ice_fraction>1)return
  if(t<0.and.ice_fraction/=1)return
  if(t>0.and.ice_fraction/=0)return
  call initialize_b2_pool_caloric(q,p)
  call evaluate_phase_energy13(q,ledger)
  if(.not.ledger%admissible)return
  call observe_specific_enthalpy_phase_energy13(q,1,t,.true.,hl128,st)
  if(st/=PE_OK)return
  call observe_specific_enthalpy_phase_energy13(q,3,t,.true.,hi128,st)
  if(st/=PE_OK)return
  call observe_specific_enthalpy_phase_energy13(q,2,t,.true.,hv128,st)
  if(st/=PE_OK)return
  hc=real((1-real(ice_fraction,real128))*hl128+real(ice_fraction,real128)*hi128,real64)
  hv=real(hv128,real64);status=0
 end subroutine
 subroutine trial_b2_air_condensate_export(p,condensate_mm,vapor_donor_c,heat_j_m2,out)
  type(b2_phase_pool_parameters_t),intent(in)::p
  real(real64),intent(in)::condensate_mm,vapor_donor_c,heat_j_m2
  type(b2_air_condensate_result_t),intent(out)::out
  type(b2_phase_pool_parameters_t)::pool
  type(b2_phase_pool_state_t)::empty
  type(b2_phase_pool_forcing_t)::f
  real(real128)::hl,hi,hv
  integer::st
  out=b2_air_condensate_result_t()
  if(any(.not.ieee_is_finite([condensate_mm,vapor_donor_c,heat_j_m2])))return
  if(condensate_mm<0)return
  if(condensate_mm==0.and.heat_j_m2/=0)return
  pool=p;pool%retention=0;pool%pond_capacity=0
  f%vapor_export=-condensate_mm;f%vapor_donor_c=vapor_donor_c;f%heat_j_m2=heat_j_m2
  call trial_b2_surface_phase_pool(pool,empty,f,out%phase)
  out%status=out%phase%status
  if(.not.out%phase%produced)return
  ! Warm liquid may already leave as native runoff; export all remaining
  ! liquid AND ice at actual equilibrium T. No invented fog residence/capture.
  out%liquid_mm=out%phase%runoff+out%phase%candidate%water%liquid
  out%ice_mm=out%phase%candidate%water%ice
  out%temperature_c=out%phase%candidate%water%temperature
  out%phase%caloric%source_out(1,1)=out%phase%caloric%source_out(1,1)+out%phase%candidate%water%liquid
  out%phase%caloric%source_out(3,1)=out%phase%caloric%source_out(3,1)+out%ice_mm
  out%phase%caloric%m1=0
  out%phase%candidate%water%liquid=0;out%phase%candidate%water%ice=0;out%phase%candidate%snow_ice=0
  out%phase%pond_liquid=0;out%phase%swe=0;out%phase%resistance_m2_k_w=0
  call evaluate_phase_energy13(out%phase%caloric,out%phase%ledger)
  if(.not.out%phase%ledger%admissible)then
   out%phase%produced=.false.;out%status=B2_POOL_ENERGY;return
  endif
  call observe_specific_enthalpy_phase_energy13(out%phase%caloric,1,out%temperature_c,.true.,hl,st)
  if(st/=PE_OK)return
  call observe_specific_enthalpy_phase_energy13(out%phase%caloric,3,out%temperature_c,.true.,hi,st)
  if(st/=PE_OK)return
  call observe_specific_enthalpy_phase_energy13(out%phase%caloric,2,vapor_donor_c,.true.,hv,st)
  if(st/=PE_OK)return
  out%export_j_m2=real(real(out%liquid_mm,real128)*hl+real(out%ice_mm,real128)*hi,real64)
  out%vapor_in_j_m2=real(real(condensate_mm,real128)*hv,real64)
  out%status=0;out%produced=.true.
 end subroutine
end module
