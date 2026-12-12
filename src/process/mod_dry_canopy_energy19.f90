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
 type,public::instantaneous_canopy22_request_t
  type(dry_canopy19_request_t)::leaf
  real(real64)::interception_in=0d0,interception_vapor=0d0,rain_temperature=0d0
  logical::actual_interception_owned=.false.,rain_donor_available=.false.
  logical::instantaneous_warm_massless_leaf_declared=.false.
 end type
 type,public::instantaneous_canopy22_result_t
  integer::status=E19_INPUT
  logical::produced=.false.,complete_for_declared_instantaneous_leaf=.false.
  logical::whole_crop_energy_complete=.false.,full_swap_energy_complete=.false.
  type(dry_canopy19_result_t)::leaf
  real(real64)::interception_mass_residual=0d0,intercepted_rain_energy=0d0,intercepted_vapor_energy=0d0
 end type
 type,public::finite_canopy24_request_t
  type(dry_canopy19_request_t)::leaf
  real(real64)::interception_in=0d0,interception_vapor=0d0,rain_temperature=0d0
  real(real64)::water0=0d0,water1=0d0,temperature0=0d0
  logical::actual_interception_owned=.false.,rain_donor_available=.false.
  logical::actual_inventory_owned=.false.,initial_temperature_available=.false.
  logical::finite_water_warm_leaf_declared=.false.
 end type
 type,public::finite_canopy24_result_t
  integer::status=E19_INPUT
  logical::produced=.false.,complete_for_declared_finite_water_leaf=.false.
  logical::whole_crop_energy_complete=.false.,full_swap_energy_complete=.false.
  type(dry_canopy19_result_t)::leaf
  real(real64)::interception_mass_residual=0d0,intercepted_rain_energy=0d0,intercepted_vapor_energy=0d0
  real(real64)::storage_initial=0d0,storage_final=0d0,storage_change=0d0
 end type
 public::trial_dry_canopy19,trial_instantaneous_canopy22,trial_finite_canopy24
