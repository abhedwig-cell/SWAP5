! Exact native absence certificate; no stock, flux or energy reconstruction.
module mod_b2_ground_surface_ownership
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_surface_phase_pool
 implicit none
 private
 public::b2_ground_owner_is_absent
contains
 logical function b2_ground_owner_is_absent(base,forcing,native,accepted_pond_cm,trial_pond_cm,release)result(absent)
  type(b2_phase_pool_state_t),intent(in)::base
  type(b2_phase_pool_forcing_t),intent(in)::forcing
  type(b2_phase_pool_result_t),intent(in)::native
  real(real64),intent(in)::accepted_pond_cm,trial_pond_cm
  logical,intent(in)::release
  absent=.false.
  if(release.or..not.native%produced.or.native%status/=B2_POOL_OK)return
  if(.not.native%ledger%admissible)return
  if(any(.not.ieee_is_finite([base%water%liquid,base%water%ice,base%snow_ice,accepted_pond_cm,trial_pond_cm, &
   forcing%rain,forcing%snow,forcing%material_liquid_in,forcing%material_ice_in,forcing%infiltration, &
   forcing%exfiltration,forcing%vapor_export,forcing%heat_j_m2,native%candidate%water%liquid, &
   native%candidate%water%ice,native%candidate%snow_ice,native%candidate%water%temperature, &
   native%runoff,native%infiltration,native%ice_vapor_export])))return
  if(any([base%water%liquid,base%water%ice,base%snow_ice,accepted_pond_cm,trial_pond_cm]/=0))return
  if(any([forcing%rain,forcing%snow,forcing%material_liquid_in,forcing%material_ice_in, &
   forcing%infiltration,forcing%exfiltration,forcing%vapor_export,forcing%heat_j_m2]/=0))return
  if(any([native%candidate%water%liquid,native%candidate%water%ice,native%candidate%snow_ice, &
   native%runoff,native%infiltration,native%ice_vapor_export]/=0))return
  if(.not.allocated(native%caloric%m0).or..not.allocated(native%caloric%m1))return
  if(.not.allocated(native%caloric%source_in).or..not.allocated(native%caloric%source_out))return
  if(.not.allocated(native%caloric%face).or..not.allocated(native%caloric%transfer))return
  if(.not.allocated(native%caloric%heat).or..not.allocated(native%caloric%conduction))return
  if(.not.allocated(native%ledger%u0).or..not.allocated(native%ledger%u1))return
  if(.not.allocated(native%ledger%phase_energy_face).or..not.allocated(native%ledger%net_energy))return
  if(any(shape(native%caloric%m0)/=[3,1]).or.any(shape(native%caloric%m1)/=[3,1]))return
  if(any(shape(native%caloric%source_in)/=[3,1]).or.any(shape(native%caloric%source_out)/=[3,1]))return
  if(any(shape(native%caloric%face)/=[3,2]).or.any(shape(native%caloric%transfer)/=[3,3,1]))return
  if(size(native%caloric%heat)/=1.or.size(native%caloric%conduction)/=2)return
  if(size(native%ledger%u0)/=1.or.size(native%ledger%u1)/=1.or.size(native%ledger%net_energy)/=1)return
  if(any(shape(native%ledger%phase_energy_face)/=[3,2]))return
  if(any(.not.ieee_is_finite(native%caloric%m0)).or.any(.not.ieee_is_finite(native%caloric%m1)))return
  if(any(.not.ieee_is_finite(native%caloric%source_in)).or.any(.not.ieee_is_finite(native%caloric%source_out)))return
  if(any(.not.ieee_is_finite(native%caloric%face)).or.any(.not.ieee_is_finite(native%caloric%transfer)))return
  if(any(.not.ieee_is_finite(native%caloric%heat)).or.any(.not.ieee_is_finite(native%caloric%conduction)))return
  if(any(.not.ieee_is_finite(native%ledger%u0)).or.any(.not.ieee_is_finite(native%ledger%u1)))return
  if(any(.not.ieee_is_finite(native%ledger%phase_energy_face)).or.any(.not.ieee_is_finite(native%ledger%net_energy)))return
  if(any(native%caloric%m0/=0).or.any(native%caloric%m1/=0))return
  if(any(native%caloric%source_in/=0).or.any(native%caloric%source_out/=0))return
  if(any(native%caloric%face/=0).or.any(native%caloric%transfer/=0))return
  if(any(native%caloric%heat/=0).or.any(native%caloric%conduction/=0))return
  if(any(native%ledger%u0/=0).or.any(native%ledger%u1/=0))return
  if(any(native%ledger%phase_energy_face/=0).or.any(native%ledger%net_energy/=0))return
  absent=.true.
 end function
end module
