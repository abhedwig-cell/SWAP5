! Read-only graph eligibility for numerical line search, never acceptance.
module mod_b2_joint_surface_graph
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_shared_surface_energy,only:b2_surface_result_t
 implicit none
 private
 public::b2_warm_liquid_dry_onset
contains
 logical function b2_warm_liquid_dry_onset(a,b)result(eligible)
  type(b2_surface_result_t),intent(in)::a,b
  eligible=.false.
  if(.not.a%produced.or..not.b%produced)return
  if(a%dry_condensation_branch/=1.and.a%dry_condensation_branch/=2)return
  if(b%dry_condensation_branch/=1.and.b%dry_condensation_branch/=2)return
  if(a%dry_condensation_branch==b%dry_condensation_branch)return
  if(any(.not.ieee_is_finite([a%temperature(2),a%temperature(4),b%temperature(2),b%temperature(4), &
   a%dry_condensate_liquid_mm,b%dry_condensate_liquid_mm,a%dry_condensate_ice_mm,b%dry_condensate_ice_mm])))return
  if(min(a%temperature(2),a%temperature(4),b%temperature(2),b%temperature(4))<=0)return
  if(a%dry_condensate_ice_mm/=0.or.b%dry_condensate_ice_mm/=0)return
  if(min(a%dry_condensate_liquid_mm,b%dry_condensate_liquid_mm)<0)return
  eligible=.true.
 end function
end module
