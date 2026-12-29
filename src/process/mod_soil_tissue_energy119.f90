! Optional actual soil/skin/tissue composition; all committed inputs immutable.
module mod_soil_tissue_energy119
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_energy08,only:soil_energy08_result_t,E08_ENERGY_LIMIT
 use mod_bare_surface_energy15,only:bare_surface15_forcing_t,bare_surface15_result_t,trial_partitioned_soil_skin20
 use mod_soil_canopy_energy20,only:soil_canopy20_request_t
 use mod_finite_canopy_tissue117,only:finite_tissue117_request_t,finite_tissue117_result_t
 use mod_finite_tissue_state118,only:tissue_state118_t,tissue_candidate118_t,trial_state118
 use mod_pmdirect_swetr0_process,only:pmdirect_swetr0_daily_result_t,pmdirect_swetr0_diagnostics_t, &
  evaluate_pmdirect_canopy_partition19_daily
 implicit none
 private
 integer,parameter,public::ST119_OK=0,ST119_INPUT=11901,ST119_DOMAIN=11902,ST119_ROOT=11903, &
  ST119_METEO=11904,ST119_SOIL=11905,ST119_TISSUE=11906,ST119_ENERGY=11907
 type,public::soil_tissue119_request_t
  type(soil_canopy20_request_t)::coupled
  type(finite_tissue117_request_t)::tissue
  real(real64)::time0=0d0,time1=0d0
  logical::declared_warm_soil_skin_tissue_domain=.false.
 end type
 type,public::soil_tissue119_result_t
  integer::status=ST119_INPUT,soil_status=0,tissue_status=0
  logical::produced=.false.,soil_trial_produced=.false.,tissue_trial_attempted=.false.
  logical::complete_for_declared_sensible_inventory=.false.
  logical::whole_crop_energy_complete=.false.,full_swap_energy_complete=.false.,joint_native_publication_qualified=.false.
  type(soil_energy08_result_t)::soil
  type(finite_tissue117_result_t)::tissue
  type(tissue_candidate118_t)::tissue_candidate
  real(real64)::skin_temperature=0d0,raw_net(3)=0d0,net(3)=0d0,contact(3)=0d0,air_temperature=0d0
  real(real64)::soil_storage_change=0d0,external_except_root=0d0,root_internal_energy=0d0
  real(real64)::skin_air_energy=0d0,skin_vapor_energy=0d0,rain_energy=0d0,runoff_energy=0d0
  real(real64)::combined_residual=0d0
 end type
 public::trial_soil_tissue119
