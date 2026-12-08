! Explicit dry, massless, warm leaf trial. No implicit whole-crop heat claim.
module mod_dry_canopy_energy19
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 integer,parameter,public::E19_OK=0,E19_INPUT=1901,E19_DOMAIN=1902,E19_MASS=1903,E19_UNANCHORED=1904,E19_ENERGY=1905
 type,public::dry_canopy19_request_t
  real(real64)::radiation=0d0,air_contact=0d0,air_temperature=0d0,transpiration=0d0
  real(real64)::temperature_range(2)=0d0
  real(real64),allocatable::root_withdrawal(:),soil_withdrawal(:),donor_temperature(:)
  logical::forcing_available=.false.,actual_water_owned=.false.,donors_available=.false.
  logical::caloric_range_available=.false.
  logical::dry_massless_warm_leaf_declared=.false.,other_heat_or_storage_active=.false.
 end type
 type,public::dry_canopy19_result_t
  integer::status=E19_INPUT
  logical::produced=.false.,complete_for_declared_leaf=.false.,whole_crop_energy_complete=.false.,full_swap_energy_complete=.false.
  real(real64)::leaf_temperature=0d0,root_energy=0d0,air_energy=0d0,vapor_energy=0d0,mass_residual=0d0,energy_residual=0d0
 end type
 public::trial_dry_canopy19
contains
 pure subroutine trial_dry_canopy19(r,result)
  type(dry_canopy19_request_t),intent(in)::r
  type(dry_canopy19_result_t),intent(out)::result
  real(real128)::root,mass,scale,temperature,denominator,air,vapor,residual
  integer::i,n
  result=dry_canopy19_result_t()
  if(.not.r%forcing_available.or..not.r%actual_water_owned.or..not.r%donors_available.or..not.r%caloric_range_available)return
  result%status=E19_DOMAIN
  if(.not.r%dry_massless_warm_leaf_declared.or.r%other_heat_or_storage_active)return
  result%status=E19_INPUT
  if(.not.allocated(r%root_withdrawal).or..not.allocated(r%soil_withdrawal).or..not.allocated(r%donor_temperature))return
  n=size(r%root_withdrawal)
  if(n<1.or.size(r%soil_withdrawal)/=n.or.size(r%donor_temperature)/=n)return
  if(any(.not.ieee_is_finite([r%radiation,r%air_contact,r%air_temperature,r%transpiration])))return
  if(r%air_contact<0d0.or.r%transpiration<0d0)return
  if(any(.not.ieee_is_finite(r%temperature_range)))return
  if(r%temperature_range(1)<0d0.or.r%temperature_range(2)<=r%temperature_range(1))return
  if(any(.not.ieee_is_finite(r%root_withdrawal)).or.any(.not.ieee_is_finite(r%soil_withdrawal)).or. &
    any(.not.ieee_is_finite(r%donor_temperature)))return
  if(any(r%root_withdrawal<0d0).or.any(r%soil_withdrawal<0d0))return
  result%status=E19_MASS
  if(any(r%root_withdrawal>r%soil_withdrawal))return
  root=0;mass=-real(r%transpiration,real128);scale=real(r%transpiration,real128)
  do i=1,n
   mass=mass+real(r%root_withdrawal(i),real128);scale=scale+real(r%root_withdrawal(i),real128)
   root=root+real(4.18d0,real128)*real(r%root_withdrawal(i),real128)*real(r%donor_temperature(i),real128)
  enddo
  if(abs(mass)>min(1.0e-10_real128,128*real(epsilon(1d0),real128)*max(real(tiny(1d0),real128),scale)))return
  result%status=E19_DOMAIN
  if(any(r%donor_temperature<r%temperature_range(1)).or.any(r%donor_temperature>r%temperature_range(2)))return
  denominator=real(r%air_contact,real128)+real(1.819d0,real128)*real(r%transpiration,real128)
  result%status=E19_UNANCHORED
  if(denominator<=0)return
  temperature=(real(r%radiation,real128)+real(r%air_contact,real128)*real(r%air_temperature,real128)+root- &
    real(2501d0,real128)*real(r%transpiration,real128))/denominator
  ! Publish binary64 temperature only after checking its actual rounded ledger.
  temperature=real(real(temperature,real64),real128)
  result%status=E19_DOMAIN
  if(.not.ieee_is_finite(temperature))return
  if(temperature<real(r%temperature_range(1),real128).or.temperature>real(r%temperature_range(2),real128))return
  air=real(r%air_contact,real128)*(real(r%air_temperature,real128)-temperature)
  vapor=real(r%transpiration,real128)*(real(2501d0,real128)+real(1.819d0,real128)*temperature)
  residual=real(r%radiation,real128)+air+root-vapor
  result%status=E19_ENERGY
  if(.not.ieee_is_finite(residual).or.abs(residual)>1.0e-9_real128)return
  result%leaf_temperature=real(temperature,real64);result%root_energy=real(root,real64)
  result%air_energy=real(air,real64);result%vapor_energy=real(vapor,real64)
  result%mass_residual=real(mass,real64);result%energy_residual=real(residual,real64)
  result%status=E19_OK;result%produced=.true.;result%complete_for_declared_leaf=.true.
 end subroutine
end module