contains
 pure subroutine trial_dry_canopy19(r,result)
  type(dry_canopy19_request_t),intent(in)::r
  type(dry_canopy19_result_t),intent(out)::result
  call trial_canopy22_core(r,result,r%dry_massless_warm_leaf_declared,.false.,0d0,0d0,0d0)
 end subroutine

 pure subroutine trial_instantaneous_canopy22(r,result)
  type(instantaneous_canopy22_request_t),intent(in)::r
  type(instantaneous_canopy22_result_t),intent(out)::result
  type(dry_canopy19_result_t)::leaf
  result=instantaneous_canopy22_result_t()
  if(.not.r%actual_interception_owned.or..not.r%rain_donor_available)return
  result%status=E19_DOMAIN
  if(.not.r%instantaneous_warm_massless_leaf_declared.or.r%leaf%dry_massless_warm_leaf_declared)return
  call trial_canopy22_core(r%leaf,leaf,r%instantaneous_warm_massless_leaf_declared,.true., &
   r%interception_in,r%interception_vapor,r%rain_temperature)
  result%status=leaf%status
  if(.not.leaf%produced)return
  result%leaf=leaf;result%leaf%complete_for_declared_leaf=.false.
  result%interception_mass_residual=real(real(r%interception_in,real128)-real(r%interception_vapor,real128),real64)
  result%intercepted_rain_energy=real(real(4.18d0,real128)*real(r%interception_in,real128)*real(r%rain_temperature,real128),real64)
  result%intercepted_vapor_energy=real(real(r%interception_vapor,real128)*(real(2501d0,real128)+ &
   real(1.819d0,real128)*real(leaf%leaf_temperature,real128)),real64)
  result%produced=.true.;result%complete_for_declared_instantaneous_leaf=.true.
 end subroutine

 pure subroutine trial_finite_canopy24(r,result)
  type(finite_canopy24_request_t),intent(in)::r
  type(finite_canopy24_result_t),intent(out)::result
  type(dry_canopy19_result_t)::leaf
  real(real128)::storage0,storage1
  result=finite_canopy24_result_t()
  if(.not.r%actual_interception_owned.or..not.r%rain_donor_available.or. &
   .not.r%actual_inventory_owned.or..not.r%initial_temperature_available)return
  result%status=E19_DOMAIN
  if(.not.r%finite_water_warm_leaf_declared.or.r%leaf%dry_massless_warm_leaf_declared)return
  call trial_canopy22_core(r%leaf,leaf,r%finite_water_warm_leaf_declared,.true., &
   r%interception_in,r%interception_vapor,r%rain_temperature,r)
  result%status=leaf%status
  if(.not.leaf%produced)return
  result%leaf=leaf;result%leaf%complete_for_declared_leaf=.false.
  result%interception_mass_residual=real(real(r%interception_in,real128)-real(r%interception_vapor,real128)- &
   (real(r%water1,real128)-real(r%water0,real128)),real64)
  result%intercepted_rain_energy=real(real(4.18d0,real128)*real(r%interception_in,real128)*real(r%rain_temperature,real128),real64)
  result%intercepted_vapor_energy=real(real(r%interception_vapor,real128)*(real(2501d0,real128)+ &
   real(1.819d0,real128)*real(leaf%leaf_temperature,real128)),real64)
  storage0=real(4.18d0,real128)*real(r%water0,real128)*real(r%temperature0,real128)
  storage1=real(4.18d0,real128)*real(r%water1,real128)*real(leaf%leaf_temperature,real128)
  result%storage_initial=real(storage0,real64);result%storage_final=real(storage1,real64)
  result%storage_change=real(storage1-storage0,real64)
  result%produced=.true.;result%complete_for_declared_finite_water_leaf=.true.
 end subroutine

 pure subroutine trial_canopy22_core(r,result,domain_declared,wet_enabled,interception_in,interception_vapor,rain_temperature,finite)
  type(dry_canopy19_request_t),intent(in)::r
  type(dry_canopy19_result_t),intent(out)::result
  logical,intent(in)::domain_declared,wet_enabled
  real(real64),intent(in)::interception_in,interception_vapor,rain_temperature
  type(finite_canopy24_request_t),intent(in),optional::finite
  real(real128)::initial_storage,storage_change
  real(real128)::root,mass,scale,temperature,denominator,air,vapor,residual,rain,interception_mass,interception_scale
  integer::i,n
  result=dry_canopy19_result_t()
  initial_storage=0;storage_change=0
  if(.not.r%forcing_available.or..not.r%actual_water_owned.or..not.r%donors_available.or..not.r%caloric_range_available)return
  result%status=E19_DOMAIN
  if(.not.domain_declared.or.r%other_heat_or_storage_active)return
  result%status=E19_INPUT
  if(.not.allocated(r%root_withdrawal).or..not.allocated(r%soil_withdrawal).or..not.allocated(r%donor_temperature))return
  n=size(r%root_withdrawal)
  if(n<1.or.size(r%soil_withdrawal)/=n.or.size(r%donor_temperature)/=n)return
  if(any(.not.ieee_is_finite([r%radiation,r%air_contact,r%air_temperature,r%transpiration])))return
  if(r%air_contact<0d0.or.r%transpiration<0d0)return
  if(wet_enabled)then
   if(any(.not.ieee_is_finite([interception_in,interception_vapor,rain_temperature])))return
   if(interception_in<0d0.or.interception_vapor<0d0)return
  endif
  if(present(finite))then
   if(.not.wet_enabled)return
   if(any(.not.ieee_is_finite([finite%water0,finite%water1,finite%temperature0])))return
   if(finite%water0<0d0.or.finite%water1<0d0)return
  endif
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
  if(wet_enabled)then
   interception_mass=real(interception_in,real128)-real(interception_vapor,real128)
   interception_scale=real(interception_in,real128)+real(interception_vapor,real128)
   if(present(finite))then
    interception_mass=interception_mass-(real(finite%water1,real128)-real(finite%water0,real128))
    interception_scale=interception_scale+real(finite%water0,real128)+real(finite%water1,real128)
   endif
   if(abs(interception_mass)>min(1.0e-10_real128,128*real(epsilon(1d0),real128)* &
     max(real(tiny(1d0),real128),interception_scale)))return
  endif
  result%status=E19_DOMAIN
  if(any(r%donor_temperature<r%temperature_range(1)).or.any(r%donor_temperature>r%temperature_range(2)))return
  if(present(finite))then
   if(finite%temperature0<r%temperature_range(1).or.finite%temperature0>r%temperature_range(2))return
  endif
  if(wet_enabled.and.interception_in>0d0)then
   if(rain_temperature<r%temperature_range(1).or.rain_temperature>r%temperature_range(2))return
  endif
  denominator=real(r%air_contact,real128)+real(1.819d0,real128)*real(r%transpiration,real128)
  if(wet_enabled)denominator=denominator+real(1.819d0,real128)*real(interception_vapor,real128)
  if(present(finite))then
   denominator=denominator+real(4.18d0,real128)*real(finite%water1,real128)
   initial_storage=real(4.18d0,real128)*real(finite%water0,real128)*real(finite%temperature0,real128)
  endif
  result%status=E19_UNANCHORED
  if(denominator<=0)return
  if(wet_enabled)then
   rain=real(4.18d0,real128)*real(interception_in,real128)*real(rain_temperature,real128)
   temperature=(real(r%radiation,real128)+real(r%air_contact,real128)*real(r%air_temperature,real128)+root+rain- &
    real(2501d0,real128)*real(r%transpiration,real128)-real(2501d0,real128)*real(interception_vapor,real128))/denominator
  else
  temperature=(real(r%radiation,real128)+real(r%air_contact,real128)*real(r%air_temperature,real128)+root- &
    real(2501d0,real128)*real(r%transpiration,real128))/denominator
  endif
  ! Prior inventory contributes through the same linear scalar denominator.
  if(present(finite))temperature=temperature+initial_storage/denominator
  ! Publish binary64 temperature only after checking its actual rounded ledger.
  temperature=real(real(temperature,real64),real128)
  result%status=E19_DOMAIN
  if(.not.ieee_is_finite(temperature))return
  if(temperature<real(r%temperature_range(1),real128).or.temperature>real(r%temperature_range(2),real128))return
  air=real(r%air_contact,real128)*(real(r%air_temperature,real128)-temperature)
  vapor=real(r%transpiration,real128)*(real(2501d0,real128)+real(1.819d0,real128)*temperature)
  if(wet_enabled)vapor=vapor+real(interception_vapor,real128)*(real(2501d0,real128)+real(1.819d0,real128)*temperature)
  residual=real(r%radiation,real128)+air+root-vapor
  if(wet_enabled)residual=residual+rain
  if(present(finite))then
   storage_change=real(4.18d0,real128)*real(finite%water1,real128)*temperature-initial_storage
   residual=residual-storage_change
  endif
  result%status=E19_ENERGY
  if(.not.ieee_is_finite(residual).or.abs(residual)>1.0e-9_real128)return
  result%leaf_temperature=real(temperature,real64);result%root_energy=real(root,real64)
  result%air_energy=real(air,real64);result%vapor_energy=real(vapor,real64)
  result%mass_residual=real(mass,real64);result%energy_residual=real(residual,real64)
  result%status=E19_OK;result%produced=.true.;result%complete_for_declared_leaf=.true.
 end subroutine
end module