contains
 subroutine trial_soil_tissue119(r,state,result)
  type(soil_tissue119_request_t),intent(in)::r
  type(tissue_state118_t),intent(in)::state
  type(soil_tissue119_result_t),intent(out)::result
  type(bare_surface15_forcing_t)::f
  type(bare_surface15_result_t)::skin
  type(finite_tissue117_request_t)::leaf_request
  type(finite_tissue117_result_t)::leaf
  type(tissue_candidate118_t)::candidate
  type(pmdirect_swetr0_daily_result_t)::daily
  type(pmdirect_swetr0_diagnostics_t)::diagnostics
  real(real64)::raw(3),net(3),contact(3),ta
  real(real128)::storage,external,cw,cg,c0,c1,air,rain,vapor,runoff,combined,root
  integer::i,n,status
  logical::available
  result=soil_tissue119_result_t();result%status=ST119_DOMAIN
  if(.not.r%declared_warm_soil_skin_tissue_domain.or.r%coupled%dry_massless_domain_declared.or. &
   r%coupled%other_canopy_heat_or_storage_active.or.r%coupled%skin%bare_massless_domain_declared)return
  result%status=ST119_INPUT
  if(.not.r%coupled%actual_root_water_owned.or..not.r%coupled%caloric_range_available)return
  if(any(.not.ieee_is_finite([r%time0,r%time1,r%coupled%duration_days,r%coupled%transpiration])))return
  if(r%time1<=r%time0.or.r%coupled%duration_days/=r%time1-r%time0.or.r%coupled%transpiration<0d0)return
  if(.not.allocated(r%coupled%soil%material).or..not.allocated(r%coupled%soil%water_out).or. &
   .not.allocated(r%coupled%root_withdrawal))return
  n=size(r%coupled%soil%material)
  if(n<1.or.size(r%coupled%root_withdrawal)/=n.or.size(r%coupled%soil%water_out)/=n)return
  result%status=ST119_ROOT
  if(any(.not.ieee_is_finite(r%coupled%root_withdrawal)).or.any(r%coupled%root_withdrawal<0d0))return
  if(any(.not.ieee_is_finite(r%coupled%soil%water_out)).or. &
   any(r%coupled%root_withdrawal>r%coupled%soil%water_out))return
  result%status=ST119_METEO
  call evaluate_pmdirect_canopy_partition19_daily(r%coupled%weather,r%coupled%site,r%coupled%canopy, &
   daily,diagnostics,raw,net,contact,ta,available)
  if(.not.available)return
  f=r%coupled%skin;f%radiation=net(1)*r%coupled%duration_days/1d4
  f%air_contact=contact(1)*r%coupled%duration_days*86400d0/1d4;f%air_temperature=ta
  call trial_partitioned_soil_skin20(r%coupled%soil,f,r%declared_warm_soil_skin_tissue_domain,skin)
  result%soil_status=skin%status;result%status=ST119_SOIL
  if(.not.skin%produced)return
  result%soil_trial_produced=.true.
  leaf_request=r%tissue
  leaf_request%water%leaf%radiation=net(2)*r%coupled%duration_days/1d4
  leaf_request%water%leaf%air_contact=contact(2)*r%coupled%duration_days*86400d0/1d4
  leaf_request%water%leaf%air_temperature=ta
  leaf_request%water%leaf%transpiration=r%coupled%transpiration
  leaf_request%water%leaf%root_withdrawal=r%coupled%root_withdrawal
  leaf_request%water%leaf%soil_withdrawal=r%coupled%soil%water_out
  leaf_request%water%leaf%donor_temperature=skin%soil%temperature
  leaf_request%water%leaf%temperature_range=r%coupled%temperature_range
  leaf_request%water%leaf%caloric_range_available=r%coupled%caloric_range_available
  leaf_request%water%leaf%forcing_available=.true.
  leaf_request%water%leaf%actual_water_owned=r%coupled%actual_root_water_owned
  leaf_request%water%leaf%donors_available=.true.
  leaf_request%water%leaf%dry_massless_warm_leaf_declared=.false.
  leaf_request%water%leaf%other_heat_or_storage_active=r%coupled%other_canopy_heat_or_storage_active
  call trial_state118(state,r%time0,r%time1,leaf_request,candidate,leaf,status)
  result%tissue_trial_attempted=.true.;result%tissue_status=status;result%status=ST119_TISSUE
  if(status/=0.or..not.leaf%produced)return
  ! Full external inventory from owned input ports, not component residual sums.
  cw=real(4.18d0,real128);cg=real(r%coupled%soil%material(1)%gas_heat_capacity_j_cm3_k,real128)
  storage=0;external=0;root=0
  do i=1,n
   c0=real(r%coupled%soil%material(i)%solid_heat_capacity_j_cm3_k,real128)+cw*real(r%coupled%soil%water0(i),real128)+ &
    cg*(real(r%coupled%soil%material(i)%theta_sat,real128)-real(r%coupled%soil%water0(i),real128))
   c1=real(r%coupled%soil%material(i)%solid_heat_capacity_j_cm3_k,real128)+cw*real(r%coupled%soil%water1(i),real128)+ &
    cg*(real(r%coupled%soil%material(i)%theta_sat,real128)-real(r%coupled%soil%water1(i),real128))
   storage=storage+real(r%coupled%soil%dz(i),real128)*(c1*real(skin%soil%temperature(i),real128)- &
    c0*real(r%coupled%soil%temperature0(i),real128))
   if(r%coupled%soil%water_in(i)>0d0)external=external+cw*real(r%coupled%soil%water_in(i),real128)* &
    real(r%coupled%soil%water_source_t(i),real128)
   if(r%coupled%soil%gas_in(i)>0d0)external=external+cg*real(r%coupled%soil%gas_in(i),real128)* &
    real(r%coupled%soil%gas_source_t(i),real128)
   external=external-(cw*(real(r%coupled%soil%water_out(i),real128)-real(r%coupled%root_withdrawal(i),real128))+ &
    cg*real(r%coupled%soil%gas_out(i),real128))*real(skin%soil%temperature(i),real128)
   root=root+cw*real(r%coupled%root_withdrawal(i),real128)*real(skin%soil%temperature(i),real128)
  enddo
  external=external+real(r%coupled%soil%heat_into(2),real128)
  if(r%coupled%soil%contact(2)>0d0)external=external+real(r%coupled%soil%contact(2),real128)* &
   (real(r%coupled%soil%contact_t(2),real128)-real(skin%soil%temperature(n),real128))
  if(r%coupled%soil%water_face(n+1)<0d0)then
   external=external-cw*real(r%coupled%soil%water_face(n+1),real128)*real(r%coupled%soil%water_boundary_t(2),real128)
  else
   external=external-cw*real(r%coupled%soil%water_face(n+1),real128)*real(skin%soil%temperature(n),real128)
  endif
  if(r%coupled%soil%gas_face(n+1)<0d0)then
   external=external-cg*real(r%coupled%soil%gas_face(n+1),real128)*real(r%coupled%soil%gas_boundary_t(2),real128)
  else
   external=external-cg*real(r%coupled%soil%gas_face(n+1),real128)*real(skin%soil%temperature(n),real128)
  endif
  air=real(f%air_contact,real128)*(real(f%air_temperature,real128)-real(skin%surface_temperature,real128))
  rain=cw*real(f%rain,real128)*real(f%rain_temperature,real128)
  vapor=real(f%evaporation,real128)*(real(2501d0,real128)+real(1.819d0,real128)*real(skin%surface_temperature,real128))
  runoff=cw*real(f%runoff,real128)*real(skin%surface_temperature,real128)
  combined=storage+cw*(real(leaf_request%water%water1,real128)*real(leaf%temperature_C,real128)- &
   real(leaf_request%water%water0,real128)*real(leaf_request%water%temperature0,real128))+ &
   real(leaf_request%heat_capacity_J_g_K,real128)*(real(leaf_request%mass1_g_cm2,real128)*real(leaf%temperature_C,real128)- &
   real(leaf_request%mass0_g_cm2,real128)*real(leaf_request%temperature0_C,real128))-external- &
   real(f%radiation,real128)-air-rain+vapor+runoff-real(leaf_request%water%leaf%radiation,real128)- &
   real(leaf_request%water%leaf%air_contact,real128)*(real(ta,real128)-real(leaf%temperature_C,real128))- &
   cw*real(leaf_request%water%interception_in,real128)*real(leaf_request%water%rain_temperature,real128)+ &
   (real(leaf_request%water%leaf%transpiration,real128)+real(leaf_request%water%interception_vapor,real128))* &
   (real(2501d0,real128)+real(1.819d0,real128)*real(leaf%temperature_C,real128))- &
   real(leaf_request%heat_capacity_J_g_K,real128)*real(leaf_request%in_g_cm2,real128)*real(leaf_request%in_temperature_C,real128)+ &
   real(leaf_request%heat_capacity_J_g_K,real128)*real(leaf_request%out_g_cm2,real128)*real(leaf%temperature_C,real128)
  result%status=ST119_ENERGY
  if(.not.ieee_is_finite(combined).or.abs(combined)>real(E08_ENERGY_LIMIT,real128))return
  if(abs(root-real(leaf%root_energy,real128))>real(E08_ENERGY_LIMIT,real128))return
  result%soil=skin%soil;result%tissue=leaf;result%tissue_candidate=candidate
  result%skin_temperature=skin%surface_temperature;result%raw_net=raw;result%net=net
  result%contact=contact;result%air_temperature=ta
  result%soil_storage_change=real(storage,real64);result%external_except_root=real(external,real64)
  result%root_internal_energy=real(root,real64);result%skin_air_energy=real(air,real64)
  result%rain_energy=real(rain,real64);result%skin_vapor_energy=real(vapor,real64);result%runoff_energy=real(runoff,real64)
  result%combined_residual=real(combined,real64);result%status=0;result%produced=.true.
  result%complete_for_declared_sensible_inventory=.true.
 end subroutine
end module
