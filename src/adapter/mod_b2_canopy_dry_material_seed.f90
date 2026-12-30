! Caller-local numerical guesses only; never a physical/accepted material receipt.
! Native signed allocation owns the amount. Existing donor phase fractions and
! temperature own its interpretation; an unidentified new phase is refused.
module mod_b2_canopy_dry_material_seed
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_canopy_interval,only:b2_canopy_interval_result_t,trial_b2_canopy_signed_interval,B2_CANOPY_OK
 implicit none
 private
 integer,parameter,public::B2_DRY_SEED_OK=0,B2_DRY_SEED_INPUT=1,B2_DRY_SEED_ALLOCATION=2, &
  B2_DRY_SEED_UNKNOWN_PHASE=3,B2_DRY_SEED_ARITHMETIC=4
 type,public::b2_canopy_dry_seed_t
  logical::available=.false.,repacked=.false.
  integer::status=B2_DRY_SEED_INPUT
  real(real64)::liquid_mm=0,ice_mm=0,dry_c=0,allocation_dry_mm=0
 end type
 public::trial_b2_canopy_dry_material_seed
contains
 pure subroutine trial_b2_canopy_dry_material_seed(s0,precipitation,old_wet_demand,new_wet_demand, &
  dry_demand,capacity,old_liquid,old_ice,dry_c,result)
  real(real64),intent(in)::s0,precipitation,old_wet_demand,new_wet_demand,dry_demand,capacity
  real(real64),intent(in)::old_liquid,old_ice,dry_c
  type(b2_canopy_dry_seed_t),intent(out)::result
  type(b2_canopy_interval_result_t)::allocation
  real(real128)::old_total,amount
  result=b2_canopy_dry_seed_t()
  if(any(.not.ieee_is_finite([s0,precipitation,old_wet_demand,new_wet_demand,dry_demand, &
    capacity,old_liquid,old_ice,dry_c])))return
  if(capacity<=0.or.s0<0.or.s0>capacity.or.precipitation<0.or.dry_demand>0)return
  if(min(old_liquid,old_ice)<0)return
  result%dry_c=dry_c
  ! Identity packing preserves every original IEEE word; ordinary native owners
  ! retain authority to validate the original material receipt itself.
  if(new_wet_demand==old_wet_demand)then
   result%liquid_mm=old_liquid;result%ice_mm=old_ice
   result%available=.true.;result%status=B2_DRY_SEED_OK;return
  endif
  result%status=B2_DRY_SEED_ALLOCATION
  call trial_b2_canopy_signed_interval(s0,precipitation,new_wet_demand,dry_demand,capacity,allocation)
  if(allocation%status/=B2_CANOPY_OK)return
  if(.not.ieee_is_finite(allocation%dry_condensation_mm).or.allocation%dry_condensation_mm<0)return
  result%allocation_dry_mm=allocation%dry_condensation_mm
  if(result%allocation_dry_mm==0)then
   result%available=.true.;result%repacked=.true.;result%status=B2_DRY_SEED_OK;return
  endif
  result%status=B2_DRY_SEED_UNKNOWN_PHASE
  if(max(old_liquid,old_ice)==0)return
  old_total=real(old_liquid,real128)+real(old_ice,real128)
  amount=real(result%allocation_dry_mm,real128)
  ! Compute the minority component first, retaining representable tiny phases;
  ! the majority is its complement. Quad arithmetic prevents ratio overflow or
  ! subnormal-total underflow. There is no material/Cp/temperature floor.
  if(old_liquid>=old_ice)then
   result%ice_mm=real(amount*real(old_ice,real128)/old_total,real64)
   result%liquid_mm=result%allocation_dry_mm-result%ice_mm
  else
   result%liquid_mm=real(amount*real(old_liquid,real128)/old_total,real64)
   result%ice_mm=result%allocation_dry_mm-result%liquid_mm
  endif
  result%status=B2_DRY_SEED_ARITHMETIC
  if(any(.not.ieee_is_finite([result%liquid_mm,result%ice_mm])))return
  if(min(result%liquid_mm,result%ice_mm)<0)return
  result%available=.true.;result%repacked=.true.;result%status=B2_DRY_SEED_OK
 end subroutine
end module
