! EXPERIMENTAL_NOT_QUALIFIED: composition only; native process owners retain laws.
! One configuration is a value snapshot of accepted crop/root parameters. The
! caller rebinds it after an accepted crop event and supplies the current trial
! H/theta/T and canopy potential transpiration on every evaluation.
module mod_b2_vegetation_root_composition
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_process_hydraulic_view,only:process_hydraulic_view_t
 use mod_root_water_uptake_process
 use mod_root_micro_de_willigen_process,only:micro_de_willigen_parameters_t,micro_de_willigen_result_t, &
  evaluate_micro_de_willigen,attribute_micro_root_stress_losses,MICRO_DW_OK
 use mod_root_micro_matric_flux_table,only:micro_matric_flux_table_t
 use mod_bartholomeus_runtime_input,only:bartholomeus_runtime_view_t
 use mod_bartholomeus_parameter_contract,only:BartholomeusImmutableDataset,BartholomeusCropParameters
 use mod_bartholomeus_factor_provider,only:evaluate_bartholomeus_factors_from_state
 use mod_bartholomeus_waterfilm_provider,only:BARTHOLOMEUS_WATERFILM_REFERENCE
 use mod_root_frost_stress,only:root_frost_config_t,compose_legacy_zero_root_frost,ROOT_FROST_OK
 implicit none
 private
 integer,parameter,public::B2_ROOT_OK=0,B2_ROOT_INVALID=1,B2_ROOT_UNSUPPORTED=2,B2_ROOT_PHYSICS=3
 type,public::b2_vegetation_root_configuration_t
  integer::drought_switch=0,oxygen_switch=0,rooted_nodes=0
  ! Unsupported original branches must be declared, never silently dropped.
  integer::frost_switch=0,salinity_switch=0,hydraulic_lift_switch=0,maximum_drought_switch=0
  integer::combined_stress_switch=1
  type(root_water_uptake_parameters_t)::feddes
  type(root_water_uptake_request_t)::feddes_request
  type(micro_de_willigen_parameters_t)::micro
  type(micro_matric_flux_table_t),allocatable::tables(:)
  real(real64),allocatable::dz_cm(:),root_length_density_cm_cm3(:)
  real(real64),allocatable::root_cumulative_fraction(:)
  type(BartholomeusImmutableDataset)::oxygen_soil
  type(BartholomeusCropParameters)::oxygen_crop=BartholomeusCropParameters(0d0,0d0,0d0,0d0,0d0,0d0,0d0,0d0,0d0)
  real(real64),allocatable::w_root_kg_m(:),w_root_z0_kg_m3(:)
  real(real64)::atmospheric_oxygen_kg_m3=0.0_real64
  integer::waterfilm_mode=BARTHOLOMEUS_WATERFILM_REFERENCE
  real(real64)::previous_drought_factor=0d0
  ! Numerical root-pressure search only; native flux certificate/laws unchanged.
  logical::precise_micro_pressure_search=.false.
 end type
 ! Prepared factors belong to ONE immutable trial hydraulic/root/temperature
 ! environment. Private dependencies prevent callers forging/staling factors.
 type,public::b2_root_environment_t
  private
  logical::ready=.false.
  integer::n=0,k=0,oxygen_switch=0,waterfilm_mode=0,initial_branch=0
  real(real64)::air_oxygen=0,crop(9)=0
  real(real64),allocatable::head(:),theta(:),temperature(:),soil(:,:),root_mass(:),root_surface_mass(:)
  real(real64),allocatable::dz(:),root_density(:)
  real(real64),allocatable::factors(:)
 end type
 type,public::b2_vegetation_root_diagnostics_t
  real(real64),allocatable::potential_root_sink(:),root_sink_reduction(:),oxygen_factor(:)
  real(real64)::drought_loss=0d0,oxygen_loss=0d0,frost_loss=0d0,drought_factor=0d0
  logical::source_clipped_reduction=.false.
 end type
 public::evaluate_b2_vegetation_roots,prepare_b2_root_environment
