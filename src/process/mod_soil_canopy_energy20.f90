! One actual soil/skin solve and dry leaf; independent complete external ledger.
module mod_soil_canopy_energy20
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_energy08,only:soil_energy08_request_t,soil_energy08_result_t,E08_ENERGY_LIMIT
 use mod_bare_surface_energy15,only:bare_surface15_forcing_t,bare_surface15_result_t,trial_partitioned_soil_skin20
 use mod_dry_canopy_energy19,only:dry_canopy19_request_t,dry_canopy19_result_t,trial_dry_canopy19, &
  instantaneous_canopy22_request_t,instantaneous_canopy22_result_t,trial_instantaneous_canopy22, &
  finite_canopy24_request_t,finite_canopy24_result_t,trial_finite_canopy24
 use mod_pmdirect_swetr0_process,only:pmdirect_swetr0_weather_t,pmdirect_swetr0_site_t,pmdirect_swetr0_canopy_t, &
  pmdirect_swetr0_daily_result_t,pmdirect_swetr0_diagnostics_t,evaluate_pmdirect_canopy_partition19_daily
 implicit none
 private
 integer,parameter,public::E20_OK=0,E20_INPUT=2001,E20_DOMAIN=2002,E20_METEO=2003,E20_ROOT=2004,E20_SOIL=2005,E20_LEAF=2006,E20_ENERGY=2007
 type,public::soil_canopy20_request_t
  type(soil_energy08_request_t)::soil
  type(bare_surface15_forcing_t)::skin
  type(pmdirect_swetr0_weather_t)::weather
  type(pmdirect_swetr0_site_t)::site
  type(pmdirect_swetr0_canopy_t)::canopy
  real(real64),allocatable::root_withdrawal(:)
  real(real64)::transpiration=0d0,duration_days=0d0,temperature_range(2)=0d0
  logical::actual_root_water_owned=.false.,caloric_range_available=.false.,dry_massless_domain_declared=.false.
  logical::other_canopy_heat_or_storage_active=.false.
 end type
 type,public::soil_canopy20_result_t
  integer::status=E20_INPUT,soil_status=0,leaf_status=0
  logical::produced=.false.,complete_for_declared_soil_skin_leaf=.false.,full_swap_energy_complete=.false.
  logical::soil_trial_produced=.false.,leaf_trial_attempted=.false.
  type(soil_energy08_result_t)::soil
  type(dry_canopy19_result_t)::leaf
  real(real64)::skin_temperature=0d0,raw_net(3)=0d0,net(3)=0d0,contact(3)=0d0,air_temperature=0d0
  real(real64)::soil_storage_change=0d0,external_except_root=0d0,root_internal_energy=0d0
  real(real64)::skin_air_energy=0d0,skin_vapor_energy=0d0,rain_energy=0d0,runoff_energy=0d0
  real(real64)::combined_residual=0d0
 end type
 type,public::soil_canopy22_request_t
  type(soil_canopy20_request_t)::coupled
  real(real64)::interception_in=0d0,interception_vapor=0d0,rain_temperature=0d0
  logical::actual_interception_owned=.false.,rain_donor_available=.false.
  logical::instantaneous_warm_massless_leaf_declared=.false.
 end type
 type,public::soil_canopy22_result_t
  integer::status=E20_INPUT,soil_status=0,leaf_status=0
  logical::produced=.false.,complete_for_declared_soil_skin_instantaneous_leaf=.false.
  logical::soil_trial_produced=.false.,leaf_trial_attempted=.false.
  logical::whole_crop_energy_complete=.false.,full_swap_energy_complete=.false.
  type(soil_canopy20_result_t)::coupled
  type(instantaneous_canopy22_result_t)::canopy
 end type
 type,public::soil_canopy24_request_t
  type(soil_canopy20_request_t)::coupled
  real(real64)::interception_in=0d0,interception_vapor=0d0,rain_temperature=0d0
  real(real64)::water0=0d0,water1=0d0,temperature0=0d0
  logical::actual_interception_owned=.false.,rain_donor_available=.false.
  logical::actual_inventory_owned=.false.,initial_temperature_available=.false.
  logical::finite_water_warm_leaf_declared=.false.
 end type
 type,public::soil_canopy24_result_t
  integer::status=E20_INPUT,soil_status=0,leaf_status=0
  logical::produced=.false.,complete_for_declared_soil_skin_finite_water_leaf=.false.
  logical::soil_trial_produced=.false.,leaf_trial_attempted=.false.
  logical::whole_crop_energy_complete=.false.,full_swap_energy_complete=.false.
  type(soil_canopy20_result_t)::coupled
  type(finite_canopy24_result_t)::canopy
 end type
 public::trial_soil_canopy20,trial_soil_canopy22,trial_soil_canopy24
