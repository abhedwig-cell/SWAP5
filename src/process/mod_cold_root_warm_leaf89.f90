! Isolated opt-in algebraic warm dry leaf with explicitly known cold LIQUID donors.
! Existing19 entries and all original/default B1 bodies remain unchanged.
module mod_cold_root_warm_leaf89
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_dry_canopy_energy19,only:dry_canopy19_request_t,dry_canopy19_result_t,trial_dry_canopy19,E19_OK
 implicit none
 private
 integer,parameter,public::CL89_OK=0,CL89_INPUT=8901,CL89_DOMAIN=8902,CL89_MASS=8903,CL89_UNANCHORED=8904,CL89_ENERGY=8905,CL89_PARENT=8906
 type,public::cold_root_leaf89_request_t
  type(dry_canopy19_request_t)::leaf
  logical,allocatable::donor_liquid_known(:)
  real(real64)::donor_temperature_range_C(2)=0
  logical::instantaneous_liquid_root_transport_declared=.false.
 end type
 type,public::cold_root_leaf89_result_t
  integer::status=CL89_INPUT,parent_status=0
  logical::produced=.false.,complete_for_declared_cold_root_warm_leaf=.false.
  logical::legacy_warm_entry_reused=.false.
  logical::whole_crop_energy_complete=.false.,full_swap_energy_complete=.false.
  type(dry_canopy19_result_t)::leaf
 end type
 public::trial_cold_root_leaf89
contains
 pure subroutine trial_cold_root_leaf89(r,result)
  type(cold_root_leaf89_request_t),intent(in)::r
  type(cold_root_leaf89_result_t),intent(out)::result
  type(dry_canopy19_result_t)::candidate
  real(real128)::root,mass,scale,denominator,temperature,air,vapor,residual
  integer::i,n
  result=cold_root_leaf89_result_t();candidate=dry_canopy19_result_t()
  if(.not.r%leaf%forcing_available.or..not.r%leaf%actual_water_owned.or. &
   .not.r%leaf%donors_available.or..not.r%leaf%caloric_range_available)return
  result%status=CL89_DOMAIN
  if(.not.r%instantaneous_liquid_root_transport_declared.or. &
   .not.r%leaf%dry_massless_warm_leaf_declared.or.r%leaf%other_heat_or_storage_active)return
  result%status=CL89_INPUT
  if(.not.allocated(r%donor_liquid_known).or..not.allocated(r%leaf%root_withdrawal).or. &
   .not.allocated(r%leaf%soil_withdrawal).or..not.allocated(r%leaf%donor_temperature))return
  n=size(r%leaf%root_withdrawal)
  if(n/=2.or.size(r%leaf%soil_withdrawal)/=n.or.size(r%leaf%donor_temperature)/=n.or.size(r%donor_liquid_known)/=n)return
  if(any(.not.ieee_is_finite([r%leaf%radiation,r%leaf%air_contact,r%leaf%air_temperature,r%leaf%transpiration])))return
  if(any(.not.ieee_is_finite(r%leaf%temperature_range)).or.any(.not.ieee_is_finite(r%donor_temperature_range_C)))return
  if(any(.not.ieee_is_finite(r%leaf%root_withdrawal)).or.any(.not.ieee_is_finite(r%leaf%soil_withdrawal)).or. &
   any(.not.ieee_is_finite(r%leaf%donor_temperature)))return
  result%status=CL89_DOMAIN
  if(.not.all(r%donor_liquid_known))return
  if(any(r%leaf%temperature_range/=[0d0,50d0]).or.any(r%donor_temperature_range_C/=[-20d0,20d0]))return
  if(any(r%leaf%donor_temperature<r%donor_temperature_range_C(1)).or. &
   any(r%leaf%donor_temperature>r%donor_temperature_range_C(2)))return
  result%status=CL89_INPUT
  if(r%leaf%air_contact<0.or.r%leaf%transpiration<0)return
  if(any(r%leaf%root_withdrawal<0).or.any(r%leaf%soil_withdrawal<0))return
  result%status=CL89_MASS
  if(any(r%leaf%root_withdrawal>r%leaf%soil_withdrawal))return
  root=0;mass=-real(r%leaf%transpiration,real128);scale=real(r%leaf%transpiration,real128)
  do i=1,n
   mass=mass+real(r%leaf%root_withdrawal(i),real128);scale=scale+real(r%leaf%root_withdrawal(i),real128)
   root=root+real(4.18d0,real128)*real(r%leaf%root_withdrawal(i),real128)*real(r%leaf%donor_temperature(i),real128)
  enddo
  if(abs(mass)>min(1.0e-10_real128,128*real(epsilon(1d0),real128)*max(real(tiny(1d0),real128),scale)))return
  if(all(r%leaf%donor_temperature>=r%leaf%temperature_range(1)).and. &
   all(r%leaf%donor_temperature<=r%leaf%temperature_range(2)))then
   ! Preserve the existing numerical entry, rather than recalculate its warm route.
   call trial_dry_canopy19(r%leaf,candidate)
   result%status=CL89_PARENT;result%parent_status=candidate%status
   if(candidate%status/=E19_OK.or..not.candidate%produced)return
   result%leaf=candidate;result%legacy_warm_entry_reused=.true.
  else
   denominator=real(r%leaf%air_contact,real128)+real(1.819d0,real128)*real(r%leaf%transpiration,real128)
   result%status=CL89_UNANCHORED
   if(denominator<=0)return
   temperature=(real(r%leaf%radiation,real128)+real(r%leaf%air_contact,real128)*real(r%leaf%air_temperature,real128)+root- &
    real(2501d0,real128)*real(r%leaf%transpiration,real128))/denominator
   result%status=CL89_DOMAIN
   if(.not.ieee_is_finite(temperature))return
   if(abs(temperature)>real(huge(1d0),real128))return
   temperature=real(real(temperature,real64),real128)
   if(.not.ieee_is_finite(temperature))return
   if(temperature<real(r%leaf%temperature_range(1),real128).or.temperature>real(r%leaf%temperature_range(2),real128))return
   air=real(r%leaf%air_contact,real128)*(real(r%leaf%air_temperature,real128)-temperature)
   vapor=real(r%leaf%transpiration,real128)*(real(2501d0,real128)+real(1.819d0,real128)*temperature)
   residual=real(r%leaf%radiation,real128)+air+root-vapor
   result%status=CL89_ENERGY
   if(.not.ieee_is_finite(residual).or.abs(residual)>1.0e-9_real128)return
   candidate%leaf_temperature=real(temperature,real64);candidate%root_energy=real(root,real64)
   candidate%air_energy=real(air,real64);candidate%vapor_energy=real(vapor,real64)
   candidate%mass_residual=real(mass,real64);candidate%energy_residual=real(residual,real64)
   candidate%status=E19_OK;candidate%produced=.true.;candidate%complete_for_declared_leaf=.true.
   result%leaf=candidate
  endif
  result%status=CL89_OK;result%produced=.true.;result%complete_for_declared_cold_root_warm_leaf=.true.
 end subroutine
end module