contains
 pure function crop_signature(c)result(v)
  type(BartholomeusCropParameters),intent(in)::c
  real(real64)::v(9)
  v=[c%c_mroot,c%f_senes,c%q10_root,c%specific_resp_humus,c%q10_microbial, &
   c%microbial_shape_m,c%root_shape_m,c%root_radius_m,c%max_resp_factor]
 end function
 pure function soil_signature(c,i)result(v)
  type(BartholomeusImmutableDataset),intent(in)::c
  integer,intent(in)::i
  real(real64)::v(13)
  associate(p=>c%soil(i))
   v=[p%saturated_water_content,p%percent_org_mat,p%percent_sand,p%soil_density,p%depth_m, &
    p%waterfilm_capac_term,p%waterfilm_n_minus_1,p%waterfilm_m_plus_1,p%waterfilm_alpha_per_pa, &
    p%waterfilm_gen_n,p%diffusivity%term1,p%diffusivity%exponent,p%diffusivity%gfp100]
  end associate
 end function
 logical function environment_matches(e,c,h,t)result(ok)
  type(b2_root_environment_t),intent(in)::e
  type(b2_vegetation_root_configuration_t),intent(in)::c
  type(process_hydraulic_view_t),intent(in)::h
  real(real64),intent(in)::t(:)
  integer::i
  ok=.false.
  if(.not.e%ready)return
  if(h%active_nodes/=e%n.or.c%rooted_nodes/=e%k.or.c%oxygen_switch/=e%oxygen_switch)return
  if(.not.allocated(h%pressure_head).or..not.allocated(h%water_content))return
  if(size(h%pressure_head)/=e%n.or.size(h%water_content)/=e%n.or.size(t)/=e%n)return
  if(any(h%pressure_head/=e%head).or.any(h%water_content/=e%theta).or.any(t/=e%temperature))return
  if(c%oxygen_switch==2)then
   if(c%waterfilm_mode/=e%waterfilm_mode.or.c%atmospheric_oxygen_kg_m3/=e%air_oxygen)return
   if(any(crop_signature(c%oxygen_crop)/=e%crop))return
   if(.not.allocated(c%oxygen_soil%soil).or..not.allocated(c%w_root_kg_m).or..not.allocated(c%w_root_z0_kg_m3))return
   if(size(c%oxygen_soil%soil)/=size(e%soil,2))return
   if(size(c%w_root_kg_m)/=size(e%root_mass).or.size(c%w_root_z0_kg_m3)/=size(e%root_surface_mass))return
   if(any(c%w_root_kg_m/=e%root_mass).or.any(c%w_root_z0_kg_m3/=e%root_surface_mass))return
   if(c%oxygen_soil%initial_hysteresis_branch/=e%initial_branch)return
   do i=1,size(e%soil,2)
    if(any(soil_signature(c%oxygen_soil,i)/=e%soil(:,i)))return
   enddo
   if(allocated(c%dz_cm).neqv.allocated(e%dz))return
   if(allocated(c%root_length_density_cm_cm3).neqv.allocated(e%root_density))return
   if(allocated(e%dz))then
    if(size(c%dz_cm)/=size(e%dz))return
    if(any(c%dz_cm/=e%dz))return
   endif
   if(allocated(e%root_density))then
    if(size(c%root_length_density_cm_cm3)/=size(e%root_density))return
    if(any(c%root_length_density_cm_cm3/=e%root_density))return
   endif
  endif
  ok=.true.
 end function
 subroutine prepare_b2_root_environment(config,hydraulic,soil_temperature_c,environment,status)
  type(b2_vegetation_root_configuration_t),intent(in)::config
  type(process_hydraulic_view_t),intent(in)::hydraulic
  real(real64),intent(in)::soil_temperature_c(:)
  type(b2_root_environment_t),intent(out)::environment
  integer,intent(out)::status
  type(bartholomeus_runtime_view_t)::oxygen_view
  real(real64),allocatable::factors(:)
  integer::n,k,i
  logical::ok
  status=B2_ROOT_INVALID;n=hydraulic%active_nodes;k=config%rooted_nodes
  if(n<=0.or.k<0.or.k>n.or.size(soil_temperature_c)/=n)return
  if(.not.allocated(hydraulic%pressure_head).or..not.allocated(hydraulic%water_content))return
  if(size(hydraulic%pressure_head)/=n.or.size(hydraulic%water_content)/=n)return
  if(any(.not.ieee_is_finite(hydraulic%pressure_head)).or.any(.not.ieee_is_finite(hydraulic%water_content)))return
  if(any(.not.ieee_is_finite(soil_temperature_c)).or.any(soil_temperature_c<=-273))return
  if(any(hydraulic%water_content<0).or.any(hydraulic%water_content>1))return
  if(config%oxygen_switch<0.or.config%oxygen_switch>2)return
  environment%n=n;environment%k=k;environment%oxygen_switch=config%oxygen_switch
  environment%head=hydraulic%pressure_head;environment%theta=hydraulic%water_content
  environment%temperature=soil_temperature_c;environment%factors=spread(1d0,1,n)
  if(config%oxygen_switch==2)then
   if(.not.allocated(config%w_root_kg_m).or..not.allocated(config%w_root_z0_kg_m3))return
   if(size(config%w_root_kg_m)/=k.or.size(config%w_root_z0_kg_m3)/=k)return
   if(.not.allocated(config%oxygen_soil%soil))return
   oxygen_view%rooted_nodes=k;oxygen_view%pressure_head_cm=hydraulic%pressure_head(:k)
   oxygen_view%water_content=hydraulic%water_content(:k)
   oxygen_view%soil_temperature_k=soil_temperature_c(:k)+273.0_real64
   call evaluate_bartholomeus_factors_from_state(oxygen_view,config%oxygen_soil,config%oxygen_crop, &
    config%w_root_kg_m,config%w_root_z0_kg_m3,config%atmospheric_oxygen_kg_m3,config%waterfilm_mode,factors,ok)
   status=B2_ROOT_PHYSICS;if(.not.ok)return
   environment%factors(:k)=factors;environment%waterfilm_mode=config%waterfilm_mode
   environment%air_oxygen=config%atmospheric_oxygen_kg_m3;environment%crop=crop_signature(config%oxygen_crop)
   environment%initial_branch=config%oxygen_soil%initial_hysteresis_branch
   allocate(environment%soil(13,size(config%oxygen_soil%soil)))
   do i=1,size(config%oxygen_soil%soil)
    environment%soil(:,i)=soil_signature(config%oxygen_soil,i)
   enddo
   environment%root_mass=config%w_root_kg_m;environment%root_surface_mass=config%w_root_z0_kg_m3
   if(allocated(config%dz_cm))environment%dz=config%dz_cm
   if(allocated(config%root_length_density_cm_cm3))environment%root_density=config%root_length_density_cm_cm3
  endif
  environment%ready=.true.;status=B2_ROOT_OK
 end subroutine
 subroutine evaluate_b2_vegetation_roots(config,hydraulic,soil_temperature_c,potential_cm_day,flux,status,oxygen_factors,diagnostics,environment)
  type(b2_vegetation_root_configuration_t),intent(in)::config
  type(process_hydraulic_view_t),intent(in)::hydraulic
  real(real64),intent(in)::soil_temperature_c(:),potential_cm_day
  type(root_water_uptake_flux_result_t),intent(out)::flux
  integer,intent(out)::status
  real(real64),allocatable,optional,intent(out)::oxygen_factors(:)
  type(b2_vegetation_root_diagnostics_t),optional,intent(out)::diagnostics
  type(b2_root_environment_t),optional,intent(in)::environment
  type(root_water_uptake_request_t)::request
  type(root_water_uptake_diagnostics_t)::diagnostic
  type(micro_de_willigen_result_t)::result
  type(bartholomeus_runtime_view_t)::oxygen_view
  type(root_frost_config_t)::frost
  type(root_water_uptake_flux_result_t)::frozen_flux
  real(real64),allocatable::frost_factors(:)
  real(real64),allocatable::stress(:),factors(:)
  integer::n,k
  integer::attribution_status
  real(real64)::drought_loss,oxygen_loss,salt_loss,drought_factor,frost_loss
  logical::ok
  flux=root_water_uptake_flux_result_t();status=B2_ROOT_INVALID
  if(present(diagnostics))diagnostics=b2_vegetation_root_diagnostics_t()
  n=hydraulic%active_nodes;k=config%rooted_nodes
  if(n<=0.or.k<0.or.k>n)return
  if(.not.allocated(hydraulic%pressure_head).or..not.allocated(hydraulic%water_content))return
  if(size(hydraulic%pressure_head)/=n.or.size(hydraulic%water_content)/=n)return
  if(size(soil_temperature_c)/=n)return
  if(any(.not.ieee_is_finite(hydraulic%pressure_head)).or.any(.not.ieee_is_finite(hydraulic%water_content)))return
  if(any(hydraulic%water_content<0).or.any(hydraulic%water_content>1))return
  if(any(.not.ieee_is_finite(soil_temperature_c)).or.any(soil_temperature_c<=-273))return
  if(.not.ieee_is_finite(potential_cm_day).or.potential_cm_day<0)return
  status=B2_ROOT_UNSUPPORTED
  ! Explicit source bare-soil/no-crop route. No Feddes parameters, artificial
  ! biomass, zero-LAI leaf network or microscopic roots are constructed.
  if(config%drought_switch==0)then
   if(k/=0.or.config%oxygen_switch/=0.or.potential_cm_day>=1d-10)return
   flux%root_extraction_sink=spread(0d0,1,n);flux%actual_uptake_total=0
   if(present(oxygen_factors))oxygen_factors=spread(1d0,1,n)
   if(present(diagnostics))then
    diagnostics%potential_root_sink=spread(0d0,1,n);diagnostics%root_sink_reduction=spread(0d0,1,n)
    diagnostics%oxygen_factor=spread(1d0,1,n);diagnostics%drought_factor=config%previous_drought_factor
   endif
   status=B2_ROOT_OK;return
  endif
  if(config%salinity_switch/=0.or.config%hydraulic_lift_switch/=0.or.config%maximum_drought_switch/=0)return
  if(config%frost_switch/=0.and.config%frost_switch/=1)return
  ! The retained original MICRO route explicitly errors for SWFROST=1.
  if(config%drought_switch==3.and.config%frost_switch/=0)return
  if(config%combined_stress_switch/=1)return
  if(config%drought_switch/=1.and.config%drought_switch/=3)return
  if(config%oxygen_switch<0.or.config%oxygen_switch>2)return
  ! SWDROUGHT3: oxygen alters root activity INSIDE the microscopic model.
  ! Pinned original RootExtraction_MICRO calls do_RWU_micro with alpwet;
  ! a post-hoc multiplication of the resulting sink changes the physics.
  allocate(stress(n));stress=1
  if(present(environment))then
   status=B2_ROOT_INVALID
   if(.not.environment_matches(environment,config,hydraulic,soil_temperature_c))return
   stress=environment%factors
  else if(config%oxygen_switch==2)then
   status=B2_ROOT_INVALID
   if(.not.allocated(config%w_root_kg_m).or..not.allocated(config%w_root_z0_kg_m3))return
   if(size(config%w_root_kg_m)/=k.or.size(config%w_root_z0_kg_m3)/=k)return
   oxygen_view%rooted_nodes=k
   oxygen_view%pressure_head_cm=hydraulic%pressure_head(:k)
   oxygen_view%water_content=hydraulic%water_content(:k)
   ! Preserve pinned SWAP OxygenStress convention (+273), not a new correction.
   oxygen_view%soil_temperature_k=soil_temperature_c(:k)+273.0_real64
   call evaluate_bartholomeus_factors_from_state(oxygen_view,config%oxygen_soil,config%oxygen_crop, &
    config%w_root_kg_m,config%w_root_z0_kg_m3,config%atmospheric_oxygen_kg_m3, &
    config%waterfilm_mode,factors,ok)
   status=B2_ROOT_PHYSICS
   if(.not.ok)return
   stress(:k)=factors
  end if
  select case(config%drought_switch)
  case(1)
   request=config%feddes_request;request%potential_transpiration=potential_cm_day
   status=B2_ROOT_INVALID
   if(request%rooted_nodes/=k.or.config%feddes%active_nodes/=n)return
   if(config%feddes%empirical_oxygen_enabled.neqv.(config%oxygen_switch==1))return
   call evaluate_macro_feddes_drought_uptake(config%feddes,hydraulic,request,flux,diagnostic)
   status=B2_ROOT_PHYSICS
   if(diagnostic%status/=ROOT_UPTAKE_OK)return
   if(config%oxygen_switch==2)then
    flux%root_extraction_sink=flux%root_extraction_sink*stress
    flux%actual_uptake_total=sum(flux%root_extraction_sink)
   end if
   if(present(diagnostics))then
    diagnostics%potential_root_sink=diagnostic%potential_root_sink
    diagnostics%root_sink_reduction=max(0d0,diagnostic%potential_root_sink-flux%root_extraction_sink)
    diagnostics%drought_loss=diagnostic%drought_reduction_total
    diagnostics%oxygen_loss=max(0d0,potential_cm_day-flux%actual_uptake_total-diagnostics%drought_loss)
    diagnostics%drought_factor=config%previous_drought_factor
    if(potential_cm_day>=1d-10)diagnostics%drought_factor=1d0-diagnostics%drought_loss/potential_cm_day
   endif
  case(3)
   status=B2_ROOT_UNSUPPORTED
   if(config%oxygen_switch==1)return
   ! oxygen_mode=1 is original SWO2ECT=1: reduce Lrv before solving.
   if(config%oxygen_switch==2.and.config%micro%oxygen_mode/=1)return
   status=B2_ROOT_INVALID
   if(.not.allocated(config%tables).or..not.allocated(config%dz_cm).or. &
      .not.allocated(config%root_length_density_cm_cm3))return
   if(size(config%tables)/=n.or.size(config%dz_cm)/=n.or.size(config%root_length_density_cm_cm3)/=n)return
   call evaluate_micro_de_willigen(config%micro,hydraulic%pressure_head,config%dz_cm, &
    config%root_length_density_cm_cm3,stress,k,potential_cm_day,config%tables,result, &
    precise_pressure_search=config%precise_micro_pressure_search, &
    cache_matric_lookups=present(environment))
   status=B2_ROOT_PHYSICS
   if(result%status/=MICRO_DW_OK)return
   flux%root_extraction_sink=result%root_extraction_sink
   flux%actual_uptake_total=result%actual_uptake_total
   call attribute_micro_root_stress_losses(config%dz_cm,config%root_length_density_cm_cm3,stress, &
    spread(1d0,1,n),k,potential_cm_day,flux%actual_uptake_total,0,0d0,drought_loss,oxygen_loss, &
    salt_loss,drought_factor,attribution_status,previous_drought_factor=config%previous_drought_factor)
   if(attribution_status/=MICRO_DW_OK)return
   if(present(diagnostics))then
    diagnostics%potential_root_sink=result%potential_root_sink
    diagnostics%root_sink_reduction=max(0d0,result%potential_root_sink-flux%root_extraction_sink)
    diagnostics%drought_loss=drought_loss;diagnostics%oxygen_loss=oxygen_loss;diagnostics%drought_factor=drought_factor
    diagnostics%source_clipped_reduction=.true.
   endif
  end select
  if(config%drought_switch==1.and.config%frost_switch==1)then
   frost%active=.true.;frost%rooted_nodes=k
   call compose_legacy_zero_root_frost(frost,soil_temperature_c,flux,frozen_flux,frost_factors,frost_loss,attribution_status)
   if(attribution_status/=ROOT_FROST_OK)return
   flux=frozen_flux
   if(present(diagnostics))then
    diagnostics%frost_loss=frost_loss
    diagnostics%root_sink_reduction=max(0d0,diagnostics%potential_root_sink-flux%root_extraction_sink)
   endif
  endif
  if(present(diagnostics))diagnostics%oxygen_factor=stress
  if(present(oxygen_factors))oxygen_factors=stress
  status=B2_ROOT_OK
 end subroutine
end module
