! Source-backed first Andelst hydraulic request. Preparation packet is read-only.
! This is not a weather/crop trajectory or a legacy checkpoint import.
program andelst_initial_case
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_transaction_reference,only:transaction_state_t,TX_TEMPORAL_EXTERNAL_FULL_HALF
  use mod_canonical_contracts,only:canonical_numerical_config_t
  use mod_kernel_transactions,only:kernel_committed_state_t,kernel_checkpoint_t,kernel_result_t, &
    kernel_candidate_state_t,kernel_diagnostics_t
  use mod_fmr_runtime_core,only:fmr_logical_column_t,fmr_template_t,FMR_BACKEND_SERIALIZED_REFERENCE, &
    FMR_OPTIONAL_STATE_LAYOUT_MACROPORE,FMR_NUMERICAL_CONTINUATION_NONE,FMR_OPTIONAL_STATE_LAYOUT_RUTTER_BOESTEN_MACROPORE
  use mod_fmr_checkpoint_orchestrator,only:fmr_capture_checkpoint
  use mod_fmr_serialized_reference_backend,only:fmr_b110_physical_parameters_t,fmr_b110_physical_forcing_t, &
    fmr_b110_physical_state_t,fmr_serialized_reference_backend_t,fmr_new_b110_committed_state, &
    fmr_serialized_physical_observation_t,fmr_new_b110_boesten_macropore_committed_state,fmr_b110_boesten_macropore_state_t
  use mod_fmr_macropore_configuration,only:initialize_fmr_macropore_standard_config
  use mod_fmr_macropore_core_profile,only:configure_fmr_macropore_core_operator,configure_fmr_macropore_core_iteration,configure_fmr_macropore_core_residual_budget
  use mod_macropore_single_column_runtime,only:macropore_runtime_policy_t, macropore_single_column_runtime_t
  use mod_ppa_wu05a5_multi_domain_process,only:macropore_geometry_result_t,evaluate_macropore_geometry
  use mod_macropore_standard_storage,only:macropore_standard_storage_view_t,canonicalize_macropore_standard_storage
  use mod_macropore_dynamic_shrinkage,only:dynamic_shrinkage_config_t,prepare_initial_dynamic_crack_profile
  use mod_b110_default_mvg_provider,only:b110_default_mvg_parameters_t,b110_default_mvg_provider_t, &
    initialize_b110_default_mvg_parameters,bind_b110_default_mvg_provider
  use mod_fmr_legacy_cauchy_bottom_boundary_provider,only:FMR_CAUCHY3_OK
  use mod_fixed_flux_top_boundary_provider,only:fixed_flux_top_boundary_provider_t
  use mod_fmr_macropore_standard_restart_file
  use mod_fmr_macropore_surface_restart_file,only:write_fmr_macropore_surface_restart,read_fmr_macropore_surface_restart, &
    write_fmr_certified_macropore_surface_restart,read_fmr_certified_macropore_surface_restart
  use mod_macropore_surface_codec,only:encode_macropore_surface_fields,MACRO_SURFACE_WORDS
  use mod_restricted_surface_evaporation,only:boesten_evaporation_state_t
  use mod_rutter_source_window_processor,only:initialize_rutter_canopy_state
  use mod_fmr_drainage_response_binding,only:FMR_DRAIN_VARIANT_DRAMET3,FMR_DRAIN_BIND_OK, &
    evaluate_fmr_drainage_response_bottom_lumped,fmr_drainage_response_diagnostics_t
  use mod_drainage_dramet3_response,only:initialize_dramet3_channel_control,DRAMET3_OK
  use mod_drainage_spatial_distribution,only:distribute_single_level_signed_divdra, &
    drainage_node_transfer_t,drainage_distribution_diagnostics_t,DRAIN_DIST_OK
  use mod_fmr_process_hydraulic_view_binding,only:fmr_build_committed_process_hydraulic_view
  use mod_process_hydraulic_view,only:process_hydraulic_view_t
  use mod_swap_daily_weather_file_adapter,only:swap_weather_calendar_day
  use mod_interception_source_window_runtime,only:initialize_interception_window
  use mod_swap_detailed_rain_file_adapter,only:swap_detailed_rain_series_t,read_swap_detailed_rain_files,SWAP_RAIN_FILE_OK
  use mod_reference_et_demand_process,only:daily_atmospheric_demand_parameters_t,traditional_pm_weather_t, &
    reference_et_demand_canopy_view_t,reference_et_demand_parameters_t,reference_et_demand_forcing_t, &
    reference_et_demand_result_t,traditional_pm_daily_result_t,reference_et_demand_diagnostics_t, &
    evaluate_daily_atmospheric_demand,evaluate_reference_et_rutter_demand
  use mod_fmr_root_uptake_process_binding,only:fmr_root_uptake_crop_input_t,fmr_root_uptake_binding_diagnostics_t, &
    fmr_evaluate_committed_root_uptake,FMR_ROOT_UPTAKE_BINDING_OK
  use mod_root_water_uptake_process,only:root_water_uptake_parameters_t,root_water_uptake_flux_result_t, &
    root_water_uptake_diagnostics_t
  use original_fixed_crop_forcing
  use mod_crop_fixed_forcing_view,only:fixed_crop_forcing_view_t
  ! OPTIONAL_BOOTSTRAP_IMPORTS
  implicit none
  type(macropore_single_column_runtime_t) :: injected_macro_executor
  ! Generated declarations and read statements follow the hashed source schema.
  include 'original_packet_declarations.inc'
  integer,parameter::n=112,nd=5
  type(fmr_serialized_reference_backend_t)::backend
  type(fixed_flux_top_boundary_provider_t),target::top
  type(fmr_b110_physical_parameters_t),target::p
  type(fmr_b110_physical_forcing_t)::f
  type(fmr_b110_physical_state_t)::physical
  type(fmr_logical_column_t)::column
  type(fmr_template_t)::template
  type(canonical_numerical_config_t)::config
  type(kernel_committed_state_t)::owner
  type(kernel_checkpoint_t)::checkpoint
  type(kernel_result_t)::result
  type(kernel_candidate_state_t)::candidate
  type(kernel_diagnostics_t)::diagnostics
  type(macropore_runtime_policy_t)::policy
  type(macropore_geometry_result_t)::geometry
  type(macropore_standard_storage_view_t)::storage
  type(dynamic_shrinkage_config_t)::shrink
  type(b110_default_mvg_parameters_t),target::hp
  type(b110_default_mvg_provider_t)::hyd
  type(fmr_serialized_physical_observation_t)::obs
  type(root_water_uptake_parameters_t)::root_parameters
  type(root_water_uptake_flux_result_t)::root_flux
  type(root_water_uptake_diagnostics_t)::root_diagnostics
  type(fmr_root_uptake_crop_input_t)::crop_input
  type(fmr_root_uptake_binding_diagnostics_t)::root_binding
  type(boesten_evaporation_state_t)::boesten_pair
  type(swap_detailed_rain_series_t)::rain
  type(daily_atmospheric_demand_parameters_t)::demand_parameters
  type(traditional_pm_weather_t)::weather
  type(reference_et_demand_canopy_view_t)::canopy
  type(reference_et_demand_parameters_t)::wet_parameters
  type(reference_et_demand_forcing_t)::demand_forcing
  type(reference_et_demand_result_t)::dry_demand
  type(traditional_pm_daily_result_t)::wet_demand
  type(reference_et_demand_diagnostics_t)::demand_diagnostics
  class(transaction_state_t),allocatable::snapshot
  class(transaction_state_t),allocatable::stage_snapshot
  class(transaction_state_t),allocatable::rejected_origin
  real(real64)::theta(n),k(n),cap(n),dk(n),smax(n),alpha(n),parallel(n),dt,mr,wr,h,e,md,wd,elapsed,tstart
  real(real64),allocatable::dynamic(:),subsidence(:)
  integer(int64)::request_header(8)
  integer(int64)::root_header(12)
  real(real64)::root_scalars(12)
  integer(int64)::demand_header(8)
  real(real64)::demand_values(21),rain_until,gross_rain
  real(real64),allocatable::root_fraction(:)
  real(real64)::r(18),root(n),drain(1,n),ssdi(n),source(n),sink(n),original_f(n)
  integer::u,i,l,status,stage,stage_count
  logical::ok,available,did_commit,root_feedback,compound
  character(1024)::packet,request_path,output,capsule,root_packet,demand_packet,rain_first,rain_second
  character(32)::mode
  character(32)::surface_verification
  character(64)::maximum_step_text
  character(32)::interval_mass_policy
  real(real64)::maximum_outer_step,window_end,rain_epoch,rain_clock_origin
  integer(int64)::rain_window_id_base
  logical::rain_transition,transition_started
  logical::day_boundary
  logical::next_original_day
  real(real64)::selected_end=1.002d0
  real(real64),allocatable::source_event_ends(:),source_event_rates(:)
  character(32)::original_next_scope
  character(1024)::next_checkpoint
  character(32)::application_route
  type(original_fixed_crop_forcing_t)::daily_crop
  type(fixed_crop_forcing_view_t)::daily_view
  character(1024)::crop_packet,weather_prefix,cauchy_packet
  character(1024)::prescribed_calendar_packet,second_crop_packet
  character(64)::trajectory_end_text
  character(64)::trajectory_start_text
  character(32)::macro_hydraulic_profile,perched_numerical_option,rain_clock_option,residual_budget_option,canopy_boundary_option,certified_native_control
  character(32)::matrix_phase_option
  integer(int64)::cauchy_header(5)
  integer(int64),allocatable::cauchy_dates(:,:)
  real(real64),allocatable::cauchy_heads(:),cauchy_times(:)
  real(real64)::cauchy_values(2),daily_etref
  character(1024)::drainage_packet
  logical::drainage_owned
  character(32)::groundwater_invariant
  character(32)::rain_retry_control
  real(real64)::saved_mass_tolerance
  integer::saved_retries
  integer(int64)::drainage_header(10),drainage_dates(3,2)
  real(real64)::drainage_values(4),drainage_anisotropy(8),drainage_heads(2),drainage_times(2)
  call get_command_argument(1,packet);call get_command_argument(2,request_path)
  call get_command_argument(3,mode);call get_command_argument(4,output);call get_command_argument(5,capsule)
  call get_command_argument(10,surface_verification)
  rain_transition=index(trim(mode),'forcing-window-transition')==1;transition_started=.false.
  day_boundary=index(trim(mode),'forcing-window-day')==1
  call get_command_argument(19,application_route)
  call get_command_argument(21,original_next_scope);call get_command_argument(22,next_checkpoint)
  next_original_day=trim(original_next_scope)=='next-day'
  if(next_original_day)selected_end=2.002d0
  call get_command_argument(23,prescribed_calendar_packet);call get_command_argument(24,second_crop_packet)
  call get_command_argument(25,trajectory_end_text)
  call get_command_argument(26,trajectory_start_text)
  call get_command_argument(32,certified_native_control)
  call get_command_argument(33,matrix_phase_option)
  call require(len_trim(matrix_phase_option)==0.or.trim(matrix_phase_option)=='phase-initial'.or. &
    trim(matrix_phase_option)=='phase-native'.or.trim(matrix_phase_option)=='phase-transfer'.or. &
    trim(matrix_phase_option)=='wall-initial'.or.trim(matrix_phase_option)=='wall-native'.or. &
    trim(matrix_phase_option)=='wall-transfer','explicit matrix phase model selection')
  call get_command_argument(31,canopy_boundary_option)
  call require(len_trim(canopy_boundary_option)==0.or.trim(canopy_boundary_option)=='canopy-endpoint-control'.or. &
    trim(canopy_boundary_option)=='harvest-endpoints','explicit canopy endpoint option')
  call get_command_argument(30,residual_budget_option)
  call require(len_trim(residual_budget_option)==0.or.trim(residual_budget_option)=='core-residual-budget', &
    'explicit numerical residual budget option')
  call get_command_argument(27,macro_hydraulic_profile)
  call get_command_argument(28,perched_numerical_option)
  call get_command_argument(29,rain_clock_option)
  call require(len_trim(rain_clock_option)==0.or.trim(rain_clock_option)=='origin-aware-rain-clock', &
    'explicit numerical rainfall clock frame')
  if(len_trim(trajectory_end_text)>0)then
    read(trajectory_end_text,*,iostat=status)selected_end
    call require(status==0.and.selected_end>0d0.and. &
      (selected_end<232d0.or.(trim(canopy_boundary_option)=='harvest-endpoints'.and.selected_end<=481d0)), &
      'declared original trajectory and harvest scope')
  endif
  call get_command_argument(16,crop_packet);call get_command_argument(17,weather_prefix);call get_command_argument(18,cauchy_packet)
  call get_command_argument(13,drainage_packet);drainage_owned=len_trim(drainage_packet)>0
  call get_command_argument(14,groundwater_invariant)
  call get_command_argument(15,rain_retry_control)
  call get_command_argument(6,root_packet);root_feedback=len_trim(root_packet)>0
  call get_command_argument(7,demand_packet);compound=len_trim(demand_packet)>0
  if(compound)then
    call require(root_feedback,'compound source requires actual root owner')
    call get_command_argument(8,rain_first);call get_command_argument(9,rain_second)
    open(newunit=u,file=trim(demand_packet),access='stream',form='unformatted',status='old',action='read')
    read(u)demand_header,demand_values;close(u)
    call require(all(demand_header==[0_int64,1_int64,0_int64,1_int64,1_int64,1_int64,3_int64,2_int64]),'original surface process selection')
  endif
  open(newunit=u,file=trim(packet),access='stream',form='unformatted',status='old',action='read')
  include 'original_packet_reads.inc'
  close(u)
  call require(all(o_header==[112_int64,5_int64,8_int64,42_int64,1_int64,1_int64,1_int64,1_int64,1_int64,1_int64,30_int64,4_int64,1_int64]),'original case header')
  open(newunit=u,file=trim(request_path),access='stream',form='unformatted',status='old',action='read')
  read(u)request_header,r,root,drain,ssdi,source,sink,original_f
  close(u)
  call require(all(request_header==[112_int64,1_int64,3_int64,1_int64,0_int64,0_int64,0_int64,1_int64]),'original request header')
  call require(r(1)==o_scalars(1).and.r(2)==o_scalars(4),'request belongs to original initial clock')
  call require(all(source==0d0).and.all(sink==0d0),'no unmapped source or sink')
  dt=r(2)
  p%parameter_set_id=509001_int64;p%active_nodes=n
  if(drainage_owned)p%parameter_set_id=509101_int64
  p%z=o_z;p%dz=o_dz;p%node_distance=o_distance(:n);p%cofgen=o_coefficients(:24,:)
  p%bottom_mode=3;p%swkimpl=0;p%swkmean=1;p%swsophy=0
  p%root_extraction_active=.true.;p%macropore_active=.true.
  if(compound)then
    p%boesten_evaporation_active=.true.;allocate(p%boesten_evaporation)
    p%boesten_evaporation%cofred=demand_values(18)
    boesten_pair%spev=demand_values(19);boesten_pair%saev=demand_values(20)
    allocate(physical%rutter)
    if(trim(surface_verification)=='canopy'.or.trim(surface_verification)=='capacity')demand_values(13)=.5d0*demand_values(12)
    call initialize_rutter_canopy_state(demand_values(13),physical%rutter,status)
    call require(status==0,'source initial canopy owner')
  endif
  ! Preselected numerical policy: original iteration/backtrack/dtmin budgets,
  ! strict local residual as in the qualified core, no flux reduction.
  p%max_iterations=30;p%max_backtracking=4;p%min_step_duration=o_scalars(5)
  p%compartment_balance_tolerance=1d-12;p%total_balance_tolerance=1d-12
  p%head_abs_tolerance=1d-12;p%head_rel_tolerance=1d-12;p%ponding_tolerance=1d-12
  if(index(trim(mode),'original-')==1.or.index(trim(mode),'forcing-window')==1)then
    ! Separate source-policy comparison, never a PASS of the strict1e-12 case.
    p%compartment_balance_tolerance=o_scalars(6);p%total_balance_tolerance=o_scalars(7)
    p%head_abs_tolerance=o_scalars(8);p%head_rel_tolerance=o_scalars(9);p%ponding_tolerance=o_scalars(10)
  endif
  call initialize_b110_default_mvg_parameters(hp,p%cofgen)
  call bind_b110_default_mvg_provider(hyd,hp,dt)
  call hyd%evaluate(o_heads,theta,k,cap,dk)
  write(*,*)'ANDELST_INITIAL_MVG ',maxval(abs(theta-o_theta))
  call require(maxval(abs(theta-o_theta))<=1d-14,'original and typed MvG initial retention')
  shrink%enabled=.true.;shrink%surface_crack_area_depth_supplied=.true.
  shrink%surface_crack_area_depth_cm=-5d0
  shrink%theta_s=p%cofgen(2,:)
  allocate(shrink%theta_crack(n),shrink%geometry_factor(n),shrink%kim(n))
  do i=1,n
    l=int(o_layer(i));call require(o_shrink_kind(l)==1,'source Kim shrink law')
    shrink%theta_crack(i)=o_theta_crack(l);shrink%geometry_factor(i)=o_geometry_factor(l)
    shrink%kim(i)%alpha_k=o_shrink_a(l);shrink%kim(i)%beta_k=o_shrink_b(l)
    shrink%kim(i)%gamma_k=o_shrink_c(l);shrink%kim(i)%transition_moisture_ratio=o_shrink_d(l)
    smax(i)=o_sorption_max(l);alpha(i)=o_sorption_alpha(l);parallel(i)=o_sorption_parallel(l)
  enddo
  allocate(p%macropore)
  call initialize_fmr_macropore_standard_config(p%macropore,1,o_static_volume,o_fraction,int(o_potential_bottom), &
    o_z,o_dz,o_diameter,p%cofgen(2,:),p%cofgen(1,:),o_wall_correction,smax,alpha,k,p%cofgen(9,:), &
    parallel,p%cofgen(3,:),o_cdarcy,1d0,o_scalars(12),1,ok,rapid_enabled=.true.,rapid_drain_type=1, &
    rapid_drain_level_cm=o_scalars(19),rapid_area_exponent=o_scalars(18),rapid_kd_reference=o_scalars(16), &
    rapid_resistance_reference_day=o_scalars(17),perched_enabled=.true., &
    critical_under_saturated_volume_cm=o_scalars(13),matrix_area_fraction=o_matrix_area,shrinkage=shrink)
  call require(ok,'source-backed standard macro configuration')
  call prepare_initial_dynamic_crack_profile(p%macropore%shrinkage,o_theta,o_dz,o_matrix_area,1, &
    count(o_heads<0d0),dynamic,subsidence,ok)
  call require(ok,'source-backed initial shrink geometry')
  write(*,*)'ANDELST_INITIAL_SHRINK ',maxval(abs(dynamic-o_dynamic_volume)),maxval(abs(subsidence-o_subsidence))
  call require(maxval(abs(dynamic-o_dynamic_volume))<=1d-13,'original initial dynamic capacity')
  call require(maxval(abs(subsidence-o_subsidence))<=1d-13,'original initial subsidence')
  physical%active_nodes=n;physical%pressure_head=o_heads;physical%water_content=o_theta
  physical%ponding_depth=o_scalars(3);physical%groundwater_level=o_scalars(2)
  allocate(physical%macropore);call physical%macropore%initialize(nd,n,ok)
  call require(ok,'standard macro state allocation')
  physical%macropore%dynamic_volume_cp=o_dynamic_volume
  call evaluate_macropore_geometry(p%macropore%geometry,o_dynamic_volume,geometry)
  call require(geometry%valid,'source-backed initial domain geometry')
  call require(all(geometry%bottom_domain==int(o_actual_bottom)),'original actual domain bottoms')
  call require(maxval(abs(geometry%volume_domain_cp-o_volume))<=1d-14,'original domain capacity')
  physical%macropore%icp_bottom_domain=int(o_actual_bottom)
  physical%macropore%volume_domain_cp=o_volume;physical%macropore%water_domain_cp=o_water
  physical%macropore%sorptivity=o_sorptivity;physical%macropore%theta_sorption_ref=o_theta_reference
  physical%macropore%absorption_time=o_absorption_time
  call canonicalize_macropore_standard_storage(physical%macropore,1,o_z,o_dz,storage,ok)
  call require(ok,'initial native storage canonical')
  if(drainage_owned)call configure_original_drainage()
  if(index(trim(mode),'cold')==0.and.index(trim(mode),'split-read')==0.and.trim(mode)/='native-invalid')then
    if(trim(mode)=='native-unsupported')then
      allocate(physical%micro_drought_factor_carry);physical%micro_drought_factor_carry=.5d0
    endif
    if(compound)then
      call fmr_new_b110_boesten_macropore_committed_state(owner,509001_int64,physical,boesten_pair,0d0,ok)
    else
      call fmr_new_b110_committed_state(owner,509001_int64,physical,0d0,ok)
    endif
    call require(ok,'initial FMR owner')
  endif
  template%template_id=509001_int64;template%physics_topology_id=509002_int64
  template%vertical_layout_id=509003_int64;template%state_layout_id=509004_int64
  template%solver_interface_id=509005_int64;template%optional_state_layout_id=FMR_OPTIONAL_STATE_LAYOUT_MACROPORE
  template%numerical_continuation_layout_id=FMR_NUMERICAL_CONTINUATION_NONE
  template%compatible_backend_id=FMR_BACKEND_SERIALIZED_REFERENCE
  if(compound)template%optional_state_layout_id=FMR_OPTIONAL_STATE_LAYOUT_RUTTER_BOESTEN_MACROPORE
  column%column_id=509001_int64;column%template_id=template%template_id
  column%parameter_ref=1_int64;column%state_handle=1_int64;column%forcing_handle=1_int64
  column%backend_id=FMR_BACKEND_SERIALIZED_REFERENCE
  f%top_flux=r(3);f%top_head=r(4);f%bottom_flux=r(5);f%bottom_head=r(6)
  f%root_extraction_sink=root;f%drainage_flux_by_level=drain;f%subsurface_irrigation_source=ssdi
  if(drainage_owned)then
    deallocate(f%drainage_flux_by_level);allocate(f%drainage_response_controls(1))
    if(index(trim(mode),'cold')==0.and.trim(mode)/='native-invalid')call qualify_original_drainage_mapping()
  endif
  if(root_feedback)then
    open(newunit=u,file=trim(root_packet),access='stream',form='unformatted',status='old',action='read')
    read(u)root_header,root_scalars
    call require(all(root_header==[112_int64,30_int64,12_int64,1_int64,0_int64,0_int64,0_int64,0_int64,1_int64,0_int64,1_int64,1_int64]), &
      'original first crop root process selection')
    allocate(root_fraction(int(root_header(2))+1));read(u)root_fraction;close(u)
    root_parameters%active_nodes=n;root_parameters%hlim3l=root_scalars(3)
    root_parameters%hlim3h=root_scalars(4);root_parameters%hlim4=root_scalars(5)
    root_parameters%adcrl=root_scalars(6);root_parameters%adcrh=root_scalars(7)
    root_parameters%empirical_oxygen_enabled=.false.
    crop_input%crop_emerged=.true.;crop_input%potential_transpiration=root_scalars(1)
    crop_input%rooted_nodes=int(root_header(2));crop_input%cumulative_root_fraction=root_fraction
    ! Map from the actual committed owner, not a copied hypothetical head array.
    if(index(trim(mode),'cold')==0.and.index(trim(mode),'split-read')==0.and.trim(mode)/='native-invalid')then
      call fmr_evaluate_committed_root_uptake(owner,root_parameters,crop_input,root_flux,root_diagnostics,root_binding)
      call require(root_binding%status==FMR_ROOT_UPTAKE_BINDING_OK,'original root process maps through committed state')
      call require(all(root_flux%root_extraction_sink==root),'original initial per-node root extraction exact')
      write(*,*)'ANDELST_ORIGINAL_ROOT_MAPPING_PASS ',crop_input%rooted_nodes,root_flux%actual_uptake_total
    endif
    allocate(f%substep_root);f%substep_root%parameters=root_parameters
    f%substep_root%request%potential_transpiration=crop_input%potential_transpiration
    f%substep_root%request%rooted_nodes=crop_input%rooted_nodes
    f%substep_root%request%cumulative_root_fraction=root_fraction
    f%root_extraction_sink=0d0
  endif
  if(compound)then
    demand_parameters%mode=1;demand_parameters%soil_factor_enabled=.true.
    demand_parameters%soil_factor=demand_values(2);demand_parameters%pond_factor=demand_values(3)
    canopy%crop_emerged=.true.;canopy%vegetation_cover_fraction=demand_values(4)
    canopy%crop_factor=demand_values(5);canopy%co2_transpiration_factor=demand_values(6)
    call evaluate_daily_atmospheric_demand(demand_parameters,weather,demand_values(1),canopy,dry_demand,status)
    call require(status==0,'source daily demand owner')
    wet_parameters%pond_evaporation_factor=demand_values(3);demand_forcing%reference_et_mm_per_day=demand_values(1)
    call evaluate_reference_et_rutter_demand(wet_parameters,demand_forcing,canopy,wet_demand,demand_diagnostics)
    call require(demand_diagnostics%result_produced,'source wet canopy demand owner')
    rain_clock_origin=0d0;rain_epoch=r(1);rain_window_id_base=510000_int64
    if(trim(rain_clock_option)=='origin-aware-rain-clock')then
      rain_clock_origin=r(1);rain_epoch=0d0;rain_window_id_base=1000000000_int64
    endif
    call read_swap_detailed_rain_files([rain_first,rain_second],35795d0, &
      merge(36276d0,36275d0,trim(canopy_boundary_option)=='harvest-endpoints'),rain,status, &
      clock_origin_t1900=rain_clock_origin)
    call require(status==SWAP_RAIN_FILE_OK,'source detailed rainfall owner')
    call rain%segment(rain_epoch,rain_epoch+1d0,rain_until,gross_rain,status)
    call require(status==SWAP_RAIN_FILE_OK,'first detailed source window')
    if(trim(surface_verification)=='rain')gross_rain=.1d0
    allocate(f%rutter,f%boesten_evaporation)
    call initialize_interception_window(509011_int64,0d0,rain_until-rain_epoch,gross_rain*(rain_until-rain_epoch), &
      f%rutter%source_window,status)
    call require(status==0,'exact original first rain event window')
    f%rutter%matrix_source_area_partition=.true.
    f%rutter%process%vegetation_cover_fraction=canopy%vegetation_cover_fraction
    f%rutter%process%canopy_storage_capacity_cm=demand_values(12)
    if(trim(surface_verification)=='capacity')f%rutter%process%canopy_storage_capacity_cm=.25d0*demand_values(12)
    f%rutter%process%interception_evaporation_capacity_cm_per_day=wet_demand%interception_evaporation_capacity_cm_per_day
    f%rutter%process%potential_transpiration_dry_cm_per_day=dry_demand%potential_transpiration_cm_per_day
    f%rutter%process%potential_transpiration_wet_cm_per_day=wet_demand%potential_transpiration_wet_cm_per_day
    f%rutter%potential_bare_soil_evaporation_cm_per_day=dry_demand%potential_soil_evaporation_cm_per_day
    f%rutter%potential_pond_evaporation_cm_per_day=dry_demand%potential_pond_evaporation_cm_per_day
    ! Exact original constant PONDMX/RSRO/RSROEXP, pinned swap.swp input.
    f%rutter%ponding_max_cm=1d0;f%rutter%runoff_resistance_day=.001d0;f%rutter%runoff_exponent=1d0
    f%boesten_evaporation%precipitation_rate_cm_per_day=gross_rain
    f%boesten_evaporation%potential_bare_soil_evaporation_cm_per_day=dry_demand%potential_soil_evaporation_cm_per_day
    f%boesten_evaporation%potential_pond_evaporation_cm_per_day=dry_demand%potential_pond_evaporation_cm_per_day
    f%boesten_evaporation%ponding_max_cm=1d0;f%boesten_evaporation%runoff_resistance_day=.001d0
    f%top_flux=0d0;f%root_potential_transpiration=dry_demand%potential_transpiration_cm_per_day
  endif
  allocate(f%legacy_swbotb3_implicit_control)
  call f%legacy_swbotb3_implicit_control%initialize_table(0d0,r(1),[r(1),r(1)+1d0], &
    [-80.9d0,-80.5d0],r(8),.true.,status)
  call require(status==FMR_CAUCHY3_OK,'original Cauchy resistance and first two table dates')
  if(day_boundary)then
    open(newunit=u,file=trim(cauchy_packet),access='stream',form='unformatted',status='old',action='read')
    read(u)cauchy_header,cauchy_values
    call require(all(cauchy_header(2:)==[1_int64,3_int64,0_int64,1_int64]).and.cauchy_header(1)>2.and.cauchy_header(1)<10000,'full source Cauchy table schema')
    allocate(cauchy_dates(3,cauchy_header(1)),cauchy_heads(cauchy_header(1)),cauchy_times(cauchy_header(1)))
    read(u)cauchy_dates,cauchy_heads;close(u)
    do i=1,size(cauchy_heads)
      cauchy_times(i)=real(swap_weather_calendar_day(int(cauchy_dates(1,i)),int(cauchy_dates(2,i)),int(cauchy_dates(3,i)))- &
        swap_weather_calendar_day(1899,12,31),real64)
    enddo
    call require(cauchy_times(1)==r(1).and.cauchy_values(1)==r(8),'source Cauchy epoch and resistance')
    call f%legacy_swbotb3_implicit_control%initialize_table(0d0,r(1),cauchy_times,cauchy_heads,cauchy_values(1),.true.,status)
    call require(status==FMR_CAUCHY3_OK,'complete original aquifer table')
    if(len_trim(prescribed_calendar_packet)>0)then
      call read_original_fixed_crop_forcing(trim(crop_packet),trim(weather_prefix),r(1),daily_crop,status, &
        trim(prescribed_calendar_packet),trim(second_crop_packet))
    else
      call read_original_fixed_crop_forcing(trim(crop_packet),trim(weather_prefix),r(1),daily_crop,status)
    endif
    call require(status==0,'original fixed crop fixture')
    call refresh_daily_forcing(0d0)
    if(len_trim(macro_hydraulic_profile)>0)then
      call rain%events(source_event_ends,source_event_rates,available)
      call require(available,'immutable original events for current hydraulic profile')
    endif
  endif
  write(*,*)'ANDELST_INITIAL_MAPPING_PASS ',n,nd,sum(o_dz*o_matrix_area*o_theta),sum(o_water),r(3),sum(root)
  if(trim(mode)=='mapping')then
    block
      real(real64)::remaining,part
      remaining=.002d0+4.085620730620576d-13
      part=plan_original_window_step(19d0,19d0+remaining,.002d0,p%min_step_duration)
      call require(part>=p%min_step_duration.and.part<=.002d0.and.2d0*part==(19d0+remaining)-19d0, &
        'original window tail partitions into feasible complete intervals')
      call require(plan_original_window_step(1d0,1.002d0,.002d0,p%min_step_duration)==.002d0, &
        'rounded DTMAX endpoint is already reached without unnecessary subdivision')
      call require(plan_original_window_step(0d0,.5d0*p%min_step_duration,.002d0,p%min_step_duration)== &
        .5d0*p%min_step_duration,'genuinely subminimum window remains a refusal request')
      write(*,*)'ANDELST_FEASIBLE_WINDOW_PLAN ',remaining,part,p%min_step_duration
    end block
    stop
  endif
  if(trim(mode)=='native-invalid')then
    call read_native(trim(capsule),owner,status)
    call require(status/=0.and..not.owner%ready(),'native semantic/checksum refusal preserves empty owner')
    write(*,*)'ANDELST_NATIVE_REFUSAL_PASS ',status;stop
  endif
  if(trim(mode)=='native-existing')then
    call owner%snapshot(rejected_origin,available);call require(available,'existing owner origin')
    call read_native(trim(capsule),owner,status)
    call require(status/=0.and.owner%ready(),'native refuses existing owner')
    call owner%snapshot(snapshot,available);call require(available,'existing owner after refusal')
    call surface_same(snapshot,rejected_origin,0d0)
    write(*,*)'ANDELST_NATIVE_EXISTING_OWNER_PASS';stop
  endif
  if(trim(mode)=='native-existing-file'.or.trim(mode)=='native-unsupported')then
    call write_native(trim(capsule),owner,status)
    call require(status/=0,'native refuses existing file or unsupported store')
    write(*,*)'ANDELST_NATIVE_WRITE_REFUSAL_PASS ',status;stop
  endif
  if(trim(macro_hydraulic_profile)=='matrix-origin-initial'.or.trim(macro_hydraulic_profile)=='manual-gradient-initial'.or.(trim(macro_hydraulic_profile)=='surface-connected-initial'.or.(trim(macro_hydraulic_profile)=='wet-wall-initial'.or.trim(macro_hydraulic_profile)=='continuous-head-initial')))then
    p%macropore%rate_template%matrix_origin_conductivity=.true.;p%parameter_set_id=509201_int64
    if(index(trim(macro_hydraulic_profile),'manual-gradient')==1.or.(index(trim(macro_hydraulic_profile),'surface-connected')==1.or.(index(trim(macro_hydraulic_profile),'wet-wall')==1.or.index(trim(macro_hydraulic_profile),'continuous-head')==1)))then
      p%macropore%rate_template%unsaturated%entry_head_gate=.false.;p%parameter_set_id=509301_int64
    endif
    if((index(trim(macro_hydraulic_profile),'surface-connected')==1.or.(index(trim(macro_hydraulic_profile),'wet-wall')==1.or.index(trim(macro_hydraulic_profile),'continuous-head')==1)))then
      call configure_fmr_macropore_core_operator(p%macropore,p%swkimpl,ok, &
        wet_wall_darcy=(index(trim(macro_hydraulic_profile),'wet-wall')==1.or.index(trim(macro_hydraulic_profile),'continuous-head')==1), &
        continuous_saturated_head_difference=index(trim(macro_hydraulic_profile),'continuous-head')==1)
      call require(ok,'public corrected macro operator selected before material binding')
      p%parameter_set_id=509401_int64
      if((index(trim(macro_hydraulic_profile),'wet-wall')==1.or.index(trim(macro_hydraulic_profile),'continuous-head')==1))p%parameter_set_id=509501_int64
      if(index(trim(macro_hydraulic_profile),'continuous-head')==1)p%parameter_set_id=509601_int64
    endif
  endif
  if(index(trim(mode),'cold')>0.or.index(trim(mode),'split-read')>0)then
    if(trim(macro_hydraulic_profile)=='matrix-origin-native')then
      p%macropore%rate_template%matrix_origin_conductivity=.true.;p%parameter_set_id=509201_int64
    else if(trim(macro_hydraulic_profile)=='manual-gradient-transfer')then
      p%macropore%rate_template%matrix_origin_conductivity=.true.;p%parameter_set_id=509201_int64
    else if(trim(macro_hydraulic_profile)=='surface-connected-transfer')then
      p%macropore%rate_template%matrix_origin_conductivity=.true.;p%parameter_set_id=509301_int64
      p%macropore%rate_template%unsaturated%entry_head_gate=.false.
    else if((trim(macro_hydraulic_profile)=='surface-connected-native'.or.(trim(macro_hydraulic_profile)=='wet-wall-native'.or.trim(macro_hydraulic_profile)=='continuous-head-native')))then
      p%macropore%rate_template%matrix_origin_conductivity=.true.;p%parameter_set_id=509401_int64
      if((index(trim(macro_hydraulic_profile),'wet-wall')==1.or.index(trim(macro_hydraulic_profile),'continuous-head')==1))p%parameter_set_id=509501_int64
      if(index(trim(macro_hydraulic_profile),'continuous-head')==1)p%parameter_set_id=509601_int64
      call configure_fmr_macropore_core_operator(p%macropore,p%swkimpl,ok, &
        wet_wall_darcy=(index(trim(macro_hydraulic_profile),'wet-wall')==1.or.index(trim(macro_hydraulic_profile),'continuous-head')==1), &
        continuous_saturated_head_difference=index(trim(macro_hydraulic_profile),'continuous-head')==1)
      call require(ok,'public corrected operator for own native declaration')
    else if(trim(macro_hydraulic_profile)=='manual-gradient-native')then
      p%macropore%rate_template%matrix_origin_conductivity=.true.;p%parameter_set_id=509301_int64
      p%macropore%rate_template%unsaturated%entry_head_gate=.false.
    endif
    ! Read-only native negative controls stop before any runtime or water step.
    if(len_trim(certified_native_control)>0)then
      call require(len_trim(canopy_boundary_option)>0,'certificate controls require explicit native4')
      select case(trim(certified_native_control))
      case('wrong-z');p%z(1)=p%z(1)+.01d0
      case('wrong-dz');p%dz(1)=p%dz(1)*1.01d0
      case('wrong-heat');p%soil_temperature_active=.true.
      case('wrong-id');p%parameter_set_id=p%parameter_set_id+1
      case('invalid-capsule','existing-owner')
      case default
        error stop 'unknown certified native control'
      end select
      call read_native(trim(capsule),owner,status)
      if(trim(certified_native_control)=='existing-owner')then
        call require(status==0.and.owner%ready(),'certified existing owner initialized once')
        call write_native(trim(output)//'-before.bin',owner,status);call require(status==0,'native owner before refused reimport')
        call read_native(trim(capsule),owner,status);call require(status/=0,'certified live owner refuses overwrite')
        call write_native(trim(output)//'-after.bin',owner,status);call require(status==0,'native owner after refused reimport')
      else
        call require(status/=0.and..not.owner%ready(),'invalid certified native publishes no owner')
      endif
      write(*,*)'ANDELST_CERTIFIED_NATIVE_REFUSAL_PASS ',trim(certified_native_control)
      stop
    endif
    ! A fresh process imports the exact initial FMR owner, with no legacy caches.
    call read_native(trim(capsule),owner,status)
    call require(status==0,'cold original initial state')
  else if(index(trim(mode),'split-write')==0.and..not.rain_transition.and..not.day_boundary)then
    call write_native(trim(capsule),owner,status)
    call require(status==0,'write original initial native state')
  endif
  if(len_trim(macro_hydraulic_profile)>0)then
    call require(index(trim(mode),'cold')>0.or.trim(macro_hydraulic_profile)=='matrix-origin-initial'.or. &
      trim(macro_hydraulic_profile)=='manual-gradient-initial'.or.(trim(macro_hydraulic_profile)=='surface-connected-initial'.or.(trim(macro_hydraulic_profile)=='wet-wall-initial'.or.trim(macro_hydraulic_profile)=='continuous-head-initial')), &
      'explicit matrix-origin profile uses declared initial/native context')
    call require(trim(macro_hydraulic_profile)=='matrix-origin-transfer'.or. &
      trim(macro_hydraulic_profile)=='matrix-origin-native'.or.trim(macro_hydraulic_profile)=='matrix-origin-initial'.or. &
      trim(macro_hydraulic_profile)=='manual-gradient-transfer'.or.trim(macro_hydraulic_profile)=='manual-gradient-native'.or. &
      trim(macro_hydraulic_profile)=='surface-connected-transfer'.or.(trim(macro_hydraulic_profile)=='surface-connected-native'.or.(trim(macro_hydraulic_profile)=='wet-wall-native'.or.trim(macro_hydraulic_profile)=='continuous-head-native')).or. &
      trim(macro_hydraulic_profile)=='manual-gradient-initial'.or.(trim(macro_hydraulic_profile)=='surface-connected-initial'.or.(trim(macro_hydraulic_profile)=='wet-wall-initial'.or.trim(macro_hydraulic_profile)=='continuous-head-initial')), &
      'known matrix-origin hydraulic profile')
    p%macropore%rate_template%matrix_origin_conductivity=.true.;p%parameter_set_id=509201_int64
    if(index(trim(macro_hydraulic_profile),'manual-gradient')==1.or.(index(trim(macro_hydraulic_profile),'surface-connected')==1.or.(index(trim(macro_hydraulic_profile),'wet-wall')==1.or.index(trim(macro_hydraulic_profile),'continuous-head')==1)))then
      p%macropore%rate_template%unsaturated%entry_head_gate=.false.;p%parameter_set_id=509301_int64
    endif
    if((index(trim(macro_hydraulic_profile),'surface-connected')==1.or.(index(trim(macro_hydraulic_profile),'wet-wall')==1.or.index(trim(macro_hydraulic_profile),'continuous-head')==1)))then
      call configure_fmr_macropore_core_operator(p%macropore,p%swkimpl,ok, &
        wet_wall_darcy=(index(trim(macro_hydraulic_profile),'wet-wall')==1.or.index(trim(macro_hydraulic_profile),'continuous-head')==1), &
        continuous_saturated_head_difference=index(trim(macro_hydraulic_profile),'continuous-head')==1)
      call require(ok,'public corrected macro operator selected before material binding')
      p%parameter_set_id=509401_int64
      if((index(trim(macro_hydraulic_profile),'wet-wall')==1.or.index(trim(macro_hydraulic_profile),'continuous-head')==1))p%parameter_set_id=509501_int64
      if(index(trim(macro_hydraulic_profile),'continuous-head')==1)p%parameter_set_id=509601_int64
    endif
    write(*,*)'ANDELST_HYDRAULIC_PROFILE ',trim(macro_hydraulic_profile),p%parameter_set_id
  endif
  if(len_trim(matrix_phase_option)>0)call bind_matrix_phase_context()
  config%transaction%temporal_mode=TX_TEMPORAL_EXTERNAL_FULL_HALF
  config%transaction%temporal_tolerance=1d0;config%transaction%mass_tolerance=1d-9
  config%transaction%retry_scale=.5d0;config%transaction%max_retries=4
  config%max_committed_substeps=16;config%progress_tolerance=0d0
  call get_command_argument(12,interval_mass_policy)
  if(trim(interval_mass_policy)=='allocate')then
    ! An outer interval accepts at most this many transaction receipts. Their
    ! absolute errors must sum within the unchanged outer1e-9cm budget.
    config%transaction%mass_tolerance=1d-9/real(config%max_committed_substeps,real64)
  endif
  policy%enabled=.true.;policy%inner_richards_exchange_enabled=.true.;policy%max_correctors=80
  policy%exchange_relative_tolerance=1d-10;policy%exchange_floor=1d-12;policy%damping_previous_weight=.5d0
  policy%solver_mass_tolerance_cm=1d-9;policy%internal_exchange_tolerance_cm=1d-9
  call require(len_trim(perched_numerical_option)==0.or.trim(perched_numerical_option)=='perched-jacobian', &
    'explicit existing perched numerical option')
  policy%perched_jacobian_enabled=trim(perched_numerical_option)=='perched-jacobian'
  if(policy%perched_jacobian_enabled)then
    call configure_fmr_macropore_core_iteration(policy,ok)
    call require(ok,'public conservative coupled iteration selected')
  endif
  if(trim(residual_budget_option)=='core-residual-budget')then
    call configure_fmr_macropore_core_residual_budget(p%compartment_balance_tolerance,p%total_balance_tolerance,ok)
    call require(ok,'public core residual budget selected without relaxed depth budget')
  endif
  call backend%initialize(top);call backend%configure_macropore_policy(policy,ok,executor=injected_macro_executor)
  call require(ok,'qualified core policy')
  if(compound)write(*,*)'ANDELST_COMPOUND_SELECTION ',p%macropore_active,p%boesten_evaporation_active, &
    p%soil_temperature_active,template%optional_state_layout_id,config%transaction%temporal_mode
  tstart=0d0;stage_count=1
  if(index(trim(mode),'forcing-window')==1)then
    call get_command_argument(11,maximum_step_text)
    read(maximum_step_text,*,iostat=status)maximum_outer_step
    call require(status==0,'original DTMAX parsed')
    call require(maximum_outer_step==.002d0,'pinned original DTMAX')
    window_end=rain_until-rain_epoch;dt=min(r(2),maximum_outer_step)
    stage_count=ceiling(window_end/maximum_outer_step)+1
    if(rain_transition)then
      stage_count=stage_count+1
      if(index(trim(mode),'cold')>0)then
        tstart=window_end;transition_started=.true.;stage_count=1
        call prepare_actual_rain_onset(tstart)
      endif
    endif
    if(day_boundary)then
      stage_count=ceiling(1.002d0/maximum_outer_step)+4
      if(trim(macro_hydraulic_profile)=='matrix-origin-initial'.or.trim(macro_hydraulic_profile)=='manual-gradient-initial'.or.(trim(macro_hydraulic_profile)=='surface-connected-initial'.or.(trim(macro_hydraulic_profile)=='wet-wall-initial'.or.trim(macro_hydraulic_profile)=='continuous-head-initial'))) &
        call prepare_daily_window(0d0)
      if(index(trim(mode),'cold')>0)then
        tstart=1d0;transition_started=.true.;stage_count=1
        if(next_original_day)then
          if(index(trim(mode),'next2')>0)tstart=2d0
          if(len_trim(trajectory_start_text)>0)then
            read(trajectory_start_text,*,iostat=status)tstart
            call require(status==0.and.tstart>=0d0.and.tstart<selected_end,'selected own native continuation clock')
            block
              real(real64)::native_clock
              logical::clock_bound
              call owner%current_time(native_clock,clock_bound)
              call require(clock_bound.and.native_clock==tstart,'selected origin clock matches actual owned native')
            end block
          endif
          call rain%events(source_event_ends,source_event_rates,available)
          call require(available,'existing immutable rainfall event table')
          stage_count=ceiling((selected_end-tstart)/maximum_outer_step)+ &
            count(source_event_ends>rain_epoch+tstart.and.source_event_ends<rain_epoch+selected_end)+ceiling(selected_end-tstart)+4
        endif
        call prepare_daily_window(tstart)
        dt=plan_original_window_step(tstart,window_end,maximum_outer_step,p%min_step_duration)
      endif
    endif
  endif
  if(index(trim(mode),'split-')>0)dt=.5d0*r(2)
  if(index(trim(mode),'split-read')>0)tstart=dt
  if(index(trim(mode),'split-write')>0)stage_count=2
  if(trim(mode)=='original-small'.or.trim(mode)=='original-retry')dt=.5d0*r(2)
  if(trim(mode)=='original-retry')then
    call owner%snapshot(rejected_origin,available);call require(available,'exact rejection origin')
    call fmr_capture_checkpoint(owner,checkpoint,ok);call require(ok,'rejection checkpoint')
    p%max_iterations=1;config%transaction%max_retries=0
    call backend%run_trial(column,template,p,owner,f,config,0d0,r(2),checkpoint,result,candidate,diagnostics, &
      trace_accepted_water_flux_substeps=.true.)
    call require(.not.result%completed.and..not.candidate%ready().and.diagnostics%headcalc_calls>0,'actual larger nonlinear rejection')
    call owner%snapshot(snapshot,available);call require(available,'rejected owner snapshot')
    select type(s=>snapshot)
    class is(fmr_b110_physical_state_t)
      call require(all(s%pressure_head==physical%pressure_head).and.all(s%water_content==physical%water_content), &
        'larger rejection restores matrix authority')
      call require(s%macropore%same_values(physical%macropore),'larger rejection restores macro authority')
    class default
      error stop 'unexpected rejection owner'
    end select
    call surface_same(snapshot,rejected_origin,0d0)
    deallocate(rejected_origin)
    deallocate(snapshot)
    write(*,*)'ANDELST_LARGER_REJECT_ROLLBACK_PASS ',diagnostics%headcalc_calls
    p%max_iterations=30;config%transaction%max_retries=4
    if(trim(residual_budget_option)=='core-residual-budget')then
    call configure_fmr_macropore_core_residual_budget(p%compartment_balance_tolerance,p%total_balance_tolerance,ok)
    call require(ok,'public core residual budget selected without relaxed depth budget')
  endif
  call backend%initialize(top);call backend%configure_macropore_policy(policy,ok,executor=injected_macro_executor)
    call require(ok,'independent retry policy reset')
  endif
  ! OPTIONAL_BOOTSTRAP_CALL
  do stage=1,stage_count
  if(trim(interval_mass_policy)=='allocate')then
    ! Current local residuals are depths divided by dt. Bound their absolute
    ! sum by the allocated transaction depth budget, rather than asking only
    ! the post-solve mass gate to recover an insufficiently solved candidate.
    p%compartment_balance_tolerance=min(o_scalars(6),config%transaction%mass_tolerance/(real(n,real64)*dt))
    p%total_balance_tolerance=min(o_scalars(7),config%transaction%mass_tolerance/dt)
  endif
  if(transition_started.and.trim(rain_retry_control)=='reject')then
    ! A diagnostic negative control only: leave the derived nonlinear
    ! criteria unchanged and force refusal at the post-solve mass gate.
    ! The ordinary retry below retains its original allocated budget.
    call write_native(trim(output)//'-rollback-before.bin',owner,status)
    call require(status==0,'native owner before actual post-solve refusal')
    call fmr_capture_checkpoint(owner,checkpoint,ok);call require(ok,'post-solve refusal origin')
    saved_mass_tolerance=config%transaction%mass_tolerance;saved_retries=config%transaction%max_retries
    config%transaction%mass_tolerance=1d-30;config%transaction%max_retries=0
    call backend%run_trial(column,template,p,owner,f,config,tstart,tstart+2d0*dt,checkpoint,result,candidate,diagnostics, &
      trace_accepted_water_flux_substeps=.true.)
    call require(.not.result%completed.and..not.candidate%ready(),'post-solve mass refusal has no published candidate')
    call require(diagnostics%mass_rejections>0.and.diagnostics%headcalc_calls>0.and.diagnostics%solver_rejections==0, &
      'actual converged hydraulic attempt refused by mass gate')
    call write_native(trim(output)//'-rollback-after.bin',owner,status)
    call require(status==0,'native owner after actual post-solve refusal')
    write(*,*)'ANDELST_POST_SOLVE_REFUSAL ',diagnostics%headcalc_calls,diagnostics%mass_rejections
    config%transaction%mass_tolerance=saved_mass_tolerance;config%transaction%max_retries=saved_retries
    if(trim(residual_budget_option)=='core-residual-budget')then
    call configure_fmr_macropore_core_residual_budget(p%compartment_balance_tolerance,p%total_balance_tolerance,ok)
    call require(ok,'public core residual budget selected without relaxed depth budget')
  endif
  call backend%initialize(top);call backend%configure_macropore_policy(policy,ok,executor=injected_macro_executor)
    call require(ok,'independent smaller retry backend')
  endif
  call owner%snapshot(stage_snapshot,available);call require(available,'stage origin snapshot')
  call fmr_capture_checkpoint(owner,checkpoint,ok);call require(ok,'stage checkpoint')
  call backend%run_trial(column,template,p,owner,f,config,tstart,tstart+dt,checkpoint,result,candidate,diagnostics, &
    trace_accepted_water_flux_substeps=.true.)
  obs=backend%observation()
  write(*,*)'ANDELST_INITIAL_TRIAL ',result%completed,result%status,diagnostics%headcalc_calls, &
    diagnostics%nonlinear_iterations,diagnostics%retries,obs%solver_equation_residual_available,obs%solver_equation_residual
  write(*,*)'ANDELST_INITIAL_REJECTIONS ',diagnostics%solver_rejections,diagnostics%temporal_rejections, &
    diagnostics%mass_rejections,diagnostics%max_abs_step_mass_residual,diagnostics%max_temporal_indicator
  call owner%snapshot(snapshot,available);call require(available,'precommit owner')
  select type(s=>snapshot)
  class is(fmr_b110_physical_state_t)
    if(drainage_owned.or.trim(groundwater_invariant)=='groundwater')call require_groundwater_profile(s)
    select type(b=>stage_snapshot)
    class is(fmr_b110_physical_state_t)
      call require(all(s%pressure_head==b%pressure_head).and.all(s%water_content==b%water_content),'trial preserves matrix owner')
      call require(s%macropore%same_values(b%macropore),'trial preserves complete macro owner')
      if(result%completed)then
        call require(obs%accepted_water_flux_trace_available,'stage accepted trace available')
        associate(a=>obs%accepted_water_flux_substeps(1))
          call require(all(b%water_content==a%water_start),'trace starts at authoritative matrix state')
          call require(all(b%macropore%water_domain_cp==a%macropore_water_start),'trace starts at authoritative macro state')
        end associate
      endif
    end select
  class default
    error stop 'unexpected owner'
  end select
  call surface_same(snapshot,stage_snapshot,tstart)
  deallocate(snapshot)
  deallocate(stage_snapshot)
  if(.not.result%completed)then
    call require(.not.candidate%ready(),'rejected trial has no candidate')
    write(*,*)'ANDELST_INITIAL_REJECT_OWNER_PRESERVED'
    stop 2
  endif
  call require(obs%solver_equation_residual_available.and. &
    obs%solver_equation_residual<=p%compartment_balance_tolerance,'full local residual at selected policy')
  if(index(trim(mode),'forcing-window')==1)write(*,*)'ANDELST_WINDOW_STAGE_MASS ',stage,tstart,dt, &
    result%mass%complete,result%mass%residual,result%mass%storage_change,result%mass%total_in,result%mass%total_out
  call require(result%mass%complete.and.abs(result%mass%residual)<=1d-9,'complete global mass')
  call require(obs%accepted_water_flux_trace_available,'actual accepted flux trace')
  if(drainage_owned)then
    call require(obs%drainage_response_active.and.obs%drainage_response_evaluations>0,'actual native drainage owner executes')
    call require(obs%drainage_response_mass_accounted_in_trial,'native drainage transfer enters one mass ledger')
    write(*,*)'ANDELST_DRAINAGE_TRIAL ',obs%drainage_response_evaluations,obs%drainage_response_signed_exchange_native
  endif
  elapsed=tstart
  do i=1,size(obs%accepted_water_flux_substeps)
    associate(a=>obs%accepted_water_flux_substeps(i))
      call require(a%t0==elapsed,'accepted chronology');elapsed=a%t1;h=a%t1-a%t0
      md=sum(o_dz*a%matrix_area_fraction*(a%water_end-a%water_start))
      wd=sum(a%macropore_water_end-a%macropore_water_start);e=h*sum(a%macropore_matrix_exchange_domain)
      mr=md+h*a%top_flux-h*a%bottom_flux-e-h*sum(a%subsurface_source-a%root_sink-a%drainage_sink)
      wr=wd-h*sum(a%macropore_vertical_face_rate(:,1))+e+ &
        h*(sum(a%macropore_vertical_face_rate(:,n+1))+sum(a%macropore_external_outflow_rate))
      write(*,*)'ANDELST_INITIAL_BALANCE ',i,mr,wr,md,wd,e
      call require(abs(mr)<=1d-10.and.abs(wr)<=1d-10,'independent matrix and macro balances')
      if(len_trim(surface_verification)==0.and.index(trim(mode),'forcing-window')/=1) &
        call require(all(a%root_sink==root),'original unscaled root sink')
      if(len_trim(surface_verification)>0.or.transition_started)then
        write(*,*)'ANDELST_SURFACE_LEDGER_AVAILABLE ',a%rutter_reservoir_available
        call require(a%rutter_reservoir_available,'actual atomic canopy ledger required')
        call require(abs(a%rutter_reservoir_residual_cm)<=1d-12,'independent atomic canopy residual')
        h=a%t1-a%t0
        e=md+wd+a%pond_end_cm-a%pond_start_cm+a%rutter_canopy_end_cm-a%rutter_canopy_start_cm- &
          h*(a%rutter_gross_rain_rate_cm_day+a%rutter_gross_irrigation_rate_cm_day+a%bottom_flux+ &
          sum(a%subsurface_source-a%root_sink-a%drainage_sink)-a%converged_bare_soil_evaporation_cm_day- &
          a%converged_pond_evaporation_cm_day-sum(a%macropore_vertical_face_rate(:,n+1))- &
          sum(a%macropore_external_outflow_rate))+a%rutter_evaporation_cm+a%converged_runoff_depth_cm
        write(*,*)'ANDELST_SURFACE_TOTAL_INVENTORY ',e
        call require(abs(e)<=1d-10,'independent total canopy pond matrix macro inventory')
        write(*,*)'ANDELST_SURFACE_LEDGER ',a%t0,a%t1,a%rutter_canopy_start_cm,a%rutter_canopy_end_cm, &
          a%rutter_gross_rain_rate_cm_day,a%rutter_evaporation_cm,a%rutter_reservoir_residual_cm
      endif
      if(root_feedback)call require(a%substep_root_available,'root owner actually reevaluated at accepted substep')
    end associate
  enddo
  call require(elapsed==tstart+dt,'accepted trace covers selected original request interval')
  call backend%commit_trial_candidate(owner,candidate,diagnostics,did_commit,status)
  call require(did_commit,'commit accepted state')
  call owner%snapshot(snapshot,available);call require(available,'committed stage snapshot')
  select type(s=>snapshot)
  class is(fmr_b110_physical_state_t)
    if(drainage_owned.or.trim(groundwater_invariant)=='groundwater')call require_groundwater_profile(s)
    associate(a=>obs%accepted_water_flux_substeps(size(obs%accepted_water_flux_substeps)))
      call require(all(s%water_content==a%water_end),'trace ends at committed matrix state')
      call require(all(s%macropore%water_domain_cp==a%macropore_water_end),'trace ends at committed macro state')
    end associate
  class default
    error stop 'unexpected committed owner'
  end select
  if(compound)then
    select type(s=>snapshot)
    type is(fmr_b110_boesten_macropore_state_t)
      call require(s%rutter%accepted_until()==tstart+dt,'committed canopy source clock exact')
      if(len_trim(surface_verification)==0.and..not.transition_started)then
        call require(gross_rain==0d0.and.obs%rutter_net_rain_rate_cm_per_day==0d0,'selected first dry canopy forcing')
        call require(s%rutter%canopy_storage()==demand_values(13).and.demand_values(13)==0d0,'independent zero canopy inventory')
      else
        if(transition_started)call require(gross_rain>0d0.and.s%rutter%canopy_storage()>0d0,'actual next rain enters canopy')
        if(trim(surface_verification)=='rain')call require(s%rutter%canopy_storage()>0d0,'rain enters canopy stock')
        if(trim(surface_verification)=='canopy')call require(s%rutter%canopy_storage()<demand_values(13),'nonzero canopy stock evaporates')
        if(trim(surface_verification)=='capacity')call require(s%rutter%canopy_storage()<=.25d0*demand_values(12), &
          'decreased canopy capacity limits the actual accepted stock')
      endif
      call require(obs%boesten_evaporation_evaluated,'actual Boesten process executed')
      if(trim(surface_verification)/='rain'.and..not.day_boundary)then
        call require(s%boesten_evaporation%spev>boesten_pair%spev,'committed Boesten memory actually advances')
      else if(.not.day_boundary)then
        call require(s%boesten_evaporation%spev==0d0.and.s%boesten_evaporation%saev==0d0,'rain resets Boesten dry memory')
      endif
      write(*,*)'ANDELST_COMPOUND_OWNED_STATE ',s%boesten_evaporation%spev,s%boesten_evaporation%saev, &
        s%rutter%canopy_storage(),s%rutter%accepted_until()
    class default
      error stop 'compound carrier type lost'
    end select
  endif
  deallocate(snapshot)
  if(index(trim(mode),'split-write')>0.and.stage==1)then
    call write_native(trim(capsule),owner,status)
    call require(status==0,'native accepted-state checkpoint within original forcing window')
  endif
  tstart=tstart+dt
  if(index(trim(mode),'forcing-window')==1)then
    if(tstart==window_end)then
      if(day_boundary)then
        if(tstart>=1.002d0)exit
        if(tstart==1d0)then
          call write_native(trim(capsule),owner,status)
          call require(status==0,'own native exact day boundary before next daily forcing')
        endif
        transition_started=.true.
        call prepare_daily_window(tstart)
      else if(rain_transition.and..not.transition_started)then
        call write_native(trim(capsule),owner,status)
        call require(status==0,'own accepted dry-window checkpoint')
        transition_started=.true.
        call prepare_actual_rain_onset(tstart)
      else
        exit
      endif
    endif
    dt=plan_original_window_step(tstart,window_end,maximum_outer_step,p%min_step_duration)
  endif
  enddo
  if(day_boundary)call require(tstart==1.002d0,'selected full first day and one post-boundary DTMAX reached')
  call write_native(trim(output),owner,status)
  call require(status==0,'final native state')
  write(*,*)'ANDELST_INITIAL_PASS ',result%mass%residual
contains
  pure real(real64) function plan_original_window_step(start,finish,maximum,minimum) result(part)
    real(real64),intent(in)::start,finish,maximum,minimum
    real(real64)::remaining
    remaining=finish-start
    part=min(maximum,remaining)
    if(start+part==finish)return
    if(remaining>maximum.and.remaining-maximum<minimum)then
      if(.5d0*remaining>=minimum.and..5d0*remaining<=maximum)part=.5d0*remaining
    endif
  end function plan_original_window_step
  ! OPTIONAL_BOOTSTRAP_PROBE
  subroutine refresh_daily_forcing(time)
    real(real64),intent(in)::time
    call resolve_original_fixed_crop_day(daily_crop,time,o_z-.5d0*o_dz,daily_view,daily_etref,status)
    call require(status==0.and.daily_view%valid,'fixed crop daily forcing view')
    f%substep_root%parameters=daily_crop%roots
    f%substep_root%parameters%active_nodes=n
    canopy%crop_emerged=daily_view%canopy%crop_emerged;canopy%vegetation_cover_fraction=daily_view%canopy%vegetation_cover_fraction
    canopy%crop_factor=daily_view%canopy%crop_factor;canopy%co2_transpiration_factor=1d0
    call evaluate_daily_atmospheric_demand(demand_parameters,weather,daily_etref,canopy,dry_demand,status)
    call require(status==0,'original daily ET owner')
    demand_forcing%reference_et_mm_per_day=daily_etref
    call evaluate_reference_et_rutter_demand(wet_parameters,demand_forcing,canopy,wet_demand,demand_diagnostics)
    call require(demand_diagnostics%result_produced,'original daily wet ET owner')
    f%substep_root%request%potential_transpiration=dry_demand%potential_transpiration_cm_per_day
    f%substep_root%request%rooted_nodes=daily_view%rooted_nodes
    if(allocated(daily_view%cumulative_root_fraction))then
      f%substep_root%request%cumulative_root_fraction=daily_view%cumulative_root_fraction
    else
      call require(daily_view%rooted_nodes==0.and.dry_demand%potential_transpiration_cm_per_day==0d0, &
        'bare original calendar has no roots or transpiration')
      if(allocated(f%substep_root%request%cumulative_root_fraction)) &
        deallocate(f%substep_root%request%cumulative_root_fraction)
    endif
    f%rutter%process%vegetation_cover_fraction=canopy%vegetation_cover_fraction
    f%rutter%process%canopy_storage_capacity_cm=daily_view%canopy_capacity_cm
    f%rutter%process%interception_evaporation_capacity_cm_per_day=wet_demand%interception_evaporation_capacity_cm_per_day
    f%rutter%process%potential_transpiration_dry_cm_per_day=dry_demand%potential_transpiration_cm_per_day
    f%rutter%process%potential_transpiration_wet_cm_per_day=wet_demand%potential_transpiration_wet_cm_per_day
    f%rutter%potential_bare_soil_evaporation_cm_per_day=dry_demand%potential_soil_evaporation_cm_per_day
    f%rutter%potential_pond_evaporation_cm_per_day=dry_demand%potential_pond_evaporation_cm_per_day
    f%boesten_evaporation%potential_bare_soil_evaporation_cm_per_day=dry_demand%potential_soil_evaporation_cm_per_day
    f%boesten_evaporation%potential_pond_evaporation_cm_per_day=dry_demand%potential_pond_evaporation_cm_per_day
    f%root_potential_transpiration=dry_demand%potential_transpiration_cm_per_day
    write(*,*)'ANDELST_DAILY_CROP ',floor(time),daily_view%development_stage,daily_view%leaf_area_index,daily_etref, &
      daily_view%canopy_capacity_cm,daily_view%rooted_nodes
  end subroutine
  subroutine prepare_daily_window(start)
    real(real64),intent(in)::start
    real(real64)::begin
    integer::event
    integer(int64)::window_id
    call refresh_daily_forcing(start)
    call rain%segment(rain_epoch+start,rain_epoch+real(floor(start)+1,real64),rain_until,gross_rain,status)
    call require(status==SWAP_RAIN_FILE_OK.and.rain_until>rain_epoch+start,'daily/rain source intersection')
    begin=start;window_id=509011_int64+int(ceiling(start),int64)+int(floor(start),int64)
    if(next_original_day.or.len_trim(macro_hydraulic_profile)>0)then
      event=1
      do while(event<=size(source_event_ends))
        if(source_event_ends(event)>rain_epoch+start)exit
        event=event+1
      enddo
      call require(event<=size(source_event_ends),'source interval identified from immutable original record')
      call require(source_event_rates(event)==gross_rain,'source interval rate remains original')
      begin=real(floor(start),real64)
      if(event>1)begin=max(begin,source_event_ends(event-1)-rain_epoch)
      window_id=rain_window_id_base+1000_int64*int(event,int64)+int(floor(start),int64)
    endif
    call initialize_interception_window(window_id,begin,rain_until-rain_epoch, &
      gross_rain*(rain_until-rain_epoch-begin),f%rutter%source_window,status)
    call require(status==0,'day-clipped original source window')
    f%boesten_evaporation%precipitation_rate_cm_per_day=gross_rain
    window_end=min(selected_end,rain_until-rain_epoch)
    write(*,*)'ANDELST_DAILY_SOURCE_WINDOW ',start,window_end,rain_until-rain_epoch,gross_rain
  end subroutine
  subroutine require_groundwater_profile(q)
    class(fmr_b110_physical_state_t),intent(in)::q
    integer::j,lower
    real(real64)::head_at_stored_level
    lower=0
    do j=n-1,1,-1
      if(q%pressure_head(j)<0d0.and.q%pressure_head(j+1)>=0d0)then
        lower=j;exit
      endif
    enddo
    call require(lower>0,'selected original context has an interior water table')
    head_at_stored_level=q%pressure_head(lower)+(q%groundwater_level-o_z(lower))* &
      (q%pressure_head(lower+1)-q%pressure_head(lower))/(o_z(lower+1)-o_z(lower))
    write(*,*)'ANDELST_GROUNDWATER_PROFILE ',q%groundwater_level,head_at_stored_level
    call require(abs(head_at_stored_level)<=1d-12,'stored groundwater lies on accepted zero-pressure surface')
  end subroutine
  subroutine configure_original_drainage()
    integer::j
    open(newunit=u,file=trim(drainage_packet),access='stream',form='unformatted',status='old',action='read')
    read(u)drainage_header,drainage_values,drainage_anisotropy,drainage_dates,drainage_heads;close(u)
    call require(all(drainage_header==[3_int64,1_int64,0_int64,0_int64,1_int64,0_int64,3_int64,1_int64,2_int64,1_int64]), &
      'original DRAMET3 SWDIVD1 selected switches')
    p%drainage_response_active=.true.;allocate(p%drainage_response_levels(1),p%drainage_trial_distribution)
    p%drainage_response_levels(1)%variant=FMR_DRAIN_VARIANT_DRAMET3
    associate(q=>p%drainage_response_levels(1)%dramet3)
      q%drainage_resistance_day=drainage_values(1);q%infiltration_resistance_day=drainage_values(2)
      q%drain_bottom_cm=drainage_values(4);q%allocation_mode=int(drainage_header(7));q%drain_type=int(drainage_header(8))
    end associate
    do j=1,2
      drainage_times(j)=real(swap_weather_calendar_day(int(drainage_dates(1,j)),int(drainage_dates(2,j)), &
        int(drainage_dates(3,j)))-swap_weather_calendar_day(1899,12,31),real64)
    enddo
    call require(drainage_times(1)==r(1),'original drainage table epoch')
    call initialize_dramet3_channel_control(p%drainage_response_levels(1)%dramet3_channel,0d0,r(1), &
      drainage_times,drainage_heads,status)
    call require(status==DRAMET3_OK,'original source channel table owner')
    associate(q=>p%drainage_trial_distribution)
      q%active_nodes=n;q%dz=o_dz;q%zbotcp=o_z-.5d0*o_dz;q%saturated_conductivity=p%cofgen(3,:)
      q%drain_spacing=drainage_values(3);allocate(q%horizontal_anisotropy_factor(n))
      do j=1,n
        q%horizontal_anisotropy_factor(j)=drainage_anisotropy(int(o_layer(j)))
      enddo
    end associate
  end subroutine
  subroutine qualify_original_drainage_mapping()
    type(process_hydraulic_view_t)::view
    type(fmr_drainage_response_diagnostics_t)::d
    type(drainage_node_transfer_t)::partition
    type(drainage_distribution_diagnostics_t)::pd
    real(real64)::query(4),scalar,material_k(n),material_c(n),material_dk(n),nodes(1,n)
    integer::j
    call fmr_build_committed_process_hydraulic_view(owner,view,ok);call require(ok,'drainage committed hydraulic view')
    call evaluate_fmr_drainage_response_bottom_lumped(p%drainage_response_levels,f%drainage_response_controls,view,nodes,d,substep_t1=r(2))
    call require(d%status==FMR_DRAIN_BIND_OK.and.all(nodes==drain),'exact original initial ordinary drainage')
    query=[o_scalars(2),-75d0,-74d0,-70d0]
    do j=1,size(query)
      view%groundwater_level=query(j);view%pressure_head=query(j)-o_z
      call hyd%evaluate(view%pressure_head,view%water_content,material_k,material_c,material_dk)
      call evaluate_fmr_drainage_response_bottom_lumped(p%drainage_response_levels,f%drainage_response_controls,view,nodes,d,substep_t1=r(2))
      call require(d%status==FMR_DRAIN_BIND_OK,'source drainage component query')
      scalar=max(0d0,query(j)-max(drainage_heads(1),drainage_values(4)))/drainage_values(1)
      call require(sum(nodes)==scalar,'source DRAMET3 equation and allowed branch')
      call distribute_single_level_signed_divdra(p%drainage_trial_distribution,view,scalar,partition,pd)
      call require(pd%status==DRAIN_DIST_OK,'source DIVDRA nodal partition')
      call require(abs(sum(partition%soil_to_drain_rate)-scalar)<=1d-14,'drainage scalar booked exactly once by partition')
      write(*,*)'ANDELST_DRAINAGE_COMPONENT ',query(j),scalar,sum(partition%soil_to_drain_rate)
    enddo
  end subroutine
  subroutine prepare_actual_rain_onset(start)
    real(real64),intent(in)::start
    call rain%segment(rain_epoch+start,rain_epoch+1d0,rain_until,gross_rain,status)
    call require(status==SWAP_RAIN_FILE_OK.and.gross_rain>0d0,'actual original next source rain')
    call initialize_interception_window(509012_int64,start,rain_until-rain_epoch,gross_rain*(rain_until-rain_epoch-start), &
      f%rutter%source_window,status)
    call require(status==0,'actual next rain source window')
    f%boesten_evaporation%precipitation_rate_cm_per_day=gross_rain
    window_end=start+min(maximum_outer_step,rain_until-rain_epoch-start)
    if(len_trim(rain_retry_control)>0)window_end=start+min(.5d0*maximum_outer_step,rain_until-rain_epoch-start)
    call require(window_end<1d0,'rain onset remains before daily crop/weather event')
    dt=window_end-start
    write(*,*)'ANDELST_ACTUAL_RAIN_ONSET ',start,window_end,rain_until-rain_epoch,gross_rain
  end subroutine
  subroutine write_native(path,state,code)
    character(*),intent(in)::path
    type(kernel_committed_state_t),intent(in)::state
    integer,intent(out)::code
    if(compound)then
      if(len_trim(canopy_boundary_option)>0)then
        call write_fmr_certified_macropore_surface_restart(path,column,template,p%parameter_set_id,p%macropore,state,code)
      else
        call write_fmr_macropore_surface_restart(path,column,template,p%parameter_set_id,p%macropore,state,code)
      endif
    else
      call write_fmr_macropore_standard_restart(path,column,template,p%parameter_set_id,p%macropore,state,code)
    endif
  end subroutine
  subroutine read_native(path,state,code)
    character(*),intent(in)::path
    type(kernel_committed_state_t),intent(inout)::state
    integer,intent(out)::code
    if(trim(matrix_phase_option)=='phase-native'.or.trim(matrix_phase_option)=='wall-native')call bind_matrix_phase_parameters()
    if(trim(matrix_phase_option)=='wall-transfer')call bind_matrix_phase_parameters(legacy_matrix_phase=.true.)
    if(compound)then
      if(len_trim(canopy_boundary_option)>0)then
        call read_fmr_certified_macropore_surface_restart(path,column,template,p%parameter_set_id,p%macropore,state,code,p)
      else
        call read_fmr_macropore_surface_restart(path,column,template,p%parameter_set_id,p%macropore,state,code)
      endif
    else
      call read_fmr_macropore_standard_restart(path,column,template,p%parameter_set_id,p%macropore,state,code)
    endif
  end subroutine
  subroutine bind_matrix_phase_parameters(legacy_matrix_phase)
    logical,intent(in),optional::legacy_matrix_phase
    logical::wall
    wall=index(trim(matrix_phase_option),'wall-')==1
    if(present(legacy_matrix_phase))then
      if(legacy_matrix_phase)wall=.false.
    endif
    call require(compound.and.len_trim(canopy_boundary_option)>0,'local phase uses declared certified compound profile')
    call configure_fmr_macropore_core_operator(p%macropore,p%swkimpl,ok, &
      wet_wall_darcy=.true.,continuous_saturated_head_difference=.true.,consistent_matrix_phase=.true., &
      hydraulic_potential_wall=wall)
    call require(ok,'public local matrix phase physical selection')
    p%parameter_set_id=509701_int64
    if(wall)p%parameter_set_id=509801_int64
  end subroutine
  subroutine bind_matrix_phase_context()
    type(kernel_committed_state_t)::transferred
    real(real64)::clock
    integer::st
    integer(int64)::old_id
    if(trim(matrix_phase_option)=='phase-transfer'.or.trim(matrix_phase_option)=='wall-transfer')then
      old_id=509601_int64
      if(trim(matrix_phase_option)=='wall-transfer')then
        old_id=509701_int64
        call bind_matrix_phase_parameters(legacy_matrix_phase=.true.)
      endif
      call require(index(trim(mode),'cold')>0.and.p%parameter_set_id==old_id,'declared old model transfer origin')
      call write_native(trim(output)//'-source-model.bin',owner,st);call require(st==0,'old certified transfer source retained')
      call owner%current_time(clock,ok);call require(ok,'actual transferred physical clock')
      call owner%snapshot(snapshot,available);call require(available,'actual transferred owned fields')
      select type(q=>snapshot)
      type is(fmr_b110_boesten_macropore_state_t)
        physical=q%fmr_b110_boesten_evaporation_state_t%fmr_b110_physical_state_t
        boesten_pair=q%boesten_evaporation
      class default
        error stop 'matrix phase transfer source type'
      end select
      deallocate(snapshot)
      call bind_matrix_phase_parameters()
      call fmr_new_b110_boesten_macropore_committed_state(transferred,owner%current_lineage_id(), &
        physical,boesten_pair,clock,ok,p)
      call require(ok.and.transferred%current_revision()==0,'fresh declared changed-model owner, not old certificate relabel')
      owner=transferred
      call write_native(trim(output)//'-transferred-model.bin',owner,st);call require(st==0,'new certified transfer owner')
      write(*,*)'ANDELST_MATRIX_PHASE_TRANSFER ',clock,old_id,p%parameter_set_id
    else
      call require(trim(matrix_phase_option)=='phase-initial'.or.trim(matrix_phase_option)=='phase-native'.or. &
        trim(matrix_phase_option)=='wall-initial'.or.trim(matrix_phase_option)=='wall-native','known local phase origin')
      call bind_matrix_phase_parameters()
    endif
  end subroutine
  subroutine surface_same(a,b,time)
    class(transaction_state_t),intent(in)::a,b
    real(real64),intent(in)::time
    integer(int64)::wa(MACRO_SURFACE_WORDS),wb(MACRO_SURFACE_WORDS)
    logical::valid
    if(.not.compound)return
    select type(a)
    type is(fmr_b110_boesten_macropore_state_t)
      select type(b)
      type is(fmr_b110_boesten_macropore_state_t)
        call encode_macropore_surface_fields(a%boesten_evaporation,a%rutter,time,wa,valid)
        call require(valid,'actual full surface state encodes')
        call encode_macropore_surface_fields(b%boesten_evaporation,b%rutter,time,wb,valid)
        call require(valid.and.all(wa==wb),'trial preserves Boesten and complete canopy/source-window state')
      class default
        error stop 'unexpected surface origin type'
      end select
    class default
      error stop 'unexpected surface state type'
    end select
  end subroutine
  subroutine require(condition,message)
    logical,intent(in)::condition
    character(*),intent(in)::message
    if(.not.condition)then
      write(*,*)'ANDELST_INITIAL_FAIL ',message
      error stop 1
    endif
  end subroutine
end program
