! Optional sensible-energy stock; no default B1 or whole-crop promotion.
module mod_finite_canopy_tissue117
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_dry_canopy_energy19,only:finite_canopy24_request_t,finite_canopy24_result_t,trial_finite_canopy24
 implicit none
 private
 integer,parameter,public::CT117_OK=0,CT117_INPUT=11701,CT117_DOMAIN=11702
 integer,parameter,public::CT117_IDENTITY=11703,CT117_MASS=11704,CT117_UNANCHORED=11705,CT117_ENERGY=11706
 type,public::finite_tissue117_request_t
  type(finite_canopy24_request_t)::water
  logical::finite_tissue_domain_declared=.false.,material_inventory_owned=.false.,material_ports_owned=.false.
  logical::caloric_properties_available=.false.,chemical_energy_active=.false.,other_heat_or_storage_active=.false.
  character(64)::caloric_identity='',inventory_caloric_identity='',port_caloric_identity=''
  real(real64)::heat_capacity_J_g_K=0d0
  real(real64)::mass0_g_cm2=0d0,mass1_g_cm2=0d0,in_g_cm2=0d0,out_g_cm2=0d0
  real(real64)::temperature0_C=0d0,in_temperature_C=0d0
 end type
 type,public::finite_tissue117_result_t
  integer::status=CT117_INPUT,parent_status=0
  logical::produced=.false.,complete_for_declared_sensible_inventory=.false.,zero_material_limit_reused=.false.
  logical::whole_crop_energy_complete=.false.,full_swap_energy_complete=.false.
  type(finite_canopy24_result_t)::legacy_zero_result
  real(real64)::temperature_C=0d0,root_energy=0d0,air_energy=0d0,rain_energy=0d0,vapor_energy=0d0
  real(real64)::water_storage0=0d0,water_storage1=0d0,water_storage_change=0d0
  real(real64)::material_storage0=0d0,material_storage1=0d0,material_storage_change=0d0
  real(real64)::material_in_energy=0d0,material_out_energy=0d0
  real(real64)::root_mass_residual=0d0,water_mass_residual=0d0,material_mass_residual=0d0,energy_residual=0d0
 end type
 public::trial_finite_tissue117
