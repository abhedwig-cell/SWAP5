! Experimental full-trial winter surface / fixed-ice water / native phase heat.
! All outer iterations start from the immutable accepted base. No B1 fallback.
module mod_b2_seasonal_coupled_interval
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_water_solver_contract
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_DYNAMIC_PROVIDER
 use mod_b110_default_mvg_provider
 use mod_b110_root_sink_provider
 use mod_b110_source_sink_provider
 use mod_b110_dynamic_top_boundary_solver_adapter
 use mod_frozen_liquid_hydraulics75
 use mod_b2_frozen_pore_hydraulics
 use mod_b2_shared_surface_energy
 use mod_b2_surface_newton_trace,only:trace_b2_shared_surface_request
 use mod_b2_surface_phase_pool
 use mod_b2_ground_surface_ownership
 use mod_b2_zero_end_phase_throughflow
 use mod_b2_phase_canopy
 use mod_b2_canopy_capacity_release
 use mod_b2_canopy_demand_comparison
 use mod_b2_canopy_dry_material_seed
 use mod_b2_canopy_interval
 use mod_b2_phase_trial_bounds
 use mod_b2_phase_coordinate
 use mod_b2_root_fixed_point
 use mod_b2_four_coordinate_step
 use mod_b2_joint_surface_graph,only:b2_warm_liquid_dry_onset
 use mod_b2_vegetation_root_composition,only:evaluate_b2_vegetation_roots,B2_ROOT_OK
 use mod_root_water_uptake_process,only:root_water_uptake_request_t,root_water_uptake_flux_result_t, &
  root_water_uptake_diagnostics_t,evaluate_macro_feddes_drought_uptake,ROOT_UPTAKE_OK
 use mod_b2_winter_heat
 use mod_b2_winter_state
 use mod_b2_coupled_interval
 use mod_surface_evaporation_capacity_contract
 use mod_process_hydraulic_view,only:build_process_hydraulic_view,process_hydraulic_view_t
 use mod_soil_energy08
 use mod_phase_energy13
 use mod_soil_temperature_contract,only:soil_temperature_parameters_t,SOIL_TEMP_OK
 use mod_restricted_soil_temperature,only:evaluate_soil_phase_material
 implicit none
 private
 integer,parameter::B2_JOINT_NATIVE_HARD_MAX=256,B2_JOINT_POOL_HARD_MAX=512
 type,public::b2_seasonal_numerics_t
  logical::prepared_heat=.true.,cache_heat_origin=.false.
  logical::recover_ground_supply=.true.
  logical::recover_empty_ground=.true.,initial_ground_pool_owner=.false.
  logical::seed_surface_outer=.false.
  logical::seed_heat_outer=.false.
  logical::damp_root_hydraulics=.false.
  logical::certify_canopy_exchange=.false.
  logical::joint_surface_step=.false.
  ! Caller-local numerical work limits, including failed native probes.
  ! Reference defaults remain64/128; these are not physical admission gates.
  integer::joint_native_max=64,joint_pool_max=128
  logical::joint_dry_onset=.true.
  logical::initial_canopy_guess_available=.false.
  real(real64)::initial_canopy_guess_c=0
  logical::prepare_transfer_geometry=.false.
  real(real64)::initial_ground_vapor_mm=0
  real(real64)::outer_energy_abs_j=1d-4,outer_energy_w=0
  real(real64)::whole_energy_abs_j=.02d0,whole_energy_w=1d-4
  real(real64)::node_temperature_c=1d-9,vapor_interface_mm=1d-9
  real(real64)::conductivity_relative=1d-9
 end type
 type,public::b2_seasonal_parameters_t
  logical::release_canopy_capacity=.false.
  logical::zero_end_phase_throughflow=.false.
  logical::extended_surface_phase_domain=.false.
  logical::extended_soil_phase_domain=.false.
  real(real64)::soil_phase_tmin_c=-20,soil_phase_tmax_c=20
  type(b2_phase_pool_parameters_t)::pool
  type(b2_seasonal_numerics_t)::numerical
  real(real64)::ice_impedance=0,snow_albedo=0,pond_albedo=0,emissivity=0
  real(real64)::ice_pore_shape=.14d0
 end type
 type,public::b2_seasonal_result_t
  type(b2_canopy_capacity_release_t)::capacity_release
  logical::produced=.false.,warm_dispatched=.false.
  integer::status=1,iterations=0,ground_supply_retries=0
  integer::ground_pre_supply_retries=0
  integer::empty_ground_handbacks=0
  integer::zero_end_phase_throughflow_evaluations=0
  logical::zero_end_phase_throughflow_used=.false.
  real(real64)::zero_end_phase_throughflow_ice_mm=0,zero_end_phase_throughflow_heat_j_m2=0
  type(soil_water_solve_result_t)::water
  type(soil_water_physical_state_t)::accepted_water
  type(b2_surface_result_t)::surface
  type(b2_ground_heat_probe_t)::heat
  type(b2_phase_pool_result_t)::ground
  type(b2_phase_canopy_result_t)::canopy
  type(b2_interval_result_t)::warm
  type(b2_winter_state_t)::winter_candidate
  real(real64)::water_residual_mm=0,whole_enthalpy_residual_j_m2=0,phase_temperature_error=0
  real(real64)::whole_storage_change_j_m2=0,whole_external_j_m2=0
  real(real64)::gas_external_j_m2=0,bottom_conduction_j_m2=0,bottom_liquid_j_m2=0
  real(real64)::rain_enthalpy_j_m2=0,snow_enthalpy_j_m2=0,runoff_enthalpy_j_m2=0
  real(real64)::surface_cpu_s=0,water_cpu_s=0,heat_cpu_s=0
  integer::water_iterations=0,water_linear_solves=0
  integer::surface_seed_attempts=0,surface_seed_accepted=0
  integer::heat_seed_attempts=0,heat_seed_accepted=0
  integer::heat_newton_iterations=0
  logical::root_hydraulic_relaxation_active=.false.
  real(real64)::root_hydraulic_weight=1,root_endpoint_error_mm=0
  logical::canopy_exchange_certificate_used=.false.
  real(real64)::canopy_exchange_water_defect_mm=0,canopy_exchange_energy_defect_j_m2=0
  real(real64)::canopy_exchange_root_defect_mm=0,canopy_exchange_fresh_water_residual_mm=0
  real(real64)::canopy_exchange_fresh_enthalpy_residual_j_m2=0
  integer::joint_surface_attempts=0,joint_surface_proposals=0,joint_surface_native_evaluations=0
  integer::joint_surface_isolation_checks=0,joint_surface_last_reason=0
  integer::joint_surface_pool_checks=0
  integer::joint_surface_dry_onset_proposals=0
  integer::joint_surface_native_rejections=0,joint_surface_shared_reason7_rejections=0
  integer::joint_surface_branch_rejections=0,joint_surface_merit_rejections=0,joint_surface_baseline_rejections=0
  integer::joint_surface_probe_limit_hits=0,joint_surface_last_failed_native_status=0
  integer::joint_surface_last_failed_shared_reason=0,joint_surface_last_branch_reason=0
  real(real64)::conductivity_relative_error=0
  real(real64),allocatable::soil_conductivity_j_cm_k_day(:)
 end type
 ! Caller-local numerical/receipt packet. Copies own allocatable inventories;
 ! solver workspace remains scratch under the immutable-base solve contract.
 type::b2_outer_packet_t
  type(soil_water_solve_request_t)::wr
  type(soil_water_solve_result_t)::water
  type(soil_water_physical_state_t)::guess
  type(b110_root_sink_provider_t)::roots
  type(point_law_dynamic_top81_provider_t)::top
  type(b2_surface_request_t)::ar
  type(b2_surface_result_t)::surface,previous_surface
  type(b2_root_fixed_point_t)::root_iteration
  type(b2_phase_pool_parameters_t)::p
  type(b2_phase_pool_forcing_t)::gf,cf
  type(b2_canopy_interval_result_t)::allocation
  type(soil_water_top_boundary_result_t)::cap_top
  type(b2_phase_pool_result_t)::available,joint_ground
  type(b2_zero_end_throughflow_t)::phase_throughflow
  logical::phase_throughflow_active=.false.
  type(b2_phase_canopy_result_t)::canopy
  type(b2_phase_coordinate_t)::canopy_coordinate
  type(b2_ground_heat_probe_t)::heat
  type(b2_winter_heat_origin_t)::heat_origin
  type(soil_energy08_request_t)::hr
  real(real64)::qg=0,qc=0,evg=0,ew=0,soil_t=0,ground_t=0,canopy_t=0,old_root=0,liquid_rain=0,solid_rain=0,liquid_t=0,solid_t=0,free_liquid=0,soil_r=0,cap_mm=0,qlo=0,qhi=0,canopy_probe_c=0,ground_seed_c=0,pool_temperature=0,pool_fraction=0,node_donor_c=0,clock_start=0,clock_end=0,kappa_error=0,top_atmospheric_k=0,top_saturated_k=0,dry_demand=0,dry_liquid=0,dry_ice=0,dry_c=0,root_weight=0
  logical::ok=.false.,bare_ground=.false.,bounds=.false.,ground_secant_ready=.false.,ground_seed_needed=.false.,pool_temperature_mode=.false.,pool_secant_ready=.false.,supply_deficit=.false.,root_relaxed=.false.
  real(real64),allocatable::sink(:),up(:),thermal_capacity(:),conductivity_guess(:),conductivity_next(:),previous_heat_temperature(:)
  integer::st=0,i=0
  real(real64)::bare_t=0
 end type
 public::trial_b2_seasonal_interval,bind_b2_seasonal_numerics