contains
 subroutine trial_soil_canopy20(r,result)
  type(soil_canopy20_request_t),intent(in)::r
  type(soil_canopy20_result_t),intent(out)::result
  type(instantaneous_canopy22_request_t)::unused
  type(instantaneous_canopy22_result_t)::discarded
  call trial_soil_canopy22_core(r,result,r%dry_massless_domain_declared,.false.,unused,discarded)
 end subroutine

 subroutine trial_soil_canopy22(r,result)
  type(soil_canopy22_request_t),intent(in)::r
  type(soil_canopy22_result_t),intent(out)::result
  type(soil_canopy20_result_t)::part
  type(instantaneous_canopy22_request_t)::wet
  type(instantaneous_canopy22_result_t)::candidate
  result=soil_canopy22_result_t()
  if(.not.r%actual_interception_owned.or..not.r%rain_donor_available)return
  result%status=E20_DOMAIN
  if(.not.r%instantaneous_warm_massless_leaf_declared.or.r%coupled%dry_massless_domain_declared)return
  wet%interception_in=r%interception_in;wet%interception_vapor=r%interception_vapor;wet%rain_temperature=r%rain_temperature
  wet%actual_interception_owned=r%actual_interception_owned;wet%rain_donor_available=r%rain_donor_available
  wet%instantaneous_warm_massless_leaf_declared=r%instantaneous_warm_massless_leaf_declared
  call trial_soil_canopy22_core(r%coupled,part,r%instantaneous_warm_massless_leaf_declared,.true.,wet,candidate)
  result%status=part%status;result%soil_status=part%soil_status;result%leaf_status=part%leaf_status
  result%soil_trial_produced=part%soil_trial_produced;result%leaf_trial_attempted=part%leaf_trial_attempted
  if(.not.part%produced)return
  result%coupled=part;result%coupled%complete_for_declared_soil_skin_leaf=.false.
  result%canopy=candidate;result%produced=.true.;result%complete_for_declared_soil_skin_instantaneous_leaf=.true.
 end subroutine

 subroutine trial_soil_canopy24(r,result)
  type(soil_canopy24_request_t),intent(in)::r
  type(soil_canopy24_result_t),intent(out)::result
  type(soil_canopy20_result_t)::part
  type(instantaneous_canopy22_request_t)::wet
  type(instantaneous_canopy22_result_t)::discarded
  type(finite_canopy24_request_t)::finite
  type(finite_canopy24_result_t)::candidate
  result=soil_canopy24_result_t()
  if(.not.r%actual_interception_owned.or..not.r%rain_donor_available.or. &
   .not.r%actual_inventory_owned.or..not.r%initial_temperature_available)return
  result%status=E20_DOMAIN
  if(.not.r%finite_water_warm_leaf_declared.or.r%coupled%dry_massless_domain_declared)return
  wet%interception_in=r%interception_in;wet%interception_vapor=r%interception_vapor;wet%rain_temperature=r%rain_temperature
  finite%interception_in=r%interception_in;finite%interception_vapor=r%interception_vapor;finite%rain_temperature=r%rain_temperature
  finite%water0=r%water0;finite%water1=r%water1;finite%temperature0=r%temperature0
  finite%actual_interception_owned=r%actual_interception_owned;finite%rain_donor_available=r%rain_donor_available
  finite%actual_inventory_owned=r%actual_inventory_owned;finite%initial_temperature_available=r%initial_temperature_available
  finite%finite_water_warm_leaf_declared=r%finite_water_warm_leaf_declared
  call trial_soil_canopy22_core(r%coupled,part,r%finite_water_warm_leaf_declared,.true.,wet,discarded,finite,candidate)
  result%status=part%status;result%soil_status=part%soil_status;result%leaf_status=part%leaf_status
  result%soil_trial_produced=part%soil_trial_produced;result%leaf_trial_attempted=part%leaf_trial_attempted
  if(.not.part%produced)return
  result%coupled=part;result%coupled%complete_for_declared_soil_skin_leaf=.false.
  result%canopy=candidate;result%produced=.true.;result%complete_for_declared_soil_skin_finite_water_leaf=.true.
 end subroutine

 subroutine trial_soil_canopy22_core(r,result,domain_declared,wet_enabled,wet_input,wet_result,finite_input,finite_result)
  type(soil_canopy20_request_t),intent(in)::r
  type(soil_canopy20_result_t),intent(out)::result
  logical,intent(in)::domain_declared,wet_enabled
  type(instantaneous_canopy22_request_t),intent(in)::wet_input
  type(instantaneous_canopy22_result_t),intent(out)::wet_result
  type(finite_canopy24_request_t),intent(in),optional::finite_input
  type(finite_canopy24_result_t),intent(out),optional::finite_result
  type(finite_canopy24_request_t)::finite_request
  type(instantaneous_canopy22_request_t)::wet_request
  type(bare_surface15_forcing_t)::f
  type(bare_surface15_result_t)::skin
  type(dry_canopy19_request_t)::leaf_request
  type(dry_canopy19_result_t)::leaf
  type(pmdirect_swetr0_daily_result_t)::daily
  type(pmdirect_swetr0_diagnostics_t)::diagnostics
  real(real64)::raw(3),net(3),contact(3),ta
  real(real128)::storage,external,cw,cg,c0,c1,air,rain,vapor,runoff,combined,root
  integer::i,n
  logical::available
  result=soil_canopy20_result_t()
  wet_result=instantaneous_canopy22_result_t()
  if(present(finite_input).neqv.present(finite_result))return
  if(present(finite_result))finite_result=finite_canopy24_result_t()
  result%status=E20_DOMAIN
  if(.not.domain_declared.or.r%other_canopy_heat_or_storage_active.or.r%skin%bare_massless_domain_declared)return
  result%status=E20_INPUT
  if(.not.r%actual_root_water_owned.or..not.r%caloric_range_available)return
  if(.not.ieee_is_finite(r%duration_days).or.r%duration_days<=0d0)return
  if(.not.ieee_is_finite(r%transpiration).or.r%transpiration<0d0)return
  if(.not.allocated(r%soil%material).or..not.allocated(r%soil%water_out).or..not.allocated(r%root_withdrawal))return
  n=size(r%soil%material)
  if(n<1.or.size(r%root_withdrawal)/=n.or.size(r%soil%water_out)/=n)return
  result%status=E20_ROOT
  if(any(.not.ieee_is_finite(r%root_withdrawal)).or.any(r%root_withdrawal<0d0))return
  if(any(.not.ieee_is_finite(r%soil%water_out)).or.any(r%root_withdrawal>r%soil%water_out))return
  result%status=E20_METEO
  call evaluate_pmdirect_canopy_partition19_daily(r%weather,r%site,r%canopy,daily,diagnostics,raw,net,contact,ta,available)
  if(.not.available)return
  f=r%skin
  f%radiation=net(1)*r%duration_days/1d4
  f%air_contact=contact(1)*r%duration_days*86400d0/1d4;f%air_temperature=ta
  ! Forcing ownership remains explicit; the query supplies atmospheric fields only.
  call trial_partitioned_soil_skin20(r%soil,f,domain_declared,skin)
  result%soil_status=skin%status;result%status=E20_SOIL
  if(.not.skin%produced)return
  result%soil_trial_produced=.true.
  leaf_request%radiation=net(2)*r%duration_days/1d4
  leaf_request%air_contact=contact(2)*r%duration_days*86400d0/1d4;leaf_request%air_temperature=ta
  leaf_request%transpiration=r%transpiration;leaf_request%root_withdrawal=r%root_withdrawal
  leaf_request%soil_withdrawal=r%soil%water_out
  ! This internal donor is the actual accepted soil candidate, never user Ti.
  leaf_request%donor_temperature=skin%soil%temperature
  leaf_request%temperature_range=r%temperature_range;leaf_request%caloric_range_available=r%caloric_range_available
  leaf_request%forcing_available=.true.;leaf_request%actual_water_owned=r%actual_root_water_owned
  leaf_request%donors_available=.true.;leaf_request%dry_massless_warm_leaf_declared=r%dry_massless_domain_declared
  leaf_request%other_heat_or_storage_active=r%other_canopy_heat_or_storage_active
  if(present(finite_input))then
   finite_request=finite_input;finite_request%leaf=leaf_request
   call trial_finite_canopy24(finite_request,finite_result)
   leaf=finite_result%leaf
   if(.not.finite_result%produced)leaf%status=finite_result%status
  else
  if(wet_enabled)then
   wet_request=wet_input;wet_request%leaf=leaf_request
   call trial_instantaneous_canopy22(wet_request,wet_result)
   leaf=wet_result%leaf
   if(.not.wet_result%produced)leaf%status=wet_result%status
  else
  call trial_dry_canopy19(leaf_request,leaf)
  endif
  endif
  result%leaf_trial_attempted=.true.;result%leaf_status=leaf%status;result%status=E20_LEAF
  if(.not.leaf%produced)return
  ! Independent complete external inventory: do not sum closing residual fields.
  cw=real(4.18d0,real128);cg=real(r%soil%material(1)%gas_heat_capacity_j_cm3_k,real128)
  storage=0;external=0;root=0
  do i=1,n
   c0=real(r%soil%material(i)%solid_heat_capacity_j_cm3_k,real128)+cw*real(r%soil%water0(i),real128)+ &
      cg*(real(r%soil%material(i)%theta_sat,real128)-real(r%soil%water0(i),real128))
   c1=real(r%soil%material(i)%solid_heat_capacity_j_cm3_k,real128)+cw*real(r%soil%water1(i),real128)+ &
      cg*(real(r%soil%material(i)%theta_sat,real128)-real(r%soil%water1(i),real128))
   storage=storage+real(r%soil%dz(i),real128)*(c1*real(skin%soil%temperature(i),real128)-c0*real(r%soil%temperature0(i),real128))
   if(r%soil%water_in(i)>0d0)external=external+cw*real(r%soil%water_in(i),real128)*real(r%soil%water_source_t(i),real128)
   if(r%soil%gas_in(i)>0d0)external=external+cg*real(r%soil%gas_in(i),real128)*real(r%soil%gas_source_t(i),real128)
   external=external-(cw*(real(r%soil%water_out(i),real128)-real(r%root_withdrawal(i),real128))+ &
      cg*real(r%soil%gas_out(i),real128))*real(skin%soil%temperature(i),real128)
   root=root+cw*real(r%root_withdrawal(i),real128)*real(skin%soil%temperature(i),real128)
  enddo
  external=external+real(r%soil%heat_into(2),real128)
  if(r%soil%contact(2)>0d0)external=external+real(r%soil%contact(2),real128)*(real(r%soil%contact_t(2),real128)-real(skin%soil%temperature(n),real128))
  if(r%soil%water_face(n+1)<0d0)then
   external=external-cw*real(r%soil%water_face(n+1),real128)*real(r%soil%water_boundary_t(2),real128)
  else
   external=external-cw*real(r%soil%water_face(n+1),real128)*real(skin%soil%temperature(n),real128)
  endif
  if(r%soil%gas_face(n+1)<0d0)then
   external=external-cg*real(r%soil%gas_face(n+1),real128)*real(r%soil%gas_boundary_t(2),real128)
  else
   external=external-cg*real(r%soil%gas_face(n+1),real128)*real(skin%soil%temperature(n),real128)
  endif
  air=real(f%air_contact,real128)*(real(f%air_temperature,real128)-real(skin%surface_temperature,real128))
  rain=cw*real(f%rain,real128)*real(f%rain_temperature,real128)
  vapor=real(f%evaporation,real128)*(real(2501d0,real128)+real(1.819d0,real128)*real(skin%surface_temperature,real128))
  runoff=cw*real(f%runoff,real128)*real(skin%surface_temperature,real128)
  combined=storage-external-real(f%radiation,real128)-air-rain+vapor+runoff- &
    real(leaf_request%radiation,real128)-real(leaf_request%air_contact,real128)* &
    (real(ta,real128)-real(leaf%leaf_temperature,real128))+real(r%transpiration,real128)* &
    (real(2501d0,real128)+real(1.819d0,real128)*real(leaf%leaf_temperature,real128))
  if(wet_enabled)then
   combined=combined-real(4.18d0,real128)*real(wet_input%interception_in,real128)*real(wet_input%rain_temperature,real128)+ &
    real(wet_input%interception_vapor,real128)*(real(2501d0,real128)+real(1.819d0,real128)*real(leaf%leaf_temperature,real128))
  endif
  if(present(finite_input))then
   combined=combined+cw*(real(finite_input%water1,real128)*real(leaf%leaf_temperature,real128)- &
    real(finite_input%water0,real128)*real(finite_input%temperature0,real128))
  endif
  result%status=E20_ENERGY
  if(.not.ieee_is_finite(combined).or.abs(combined)>real(E08_ENERGY_LIMIT,real128))return
  if(abs(root-real(leaf%root_energy,real128))>real(E08_ENERGY_LIMIT,real128))return
  result%soil=skin%soil;result%leaf=leaf;result%skin_temperature=skin%surface_temperature
  result%raw_net=raw;result%net=net;result%contact=contact;result%air_temperature=ta
  result%soil_storage_change=real(storage,real64);result%external_except_root=real(external,real64);result%root_internal_energy=real(root,real64)
  result%skin_air_energy=real(air,real64);result%rain_energy=real(rain,real64);result%skin_vapor_energy=real(vapor,real64);result%runoff_energy=real(runoff,real64)
  result%combined_residual=real(combined,real64);result%status=E20_OK;result%produced=.true.;result%complete_for_declared_soil_skin_leaf=.true.
 end subroutine
end module