contains
 pure logical function identity_known(s)
  character(*),intent(in)::s
  integer::i
  identity_known=.false.
  if(len_trim(s)/=64)return
  do i=1,64
   if(index('0123456789abcdefABCDEF',s(i:i))==0)return
  enddo
  identity_known=.true.
 end function

 pure logical function mass_closed(residual,scale)
  real(real128),intent(in)::residual,scale
  mass_closed=abs(residual)<=min(1.0e-10_real128,128*real(epsilon(1d0),real128)* &
   max(real(tiny(1d0),real128),scale))
 end function

 pure subroutine trial_finite_tissue117(r,out)
  type(finite_tissue117_request_t),intent(in)::r
  type(finite_tissue117_result_t),intent(out)::out
  type(finite_canopy24_result_t)::old
  real(real128)::root_mass,water_mass,dry_mass,scale,root,air,rain,vapor
  real(real128)::wet0,wet1,dry0,dry1,in_heat,out_heat,denominator,t,residual,cp
  integer::n,i
  out=finite_tissue117_result_t()
  out%status=CT117_DOMAIN
  if(.not.r%finite_tissue_domain_declared.or.r%chemical_energy_active.or.r%other_heat_or_storage_active)return
  out%status=CT117_INPUT
  if(.not.r%material_inventory_owned.or..not.r%material_ports_owned)return
  if(any(.not.ieee_is_finite([r%mass0_g_cm2,r%mass1_g_cm2,r%in_g_cm2,r%out_g_cm2])))return
  if(any([r%mass0_g_cm2,r%mass1_g_cm2,r%in_g_cm2,r%out_g_cm2]<0d0))return
  ! Exact existing zero-material route, including its original refusals.
  if(all([r%mass0_g_cm2,r%mass1_g_cm2,r%in_g_cm2,r%out_g_cm2]==0d0))then
   call trial_finite_canopy24(r%water,old)
   out%legacy_zero_result=old
   out%status=old%status;out%parent_status=old%status;out%zero_material_limit_reused=.true.
   if(.not.old%produced)return
   out%temperature_C=old%leaf%leaf_temperature;out%root_energy=old%leaf%root_energy
   out%air_energy=old%leaf%air_energy;out%rain_energy=old%intercepted_rain_energy;out%vapor_energy=old%leaf%vapor_energy
   out%water_storage0=old%storage_initial;out%water_storage1=old%storage_final;out%water_storage_change=old%storage_change
   out%root_mass_residual=old%leaf%mass_residual;out%water_mass_residual=old%interception_mass_residual
   out%energy_residual=old%leaf%energy_residual
   out%produced=.true.;out%complete_for_declared_sensible_inventory=.true.;return
  endif
  if(.not.r%caloric_properties_available)return
  if(.not.ieee_is_finite(r%heat_capacity_J_g_K))return
  if(r%heat_capacity_J_g_K<=0d0)return
  if(any(.not.ieee_is_finite([r%temperature0_C,r%in_temperature_C])))return
  out%status=CT117_IDENTITY
  if(.not.identity_known(r%caloric_identity))return
  if(r%inventory_caloric_identity/=r%caloric_identity.or.r%port_caloric_identity/=r%caloric_identity)return
  out%status=CT117_INPUT
  if(.not.r%water%actual_interception_owned.or..not.r%water%rain_donor_available.or. &
     .not.r%water%actual_inventory_owned.or..not.r%water%initial_temperature_available)return
  if(.not.r%water%leaf%forcing_available.or..not.r%water%leaf%actual_water_owned.or. &
     .not.r%water%leaf%donors_available.or..not.r%water%leaf%caloric_range_available)return
  out%status=CT117_DOMAIN
  if(.not.r%water%finite_water_warm_leaf_declared.or.r%water%leaf%dry_massless_warm_leaf_declared.or. &
      r%water%leaf%other_heat_or_storage_active)return
  out%status=CT117_INPUT
  if(.not.allocated(r%water%leaf%root_withdrawal))return
  if(.not.allocated(r%water%leaf%soil_withdrawal))return
  if(.not.allocated(r%water%leaf%donor_temperature))return
  n=size(r%water%leaf%root_withdrawal)
  if(n<1.or.size(r%water%leaf%soil_withdrawal)/=n.or.size(r%water%leaf%donor_temperature)/=n)return
  if(any(.not.ieee_is_finite([r%water%leaf%radiation,r%water%leaf%air_contact,r%water%leaf%air_temperature, &
    r%water%leaf%transpiration,r%water%interception_in,r%water%interception_vapor,r%water%rain_temperature, &
    r%water%water0,r%water%water1,r%water%temperature0])))return
  if(any([r%water%leaf%air_contact,r%water%leaf%transpiration,r%water%interception_in, &
    r%water%interception_vapor,r%water%water0,r%water%water1]<0d0))return
  if(any(.not.ieee_is_finite(r%water%leaf%temperature_range)))return
  if(r%water%leaf%temperature_range(1)<0d0.or. &
    r%water%leaf%temperature_range(2)<=r%water%leaf%temperature_range(1))return
  if(any(.not.ieee_is_finite(r%water%leaf%root_withdrawal)).or. &
     any(.not.ieee_is_finite(r%water%leaf%soil_withdrawal)).or. &
     any(.not.ieee_is_finite(r%water%leaf%donor_temperature)))return
  if(any(r%water%leaf%root_withdrawal<0d0).or.any(r%water%leaf%soil_withdrawal<0d0))return
  out%status=CT117_MASS
  if(any(r%water%leaf%root_withdrawal>r%water%leaf%soil_withdrawal))return
  root_mass=-real(r%water%leaf%transpiration,real128);scale=real(r%water%leaf%transpiration,real128);root=0
  do i=1,n
   root_mass=root_mass+real(r%water%leaf%root_withdrawal(i),real128)
   scale=scale+real(r%water%leaf%root_withdrawal(i),real128)
   root=root+real(4.18d0,real128)*real(r%water%leaf%root_withdrawal(i),real128)*real(r%water%leaf%donor_temperature(i),real128)
  enddo
  if(.not.mass_closed(root_mass,scale))return
  water_mass=real(r%water%interception_in,real128)-real(r%water%interception_vapor,real128)- &
    (real(r%water%water1,real128)-real(r%water%water0,real128))
  scale=sum(real([r%water%interception_in,r%water%interception_vapor,r%water%water0,r%water%water1],real128))
  if(.not.mass_closed(water_mass,scale))return
  dry_mass=real(r%mass0_g_cm2,real128)+real(r%in_g_cm2,real128)-real(r%out_g_cm2,real128)-real(r%mass1_g_cm2,real128)
  scale=sum(real([r%mass0_g_cm2,r%mass1_g_cm2,r%in_g_cm2,r%out_g_cm2],real128))
  if(.not.mass_closed(dry_mass,scale))return
  out%status=CT117_DOMAIN
  if(any(r%water%leaf%donor_temperature<r%water%leaf%temperature_range(1)).or. &
     any(r%water%leaf%donor_temperature>r%water%leaf%temperature_range(2)))return
  if(r%water%temperature0<r%water%leaf%temperature_range(1).or. &
     r%water%temperature0>r%water%leaf%temperature_range(2))return
  if(r%water%interception_in>0d0)then
   if(r%water%rain_temperature<r%water%leaf%temperature_range(1).or. &
      r%water%rain_temperature>r%water%leaf%temperature_range(2))return
  endif
  if(r%mass0_g_cm2>0d0)then
   if(r%temperature0_C<r%water%leaf%temperature_range(1).or.r%temperature0_C>r%water%leaf%temperature_range(2))return
  endif
  if(r%in_g_cm2>0d0)then
   if(r%in_temperature_C<r%water%leaf%temperature_range(1).or.r%in_temperature_C>r%water%leaf%temperature_range(2))return
  endif
  cp=real(r%heat_capacity_J_g_K,real128)
  wet0=real(4.18d0,real128)*real(r%water%water0,real128)*real(r%water%temperature0,real128)
  dry0=cp*real(r%mass0_g_cm2,real128)*real(r%temperature0_C,real128)
  in_heat=cp*real(r%in_g_cm2,real128)*real(r%in_temperature_C,real128)
  rain=real(4.18d0,real128)*real(r%water%interception_in,real128)*real(r%water%rain_temperature,real128)
  denominator=real(r%water%leaf%air_contact,real128)+ &
   real(1.819d0,real128)*(real(r%water%leaf%transpiration,real128)+real(r%water%interception_vapor,real128))+ &
   real(4.18d0,real128)*real(r%water%water1,real128)+cp*(real(r%mass1_g_cm2,real128)+real(r%out_g_cm2,real128))
  out%status=CT117_UNANCHORED
  if(denominator<=0)return
  t=(real(r%water%leaf%radiation,real128)+real(r%water%leaf%air_contact,real128)* &
    real(r%water%leaf%air_temperature,real128)+root+rain+wet0+dry0+in_heat- &
    real(2501d0,real128)*(real(r%water%leaf%transpiration,real128)+real(r%water%interception_vapor,real128)))/denominator
  out%status=CT117_DOMAIN
  if(.not.ieee_is_finite(t))return
  if(abs(t)>real(huge(1d0),real128))return
  t=real(real(t,real64),real128)
  if(t<real(r%water%leaf%temperature_range(1),real128).or.t>real(r%water%leaf%temperature_range(2),real128))return
  air=real(r%water%leaf%air_contact,real128)*(real(r%water%leaf%air_temperature,real128)-t)
  vapor=(real(r%water%leaf%transpiration,real128)+real(r%water%interception_vapor,real128))* &
    (real(2501d0,real128)+real(1.819d0,real128)*t)
  wet1=real(4.18d0,real128)*real(r%water%water1,real128)*t
  dry1=cp*real(r%mass1_g_cm2,real128)*t;out_heat=cp*real(r%out_g_cm2,real128)*t
  residual=real(r%water%leaf%radiation,real128)+air+root+rain-vapor+in_heat-out_heat-(wet1-wet0)-(dry1-dry0)
  out%status=CT117_ENERGY
  if(.not.ieee_is_finite(residual).or.abs(residual)>1.0e-9_real128)return
  if(any(abs([root,air,rain,vapor,wet0,wet1,wet1-wet0,dry0,dry1,dry1-dry0, &
    in_heat,out_heat,root_mass,water_mass,dry_mass,residual])>real(huge(1d0),real128)))return
  out%temperature_C=real(t,real64);out%root_energy=real(root,real64);out%air_energy=real(air,real64)
  out%rain_energy=real(rain,real64);out%vapor_energy=real(vapor,real64)
  out%water_storage0=real(wet0,real64);out%water_storage1=real(wet1,real64);out%water_storage_change=real(wet1-wet0,real64)
  out%material_storage0=real(dry0,real64);out%material_storage1=real(dry1,real64)
  out%material_storage_change=real(dry1-dry0,real64);out%material_in_energy=real(in_heat,real64);out%material_out_energy=real(out_heat,real64)
  out%root_mass_residual=real(root_mass,real64);out%water_mass_residual=real(water_mass,real64)
  out%material_mass_residual=real(dry_mass,real64);out%energy_residual=real(residual,real64)
  out%status=CT117_OK;out%produced=.true.;out%complete_for_declared_sensible_inventory=.true.
 end subroutine
end module