contains
 subroutine bind_b2_seasonal_numerics(mode,numerical,status)
  character(*),intent(in)::mode
  type(b2_seasonal_numerics_t),intent(out)::numerical
  integer,intent(out)::status
  numerical=b2_seasonal_numerics_t();status=1
  select case(trim(mode))
  case('strict')
   status=0
  case('budget')
   ! One bounded work-policy extension. All160 outer iterations and every
   ! native material/energy/RAW-root publication tolerance remain unchanged.
   numerical%joint_native_max=B2_JOINT_NATIVE_HARD_MAX
   numerical%joint_pool_max=B2_JOINT_POOL_HARD_MAX
   numerical%outer_energy_abs_j=0;numerical%outer_energy_w=1d-4
   numerical%whole_energy_w=1d-3;numerical%node_temperature_c=1d-5;numerical%vapor_interface_mm=1d-8
   numerical%conductivity_relative=1d-6
   status=0
  end select
 end subroutine
 subroutine trial_b2_seasonal_interval(solver,workspace,request,atmosphere,heat_base,capacity,hp,parameters, &
  winter_base,canopy_base,snow_mm,snow_c,result,diagnostics_unit,thermal_material)
  class(soil_water_solver_t),intent(inout)::solver
  class(soil_water_solver_workspace_base_t),intent(inout)::workspace
  type(soil_water_solve_request_t),intent(in)::request
  type(b2_surface_request_t),intent(in)::atmosphere
  type(soil_energy08_request_t),intent(in)::heat_base
  class(surface_evaporation_capacity_provider_t),intent(in)::capacity
  type(b110_default_mvg_parameters_t),target,intent(in)::hp
  type(b2_seasonal_parameters_t),intent(in)::parameters
  type(b2_outer_packet_t),target::outer
  type(b2_outer_packet_t),target::frozen_outer
  type(b2_winter_state_t),intent(in)::winter_base
  type(b2_phase_pool_state_t),intent(in)::canopy_base
  type(b2_phase_pool_state_t)::canopy_work
  real(real64),intent(in)::snow_mm,snow_c
  type(b2_seasonal_result_t),intent(out)::result
  integer,intent(in),optional::diagnostics_unit
  type(soil_temperature_parameters_t),intent(in),optional::thermal_material
  type(soil_water_solve_request_t)::wr
  type(soil_water_solve_result_t)::water
  type(soil_water_physical_state_t)::guess
  type(b2_frozen_pore_provider_t),target::hyd
  type(b110_root_sink_provider_t),target::roots
  type(point_law_dynamic_top81_provider_t),target::top
  type(b2_surface_request_t)::ar,bound_atmosphere
  type(b2_surface_result_t)::surface,previous_surface,certificate_surface
  type(b2_root_fixed_point_t)::root_iteration
  type(b2_phase_pool_parameters_t)::p
  type(b2_phase_pool_forcing_t)::gf
  type(b2_phase_pool_forcing_t)::cf
  type(b2_canopy_interval_result_t)::allocation
  type(soil_water_top_boundary_result_t)::cap_top
  type(b2_phase_pool_result_t)::ground,available
  type(b2_phase_canopy_result_t)::canopy
  type(b2_phase_coordinate_t)::canopy_coordinate
  type(b2_ground_heat_probe_t)::heat
  type(b2_winter_heat_origin_t)::heat_origin
  type(b2_winter_heat_result_t)::stageheat
  type(soil_energy08_request_t)::hr
  real(real64),allocatable,target::sink(:)
  real(real64),allocatable::heads(:),k(:),c(:),dk(:),theta(:),up(:),source(:),extra(:),cap_heads(:)
  real(real64),allocatable::thermal_capacity(:),conductivity_guess(:),conductivity_next(:)
  real(real64),allocatable::previous_heat_temperature(:)
  real(real64),allocatable::relaxed_head(:),guess_k(:),guess_c(:),guess_dk(:)
  real(real64)::dt,seconds,qg,qc,newqg,newqc,evg,ew,soil_t,ground_t,canopy_t,old_root,error, &
   liquid_rain,solid_rain,liquid_t,solid_t,free_liquid,soil_r,stock,external,gas,bottom_c,bottom_l, &
   vapor_air,rain_h,snow_h,runoff_h,initial_mass,final_mass,water_error,bare_t,bare_residual,cap_mm, &
   qlo,qhi,oldqc,oldrc,rc,can_step,dq,dr,nextqc,oldqg,oldrg,rg,nextqg,oldbare_t,oldbare_r,nextbare_t,effective_rf,canopy_probe_c, &
   ground_seed_c,qplus,qminus,ground_capacity,pool_temperature,pool_fraction,old_pool_t,old_pool_r,next_pool_t, &
   phase_denominator,q_liquid0,q_ice0,next_fraction,phase_epsilon,node_donor_c,clock_start,clock_end,outer_limit,effective_rb,kappa_error,top_atmospheric_k,top_saturated_k,dry_demand,dry_liquid,dry_ice,dry_c
  integer::n,it,st,i,rooted,outer_action,joint_mode,line_owner_mode
  logical::ok,bare_ground,bounds,ground_secant_ready,ground_seed_needed,pool_temperature_mode,pool_secant_ready,supply_deficit
  logical::root_relaxed,endpoint_ok,wet_interface_ok,exchange_ok
  logical::joint_available
  real(real64)::joint_next(4),joint_next_dry(2),joint_line_alpha
  real(real64)::root_weight,endpoint_error,exchange_mass,exchange_energy,exchange_root,fresh_water,fresh_external
  result=b2_seasonal_result_t()
  joint_line_alpha=1;line_owner_mode=0
  canopy_work=canopy_base
  previous_surface=b2_surface_result_t();certificate_surface=b2_surface_result_t()
  call reset_b2_root_fixed_point(root_iteration);root_relaxed=.false.;root_weight=1
  if(allocated(previous_heat_temperature))deallocate(previous_heat_temperature)
  call clear_b2_winter_heat_origin(heat_origin)
  bound_atmosphere=atmosphere
  bound_atmosphere%prepare_transfer_geometry=parameters%numerical%prepare_transfer_geometry
  if(atmosphere%dew_model==1.or.atmosphere%air_condensate_export)bound_atmosphere%air_phase_parameters=parameters%pool
  if(parameters%extended_soil_phase_domain)then
   if(.not.all(ieee_is_finite([parameters%soil_phase_tmin_c,parameters%soil_phase_tmax_c])))return
   if(parameters%soil_phase_tmin_c< -50.or.parameters%soil_phase_tmin_c>=0.or. &
      parameters%soil_phase_tmax_c<=0.or.parameters%soil_phase_tmax_c>65)return
  endif
  if(.not.associated(request%parameters))return
  n=request%parameters%active_nodes;dt=request%step_duration;seconds=atmosphere%seconds
  if(.not.validate_b2_winter_state(winter_base))return
  if(size(winter_base%ice_theta)/=n.or.hp%active_nodes/=n.or.n<2)return
  if(any(.not.ieee_is_finite([seconds,dt,snow_mm,snow_c,parameters%ice_impedance])))return
  if(dt<=0.or.seconds<=0.or.snow_mm<0.or.abs(seconds-86400*dt)>1d-7)return
  if(.not.all(ieee_is_finite([parameters%numerical%outer_energy_abs_j,parameters%numerical%outer_energy_w, &
   parameters%numerical%whole_energy_abs_j,parameters%numerical%whole_energy_w, &
   parameters%numerical%node_temperature_c,parameters%numerical%vapor_interface_mm,parameters%numerical%conductivity_relative])))return
  if(min(parameters%numerical%outer_energy_abs_j,parameters%numerical%outer_energy_w)<0)return
  if(min(parameters%numerical%whole_energy_abs_j,parameters%numerical%whole_energy_w)<0)return
  if(min(parameters%numerical%node_temperature_c,parameters%numerical%vapor_interface_mm)<=0)return
  if(parameters%numerical%conductivity_relative<=0)return
  if(parameters%numerical%joint_native_max<1.or. &
   parameters%numerical%joint_native_max>B2_JOINT_NATIVE_HARD_MAX)return
  if(parameters%numerical%joint_pool_max<1.or. &
   parameters%numerical%joint_pool_max>B2_JOINT_POOL_HARD_MAX)return
  if(.not.ieee_is_finite(parameters%numerical%initial_ground_vapor_mm))return
  if(parameters%numerical%initial_ground_vapor_mm<0)return
  if(parameters%numerical%initial_canopy_guess_available)then
   if(any(.not.ieee_is_finite([parameters%numerical%initial_canopy_guess_c, &
    parameters%pool%phase%tmin,parameters%pool%phase%tmax])))return
   if(parameters%numerical%initial_canopy_guess_c<parameters%pool%phase%tmin.or. &
    parameters%numerical%initial_canopy_guess_c>parameters%pool%phase%tmax)return
  endif
  outer_limit=max(parameters%numerical%outer_energy_abs_j,seconds*parameters%numerical%outer_energy_w)
  if(outer_limit<=0)return
  if(.not.atmosphere%caloric_mode.or..not.atmosphere%caloric_inputs_available)return
  if(.not.allocated(heat_base%temperature0).or..not.allocated(request%base_state%water_content))return
  if(size(heat_base%temperature0)/=n.or.size(request%base_state%water_content)/=n)return
  if(any(abs(winter_base%liquid_theta+winter_base%ice_theta-request%base_state%water_content)>1d-12))return
  if(request%physical%macropore_active.or.request%physical%prescribed_groundwater_active)return
  kappa_error=0
  if(present(thermal_material))then
   if(thermal_material%active_nodes/=n.or.parameters%pool%phase%ice_cp/=2100d0)return
   allocate(thermal_capacity(n),conductivity_guess(n),conductivity_next(n))
   call evaluate_soil_phase_material(thermal_material,request%base_state%water_content,winter_base%ice_theta, &
    parameters%pool%ice_k,parameters%ice_pore_shape,parameters%pool%phase%ice_cp,thermal_capacity,conductivity_guess,st)
   if(st/=SOIL_TEMP_OK)return
  endif
  if(associated(request%evaluation%macropore).or.associated(request%evaluation%physical_trial_receipt))return
  if(.not.associated(request%evaluation%source_sink))return
  allocate(source(n),extra(n))
  select type(s=>request%evaluation%source_sink)
  type is(b110_source_sink_provider_t)
   call s%evaluate(request%base_state%pressure_head,request%base_state%water_content,source,extra)
   if(any(source/=0).or.any(extra/=0))return
  class default
   return
  end select
  if(parameters%release_canopy_capacity)then
   if(.not.all(ieee_is_finite([atmosphere%canopy_capacity_mm,canopy_base%water%liquid, &
    canopy_base%water%ice,canopy_base%water%temperature,canopy_base%snow_ice])))return
   if(min(atmosphere%canopy_capacity_mm,canopy_base%water%liquid,canopy_base%water%ice,canopy_base%snow_ice)<0)return
   if(real(canopy_base%water%liquid,real128)+canopy_base%water%ice>real(huge(1d0),real128))return
   if(canopy_base%water%liquid+canopy_base%water%ice>atmosphere%canopy_capacity_mm)then
    call trial_b2_canopy_capacity_release(parameters%pool,canopy_base,atmosphere%canopy_capacity_mm,result%capacity_release)
    if(.not.result%capacity_release%produced)then
     result%status=10;return
    endif
    canopy_work=result%capacity_release%candidate
   endif
  endif
  ! Native warm composition is a physical phase-free route, not B1 dispatch.
  if(sum(winter_base%ice_theta)==0.and.winter_base%surface%water%ice+winter_base%surface%water%liquid==0 &
   .and.canopy_work%water%ice==0.and.snow_mm==0.and.atmosphere%air_c>=0 &
   .and.atmosphere%dew_model==0.and..not.atmosphere%air_condensate_export &
   .and..not.result%capacity_release%released)then
   call trial_b2_coupled_interval(solver,workspace,request,bound_atmosphere,heat_base,capacity,result%warm)
   if(result%warm%produced)then
    result%produced=.true.;result%warm_dispatched=.true.;result%status=0
    result%water=result%warm%water;result%accepted_water=result%water%candidate_state
    result%surface=result%warm%surface;result%heat%warm=result%warm%heat
    result%heat%produced=.true.;result%heat%temperature_c=result%warm%heat%temperature
    result%heat%liquid_theta=result%accepted_water%water_content
    allocate(result%heat%ice_theta(n));result%heat%ice_theta=0
    result%ground%produced=.true.;result%ground%status=0
    call initialize_b2_pool_caloric(result%ground%caloric,parameters%pool)
    call evaluate_phase_energy13(result%ground%caloric,result%ground%ledger)
    result%canopy%produced=.true.;result%canopy%status=0
    result%canopy%phase%produced=.true.;result%canopy%phase%status=B2_POOL_OK
    result%canopy%phase%candidate%water%liquid=result%surface%storage_end_mm
    result%canopy%phase%candidate%water%temperature=result%surface%canopy_water_temperature1_c
    stageheat%produced=.true.;stageheat%liquid_theta=result%heat%liquid_theta;stageheat%ice_theta=result%heat%ice_theta
    call stage_b2_winter_candidate(winter_base,stageheat,result%ground,seconds,result%winter_candidate,st)
    if(st/=0)then
     result%produced=.false.;result%status=1
    endif
    result%water_residual_mm=result%warm%full_water_residual_mm
    result%whole_enthalpy_residual_j_m2=result%warm%whole_caloric_residual_j_m2
    result%whole_storage_change_j_m2=result%warm%whole_storage_change_j_m2
    result%whole_external_j_m2=result%warm%whole_external_j_m2
    result%gas_external_j_m2=result%warm%gas_external_j_m2
    result%bottom_conduction_j_m2=result%warm%bottom_conduction_j_m2
    result%bottom_liquid_j_m2=result%warm%bottom_liquid_j_m2
    result%rain_enthalpy_j_m2=result%warm%rain_enthalpy_j_m2
    return
   endif
  endif
  bare_ground=winter_base%surface%water%liquid+winter_base%surface%water%ice+snow_mm<=0
  if(result%capacity_release%released)bare_ground=.false.
  if(parameters%numerical%initial_ground_pool_owner)bare_ground=.false.
  call bind_b2_frozen_pore(hyd,hp,dt,winter_base%ice_theta,parameters%ice_impedance,st)
  if(st/=B2_FP_OK)return
  call inspect_b2_frozen_pore(hyd,ok,cap_heads)
  if(.not.ok)return
  allocate(heads(n))
  call invert_b2_liquid_content(hp,dt,winter_base%liquid_theta,heads,st)
  if(st/=B2_FP_OK)return
  where(request%base_state%water_content==hp%cofgen(2,:))heads=request%base_state%pressure_head
  allocate(sink(n),k(n),c(n),dk(n),theta(n),up(n+1));sink=0
  if(parameters%numerical%damp_root_hydraulics)allocate(relaxed_head(n),guess_k(n),guess_c(n),guess_dk(n))
  wr=request;wr%base_state%pressure_head=heads;wr%base_state%ponding_depth=0
  wr%numerical%reuse_trial_head=.false.;wr%evaluation%constitutive=>hyd;wr%evaluation%root_sink=>roots
  nullify(wr%evaluation%top_boundary);wr%evaluation%dynamic_top_boundary=>top
  wr%boundary%top_mode=FSI_TOP_MODE_DYNAMIC_PROVIDER
  call hyd%evaluate(heads,theta,k,c,dk)
  guess=wr%base_state;ar=bound_atmosphere;hr=heat_base
  if(parameters%extended_surface_phase_domain) &
   ar%phase_temperature_bounds_c=[parameters%pool%phase%tmin,parameters%pool%phase%tmax]
  rooted=ar%root_request%rooted_nodes
  if(allocated(ar%root_configuration))rooted=ar%root_configuration%rooted_nodes
  if(rooted<0.or.rooted>n)return
  ar%root_donor_c=heat_base%temperature0
  ar%ground_phase_active=.true.;ar%canopy_phase_active=atmosphere%canopy_capacity_mm>0
  ar%canopy_phase_precip_mm=ar%cover*(ar%rain_mm+snow_mm)
  ar%storage_mm=canopy_work%water%liquid+canopy_work%water%ice
  ar%ground_emissivity=parameters%emissivity
  dry_demand=0;dry_liquid=0;dry_ice=0;dry_c=canopy_work%water%temperature
  qg=0;qc=0;evg=0;ew=0;soil_t=heat_base%temperature0(1);bare_t=soil_t
  evg=parameters%numerical%initial_ground_vapor_mm
  oldqc=0;oldrc=0;oldqg=0;oldrg=0;oldbare_t=bare_t;oldbare_r=0
  ground_secant_ready=.false.
  ground_seed_needed=.false.;ground_seed_c=bare_t
  pool_temperature=winter_base%surface%water%temperature;pool_fraction=0
  if(winter_base%surface%water%liquid+winter_base%surface%water%ice>0)pool_fraction= &
   winter_base%surface%water%ice/(winter_base%surface%water%liquid+winter_base%surface%water%ice)
  pool_temperature_mode=.not.(winter_base%surface%water%liquid>0.and.winter_base%surface%water%ice>0)
  pool_secant_ready=.false.;old_pool_t=pool_temperature;old_pool_r=0
  canopy_probe_c=canopy_work%water%temperature
  node_donor_c=ar%air_c
  call seed_b2_phase_coordinate(canopy_work,canopy_coordinate)
  if(parameters%numerical%initial_canopy_guess_available.and.canopy_coordinate%temperature_mode) &
   canopy_coordinate%temperature=parameters%numerical%initial_canopy_guess_c
  gf=b2_phase_pool_forcing_t()
  ! One initial packet; reference execution does not deep-copy per outer.
  outer%wr=wr
  outer%guess=guess
  outer%ar=ar
  outer%previous_surface=previous_surface
  outer%root_iteration=root_iteration
  outer%gf=gf
  outer%canopy_coordinate=canopy_coordinate
  outer%heat_origin=heat_origin
  outer%hr=hr
  outer%qg=qg
  outer%qc=qc
  outer%evg=evg
  outer%ew=ew
  outer%soil_t=soil_t
  outer%bare_t=bare_t
  outer%bare_ground=bare_ground
  outer%ground_secant_ready=ground_secant_ready
  outer%ground_seed_needed=ground_seed_needed
  outer%ground_seed_c=ground_seed_c
  outer%pool_temperature=pool_temperature
  outer%pool_fraction=pool_fraction
  outer%pool_temperature_mode=pool_temperature_mode
  outer%pool_secant_ready=pool_secant_ready
  outer%canopy_probe_c=canopy_probe_c
  outer%node_donor_c=node_donor_c
  outer%dry_demand=dry_demand
  outer%dry_liquid=dry_liquid
  outer%dry_ice=dry_ice
  outer%dry_c=dry_c
  outer%root_relaxed=root_relaxed
  outer%root_weight=root_weight
  outer%kappa_error=kappa_error
  outer%sink=sink
  allocate(outer%up(n+1))
  if(present(thermal_material))then
   outer%conductivity_guess=conductivity_guess
   allocate(outer%conductivity_next(n),outer%thermal_capacity(n))
  endif
  associate( &
   bare_t=>outer%bare_t, &
   wr=>outer%wr,water=>outer%water,guess=>outer%guess, &
   roots=>outer%roots,top=>outer%top,ar=>outer%ar, &
   surface=>outer%surface,previous_surface=>outer%previous_surface,root_iteration=>outer%root_iteration, &
   p=>outer%p,gf=>outer%gf,cf=>outer%cf, &
   allocation=>outer%allocation,cap_top=>outer%cap_top,available=>outer%available, &
   canopy=>outer%canopy,canopy_coordinate=>outer%canopy_coordinate,heat=>outer%heat, &
   heat_origin=>outer%heat_origin,hr=>outer%hr,qg=>outer%qg, &
   qc=>outer%qc,evg=>outer%evg,ew=>outer%ew, &
   soil_t=>outer%soil_t,ground_t=>outer%ground_t,canopy_t=>outer%canopy_t, &
   old_root=>outer%old_root,liquid_rain=>outer%liquid_rain,solid_rain=>outer%solid_rain, &
   liquid_t=>outer%liquid_t,solid_t=>outer%solid_t,free_liquid=>outer%free_liquid, &
   soil_r=>outer%soil_r,cap_mm=>outer%cap_mm,qlo=>outer%qlo, &
   qhi=>outer%qhi,canopy_probe_c=>outer%canopy_probe_c,ground_seed_c=>outer%ground_seed_c, &
   pool_temperature=>outer%pool_temperature,pool_fraction=>outer%pool_fraction,node_donor_c=>outer%node_donor_c, &
   clock_start=>outer%clock_start,clock_end=>outer%clock_end,kappa_error=>outer%kappa_error, &
   top_atmospheric_k=>outer%top_atmospheric_k,top_saturated_k=>outer%top_saturated_k,dry_demand=>outer%dry_demand, &
   dry_liquid=>outer%dry_liquid,dry_ice=>outer%dry_ice,dry_c=>outer%dry_c, &
   root_weight=>outer%root_weight,ok=>outer%ok,bare_ground=>outer%bare_ground, &
   bounds=>outer%bounds,ground_secant_ready=>outer%ground_secant_ready,ground_seed_needed=>outer%ground_seed_needed, &
   pool_temperature_mode=>outer%pool_temperature_mode,pool_secant_ready=>outer%pool_secant_ready,supply_deficit=>outer%supply_deficit, &
   root_relaxed=>outer%root_relaxed,sink=>outer%sink,up=>outer%up, &
   thermal_capacity=>outer%thermal_capacity,conductivity_guess=>outer%conductivity_guess,conductivity_next=>outer%conductivity_next, &
   st=>outer%st,i=>outer%i)
  do it=1,160
   if(parameters%numerical%joint_surface_step)frozen_outer=outer
   call evaluate_native_outer(outer_action,outer,result)
   if(outer_action==1)return
   if(outer_action==2)then
    joint_line_alpha=1;line_owner_mode=0;cycle
   endif
   call observe_native_outer(outer,newqg,newqc,rg,rc,bare_residual)
   if(parameters%numerical%joint_surface_step)then
    if(joint_packet_mode(outer)/=line_owner_mode)joint_line_alpha=1
    line_owner_mode=joint_packet_mode(outer)
   endif
   joint_available=.false.;joint_mode=0
   if(parameters%numerical%joint_surface_step.and.it>=4.and. &
    (max(abs(rg),abs(rc))>outer_limit.or.abs(ew-surface%canopy_potential_vapor_mm)>parameters%numerical%vapor_interface_mm.or. &
     abs(evg-surface%soil_mm)>parameters%numerical%vapor_interface_mm) &
    .and.result%joint_surface_native_evaluations<parameters%numerical%joint_native_max) &
    call propose_native_joint(frozen_outer,outer,result,joint_next,joint_available,joint_mode,joint_line_alpha,joint_next_dry)
   nextqc=qc
   if(ar%canopy_capacity_mm>0)then
    effective_rb=ar%rb
    if(ar%dynamic_transfer)effective_rb=surface%transfer%rb
    call advance_b2_phase_coordinate(parameters%pool,canopy_work,cf,qc,rc, &
     seconds*surface%mean_wet_fraction*(ar%air_density*1005/effective_rb+10d0),canopy_coordinate,bounds)
    if(.not.bounds)then
     if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_CANOPY_BOUND_FAILURE',it,qc,cf%vapor_export,cf%material_liquid_in,cf%material_ice_in,canopy_coordinate%temperature
     result%status=6;return
    endif
   endif
   nextqg=qg+.5d0*rg
   if(.not.bare_ground.and..not.ground_secant_ready)then
    if(available%candidate%water%ice>0.and.available%candidate%water%liquid>0)then
     nextqg=newqg
    else
     call bound_b2_phase_trial_heat(p,winter_base%surface,gf,qlo,qhi,bounds,ground_t+.001d0,qplus)
     if(bounds)then
      call bound_b2_phase_trial_heat(p,winter_base%surface,gf,qlo,qhi,bounds,ground_t-.001d0,qminus)
      if(bounds)then
       ground_capacity=(qplus-qminus)/.002d0
       effective_rf=ar%rf
       if(ar%dynamic_transfer)effective_rf=surface%transfer%rf
       if(ground_capacity>0)nextqg=qg+rg/(1+seconds*(ar%air_density*1005/effective_rf+hr%contact(1)*1d4/seconds+10d0)/ground_capacity)
      endif
     endif
    endif
   endif
   if(ground_secant_ready.and..not.bare_ground)then
    dq=qg-oldqg;dr=rg-oldrg
    if(abs(dq)>1d-12.and.dr*dq<0)nextqg=qg-rg*dq/dr
   endif
   oldqg=qg;oldrg=rg
   ground_secant_ready=.true.
   if(.not.bare_ground)then
    effective_rf=ar%rf
    if(ar%dynamic_transfer)effective_rf=surface%transfer%rf
    phase_denominator=seconds*(ar%air_density*1005/effective_rf+hr%contact(1)*1d4/seconds+10d0)
    if(pool_temperature_mode)then
     phase_epsilon=.001d0
     if(pool_temperature<0)phase_epsilon=-phase_epsilon
     call bound_b2_phase_trial_heat(p,winter_base%surface,gf,qlo,qhi,bounds,pool_temperature+phase_epsilon,qplus)
     if(bounds)then
      ground_capacity=(qplus-qg)/phase_epsilon
      phase_denominator=phase_denominator+max(0d0,ground_capacity)
     endif
     next_pool_t=pool_temperature+rg/phase_denominator
     dq=pool_temperature-old_pool_t;dr=rg-old_pool_r
     if(pool_secant_ready.and.abs(dq)>1d-12.and.dr*dq<0)next_pool_t=pool_temperature-rg*dq/dr
     old_pool_t=pool_temperature;old_pool_r=rg;pool_secant_ready=.true.
     if(next_pool_t*pool_temperature<0)then
      pool_temperature_mode=.false.;pool_fraction=merge(1d0,0d0,pool_temperature<0)
      pool_temperature=0;pool_secant_ready=.false.
     else
      do while(next_pool_t<p%phase%tmin.or.next_pool_t>p%phase%tmax)
       next_pool_t=(pool_temperature+next_pool_t)/2
      enddo
      pool_temperature=next_pool_t
     endif
    else
     call bound_b2_phase_trial_heat(p,winter_base%surface,gf,qlo,qhi,bounds,0d0,q_liquid0,0d0)
     call bound_b2_phase_trial_heat(p,winter_base%surface,gf,qlo,qhi,bounds,0d0,q_ice0,1d0)
     if(q_ice0==q_liquid0)then
      pool_temperature_mode=.true.;pool_temperature=0;pool_secant_ready=.false.
      next_fraction=pool_fraction
     else
     next_fraction=pool_fraction+rg/(q_ice0-q_liquid0)
     endif
     if(next_fraction<0.or.next_fraction>1)then
      pool_temperature_mode=.true.;pool_secant_ready=.false.
      pool_fraction=max(0d0,min(1d0,next_fraction))
      pool_temperature=rg/phase_denominator
     else
      pool_fraction=next_fraction
     endif
    endif
   endif
   error=max(abs(newqg-qg),abs(newqc-qc))
   if(present(diagnostics_unit))then
    if(bare_ground.and.it>=153)then
     write(diagnostics_unit,*)'SEASONAL_BARE_SCALAR_CURRENT',it,bare_t,ground_t,canopy_t,surface%temperature, &
      surface%node_q,rg,rc,oldbare_t,oldbare_r
     write(diagnostics_unit,*)'SEASONAL_BARE_ENERGY_TERMS',it,surface%ground_nonadvective_w_m2*seconds, &
      heat%g_down_j_m2,heat%top_liquid_down_j_m2,surface%vapor_surface_w_m2(3)*seconds, &
      liquid_rain*4180*liquid_t,hr%contact(1),heat%temperature_c(1)
     write(diagnostics_unit,*)'SEASONAL_BARE_SURFACE_BRANCH',it,surface%dry_condensation_branch, &
      surface%air_condensation_branch,surface%solver_attempt,surface%solver_iterations, &
      surface%transfer%ra,surface%transfer%rb,surface%transfer%rf,surface%transfer%inv_obukhov_m,surface%transfer%beta
     write(diagnostics_unit,*)'SEASONAL_BARE_ROOT_EXCHANGE',it,surface%transpiration_mm,surface%potential_transpiration_mm, &
      sum(sink)*dt*10,water%top_flux,water%bottom_flux,surface%root_liquid_w_m2*seconds
     write(diagnostics_unit,*)'SEASONAL_BARE_WATER_TOTAL',it,hr%water1
     write(diagnostics_unit,*)'SEASONAL_BARE_ROOT_HEAD_INPUT',it,guess%pressure_head
     write(diagnostics_unit,*)'SEASONAL_BARE_ROOT_WATER_INPUT',it,guess%water_content
     if(present(thermal_material))then
      write(diagnostics_unit,*)'SEASONAL_BARE_KAPPA_GUESS',it,conductivity_guess
      write(diagnostics_unit,*)'SEASONAL_BARE_KAPPA_NEXT',it,conductivity_next
      write(diagnostics_unit,*)'SEASONAL_BARE_SOIL_T',it,heat%temperature_c
      write(diagnostics_unit,*)'SEASONAL_BARE_SOIL_ICE',it,heat%ice_theta
     endif
    endif
    if(it<=3.or.mod(it,10)==0)then
     write(diagnostics_unit,*)'SEASONAL_OUTER',it,error,rg,rc,evg,surface%soil_mm,ew,surface%canopy_potential_vapor_mm
     flush(diagnostics_unit)
    endif
   endif
   gf%infiltration=max(0d0,-water%top_flux*dt*10)
   gf%exfiltration=max(0d0,water%top_flux*dt*10);gf%soil_donor_c=heat%temperature_c(1)
   if(bare_ground)then
    ground=available
    if(parameters%zero_end_phase_throughflow)then
     if(outer%phase_throughflow_active)then
      ground=outer%phase_throughflow%native
     else
      ground=b2_phase_pool_result_t();ground%produced=.true.;ground%status=0
      ground%candidate%water%temperature=ground_t
      call initialize_b2_pool_caloric(ground%caloric,p)
      call evaluate_phase_energy13(ground%caloric,ground%ledger)
     endif
    endif
   else
    call trial_b2_surface_phase_pool(parameters%pool,winter_base%surface,gf,ground)
   endif
   if(.not.ground%produced)then
    joint_line_alpha=1;line_owner_mode=0
    if(present(diagnostics_unit))call write_ground_supply_frame('CURRENT',outer,ground,result)
    call reset_b2_root_fixed_point(root_iteration);root_relaxed=.false.;root_weight=1
    ! A changed vapor/heat guess may leave insufficient liquid. Retry from base.
    qg=nextqg;qc=nextqc
    evg=surface%soil_mm;ew=surface%canopy_potential_vapor_mm
    dry_demand=min(0d0,surface%dry_potential_vapor_mm);dry_liquid=surface%dry_condensate_liquid_mm
    dry_ice=surface%dry_condensate_ice_mm;dry_c=surface%temperature(2)
    node_donor_c=surface%temperature(4)
    if(present(thermal_material))conductivity_guess=conductivity_next
    guess=water%candidate_state;ar%root_donor_c=heat%temperature_c;cycle
   endif
   if(present(diagnostics_unit))then
    if(it>=153)then
     ! Read-only failed/final-outer witness, including finite pool regimes.
     write(diagnostics_unit,*)'SEASONAL_COUPLED_PHASE_POINT',it,bare_ground,bare_t,ground_t,canopy_t, &
      pool_temperature,pool_fraction,qg,qc,rg,rc,error
     write(diagnostics_unit,*)'SEASONAL_COUPLED_VAPOR',it,evg,surface%soil_mm,ew,surface%canopy_potential_vapor_mm, &
      dry_demand,surface%dry_potential_vapor_mm,node_donor_c,surface%temperature(4)
     write(diagnostics_unit,*)'SEASONAL_COUPLED_GROUND_INPUT',it,gf%rain,gf%snow,gf%rain_c,gf%snow_c, &
      gf%material_liquid_in,gf%material_ice_in,gf%material_liquid_c,gf%material_ice_c, &
      gf%vapor_export,gf%vapor_donor_c,gf%infiltration,gf%exfiltration,gf%soil_donor_c,gf%heat_j_m2
     write(diagnostics_unit,*)'SEASONAL_COUPLED_STORES',it,canopy_work%water%liquid,canopy_work%water%ice, &
      canopy%phase%candidate%water%liquid,canopy%phase%candidate%water%ice,canopy%phase%candidate%water%temperature, &
      ground%candidate%water%liquid,ground%candidate%water%ice,ground%candidate%water%temperature, &
      available%candidate%water%liquid,available%candidate%water%ice,available%candidate%water%temperature
     write(diagnostics_unit,*)'SEASONAL_COUPLED_ROOT_TOTAL',it,surface%potential_transpiration_mm,surface%transpiration_mm, &
      old_root,root_weight,result%root_hydraulic_relaxation_active
     write(diagnostics_unit,*)'SEASONAL_COUPLED_ROOT_SINK',it,sink
     write(diagnostics_unit,*)'SEASONAL_COUPLED_GUESS_H',it,guess%pressure_head
     write(diagnostics_unit,*)'SEASONAL_COUPLED_RAW_H',it,water%candidate_state%pressure_head
     write(diagnostics_unit,*)'SEASONAL_COUPLED_GUESS_THETA',it,guess%water_content
     write(diagnostics_unit,*)'SEASONAL_COUPLED_RAW_THETA',it,water%candidate_state%water_content
     write(diagnostics_unit,*)'SEASONAL_COUPLED_USED_DONOR_T',it,ar%root_donor_c
     write(diagnostics_unit,*)'SEASONAL_COUPLED_CURRENT_HEAT_T',it,heat%temperature_c
    endif
   endif
   wet_interface_ok=abs(ew-surface%canopy_potential_vapor_mm)<parameters%numerical%vapor_interface_mm
   if(error<outer_limit.and.abs(evg-surface%soil_mm)<parameters%numerical%vapor_interface_mm.and.old_root<1d-8 &
    .and.abs(dry_liquid-surface%dry_condensate_liquid_mm)<parameters%numerical%vapor_interface_mm &
    .and.abs(dry_ice-surface%dry_condensate_ice_mm)<parameters%numerical%vapor_interface_mm &
    .and.abs(node_donor_c-surface%temperature(4))<parameters%numerical%node_temperature_c &
    .and.kappa_error<parameters%numerical%conductivity_relative)then
    if(.not.wet_interface_ok.and.parameters%numerical%certify_canopy_exchange)then
     call certify_canopy_observables(parameters%pool,canopy_work,cf,ar,surface,canopy,water%candidate_state, &
      heat%temperature_c,ew,seconds,parameters%numerical%vapor_interface_mm,outer_limit, &
      parameters%numerical%node_temperature_c,certificate_surface,exchange_mass,exchange_energy,exchange_root,exchange_ok)
     if(exchange_ok)then
      wet_interface_ok=.true.;result%canopy_exchange_certificate_used=.true.
      result%canopy_exchange_water_defect_mm=exchange_mass
      result%canopy_exchange_energy_defect_j_m2=exchange_energy
      result%canopy_exchange_root_defect_mm=exchange_root
      result%root_endpoint_error_mm=exchange_root
     endif
     if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_CANOPY_EXCHANGE_CERTIFICATE',it, &
      exchange_ok,exchange_mass,exchange_energy,exchange_root
    endif
    endpoint_ok=wet_interface_ok
    if(wet_interface_ok.and.(result%root_hydraulic_relaxation_active.or.result%joint_surface_proposals>0 &
     .or.outer%phase_throughflow_active) &
     .and..not.result%canopy_exchange_certificate_used)then
     call certify_root_endpoint(ar,surface,water%candidate_state,heat%temperature_c,seconds,endpoint_error,st)
     result%root_endpoint_error_mm=endpoint_error
     if(st/=0)then
      result%status=9
      if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_ROOT_ENDPOINT_NATIVE',st
      return
     endif
     endpoint_ok=endpoint_ok.and.endpoint_error<=1d-8
     if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_ROOT_ENDPOINT',it,endpoint_error,endpoint_ok
    endif
    if(endpoint_ok)exit
   endif
   qg=nextqg;qc=nextqc
   if(bare_ground)then
    effective_rf=ar%rf
    if(ar%dynamic_transfer)effective_rf=surface%transfer%rf
    nextbare_t=bare_t+.5d0*bare_residual/seconds/(ar%air_density*1005/effective_rf+hr%contact(1)*1d4/seconds+10d0)
    dq=bare_t-oldbare_t;dr=bare_residual-oldbare_r
    if(it>1.and.abs(dq)>1d-12.and.dr*dq<0)nextbare_t=bare_t-bare_residual*dq/dr
    oldbare_t=bare_t;oldbare_r=bare_residual
    ! A bracket for trial temperatures only. An out-of-range physical root
    ! cannot pass the unchanged independent whole-enthalpy acceptance budget.
    if(parameters%extended_soil_phase_domain)then
     if(.not.ieee_is_finite(nextbare_t))return
     if(bare_t<parameters%pool%phase%tmin.or.bare_t>parameters%pool%phase%tmax)return
     do while(nextbare_t<parameters%pool%phase%tmin.or.nextbare_t>parameters%pool%phase%tmax)
      nextbare_t=(bare_t+nextbare_t)/2
     enddo
     bare_t=nextbare_t
    else
     bare_t=max(-19.99d0,min(49.99d0,nextbare_t))
    endif
   endif
   evg=surface%soil_mm;ew=surface%canopy_potential_vapor_mm
    dry_demand=min(0d0,surface%dry_potential_vapor_mm);dry_liquid=surface%dry_condensate_liquid_mm
    dry_ice=surface%dry_condensate_ice_mm;dry_c=surface%temperature(2)
   canopy_probe_c=surface%temperature(2)
   node_donor_c=surface%temperature(4)
   if(present(thermal_material))conductivity_guess=conductivity_next
   if(joint_available)then
    ! Proposal only: every CURRENT native receipt and publication gate stays.
    ! The NEXT outer recomputes all owners after its auxiliary updates.
    if(joint_mode==1)then
     bare_t=joint_next(1);oldbare_t=bare_t;oldbare_r=0
    else if(joint_mode==2)then
     pool_temperature=joint_next(1);pool_temperature_mode=.true.;pool_fraction=0
     pool_secant_ready=.false.;ground_secant_ready=.false.
    endif
    canopy_coordinate%temperature=joint_next(2);canopy_coordinate%temperature_mode=.true.
    canopy_coordinate%ice_fraction=0;canopy_coordinate%secant_ready=.false.
    ! These are NEXT numerical demands, never modified CURRENT flux receipts.
    ew=joint_next(3);evg=joint_next(4)
    dry_liquid=joint_next_dry(1);dry_ice=joint_next_dry(2)
   endif
   if(parameters%numerical%damp_root_hydraulics)then
    call advance_b2_root_fixed_point(guess%pressure_head,water%candidate_state%pressure_head,rooted,old_root, &
     root_iteration,relaxed_head,ok)
    if(.not.ok)return
    call inspect_b2_root_fixed_point(root_iteration,root_relaxed,root_weight)
    guess=water%candidate_state
    if(root_weight/=1d0)then
     guess%pressure_head=relaxed_head
     call hyd%evaluate(guess%pressure_head,guess%water_content,guess_k,guess_c,guess_dk)
     if(any(.not.ieee_is_finite(guess%water_content)))return
    endif
    result%root_hydraulic_relaxation_active=result%root_hydraulic_relaxation_active.or.root_relaxed
    result%root_hydraulic_weight=root_weight
    if(present(diagnostics_unit).and.root_relaxed)write(diagnostics_unit,*)'SEASONAL_ROOT_RELAXATION',it,root_weight,old_root
   else
    guess=water%candidate_state
   endif
   ar%root_donor_c=heat%temperature_c;soil_t=heat%temperature_c(1)
  enddo
  result%iterations=min(it,160);result%water=water;result%surface=surface;result%heat=heat
  result%ground=ground;result%canopy=canopy;result%status=8
  if(parameters%zero_end_phase_throughflow.and.outer%phase_throughflow_active)then
   result%zero_end_phase_throughflow_used=.true.
   result%zero_end_phase_throughflow_ice_mm=outer%phase_throughflow%ice_converted_mm
   result%zero_end_phase_throughflow_heat_j_m2=outer%phase_throughflow%required_heat_j_m2
  endif
  result%conductivity_relative_error=kappa_error
  if(present(thermal_material))result%soil_conductivity_j_cm_k_day=conductivity_guess
  if(it>160)return
  result%phase_temperature_error=max(abs(ground%candidate%water%temperature-ground_t), &
   abs(canopy%phase%candidate%water%temperature-canopy_t))
  initial_mass=10*sum(request%base_state%water_content*request%parameters%dz)+ &
   winter_base%surface%water%liquid+winter_base%surface%water%ice+canopy_base%water%liquid+canopy_base%water%ice
  final_mass=10*sum(water%candidate_state%water_content*request%parameters%dz)+ &
   ground%candidate%water%liquid+ground%candidate%water%ice+ &
   canopy%phase%candidate%water%liquid+canopy%phase%candidate%water%ice
  water_error=final_mass-initial_mass-ar%rain_mm-snow_mm+surface%interception_mm-surface%dew_mm+ &
   surface%soil_mm+surface%transpiration_mm+ground%runoff-water%bottom_flux*dt*10
  result%water_residual_mm=water_error
  if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_WATER_GATE',water_error
  if(abs(water_error)>1d-7)return
  if(result%canopy_exchange_certificate_used)then
   fresh_water=water_error+certificate_surface%interception_mm-certificate_surface%dew_mm &
    -surface%interception_mm+surface%dew_mm+certificate_surface%soil_mm-surface%soil_mm &
    +certificate_surface%transpiration_mm-surface%transpiration_mm
   result%canopy_exchange_fresh_water_residual_mm=fresh_water
   if(abs(fresh_water)>1d-7)return
  endif
  if(heat%frozen%produced)then
   stock=sum(heat%frozen%ledger%u1-heat%frozen%ledger%u0)
   gas=heat%frozen%ledger%phase_energy_face(3,1)-heat%frozen%ledger%phase_energy_face(3,n+1)
   do i=1,n
    gas=gas+.012d0*hr%gas_in(i)*hr%material(i)%gas_heat_capacity_j_cm3_k*1d6/1.2d0*ar%air_c
   enddo
   bottom_c=heat%frozen%caloric%conduction(n+1);bottom_l=heat%frozen%ledger%phase_energy_face(1,n+1)
  else
   stock=heat%warm%storage_change*1d4
   gas=(heat%warm%gas_energy(1)-heat%warm%gas_energy(n+1))*1d4
   do i=1,n
    gas=gas+1d4*hr%material(i)%gas_heat_capacity_j_cm3_k*hr%gas_in(i)*ar%air_c
   enddo
   bottom_c=heat%warm%conductive_energy(n+1)*1d4;bottom_l=heat%warm%water_energy(n+1)*1d4
  endif
  stock=stock+sum(ground%ledger%u1-ground%ledger%u0)+sum(canopy%phase%ledger%u1-canopy%phase%ledger%u0)
  if(result%capacity_release%released)stock=stock+sum(result%capacity_release%ledger%u1-result%capacity_release%ledger%u0)
  rain_h=ar%rain_mm*4180*ar%rain_temperature_c;snow_h=snow_mm*(-333580d0+2100*snow_c)
  runoff_h=ground%runoff*ground%liquid_specific_j_kg
  external=(surface%rn-surface%h-surface%vapor_air_w_m2)*seconds+rain_h+snow_h-bottom_c-bottom_l+gas-runoff_h
  if(ar%air_condensate_export)external=external-surface%condensate_air_w_m2*seconds
  result%whole_storage_change_j_m2=stock;result%whole_external_j_m2=external
  result%gas_external_j_m2=gas;result%bottom_conduction_j_m2=bottom_c;result%bottom_liquid_j_m2=bottom_l
  result%rain_enthalpy_j_m2=rain_h;result%snow_enthalpy_j_m2=snow_h;result%runoff_enthalpy_j_m2=runoff_h
  result%whole_enthalpy_residual_j_m2=stock-external
  if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_ENERGY_GATE',stock-external
  if(abs(stock-external)>max(parameters%numerical%whole_energy_abs_j,seconds*parameters%numerical%whole_energy_w))return
  if(result%canopy_exchange_certificate_used)then
   fresh_external=external+seconds*(certificate_surface%rn-surface%rn-certificate_surface%h+surface%h &
    -certificate_surface%vapor_air_w_m2+surface%vapor_air_w_m2)
   if(ar%air_condensate_export)fresh_external=fresh_external-seconds*(certificate_surface%condensate_air_w_m2-surface%condensate_air_w_m2)
   result%canopy_exchange_fresh_enthalpy_residual_j_m2=stock-fresh_external
   if(abs(stock-fresh_external)>max(parameters%numerical%whole_energy_abs_j,seconds*parameters%numerical%whole_energy_w))return
  endif
  result%accepted_water=water%candidate_state
  call invert_b2_liquid_content(hp,dt,heat%liquid_theta,heads,st)
  if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_HEAD_GATE',st
  if(st/=B2_FP_OK)return
  ! At full pores retain the solved pressure excess above the old cryogenic
  ! cap, rebased to the new thermally diagnosed cap. Unsaturated heads are the
  ! native liquid-content inverse. No accepted water amount is changed.
  where(water%candidate_state%water_content==hp%cofgen(2,:)) &
   heads=heads+max(0d0,water%candidate_state%pressure_head-cap_heads)
  result%accepted_water%pressure_head=heads;result%accepted_water%ponding_depth=ground%pond_liquid/10
  stageheat%produced=.true.;stageheat%liquid_theta=heat%liquid_theta;stageheat%ice_theta=heat%ice_theta
  call stage_b2_winter_candidate(winter_base,stageheat,ground,seconds,result%winter_candidate,st)
  if(st/=B2_WS_OK)return
  result%status=0;result%produced=.true.
  end associate
 contains
  subroutine observe_native_outer(packet,new_ground,new_canopy,ground_residual,canopy_residual,bare_energy)
   type(b2_outer_packet_t),intent(in)::packet
   real(real64),intent(out)::new_ground,new_canopy,ground_residual,canopy_residual,bare_energy
   new_ground=packet%surface%ground_nonadvective_w_m2*seconds-packet%heat%g_down_j_m2
   new_canopy=packet%surface%canopy_nonadvective_w_m2*seconds
   canopy_residual=new_canopy-packet%qc;bare_energy=0
   if(packet%bare_ground)then
    bare_energy=new_ground-packet%heat%top_liquid_down_j_m2-packet%surface%vapor_surface_w_m2(3)*seconds &
     +packet%liquid_rain*4180*packet%liquid_t
    if(packet%phase_throughflow_active)then
     bare_energy=new_ground-packet%heat%top_liquid_down_j_m2-packet%surface%vapor_surface_w_m2(3)*seconds &
      +real(packet%phase_throughflow%incoming_enthalpy_j_m2,real64)
    endif
    new_ground=packet%qg+bare_energy
   endif
   ground_residual=new_ground-packet%qg
  end subroutine
  subroutine conditional_phase_throughflow(packet,temperature,trial_pond,aggregate,flow)
   type(b2_outer_packet_t),intent(in)::packet
   real(real64),intent(in)::temperature,trial_pond
   type(b2_seasonal_result_t),intent(inout)::aggregate
   type(b2_zero_end_throughflow_t),intent(out)::flow
   type(b2_phase_pool_forcing_t)::incoming
   flow=b2_zero_end_throughflow_t()
   if(.not.parameters%zero_end_phase_throughflow)return
   if(temperature<=0)return
   if(winter_base%surface%water%liquid/=0.or.winter_base%surface%water%ice/=0.or.winter_base%surface%snow_ice/=0)return
   if(request%base_state%ponding_depth/=0.or.trial_pond/=0)return
   if(packet%gf%snow+packet%gf%material_ice_in<=0.and..not.packet%phase_throughflow_active)return
   if(packet%gf%rain+packet%gf%snow+packet%gf%material_liquid_in+packet%gf%material_ice_in<=0)return
   incoming=packet%gf
   ! These are the distinct RAW net-soil/Darcian exchanges, not material
   ! inputs to the zero-end conversion. Their actual values remain in gf,
   ! the water RHS, native soil heat and the complete bare energy equation.
   incoming%infiltration=0;incoming%exfiltration=0;incoming%vapor_export=0;incoming%heat_j_m2=0
   aggregate%zero_end_phase_throughflow_evaluations=aggregate%zero_end_phase_throughflow_evaluations+1
   call trial_b2_zero_end_phase_throughflow(parameters%pool,winter_base%surface,incoming,temperature, &
    request%base_state%ponding_depth,trial_pond,flow)
  end subroutine
  logical function warm_joint_packet(packet) result(eligible)
   type(b2_outer_packet_t),intent(in)::packet
   eligible=joint_packet_mode(packet)>0
  end function
  integer function joint_packet_mode(packet) result(mode)
   type(b2_outer_packet_t),intent(in)::packet
   mode=0
   ! New physical throughflow owner is outside the previously certified
   ! bare/pool joint-probe graphs. Ordinary complete iterations still apply.
   if(packet%phase_throughflow_active)return
   if(.not.packet%canopy_coordinate%temperature_mode)return
   if(.not.packet%surface%produced.or..not.packet%heat%produced.or..not.packet%canopy%produced)return
   if(packet%water%status/=SW_SOLVE_CONVERGED)return
   if(min(packet%canopy_coordinate%temperature,packet%canopy_t)<=0)return
   if(packet%canopy%phase%candidate%water%liquid<=0.or.packet%canopy%phase%candidate%water%ice/=0)return
   if(packet%surface%mean_wet_fraction<=0)return
   if(packet%bare_ground)then
    if(packet%available%candidate%water%liquid/=0.or.packet%available%candidate%water%ice/=0)return
    if(packet%water%candidate_state%ponding_depth>1d-10.or.packet%bare_t<=0)return
    mode=1
   else
    if(.not.packet%pool_temperature_mode.or.min(packet%pool_temperature,packet%ground_t)<=0)return
    if(packet%available%candidate%water%liquid<=0.or.packet%available%candidate%water%ice/=0)return
    mode=2
   endif
  end function
  subroutine validate_joint_pool(packet,aggregate,valid)
   type(b2_outer_packet_t),intent(inout)::packet
   type(b2_seasonal_result_t),intent(inout)::aggregate
   logical,intent(out)::valid
   valid=.true.
   if(joint_packet_mode(packet)/=2)return
   if(aggregate%joint_surface_pool_checks>=parameters%numerical%joint_pool_max)then
    valid=.false.;return
   endif
   ! Additional native endpoint receipt is local to this numerical probe.
   ! The ordinary CURRENT/final ground object remains the physical authority.
   aggregate%joint_surface_pool_checks=aggregate%joint_surface_pool_checks+1
   call trial_b2_surface_phase_pool(parameters%pool,winter_base%surface,packet%gf,packet%joint_ground)
   valid=packet%joint_ground%produced
   if(.not.valid)then
    if(present(diagnostics_unit))call write_ground_supply_frame('JOINT',packet,packet%joint_ground,aggregate)
    return
   endif
   valid=packet%joint_ground%candidate%water%temperature>0.and. &
    packet%joint_ground%candidate%water%liquid>0.and.packet%joint_ground%candidate%water%ice==0
  end subroutine
  subroutine write_ground_supply_frame(label,packet,pool,aggregate)
   character(*),intent(in)::label
   type(b2_outer_packet_t),intent(in)::packet
   type(b2_phase_pool_result_t),intent(in)::pool
   type(b2_seasonal_result_t),intent(in)::aggregate
   if(.not.present(diagnostics_unit))return
   write(diagnostics_unit,*)'SEASONAL_FAILED_GROUND_BASE',label,it, &
    aggregate%joint_surface_native_evaluations,pool%status,pool%native_status, &
    winter_base%surface%water%liquid,winter_base%surface%water%ice, &
    winter_base%surface%water%temperature,winter_base%surface%snow_ice
   write(diagnostics_unit,*)'SEASONAL_FAILED_GROUND_FORCING',label,it, &
    packet%gf%rain,packet%gf%snow,packet%gf%material_liquid_in,packet%gf%material_ice_in, &
    packet%gf%vapor_export,packet%gf%infiltration,packet%gf%exfiltration,packet%gf%heat_j_m2, &
    packet%gf%rain_c,packet%gf%snow_c,packet%gf%material_liquid_c,packet%gf%material_ice_c, &
    packet%gf%vapor_donor_c,packet%gf%soil_donor_c
   write(diagnostics_unit,*)'SEASONAL_FAILED_GROUND_FRAME',label,it,packet%bare_ground, &
    packet%pool_temperature_mode,packet%pool_temperature,packet%pool_fraction,packet%ground_t, &
    packet%available%candidate%water%liquid,packet%available%candidate%water%ice, &
    packet%available%candidate%water%temperature,packet%water%top_flux, &
    packet%evg,packet%surface%soil_mm,packet%ew,packet%surface%canopy_potential_vapor_mm, &
    packet%liquid_rain,packet%canopy%liquid_throughfall
  end subroutine
  logical function same_joint_branch(a,b,reason,allow_dry_onset,allow_root_support_switch) result(same)
   type(b2_outer_packet_t),intent(in)::a,b
   integer,intent(out),optional::reason
   logical,intent(in),optional::allow_dry_onset
   logical,intent(in),optional::allow_root_support_switch
   type(soil_water_top_boundary_result_t)::ta,tb
   logical::dry_switch,root_switch
   same=.false.
   dry_switch=.false.
   root_switch=.false.
   if(present(allow_dry_onset))dry_switch=allow_dry_onset
   if(dry_switch)dry_switch=b2_warm_liquid_dry_onset(a%surface,b%surface)
   if(present(reason))reason=1
   if(.not.warm_joint_packet(a).or..not.warm_joint_packet(b))return
   if(present(reason))reason=18
   if(joint_packet_mode(a)/=joint_packet_mode(b))return
   if(joint_packet_mode(a)==2)then
    if(present(reason))reason=19
    if(.not.a%joint_ground%produced.or..not.b%joint_ground%produced)return
    if(present(reason))reason=20
    if(any((a%joint_ground%caloric%m1>0).neqv.(b%joint_ground%caloric%m1>0)))return
    if(present(reason))reason=21
    if(any((a%joint_ground%caloric%source_in>0).neqv.(b%joint_ground%caloric%source_in>0)))return
    if(present(reason))reason=22
    if(any((a%joint_ground%caloric%source_out>0).neqv.(b%joint_ground%caloric%source_out>0)))return
    if(present(reason))reason=23
    if(any((a%joint_ground%caloric%face>0).neqv.(b%joint_ground%caloric%face>0)).or. &
       any((a%joint_ground%caloric%face<0).neqv.(b%joint_ground%caloric%face<0)))return
    if(present(reason))reason=24
    if(any((a%joint_ground%caloric%transfer>0).neqv.(b%joint_ground%caloric%transfer>0)))return
    if(present(reason))reason=25
    if((a%joint_ground%candidate%snow_ice>0).neqv.(b%joint_ground%candidate%snow_ice>0))return
    if(present(reason))reason=26
    if((a%joint_ground%runoff>0).neqv.(b%joint_ground%runoff>0))return
    if(present(reason))reason=27
    if((a%gf%infiltration>0).neqv.(b%gf%infiltration>0))return
    if(present(reason))reason=28
    if((a%gf%exfiltration>0).neqv.(b%gf%exfiltration>0))return
   endif
   if(present(reason))reason=2
   if(a%surface%dry_condensation_branch/=b%surface%dry_condensation_branch.and..not.dry_switch)return
   if(present(reason))reason=3
   if(a%surface%air_condensation_branch/=b%surface%air_condensation_branch)return
   if(present(reason))reason=4
   if((a%surface%condensate_air_liquid_mm>0).neqv.(b%surface%condensate_air_liquid_mm>0))return
   if(present(reason))reason=5
   if((a%surface%condensate_air_ice_mm>0).neqv.(b%surface%condensate_air_ice_mm>0))return
   if(present(reason))reason=6
   if(((a%surface%dry_condensate_liquid_mm>0).neqv.(b%surface%dry_condensate_liquid_mm>0)).and..not.dry_switch)return
   if(present(reason))reason=7
   if((a%surface%dry_condensate_ice_mm>0).neqv.(b%surface%dry_condensate_ice_mm>0))return
   if(present(reason))reason=8
   if((a%surface%soil_mm>0).neqv.(b%surface%soil_mm>0))return
   if(present(reason))reason=9
   if((a%surface%soil_mm<0).neqv.(b%surface%soil_mm<0))return
   if(present(reason))reason=100
   if((a%surface%soil_mm>=a%ar%ground_vapor_capacity_mm).neqv. &
      (b%surface%soil_mm>=b%ar%ground_vapor_capacity_mm))return
   if(present(reason))reason=10
   if((a%surface%mean_wet_fraction==1).neqv.(b%surface%mean_wet_fraction==1))return
   if(present(reason))reason=11
   if((a%allocation%overflow_mm>0).neqv.(b%allocation%overflow_mm>0))return
   if(present(reason))reason=12
   if(present(allow_root_support_switch))then
    if(allow_root_support_switch)root_switch= &
     ((a%surface%potential_transpiration_mm>0).neqv.(b%surface%potential_transpiration_mm>0)).or. &
     any((a%sink>0).neqv.(b%sink>0))
   endif
   ! Only a fully native LINE candidate may cross root-support zero events.
   ! It still has the same frozen request/base/provider/donors; no sink is
   ! edited or accepted here. FD and baseline callers retain the strict keys.
   ! The caller must additionally lower the TRUE residual merit and returns
   ! NEXT coordinates only; final RAW-root and whole-column gates still apply.
   if(root_switch)then
    if(.not.all(ieee_is_finite([a%surface%potential_transpiration_mm,b%surface%potential_transpiration_mm, &
       a%surface%transpiration_mm,b%surface%transpiration_mm])))return
    if(min(a%surface%potential_transpiration_mm,b%surface%potential_transpiration_mm, &
       a%surface%transpiration_mm,b%surface%transpiration_mm)<0)return
    if(any(.not.ieee_is_finite(a%sink)).or.any(.not.ieee_is_finite(b%sink)))return
    if(any(a%sink<0).or.any(b%sink<0))return
   else
    if((a%surface%potential_transpiration_mm>0).neqv.(b%surface%potential_transpiration_mm>0))return
   endif
   if(present(reason))reason=13
   if(.not.root_switch)then
    if(any((a%sink>0).neqv.(b%sink>0)))return
   endif
   if(present(reason))reason=14
   if(any((a%heat%ice_theta>0).neqv.(b%heat%ice_theta>0)))return
   call a%top%evaluate(a%water%candidate_state%pressure_head(1),a%water%candidate_state%water_content(1), &
    a%water%candidate_state%ponding_depth,a%wr%boundary,ta)
   call b%top%evaluate(b%water%candidate_state%pressure_head(1),b%water%candidate_state%water_content(1), &
    b%water%candidate_state%ponding_depth,b%wr%boundary,tb)
   if(present(reason))reason=15
   if(ta%status/=SW_TOP_BOUNDARY_AVAILABLE.or.tb%status/=SW_TOP_BOUNDARY_AVAILABLE)return
   if(present(reason))reason=16
   if(ta%regime/=tb%regime.or.ta%route/=tb%route)return
   if(present(reason))reason=17
   if(ta%runoff_resolved.neqv.tb%runoff_resolved)return
   if(present(reason))reason=0
   same=.true.
  end function
  logical function same_outer_receipts(a,b) result(same)
   type(b2_outer_packet_t),intent(in)::a,b
   same=.false.
   if(.not.same_joint_branch(a,b))return
   if(any(a%water%candidate_state%pressure_head/=b%water%candidate_state%pressure_head))return
   if(any(a%water%candidate_state%water_content/=b%water%candidate_state%water_content))return
   if(any(a%heat%temperature_c/=b%heat%temperature_c).or.any(a%heat%ice_theta/=b%heat%ice_theta))return
   if(any(a%surface%temperature/=b%surface%temperature).or.a%surface%node_q/=b%surface%node_q)return
   if(any(a%sink/=b%sink).or.a%surface%soil_mm/=b%surface%soil_mm)return
   if(a%surface%canopy_potential_vapor_mm/=b%surface%canopy_potential_vapor_mm)return
   if(a%qc/=b%qc.or.a%qg/=b%qg)return
   if(any(a%canopy%phase%caloric%m1/=b%canopy%phase%caloric%m1))return
   if(any(a%canopy%phase%caloric%t1/=b%canopy%phase%caloric%t1))return
   if(any(a%canopy%phase%caloric%source_in/=b%canopy%phase%caloric%source_in))return
   if(any(a%canopy%phase%caloric%source_out/=b%canopy%phase%caloric%source_out))return
   if(joint_packet_mode(a)==2)then
    if(a%joint_ground%candidate%water%liquid/=b%joint_ground%candidate%water%liquid)return
    if(a%joint_ground%candidate%water%ice/=b%joint_ground%candidate%water%ice)return
    if(a%joint_ground%candidate%water%temperature/=b%joint_ground%candidate%water%temperature)return
    if(a%joint_ground%candidate%snow_ice/=b%joint_ground%candidate%snow_ice)return
    if(a%joint_ground%runoff/=b%joint_ground%runoff)return
    if(a%joint_ground%infiltration/=b%joint_ground%infiltration)return
    if(a%joint_ground%ice_vapor_export/=b%joint_ground%ice_vapor_export)return
    if(any(a%joint_ground%caloric%m0/=b%joint_ground%caloric%m0))return
    if(any(a%joint_ground%caloric%m1/=b%joint_ground%caloric%m1))return
    if(any(a%joint_ground%caloric%t0/=b%joint_ground%caloric%t0))return
    if(any(a%joint_ground%caloric%t1/=b%joint_ground%caloric%t1))return
    if(any(a%joint_ground%caloric%face/=b%joint_ground%caloric%face))return
    if(any(a%joint_ground%caloric%boundary_t/=b%joint_ground%caloric%boundary_t))return
    if(any(a%joint_ground%caloric%source_in/=b%joint_ground%caloric%source_in))return
    if(any(a%joint_ground%caloric%source_out/=b%joint_ground%caloric%source_out))return
    if(any(a%joint_ground%caloric%source_t/=b%joint_ground%caloric%source_t))return
    if(any(a%joint_ground%caloric%heat/=b%joint_ground%caloric%heat))return
    if(any(a%joint_ground%caloric%transfer/=b%joint_ground%caloric%transfer))return
    if(any(a%joint_ground%ledger%u0/=b%joint_ground%ledger%u0))return
    if(any(a%joint_ground%ledger%u1/=b%joint_ground%ledger%u1))return
   endif
   same=.true.
  end function
  subroutine evaluate_joint_probe(input,x,aggregate,output,residual,available_probe,vapor_guesses)
   type(b2_outer_packet_t),intent(in)::input
   real(real64),intent(in)::x(2)
   type(b2_seasonal_result_t),intent(inout)::aggregate
   type(b2_outer_packet_t),target,intent(out)::output
   real(real64),intent(out)::residual(2)
   logical,intent(out)::available_probe
   real(real64),intent(in),optional::vapor_guesses(2)
   logical::valid_pool
   type(b2_seasonal_result_t)::local_summary
   type(b2_canopy_dry_seed_t)::dry_seed
   real(real64)::g,c,bare_energy
   integer::action
   available_probe=.false.;residual=huge(1d0)
   if(aggregate%joint_surface_native_evaluations>=parameters%numerical%joint_native_max)then
    aggregate%joint_surface_probe_limit_hits=aggregate%joint_surface_probe_limit_hits+1;return
   endif
   if(any(.not.ieee_is_finite(x)).or.minval(x)<=0)return
   if(present(vapor_guesses))then
    if(any(.not.ieee_is_finite(vapor_guesses)))return
   endif
   aggregate%joint_surface_native_evaluations=aggregate%joint_surface_native_evaluations+1
   output=input
   if(present(vapor_guesses))then
    if(input%ar%dew_model==1.and.vapor_guesses(1)/=input%ew)then
     ! The signed native allocation changes its dry-area mass with EW.
     ! Repack numerical PRE inputs only; CURRENT receipts remain untouched.
     call trial_b2_canopy_dry_material_seed(input%ar%storage_mm,input%ar%canopy_phase_precip_mm, &
      input%ew,vapor_guesses(1),input%dry_demand,input%ar%canopy_capacity_mm, &
      input%dry_liquid,input%dry_ice,input%dry_c,dry_seed)
     if(.not.dry_seed%available)then
      aggregate%joint_surface_branch_rejections=aggregate%joint_surface_branch_rejections+1
      aggregate%joint_surface_last_branch_reason=29 ! Unidentified/unavailable numerical dry phase.
      if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_JOINT_DRY_SEED_REJECTION', &
       it,aggregate%joint_surface_native_evaluations,dry_seed%status
      return
     endif
     output%dry_liquid=dry_seed%liquid_mm;output%dry_ice=dry_seed%ice_mm
    endif
    output%ew=vapor_guesses(1);output%evg=vapor_guesses(2)
   endif
   if(input%bare_ground)then
    output%bare_t=x(1)
   else
    output%pool_temperature=x(1);output%pool_temperature_mode=.true.;output%pool_fraction=0
   endif
   output%canopy_coordinate%temperature=x(2)
   output%canopy_coordinate%temperature_mode=.true.
   local_summary=b2_seasonal_result_t();local_summary%capacity_release=aggregate%capacity_release
   call evaluate_native_outer(action,output,local_summary,.false.)
   aggregate%surface_cpu_s=aggregate%surface_cpu_s+local_summary%surface_cpu_s
   aggregate%water_cpu_s=aggregate%water_cpu_s+local_summary%water_cpu_s
   aggregate%heat_cpu_s=aggregate%heat_cpu_s+local_summary%heat_cpu_s
   aggregate%water_iterations=aggregate%water_iterations+local_summary%water_iterations
   aggregate%water_linear_solves=aggregate%water_linear_solves+local_summary%water_linear_solves
   aggregate%heat_newton_iterations=aggregate%heat_newton_iterations+local_summary%heat_newton_iterations
   aggregate%surface_seed_attempts=aggregate%surface_seed_attempts+local_summary%surface_seed_attempts
   aggregate%surface_seed_accepted=aggregate%surface_seed_accepted+local_summary%surface_seed_accepted
   aggregate%heat_seed_attempts=aggregate%heat_seed_attempts+local_summary%heat_seed_attempts
   aggregate%heat_seed_accepted=aggregate%heat_seed_accepted+local_summary%heat_seed_accepted
   aggregate%zero_end_phase_throughflow_evaluations=aggregate%zero_end_phase_throughflow_evaluations &
    +local_summary%zero_end_phase_throughflow_evaluations
   if(action/=0)then
    aggregate%joint_surface_native_rejections=aggregate%joint_surface_native_rejections+1
    aggregate%joint_surface_last_failed_native_status=local_summary%status
    if(local_summary%status==3)then
     aggregate%joint_surface_last_failed_shared_reason=local_summary%surface%solver_reason
     if(local_summary%surface%solver_reason==7) &
      aggregate%joint_surface_shared_reason7_rejections=aggregate%joint_surface_shared_reason7_rejections+1
    endif
    if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_JOINT_NATIVE_REJECTION',it, &
     aggregate%joint_surface_native_evaluations,action,local_summary%status,local_summary%surface%status, &
     local_summary%surface%solver_reason,x
    return
   endif
   if(.not.warm_joint_packet(output))then
    aggregate%joint_surface_branch_rejections=aggregate%joint_surface_branch_rejections+1
    aggregate%joint_surface_last_branch_reason=1
    if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_JOINT_CLASS_REJECTION',it, &
     aggregate%joint_surface_native_evaluations,x,output%bare_ground,output%ground_t,output%canopy_t, &
     output%available%candidate%water%liquid,output%available%candidate%water%ice, &
     output%canopy%phase%candidate%water%liquid,output%canopy%phase%candidate%water%ice
    return
   endif
   call validate_joint_pool(output,aggregate,valid_pool)
   if(.not.valid_pool)then
    aggregate%joint_surface_branch_rejections=aggregate%joint_surface_branch_rejections+1
    aggregate%joint_surface_last_branch_reason=19
    if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_JOINT_POOL_REJECTION',it, &
     aggregate%joint_surface_native_evaluations,output%joint_ground%status,output%joint_ground%native_status,x
    return
   endif
   call observe_native_outer(output,g,c,residual(1),residual(2),bare_energy)
   available_probe=all(ieee_is_finite(residual))
  end subroutine
  subroutine evaluate_native_four_probe(input,x,aggregate,output,residual,available_probe)
   type(b2_outer_packet_t),intent(in)::input
   real(real64),intent(in)::x(4)
   type(b2_seasonal_result_t),intent(inout)::aggregate
   type(b2_outer_packet_t),target,intent(out)::output
   real(real64),intent(out)::residual(4)
   logical,intent(out)::available_probe
   residual=huge(1d0);available_probe=.false.
   if(any(.not.ieee_is_finite(x)))return
   call evaluate_joint_probe(input,x(1:2),aggregate,output,residual(1:2),available_probe,x(3:4))
   if(.not.available_probe)return
   residual(3)=output%surface%canopy_potential_vapor_mm-x(3)
   residual(4)=output%surface%soil_mm-x(4)
   available_probe=all(ieee_is_finite(residual))
  end subroutine
  subroutine propose_native_joint(input,used,aggregate,next,available_proposal,coordinate_mode,line_start,next_dry)
   type(b2_outer_packet_t),intent(in)::input,used
   type(b2_seasonal_result_t),intent(inout)::aggregate
   real(real64),intent(out)::next(4)
   logical,intent(out)::available_proposal
   integer,intent(out)::coordinate_mode
   real(real64),intent(inout)::line_start
   real(real64),intent(out)::next_dry(2)
   type(b2_outer_packet_t),target::trial,certified_used,next_input,confirmed
   type(b2_four_coordinate_step_t)::proposal
   real(real64)::x(4),xp(4),r0(4),r(4),j(4,4),delta,alpha,merit,bounds_low(4),bounds_high(4), &
    coordinate_scale(4),residual_scale(4),confirmed_r(4)
   logical::ok_probe,column_ready,valid_pool
   integer::column,k,key_reason
   ! Experimental joint fixed point: physical temperature coordinates and
   ! SIGNED potential-canopy/ground demands. All four NEXT guesses move on
   ! one native-merit ray. No current inventory, sink or accepted flux is mixed.
   ! The 1e-3 mm coordinate unit is numerical scaling, not a water-mass floor.
   available_proposal=.false.;next=0;next_dry=0;coordinate_mode=0
   if(.not.warm_joint_packet(used))return
   coordinate_mode=joint_packet_mode(used)
   if(input%bare_ground.neqv.used%bare_ground)return
   if(coordinate_mode==2.and.(.not.input%pool_temperature_mode.or.input%pool_temperature<=0))return
   certified_used=used
   call validate_joint_pool(certified_used,aggregate,valid_pool)
   if(.not.valid_pool)return
   aggregate%joint_surface_attempts=aggregate%joint_surface_attempts+1
   aggregate%joint_surface_last_reason=1
   x=[input%bare_t,input%canopy_coordinate%temperature,input%ew,input%evg]
   if(coordinate_mode==2)x(1)=input%pool_temperature
   call evaluate_native_four_probe(input,x,aggregate,trial,r0,ok_probe)
   if(.not.ok_probe)return
   if(.not.same_outer_receipts(certified_used,trial))then
    aggregate%joint_surface_baseline_rejections=aggregate%joint_surface_baseline_rejections+1
    if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_JOINT_BASELINE_REJECTION',it, &
     aggregate%joint_surface_native_evaluations,maxval(abs(used%water%candidate_state%pressure_head-trial%water%candidate_state%pressure_head)), &
     maxval(abs(used%heat%temperature_c-trial%heat%temperature_c)),maxval(abs(used%surface%temperature-trial%surface%temperature)), &
     used%qc-trial%qc,used%qg-trial%qg
    return
   endif
   aggregate%joint_surface_isolation_checks=aggregate%joint_surface_isolation_checks+1
   ! Confirm only the NEXT dry interface against CURRENT surface material.
   ! Other auxiliaries (H, conductivity, node donor) stay in the frozen block.
   ! A confirmation still consumes the same caller-local native/pool quotas.
   next_input=input
   if(used%ar%dew_model==1)then
    next_input%ew=used%surface%canopy_potential_vapor_mm
    next_input%dry_demand=min(0d0,used%surface%dry_potential_vapor_mm)
    next_input%dry_liquid=used%surface%dry_condensate_liquid_mm
    next_input%dry_ice=used%surface%dry_condensate_ice_mm
    next_input%dry_c=used%surface%temperature(2)
   endif
   coordinate_scale=[1d0,1d0, &
    max(1d-3,abs(x(3)),abs(certified_used%surface%canopy_potential_vapor_mm)), &
    max(1d-3,abs(x(4)),abs(certified_used%surface%soil_mm))]
   residual_scale=[outer_limit,outer_limit,parameters%numerical%vapor_interface_mm,parameters%numerical%vapor_interface_mm]
   merit=maxval(abs(r0/residual_scale));if(merit<=1)return
   bounds_low=-huge(1d0);bounds_high=huge(1d0)
   bounds_low(1:2)=0;bounds_high(1:2)=min(parameters%pool%phase%tmax,used%ar%phase_temperature_bounds_c(2))
   do column=1,4
    ! FD resolution is independent of the natural trust-coordinate units.
    column_ready=.false.;delta=1d-4
    if(column>=3)delta=delta*1d-3
    do k=1,6
     xp=x;xp(column)=x(column)+delta
     if(xp(column)>bounds_low(column).and.xp(column)<bounds_high(column))then
      call evaluate_native_four_probe(input,xp,aggregate,trial,r,ok_probe)
      if(ok_probe)then
       if(same_joint_branch(certified_used,trial,key_reason))then
        j(:,column)=(r-r0)/(xp(column)-x(column));column_ready=.true.;exit
       endif
       aggregate%joint_surface_branch_rejections=aggregate%joint_surface_branch_rejections+1
       aggregate%joint_surface_last_branch_reason=key_reason
       if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_JOINT_BRANCH_REJECTION', &
        it,aggregate%joint_surface_native_evaluations,key_reason,xp
      endif
     endif
     if(mod(k,2)==1)then
      delta=-delta
     else
      delta=-delta/2
     endif
    enddo
    aggregate%joint_surface_last_reason=2
    if(.not.column_ready)return
   enddo
   call trial_b2_four_coordinate_step(x,r0,j,coordinate_scale,residual_scale,bounds_low,bounds_high,2d0,proposal)
   aggregate%joint_surface_last_reason=3
   if(.not.proposal%available)return
   ! Reuse only a successful numerical fraction within this immutable
   ! interval; owner changes and rejected-iterate recoveries reset it to 1.
   alpha=line_start
   if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_JOINT_LINE_START',it,alpha,coordinate_scale(3:4)
   do k=1,8
    xp=x+alpha*proposal%delta
    call evaluate_native_four_probe(input,xp,aggregate,trial,r,ok_probe)
    if(ok_probe)then
     if(same_joint_branch(certified_used,trial,key_reason,parameters%numerical%joint_dry_onset,.true.))then
      if(maxval(abs(r/residual_scale))<(1-1d-4*alpha)*merit)then
       ! The actually applied NEXT dry seed must itself be natively evaluable
       ! and merit-improving. No probe result becomes an accepted state.
       call evaluate_native_four_probe(next_input,xp,aggregate,confirmed,confirmed_r,ok_probe)
       if(.not.ok_probe)then
        alpha=alpha/2;cycle
       endif
       if(.not.same_joint_branch(certified_used,confirmed,key_reason,parameters%numerical%joint_dry_onset,.true.))then
        aggregate%joint_surface_branch_rejections=aggregate%joint_surface_branch_rejections+1
        aggregate%joint_surface_last_branch_reason=key_reason
        alpha=alpha/2;cycle
       endif
       if(maxval(abs(confirmed_r/residual_scale))>=(1-1d-4*alpha)*merit)then
        aggregate%joint_surface_merit_rejections=aggregate%joint_surface_merit_rejections+1
        if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_JOINT_DRY_CONFIRM_MERIT_REJECTION', &
         it,aggregate%joint_surface_native_evaluations,alpha,xp,r0,confirmed_r
        alpha=alpha/2;cycle
       endif
       r=confirmed_r
       line_start=alpha
       next_dry=[confirmed%dry_liquid,confirmed%dry_ice]
       next=xp;available_proposal=.true.;aggregate%joint_surface_proposals=aggregate%joint_surface_proposals+1
       aggregate%joint_surface_last_reason=0
       if(present(diagnostics_unit))then
        if(((certified_used%surface%potential_transpiration_mm>0).neqv. &
            (confirmed%surface%potential_transpiration_mm>0)).or. &
           any((certified_used%sink>0).neqv.(confirmed%sink>0))) &
         write(diagnostics_unit,*)'SEASONAL_JOINT_ROOT_SUPPORT_SWITCH',it, &
          certified_used%surface%potential_transpiration_mm,confirmed%surface%potential_transpiration_mm, &
          count(certified_used%sink>0),count(confirmed%sink>0),r0,r
       endif
       if(b2_warm_liquid_dry_onset(certified_used%surface,confirmed%surface))then
        aggregate%joint_surface_dry_onset_proposals=aggregate%joint_surface_dry_onset_proposals+1
        if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_JOINT_DRY_ONSET',it, &
         certified_used%surface%dry_condensation_branch,confirmed%surface%dry_condensation_branch, &
         confirmed%surface%temperature(2),confirmed%surface%temperature(4),r0,r
       endif
       if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_JOINT_FOUR_PROPOSAL',it,x,next,r0,r, &
        aggregate%joint_surface_native_evaluations
       return
      endif
      aggregate%joint_surface_merit_rejections=aggregate%joint_surface_merit_rejections+1
      if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_JOINT_FOUR_MERIT_REJECTION', &
       it,aggregate%joint_surface_native_evaluations,alpha,xp,r0,r
     else
      aggregate%joint_surface_branch_rejections=aggregate%joint_surface_branch_rejections+1
      aggregate%joint_surface_last_branch_reason=key_reason
      if(present(diagnostics_unit))write(diagnostics_unit,*)'SEASONAL_JOINT_BRANCH_REJECTION', &
       it,aggregate%joint_surface_native_evaluations,key_reason,xp
     endif
    endif
    alpha=alpha/2
   enddo
   aggregate%joint_surface_last_reason=4
  end subroutine
  subroutine evaluate_native_outer(action,packet,summary,log_trial)
   integer,intent(out)::action
   type(b2_outer_packet_t),target,intent(inout)::packet
   type(b2_seasonal_result_t),intent(inout)::summary
   logical,intent(in),optional::log_trial
   logical::log_evaluation
   type(b2_zero_end_throughflow_t)::phase_flow
   log_evaluation=.true.;if(present(log_trial))log_evaluation=log_trial
   associate( &
    bare_t=>packet%bare_t, &
    wr=>packet%wr,water=>packet%water,guess=>packet%guess, &
    roots=>packet%roots,top=>packet%top,ar=>packet%ar, &
    surface=>packet%surface,previous_surface=>packet%previous_surface,root_iteration=>packet%root_iteration, &
    p=>packet%p,gf=>packet%gf,cf=>packet%cf, &
    allocation=>packet%allocation,cap_top=>packet%cap_top,available=>packet%available, &
    canopy=>packet%canopy,canopy_coordinate=>packet%canopy_coordinate,heat=>packet%heat, &
    heat_origin=>packet%heat_origin,hr=>packet%hr,qg=>packet%qg, &
    qc=>packet%qc,evg=>packet%evg,ew=>packet%ew, &
    soil_t=>packet%soil_t,ground_t=>packet%ground_t,canopy_t=>packet%canopy_t, &
    old_root=>packet%old_root,liquid_rain=>packet%liquid_rain,solid_rain=>packet%solid_rain, &
    liquid_t=>packet%liquid_t,solid_t=>packet%solid_t,free_liquid=>packet%free_liquid, &
    soil_r=>packet%soil_r,cap_mm=>packet%cap_mm,qlo=>packet%qlo, &
    qhi=>packet%qhi,canopy_probe_c=>packet%canopy_probe_c,ground_seed_c=>packet%ground_seed_c, &
    pool_temperature=>packet%pool_temperature,pool_fraction=>packet%pool_fraction,node_donor_c=>packet%node_donor_c, &
    clock_start=>packet%clock_start,clock_end=>packet%clock_end,kappa_error=>packet%kappa_error, &
    top_atmospheric_k=>packet%top_atmospheric_k,top_saturated_k=>packet%top_saturated_k,dry_demand=>packet%dry_demand, &
    dry_liquid=>packet%dry_liquid,dry_ice=>packet%dry_ice,dry_c=>packet%dry_c, &
    root_weight=>packet%root_weight,ok=>packet%ok,bare_ground=>packet%bare_ground, &
    bounds=>packet%bounds,ground_secant_ready=>packet%ground_secant_ready,ground_seed_needed=>packet%ground_seed_needed, &
    pool_temperature_mode=>packet%pool_temperature_mode,pool_secant_ready=>packet%pool_secant_ready,supply_deficit=>packet%supply_deficit, &
    root_relaxed=>packet%root_relaxed,sink=>packet%sink,up=>packet%up, &
    thermal_capacity=>packet%thermal_capacity,conductivity_guess=>packet%conductivity_guess,conductivity_next=>packet%conductivity_next, &
    st=>packet%st,i=>packet%i, &
    result=>summary)
   ! Mechanical reference extraction: preserve the original native call order.
   ! Retry=2 retains exactly the existing numerical recovery updates.
   action=1
   wr%evaluation%root_sink=>roots
   wr%evaluation%dynamic_top_boundary=>top
   if(ar%canopy_capacity_mm>0)then
    if(ar%dew_model==1)then
     call trial_b2_canopy_signed_interval(ar%storage_mm,ar%canopy_phase_precip_mm,ew,dry_demand,ar%canopy_capacity_mm,allocation)
    else
     call trial_b2_canopy_interval(ar%storage_mm,ar%canopy_phase_precip_mm,ew,ar%canopy_capacity_mm,allocation)
    endif
    cf=b2_phase_pool_forcing_t();cf%rain=ar%cover*ar%rain_mm;cf%snow=ar%cover*snow_mm
    cf%rain_c=ar%rain_temperature_c;cf%snow_c=snow_c;cf%vapor_donor_c=node_donor_c
    cf%vapor_export=allocation%evaporation_mm-allocation%dew_mm
    if(ar%dew_model==1)then
     cf%vapor_export=allocation%wet_vapor_mm
     cf%material_liquid_in=dry_liquid;cf%material_ice_in=dry_ice
     cf%material_liquid_c=dry_c;cf%material_ice_c=dry_c
    endif
    if(canopy_work%water%liquid+canopy_work%water%ice+cf%rain+cf%snow-cf%vapor_export==0) &
     canopy_coordinate%temperature=canopy_probe_c
    call materialize_b2_phase_coordinate(parameters%pool,canopy_work,cf,canopy_coordinate,qc,bounds)
    if(.not.bounds)then
     if(present(diagnostics_unit).and.log_evaluation)write(diagnostics_unit,*)'SEASONAL_CANOPY_BOUND_FAILURE',it,qc,cf%vapor_export,cf%material_liquid_in,cf%material_ice_in,canopy_coordinate%temperature
     result%status=6;return
    endif
   endif
   if(ar%dew_model==1)then
    call trial_b2_phase_canopy(parameters%pool,canopy_work,ar%canopy_capacity_mm, &
     ar%cover*ar%rain_mm,ar%cover*snow_mm,ar%rain_temperature_c,snow_c,node_donor_c,ew,qc,canopy, &
     dry_demand,dry_liquid,dry_ice,dry_c)
   else
    call trial_b2_phase_canopy(parameters%pool,canopy_work,ar%canopy_capacity_mm, &
    ar%cover*ar%rain_mm,ar%cover*snow_mm,ar%rain_temperature_c,snow_c,node_donor_c,ew,qc,canopy)
   endif
   if(ar%canopy_capacity_mm<=0)then
    canopy=b2_phase_canopy_result_t()
    call initialize_b2_pool_caloric(canopy%phase%caloric,parameters%pool)
    call evaluate_phase_energy13(canopy%phase%caloric,canopy%phase%ledger)
    canopy%phase%produced=canopy%phase%ledger%admissible
    canopy%produced=canopy%phase%produced
    if(canopy%produced)then
     canopy%phase%status=B2_POOL_OK;canopy%status=0
    endif
   endif
   if(.not.canopy%produced)then
    if(present(diagnostics_unit).and.log_evaluation)write(diagnostics_unit,*)'SEASONAL_CANOPY_POOL_FAILURE',it,canopy%status,canopy%phase%status,canopy%allocation%status,qc,ew,dry_demand
    result%status=6;result%canopy=canopy;return
   endif
   liquid_rain=(1-ar%cover)*ar%rain_mm+canopy%liquid_throughfall
   solid_rain=(1-ar%cover)*snow_mm+canopy%ice_throughfall
   liquid_t=ar%rain_temperature_c;solid_t=snow_c
   if(liquid_rain>0)liquid_t=((1-ar%cover)*ar%rain_mm*ar%rain_temperature_c+ &
    canopy%liquid_throughfall*canopy%phase%candidate%water%temperature)/liquid_rain
   if(solid_rain>0)solid_t=((1-ar%cover)*snow_mm*snow_c+ &
    canopy%ice_throughfall*canopy%phase%candidate%water%temperature)/solid_rain
   gf%rain=liquid_rain;gf%snow=solid_rain;gf%rain_c=liquid_t;gf%snow_c=solid_t
   gf%material_liquid_in=0;gf%material_ice_in=0;gf%material_liquid_c=0;gf%material_ice_c=0
   if(ar%dew_model==1)then
    gf%snow=(1-ar%cover)*snow_mm+canopy%snow_ice_throughfall
    gf%material_ice_in=canopy%ice_throughfall-canopy%snow_ice_throughfall
    gf%material_ice_c=canopy%phase%candidate%water%temperature
    if(gf%snow>0)gf%snow_c=((1-ar%cover)*snow_mm*snow_c+ &
     canopy%snow_ice_throughfall*canopy%phase%candidate%water%temperature)/gf%snow
   end if
   call route_capacity_release(result%capacity_release,gf)
   gf%vapor_export=evg;gf%vapor_donor_c=node_donor_c;gf%heat_j_m2=qg;gf%soil_donor_c=soil_t
   gf%infiltration=0
   p=parameters%pool;p%pond_capacity=huge(1d0)/100
   call conditional_phase_throughflow(packet,bare_t,guess%ponding_depth,result,phase_flow)
   if(phase_flow%available)then
    if(.not.bare_ground)then
     ground_secant_ready=.false.;pool_secant_ready=.false.;qg=0
    endif
    bare_ground=.true.;packet%phase_throughflow_active=.true.;packet%phase_throughflow=phase_flow
    available=phase_flow%native
   else if(bare_ground.and.solid_rain<=0.and.(liquid_rain<=0.or.bare_t>=0))then
    packet%phase_throughflow_active=.false.
    available=b2_phase_pool_result_t();available%produced=.true.;available%status=0
    available%candidate%water%temperature=bare_t
    call initialize_b2_pool_caloric(available%caloric,p)
    call evaluate_phase_energy13(available%caloric,available%ledger)
   else
    packet%phase_throughflow_active=.false.
    if(bare_ground)ground_secant_ready=.false.
    bare_ground=.false.
    call bound_b2_phase_trial_heat(p,winter_base%surface,gf,qlo,qhi,bounds)
    if(ground_seed_needed)then
     pool_temperature=ground_seed_c;pool_temperature_mode=.true.;pool_secant_ready=.false.
     ground_seed_needed=.false.
    endif
    if(pool_temperature_mode)then
     call bound_b2_phase_trial_heat(p,winter_base%surface,gf,qlo,qhi,bounds,pool_temperature,qg)
    else
     call bound_b2_phase_trial_heat(p,winter_base%surface,gf,qlo,qhi,bounds,0d0,qg,pool_fraction)
    endif
    if(bounds)then
     if(qg<qlo.or.qg>qhi)ground_secant_ready=.false.
     qg=max(qlo+1d-12*(qhi-qlo),min(qhi-1d-12*(qhi-qlo),qg));gf%heat_j_m2=qg
    endif
    call trial_b2_surface_phase_pool(p,winter_base%surface,gf,available)
   endif
   if(.not.available%produced)then
    if(parameters%numerical%recover_ground_supply.and.available%status==B2_POOL_SUPPLY &
     .and.evg>0.and.result%ground_pre_supply_retries<8)then
     ! A stale numerical vapor demand exceeds this CURRENT canopy supply.
     ! Reject the entire iterate; only reseed the next demand. The next
     ! native pool call rematerializes Q at its unchanged phase coordinate.
     result%ground_pre_supply_retries=result%ground_pre_supply_retries+1
     result%ground_supply_retries=result%ground_supply_retries+1
     if(present(diagnostics_unit).and.log_evaluation)write(diagnostics_unit,*)'SEASONAL_PRE_GROUND_SUPPLY_RETRY', &
      it,result%ground_pre_supply_retries,evg,gf%rain,gf%snow,gf%material_liquid_in,gf%material_ice_in,gf%exfiltration
     evg=0;action=2;return
    endif
    if(present(diagnostics_unit).and.log_evaluation)then
     write(diagnostics_unit,*)'SEASONAL_GROUND_POOL_FAILURE',it,available%status,available%native_status,qg
     write(diagnostics_unit,*)'SEASONAL_GROUND_CURRENT_MASS',winter_base%surface%water%liquid,winter_base%surface%water%ice, &
      gf%rain,gf%snow,gf%material_liquid_in,gf%material_ice_in,gf%exfiltration,gf%infiltration,gf%vapor_export
    endif
    result%status=7;result%ground=available;return
   endif
   if(parameters%numerical%recover_empty_ground.and..not.bare_ground.and.result%empty_ground_handbacks<8)then
    if(b2_ground_owner_is_absent(winter_base%surface,gf,available,request%base_state%ponding_depth, &
     guess%ponding_depth,result%capacity_release%released))then
     ! Exact native zero inventory/streams: discard this numerical iterate.
     ! The existing bare temperature guess owns the NEXT complete evaluation.
     result%empty_ground_handbacks=result%empty_ground_handbacks+1
     if(present(diagnostics_unit).and.log_evaluation)write(diagnostics_unit,*)'SEASONAL_EMPTY_GROUND_HANDBACK', &
      it,result%empty_ground_handbacks,bare_t,available%candidate%water%temperature
     bare_ground=.true.;ground_secant_ready=.false.;pool_secant_ready=.false.
     qg=0;action=2;return
    endif
   endif
   ground_t=available%candidate%water%temperature;canopy_t=canopy%phase%candidate%water%temperature
   if(canopy%phase%candidate%water%liquid+canopy%phase%candidate%water%ice==0)then
    canopy_t=canopy_probe_c;canopy%phase%candidate%water%temperature=canopy_t
   endif
   ar%ground_temperature_c=ground_t;ar%ground_ice=available%candidate%water%ice>0
   ar%ground_bare_soil=bare_ground
   if(bare_ground)ar%ground_ice=ground_t<0
   ! Capacity is the inventory BEFORE this interval's signed vapour exchange.
   ! available already contains that exchange; subtracting it twice creates
   ! the false fixed point export <= (initial water - previous export).
   ar%ground_vapor_capacity_mm=max(0d0,available%candidate%water%liquid+available%candidate%water%ice+evg)
   if(available%empty_endpoint.and.ground_t<0)ar%ground_ice=.true.
   if(bare_ground)then
    call bind_point_law_dynamic_top81(top,request%parameters,hp,hyd,request%base_state%water_content(1), &
     1,0d0,dt,0d0,0d0,0d0,0d0,1d6,0d0,0d0,0d0,1d0,k(1),st)
    if(st/=POINT81_OK)return
    call top%evaluate(guess%pressure_head(1),guess%water_content(1),0d0,wr%boundary,cap_top)
    if(cap_top%status/=SW_TOP_BOUNDARY_AVAILABLE)return
    ar%ground_vapor_capacity_mm=max(0d0,cap_top%bare_soil_evaporation*dt*10)
   endif
   ar%ground_albedo=parameters%pond_albedo
   if(available%candidate%snow_ice>0)ar%ground_albedo=parameters%snow_albedo
   ar%canopy_temperature_c=canopy_t;ar%canopy_ice=canopy%phase%candidate%water%ice>0
   ! At an empty subzero store this selects the incipient condensate phase,
   ! not an ice inventory. Positive export remains zero through native f=0.
   if(canopy%phase%candidate%water%liquid+canopy%phase%candidate%water%ice==0.and.canopy_t<0)ar%canopy_ice=.true.
   call build_process_hydraulic_view(guess,ar%hydraulic,ok)
   if(.not.ok)return
   call cpu_time(clock_start)
   if(parameters%numerical%seed_surface_outer.and.previous_surface%produced)then
    call trial_b2_shared_surface_from_previous(ar,previous_surface,surface)
   else
    call trial_b2_shared_surface(ar,surface)
   endif
   if(surface%previous_seed_attempted)result%surface_seed_attempts=result%surface_seed_attempts+1
   if(surface%previous_seed_accepted)result%surface_seed_accepted=result%surface_seed_accepted+1
   if(parameters%numerical%seed_surface_outer.and.surface%produced)previous_surface=surface
   call cpu_time(clock_end);result%surface_cpu_s=result%surface_cpu_s+clock_end-clock_start
   if(.not.surface%produced)then
    result%status=3;result%surface=surface
    if(present(diagnostics_unit).and.log_evaluation)write(diagnostics_unit,*)'SEASONAL_SURFACE_FAILURE',surface%status, &
     ground_t,canopy_t,qg,qc,evg,ew,surface%solver_reason,surface%solver_iterations, &
     surface%solver_last_x,surface%solver_last_residual,surface%solver_last_step,surface%solver_last_candidate
    if(present(diagnostics_unit).and.log_evaluation)call trace_b2_shared_surface_request(ar,diagnostics_unit)
    return
   endif
   old_root=maxval(abs(sink-surface%root_sink_cm_day))*dt*10
   sink=surface%root_sink_cm_day;call bind_b110_root_sink_provider(roots,sink)
   free_liquid=available%pond_liquid
   if(bare_ground)then
    if(packet%phase_throughflow_active)then
     free_liquid=packet%phase_throughflow%liquid_out_mm
    else
     free_liquid=free_liquid+liquid_rain
    endif
   endif
   cap_mm=0
   if(bare_ground)cap_mm=surface%soil_mm
   call bind_point_law_dynamic_top81(top,request%parameters,hp,hyd,request%base_state%water_content(1), &
    1,0d0,dt,(free_liquid+max(0d0,-cap_mm))/(10*dt),0d0,0d0,0d0,max(0d0,cap_mm)/(10*dt),0d0, &
    parameters%pool%pond_capacity/10,0d0,1d0,k(1),st,instantaneous_overflow=.true.)
   if(st/=POINT81_OK)return
   if(present(diagnostics_unit).and.log_evaluation)then
    call inspect_point_law_dynamic_top81(top,ok,top_atmospheric_k,top_saturated_k)
    write(diagnostics_unit,*)'SEASONAL_TOP_CONTEXT',it,ok,top%step_duration,top%previous_ponding_depth, &
     top%precipitation_rate,top%potential_bare_soil_evaporation,top%potential_pond_evaporation, &
     top%ponding_max,top%runoff_resistance,top%runoff_exponent,top%fixed_top_node_conductivity, &
     top_atmospheric_k,top_saturated_k
    flush(diagnostics_unit)
   endif
   call cpu_time(clock_start)
   call solver%solve(wr,workspace,water)
   call cpu_time(clock_end);result%water_cpu_s=result%water_cpu_s+clock_end-clock_start
   result%water_iterations=result%water_iterations+water%diagnostics%nonlinear_iterations
   result%water_linear_solves=result%water_linear_solves+water%diagnostics%linear_solves
   if(present(diagnostics_unit).and.log_evaluation)then
    if(it<=3.or.mod(it,10)==0)then
     write(diagnostics_unit,*)'SEASONAL_WATER',it,water%status,ground_t,canopy_t,qg,qc
     flush(diagnostics_unit)
    endif
   endif
   if(water%status/=SW_SOLVE_CONVERGED)then
    result%status=2;result%water=water;return
   endif
   ! An actual dynamic-boundary pond activates the finite phase reservoir.
   ! Liquid throughflow alone does not invent a thermal water film.
   if(bare_ground.and.(water%candidate_state%ponding_depth>1d-10.or. &
    (packet%phase_throughflow_active.and.water%candidate_state%ponding_depth/=0)))then
    call reset_b2_root_fixed_point(root_iteration);root_relaxed=.false.;root_weight=1
    bare_ground=.false.;ground_secant_ready=.false.;qg=0
    ground_seed_needed=.true.;ground_seed_c=bare_t
    evg=surface%soil_mm;ew=surface%canopy_potential_vapor_mm
    dry_demand=min(0d0,surface%dry_potential_vapor_mm);dry_liquid=surface%dry_condensate_liquid_mm
    dry_ice=surface%dry_condensate_ice_mm;dry_c=surface%temperature(2);guess=water%candidate_state
    node_donor_c=surface%temperature(4)
    action=2;return
   endif
   up(1)=water%top_flux
   do i=1,n
    up(i+1)=up(i)+(water%candidate_state%water_content(i)-wr%base_state%water_content(i))* &
     request%parameters%dz(i)/dt+sink(i)
   enddo
   hr=heat_base;hr%water1=water%candidate_state%water_content
   hr%water_face=-up*dt;hr%gas_face=-hr%water_face
   hr%water_in=0;hr%water_out=sink*dt;hr%gas_in=sink*dt;hr%gas_out=0
   hr%gas_source_t=ar%air_c;hr%gas_source_available=.true.
   hr%water_boundary_available=.true.;hr%gas_boundary_available=.true.
   hr%water_boundary_t=[ground_t,heat_base%water_boundary_t(2)]
   hr%gas_boundary_t=[ar%air_c,heat_base%gas_boundary_t(2)]
   if(present(thermal_material))then
    do i=1,n-1
     hr%conductance(i)=2/(hr%dz(i)/conductivity_guess(i)+hr%dz(i+1)/conductivity_guess(i+1))*seconds/86400
    enddo
    hr%contact(1)=2*conductivity_guess(1)/hr%dz(1)*seconds/86400
   endif
   soil_r=seconds/(hr%contact(1)*1d4)
   hr%contact(1)=seconds/(1d4*(soil_r+available%resistance_m2_k_w))
   call cpu_time(clock_start)
   if(parameters%numerical%cache_heat_origin)then
    if(parameters%extended_soil_phase_domain)then
     call probe_b2_ground_heat(request%parameters,hp,hr,seconds,winter_base%identity,ground_t,heat, &
      parameters%numerical%prepared_heat,[parameters%soil_phase_tmin_c,parameters%soil_phase_tmax_c], &
      origin_cache=heat_origin,initial_temperature_c=packet%previous_heat_temperature)
    else
     call probe_b2_ground_heat(request%parameters,hp,hr,seconds,winter_base%identity,ground_t,heat, &
      parameters%numerical%prepared_heat,origin_cache=heat_origin,initial_temperature_c=packet%previous_heat_temperature)
    endif
   else
   if(parameters%extended_soil_phase_domain)then
    call probe_b2_ground_heat(request%parameters,hp,hr,seconds,winter_base%identity,ground_t,heat,parameters%numerical%prepared_heat, &
     [parameters%soil_phase_tmin_c,parameters%soil_phase_tmax_c],initial_temperature_c=packet%previous_heat_temperature)
   else
    call probe_b2_ground_heat(request%parameters,hp,hr,seconds,winter_base%identity,ground_t,heat,parameters%numerical%prepared_heat, &
     initial_temperature_c=packet%previous_heat_temperature)
   endif
   endif
   call cpu_time(clock_end);result%heat_cpu_s=result%heat_cpu_s+clock_end-clock_start
   if(heat%frozen%initial_temperature_attempted)result%heat_seed_attempts=result%heat_seed_attempts+1
   if(heat%frozen%initial_temperature_accepted)result%heat_seed_accepted=result%heat_seed_accepted+1
   result%heat_newton_iterations=result%heat_newton_iterations+heat%frozen%iterations
   if(parameters%numerical%seed_heat_outer.and.heat%produced)packet%previous_heat_temperature=heat%temperature_c
   if(present(diagnostics_unit).and.log_evaluation)then
    if(it<=3.or.mod(it,10)==0)then
     write(diagnostics_unit,*)'SEASONAL_HEAT',it,heat%produced,heat%frozen%native_status,heat%frozen%iterations
     flush(diagnostics_unit)
    endif
   endif
   if(.not.heat%produced)then
    result%status=4;result%heat=heat;result%water=water
    if(present(diagnostics_unit).and.log_evaluation)then
     write(diagnostics_unit,*)'SEASONAL_FAILED_THETA',maxval(hr%water1-hp%cofgen(2,:)),maxloc(hr%water1-hp%cofgen(2,:))
     write(diagnostics_unit,*)'SEASONAL_HEAT_NATIVE_STATUS',heat%frozen%solver_native_status
     if(allocated(heat%frozen%cell_status))write(diagnostics_unit,*)'SEASONAL_CELL_STATUS',heat%frozen%cell_status
     write(diagnostics_unit,*)'SEASONAL_HEAT_RESIDUAL_HISTORY',heat%frozen%solver_history
     if(allocated(heat%frozen%solver_temperature))write(diagnostics_unit,*)'SEASONAL_HEAT_LAST_T',heat%frozen%solver_temperature
     if(allocated(heat%frozen%solver_residual))write(diagnostics_unit,*)'SEASONAL_HEAT_LAST_R',heat%frozen%solver_residual
     if(allocated(heat%frozen%solver_step))write(diagnostics_unit,*)'SEASONAL_HEAT_LAST_STEP',heat%frozen%solver_step
     flush(diagnostics_unit)
    endif
    return
   endif
   if(present(thermal_material))then
    call evaluate_soil_phase_material(thermal_material,water%candidate_state%water_content,heat%ice_theta, &
     parameters%pool%ice_k,parameters%ice_pore_shape,parameters%pool%phase%ice_cp,thermal_capacity,conductivity_next,st)
    if(st/=SOIL_TEMP_OK)return
    kappa_error=maxval(abs(conductivity_next-conductivity_guess)/(1+abs(conductivity_guess)))
   endif
   ! Evaluate the outer residual with CURRENT exchange receipts, rather than
   ! carrying a previous vapour mass's large reference enthalpy into this trial.
   ! Temperature/ice-fraction are the coordinates; Q is native E13's required
   ! heat for those coordinates and the actual current water/vapour amounts.
   if(ar%canopy_capacity_mm>0)then
    if(ar%dew_model==1)then
     call trial_b2_canopy_signed_interval(ar%storage_mm,ar%canopy_phase_precip_mm,surface%canopy_potential_vapor_mm, &
      min(0d0,surface%dry_potential_vapor_mm),ar%canopy_capacity_mm,allocation)
    else
     call trial_b2_canopy_interval(ar%storage_mm,ar%canopy_phase_precip_mm,surface%canopy_potential_vapor_mm, &
     ar%canopy_capacity_mm,allocation)
    endif
    cf%vapor_export=allocation%evaporation_mm-allocation%dew_mm;cf%vapor_donor_c=surface%temperature(4)
    if(ar%dew_model==1)then
     cf%vapor_export=allocation%wet_vapor_mm
     cf%material_liquid_in=surface%dry_condensate_liquid_mm;cf%material_ice_in=surface%dry_condensate_ice_mm
     cf%material_liquid_c=surface%temperature(2);cf%material_ice_c=surface%temperature(2)
    endif
    call materialize_b2_phase_coordinate(parameters%pool,canopy_work,cf,canopy_coordinate,qc,bounds)
    if(.not.bounds)then
     if(present(diagnostics_unit).and.log_evaluation)write(diagnostics_unit,*)'SEASONAL_CANOPY_BOUND_FAILURE',it,qc,cf%vapor_export,cf%material_liquid_in,cf%material_ice_in,canopy_coordinate%temperature
     result%status=6;return
    endif
    if(ar%dew_model==1)then
     call trial_b2_phase_canopy(parameters%pool,canopy_work,ar%canopy_capacity_mm,cf%rain,cf%snow, &
      cf%rain_c,cf%snow_c,cf%vapor_donor_c,surface%canopy_potential_vapor_mm,qc,canopy, &
      min(0d0,surface%dry_potential_vapor_mm),surface%dry_condensate_liquid_mm,surface%dry_condensate_ice_mm,surface%temperature(2))
    else
     call trial_b2_phase_canopy(parameters%pool,canopy_work,ar%canopy_capacity_mm,cf%rain,cf%snow, &
     cf%rain_c,cf%snow_c,cf%vapor_donor_c,surface%canopy_potential_vapor_mm,qc,canopy)
    endif
    if(.not.canopy%produced)then
     if(present(diagnostics_unit).and.log_evaluation)write(diagnostics_unit,*)'SEASONAL_CANOPY_POOL_FAILURE',it,canopy%status,canopy%phase%status,canopy%allocation%status,qc,ew,dry_demand
    result%status=6;result%canopy=canopy;return
    endif
    if(canopy%phase%candidate%water%liquid+canopy%phase%candidate%water%ice==0) &
     canopy%phase%candidate%water%temperature=canopy_t
    liquid_rain=(1-ar%cover)*ar%rain_mm+canopy%liquid_throughfall
    solid_rain=(1-ar%cover)*snow_mm+canopy%ice_throughfall
    liquid_t=ar%rain_temperature_c;solid_t=snow_c
    if(liquid_rain>0)liquid_t=((1-ar%cover)*ar%rain_mm*ar%rain_temperature_c+canopy%liquid_throughfall*canopy_t)/liquid_rain
    if(solid_rain>0)solid_t=((1-ar%cover)*snow_mm*snow_c+canopy%ice_throughfall*canopy_t)/solid_rain
    gf%rain=liquid_rain;gf%snow=solid_rain;gf%rain_c=liquid_t;gf%snow_c=solid_t
   gf%material_liquid_in=0;gf%material_ice_in=0;gf%material_liquid_c=0;gf%material_ice_c=0
    if(ar%dew_model==1)then
     gf%snow=(1-ar%cover)*snow_mm+canopy%snow_ice_throughfall
     gf%material_ice_in=canopy%ice_throughfall-canopy%snow_ice_throughfall
     gf%material_ice_c=canopy%phase%candidate%water%temperature
     if(gf%snow>0)gf%snow_c=((1-ar%cover)*snow_mm*snow_c+ &
      canopy%snow_ice_throughfall*canopy%phase%candidate%water%temperature)/gf%snow
    end if
    call route_capacity_release(result%capacity_release,gf)
   endif
   gf%infiltration=max(0d0,-water%top_flux*dt*10)
   gf%exfiltration=max(0d0,water%top_flux*dt*10);gf%soil_donor_c=heat%temperature_c(1)
   gf%vapor_export=surface%soil_mm;gf%vapor_donor_c=surface%temperature(4)
   if(parameters%zero_end_phase_throughflow.and.bare_ground)then
    call conditional_phase_throughflow(packet,ground_t,water%candidate_state%ponding_depth,result,phase_flow)
    if(phase_flow%available)then
     packet%phase_throughflow=phase_flow;packet%phase_throughflow_active=.true.
    else
     packet%phase_throughflow_active=.false.
     if(gf%snow>0.or.gf%material_ice_in>0)then
      if(present(diagnostics_unit).and.log_evaluation)write(diagnostics_unit,*)'SEASONAL_ZERO_END_PHASE_FLOW_REJECTED', &
       it,phase_flow%status,phase_flow%native%status,phase_flow%native%native_status,ground_t,gf%snow,gf%material_ice_in
      result%status=7;return
     endif
    endif
   endif
   if(.not.bare_ground)then
    if(pool_temperature_mode)then
     call bound_b2_phase_trial_heat(p,winter_base%surface,gf,qlo,qhi,bounds,ground_t,qg,supply_deficit=supply_deficit)
    else
     call bound_b2_phase_trial_heat(p,winter_base%surface,gf,qlo,qhi,bounds,0d0,qg,pool_fraction,supply_deficit)
    endif
    if(.not.bounds)then
     if(supply_deficit.and.parameters%numerical%recover_ground_supply)then
      ! This surface trial used lagged canopy throughfall, whose CURRENT
      ! native allocation is smaller. Discard the whole iterate. Re-seed
      ! only lagged numerical fluxes so the next native canopy trial has no
      ! overflow and the next ground demand uses a conservative true source.
      ! No accepted flux, material receipt or committed inventory is clipped.
      result%ground_supply_retries=result%ground_supply_retries+1
      if(present(diagnostics_unit).and.log_evaluation)write(diagnostics_unit,*)'SEASONAL_GROUND_SUPPLY_RETRY',it,gf%vapor_export, &
       winter_base%surface%water%liquid,winter_base%surface%water%ice,gf%rain,gf%snow, &
       gf%material_liquid_in,gf%material_ice_in,gf%exfiltration
      ew=0
      if(ar%canopy_capacity_mm>0)ew=ar%storage_mm+ar%canopy_phase_precip_mm+ar%canopy_capacity_mm
      evg=0;dry_demand=0;dry_liquid=0;dry_ice=0;gf%exfiltration=0
      qg=0;qc=0;ground_secant_ready=.false.;pool_secant_ready=.false.
      call reset_b2_root_fixed_point(root_iteration);root_relaxed=.false.;root_weight=1
      canopy_coordinate%secant_ready=.false.
      canopy_probe_c=surface%temperature(2);dry_c=canopy_probe_c;node_donor_c=surface%temperature(4)
      if(present(thermal_material))conductivity_guess=conductivity_next
      guess=water%candidate_state;ar%root_donor_c=heat%temperature_c;soil_t=heat%temperature_c(1)
      action=2;return
     endif
     if(present(diagnostics_unit).and.log_evaluation)then
      write(diagnostics_unit,*)'SEASONAL_GROUND_BOUND_FAILURE',it,ground_t,pool_temperature,pool_fraction,pool_temperature_mode
      write(diagnostics_unit,*)'SEASONAL_GROUND_CURRENT_MASS',winter_base%surface%water%liquid,winter_base%surface%water%ice, &
       gf%rain,gf%snow,gf%material_liquid_in,gf%material_ice_in,gf%exfiltration,gf%infiltration,gf%vapor_export
      write(diagnostics_unit,*)'SEASONAL_GROUND_CURRENT_DONORS',gf%rain_c,gf%snow_c,gf%material_liquid_c,gf%material_ice_c, &
       gf%soil_donor_c,gf%vapor_donor_c
     endif
     result%status=7;return
    endif
    gf%heat_j_m2=qg
   endif
   action=0
   end associate
  end subroutine
 end subroutine
 subroutine certify_canopy_observables(p,base,cf,ar,used,canopy,water,temperature,old_demand,seconds, &
  mass_limit,energy_limit,temperature_limit,fresh,mass_error,energy_error,root_error,available)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_phase_pool_state_t),intent(in)::base
  type(b2_phase_pool_forcing_t),intent(in)::cf
  type(b2_surface_request_t),intent(in)::ar
  type(b2_surface_result_t),intent(in)::used
  type(b2_phase_canopy_result_t),intent(in)::canopy
  type(soil_water_physical_state_t),intent(in)::water
  real(real64),intent(in)::temperature(:),old_demand,seconds,mass_limit,energy_limit,temperature_limit
  type(b2_surface_result_t),intent(out)::fresh
  real(real64),intent(out)::mass_error,energy_error,root_error
  logical,intent(out)::available
  type(b2_surface_request_t)::request
  type(b2_canopy_demand_comparison_t)::first,second
  real(real128)::de
  real(real64)::q,dry,root_difference
  integer::status
  logical::ok
  available=.false.;fresh=b2_surface_result_t()
  mass_error=huge(1d0);energy_error=huge(1d0);root_error=huge(1d0)
  if(.not.ar%canopy_phase_active.or.ar%dew_model/=1.or..not.canopy%produced)return
  if(any(.not.ieee_is_finite([seconds,mass_limit,energy_limit,temperature_limit])))return
  if(min(seconds,mass_limit,energy_limit,temperature_limit)<=0)return
  q=canopy%phase%caloric%heat(1);dry=min(0d0,used%dry_potential_vapor_mm)
  call compare_b2_phase_canopy_demands(p,base,ar%canopy_capacity_mm,cf%rain,cf%snow,cf%rain_c,cf%snow_c, &
   used%temperature(4),old_demand,used%canopy_potential_vapor_mm,q,first,dry, &
   used%dry_condensate_liquid_mm,used%dry_condensate_ice_mm,used%temperature(2))
  if(.not.first%comparison_valid)return
  ! The CURRENT operator is the actual already-produced native material receipt.
  if(any(first%current%phase%caloric%m1/=canopy%phase%caloric%m1))return
  if(any(first%current%phase%caloric%source_in/=canopy%phase%caloric%source_in))return
  if(any(first%current%phase%caloric%source_out/=canopy%phase%caloric%source_out))return
  if(any(first%current%phase%caloric%t1/=canopy%phase%caloric%t1))return
  if(any(first%current%phase%caloric%m0/=canopy%phase%caloric%m0))return
  if(any(first%current%phase%caloric%t0/=canopy%phase%caloric%t0))return
  if(any(first%current%phase%caloric%source_t/=canopy%phase%caloric%source_t))return
  if(any(first%current%phase%caloric%heat/=canopy%phase%caloric%heat))return
  if(any(first%current%phase%ledger%u1/=canopy%phase%ledger%u1))return
  if(first%current%allocation%mean_wet_fraction/=canopy%allocation%mean_wet_fraction)return
  if(first%current%liquid_throughfall/=canopy%liquid_throughfall.or.first%current%ice_throughfall/=canopy%ice_throughfall)return
  if(first%current%snow_ice_throughfall/=canopy%snow_ice_throughfall)return
  mass_error=maxval(abs(first%water_difference_mm));de=maxval(abs(first%energy_difference_j_m2))
  if(mass_error>mass_limit.or.de>real(energy_limit,real128))return
  energy_error=real(de,real64)
  request=ar;request%canopy_temperature_c=canopy%phase%candidate%water%temperature
  request%canopy_ice=canopy%phase%candidate%water%ice>0
  if(canopy%phase%candidate%water%liquid+canopy%phase%candidate%water%ice==0) &
   request%canopy_ice=request%canopy_temperature_c<0
  call build_process_hydraulic_view(water,request%hydraulic,ok);if(.not.ok)return
  request%root_donor_c=temperature
  call trial_b2_shared_surface_from_previous(request,used,fresh)
  if(.not.fresh%produced)return
  call certify_root_endpoint(ar,used,water,temperature,seconds,root_error,status)
  if(status/=0.or.root_error>1d-8)return
  root_difference=max(maxval(abs(fresh%root_sink_cm_day-used%root_sink_cm_day)), &
   abs(sum(fresh%root_sink_cm_day)-sum(used%root_sink_cm_day)))*seconds/8640
  root_error=max(root_error,root_difference)
  if(root_error>1d-8)return
  mass_error=max(mass_error,maxval(abs([fresh%soil_mm-used%soil_mm,fresh%interception_mm-used%interception_mm, &
   fresh%dew_mm-used%dew_mm,fresh%transpiration_mm-used%transpiration_mm, &
   fresh%potential_transpiration_mm-used%potential_transpiration_mm,fresh%storage_end_mm-used%storage_end_mm, &
   fresh%dry_condensation_mm-used%dry_condensation_mm,fresh%dry_condensate_liquid_mm-used%dry_condensate_liquid_mm, &
   fresh%dry_condensate_ice_mm-used%dry_condensate_ice_mm,fresh%reference_vapor_mm-used%reference_vapor_mm, &
   fresh%condensate_air_mm-used%condensate_air_mm,fresh%condensate_air_liquid_mm-used%condensate_air_liquid_mm, &
   fresh%condensate_air_ice_mm-used%condensate_air_ice_mm,10*(fresh%boesten_candidate%spev-used%boesten_candidate%spev), &
   10*(fresh%boesten_candidate%saev-used%boesten_candidate%saev)])))
  energy_error=max(energy_error,seconds*max(maxval(abs(fresh%component_rn_w_m2-used%component_rn_w_m2)), &
   maxval(abs(fresh%component_h_w_m2-used%component_h_w_m2)),maxval(abs(fresh%vapor_surface_w_m2-used%vapor_surface_w_m2)), &
   abs(fresh%vapor_air_w_m2-used%vapor_air_w_m2),abs(fresh%condensate_air_w_m2-used%condensate_air_w_m2), &
   abs(fresh%root_liquid_w_m2-used%root_liquid_w_m2)))
  if(mass_error>mass_limit.or.energy_error>energy_limit)return
  if(abs(fresh%temperature(4)-used%temperature(4))>temperature_limit)return
  ! Close fresh material receipts too; its raw potential is not itself a flux.
  call compare_b2_phase_canopy_demands(p,base,ar%canopy_capacity_mm,cf%rain,cf%snow,cf%rain_c,cf%snow_c, &
   fresh%temperature(4),used%canopy_potential_vapor_mm,fresh%canopy_potential_vapor_mm,q,second, &
   min(0d0,fresh%dry_potential_vapor_mm),fresh%dry_condensate_liquid_mm,fresh%dry_condensate_ice_mm,fresh%temperature(2))
  if(.not.second%comparison_valid)return
  mass_error=max(mass_error,maxval(abs(second%water_difference_mm)), &
   maxval(abs(second%water_mm(:,2)-first%water_mm(:,2))))
  de=max(maxval(abs(second%energy_difference_j_m2)),maxval(abs(second%energy_j_m2(:,2)-first%energy_j_m2(:,2))))
  if(mass_error>mass_limit.or.de>real(energy_limit,real128))return
  energy_error=max(energy_error,real(de,real64))
  available=.true.
 end subroutine
 subroutine route_capacity_release(release,f)
  type(b2_canopy_capacity_release_t),intent(in)::release
  type(b2_phase_pool_forcing_t),intent(inout)::f
  real(real128)::amount,energy
  real(real64)::generic_ice
  if(.not.release%released)return
  ! Like-phase source groups share native E13 references/Cp: their mass-weighted
  ! donor temperature represents the same enthalpy, including signed cold ice.
  if(release%liquid_mm>0)then
   amount=real(f%material_liquid_in,real128)+release%liquid_mm
   energy=real(f%material_liquid_in,real128)*f%material_liquid_c+ &
    real(release%liquid_mm,real128)*release%temperature_c
   f%material_liquid_in=real(amount,real64);f%material_liquid_c=real(energy/amount,real64)
  endif
  generic_ice=release%ice_mm-release%snow_ice_mm
  if(generic_ice>0)then
   amount=real(f%material_ice_in,real128)+generic_ice
   energy=real(f%material_ice_in,real128)*f%material_ice_c+real(generic_ice,real128)*release%temperature_c
   f%material_ice_in=real(amount,real64);f%material_ice_c=real(energy/amount,real64)
  endif
  if(release%snow_ice_mm>0)then
   amount=real(f%snow,real128)+release%snow_ice_mm
   energy=real(f%snow,real128)*f%snow_c+real(release%snow_ice_mm,real128)*release%temperature_c
   f%snow=real(amount,real64);f%snow_c=real(energy/amount,real64)
  endif
 end subroutine
 subroutine certify_root_endpoint(ar,surface,water,temperature,seconds,error,status)
  type(b2_surface_request_t),intent(in)::ar
  type(b2_surface_result_t),intent(in)::surface
  type(soil_water_physical_state_t),intent(in)::water
  real(real64),intent(in)::temperature(:),seconds
  real(real64),intent(out)::error
  integer,intent(out)::status
  type(process_hydraulic_view_t)::view
  type(root_water_uptake_flux_result_t)::flux
  type(root_water_uptake_request_t)::rq
  type(root_water_uptake_diagnostics_t)::diagnostic
  logical::ok
  error=0;status=1
  if(surface%potential_transpiration_mm==0.and.all(surface%root_sink_cm_day==0))then
   status=0;return
  endif
  call build_process_hydraulic_view(water,view,ok)
  if(.not.ok)return
  if(allocated(ar%root_configuration))then
   call evaluate_b2_vegetation_roots(ar%root_configuration,view,temperature, &
    surface%potential_transpiration_mm*8640/seconds,flux,status)
   if(status/=B2_ROOT_OK)return
  else
   rq=ar%root_request;rq%potential_transpiration=surface%potential_transpiration_mm*8640/seconds
   call evaluate_macro_feddes_drought_uptake(ar%root_parameters,view,rq,flux,diagnostic)
   status=diagnostic%status
   if(status/=ROOT_UPTAKE_OK)return
  endif
  status=1
  if(.not.allocated(flux%root_extraction_sink))return
  if(size(flux%root_extraction_sink)/=size(surface%root_sink_cm_day))return
  error=max(maxval(abs(flux%root_extraction_sink-surface%root_sink_cm_day)), &
   abs(sum(flux%root_extraction_sink)-sum(surface%root_sink_cm_day)))*seconds/8640
  if(.not.ieee_is_finite(error))return
  status=0
 end subroutine
end module
