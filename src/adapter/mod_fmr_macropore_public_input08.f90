! Composition only: source-normalized inputs -> incumbent production owners.
module mod_fmr_macropore_public_input08
 use,intrinsic::iso_fortran_env,only:int32,int64,real64,iostat_end
 use,intrinsic::ieee_arithmetic,only:ieee_is_finite
 use mod_fmr_macropore_v5_input_mapping
 use mod_fmr_macropore_v5_forcing_mapping
 use mod_fmr_production_application_bootstrap
 use mod_fmr_runtime_core
 use mod_fmr_macropore_core_profile
 use mod_transaction_reference,only:TX_TEMPORAL_EXTERNAL_FULL_HALF
 use mod_fmr_drainage_response_binding,only:FMR_DRAIN_VARIANT_DRAMET3
 use mod_rutter_source_window_processor,only:initialize_rutter_canopy_state
 use mod_interception_source_window_runtime,only:initialize_interception_window
 implicit none
 private
 public::prepare_public_macro_application08,compose_mapped_macro_application08
 integer(int64),parameter,public::PUBLIC08_COLUMN_ID=508081_int64
contains
 subroutine prepare_public_macro_application08(directory,expected_id,configuration,status)
  character(*),intent(in)::directory
  integer(int64),intent(in)::expected_id
  type(fmr_production_application_config_t),intent(out)::configuration
  integer,intent(out)::status
  type(fmr_production_application_config_t)::c
  type(mapped_v5_water_input_t)::m
  type(mapped_v5_first_forcing_t)::f
  integer(int64)::header(2),extra
  integer(int32)::checksum
  real(real64)::v(19),window_end
  character(:),allocatable::dir
  character(2048)::rains(2)
  integer::s,u,i,n
  logical::ok
  configuration=fmr_production_application_config_t();status=1;dir=trim(directory)//'/'
  call read_source_bound_v5_material(dir//'material.bin',expected_id,m,s);if(s/=0)return
  rains=[dir//'sources/andelst_rain.998',dir//'sources/andelst_rain.999']
  call map_source_bound_v5_first_forcing(dir//'forcing.bin',dir//'sources/andelst_meteo.998',rains,m,f,s)
  if(s/=0)return
  if(.not.mapping_packet_integrity(dir//'controls.bin'))return
  open(newunit=u,file=dir//'controls.bin',access='stream',form='unformatted',status='old',action='read',iostat=s)
  if(s/=0)return
  read(u,iostat=s)header,v,checksum
  if(s/=0)then;close(u);return;endif
  read(u,iostat=s)extra;close(u);if(s/=iostat_end)return
  if(any(header/=[50801_int64,expected_id]).or.any(.not.ieee_is_finite(v)))return
  if(v(1)/=1d-5.or.v(2)/=30d0.or.v(3)/=4d0.or.minval(v(4:19))<=0d0)return
  call compose_mapped_macro_application08(m,f,v,expected_id,configuration,status)
 end subroutine
 subroutine compose_mapped_macro_application08(m,f,v,expected_id,configuration,status)
  type(mapped_v5_water_input_t),intent(in)::m
  type(mapped_v5_first_forcing_t),intent(in)::f
  real(real64),intent(in)::v(:)
  integer(int64),intent(in)::expected_id
  type(fmr_production_application_config_t),intent(out)::configuration
  integer,intent(out)::status
  type(fmr_production_application_config_t)::c
  integer::n,i,s
  real(real64)::window_end
  logical::ok
  configuration=fmr_production_application_config_t();status=1
  if(.not.m%ready.or..not.f%ready.or.m%material_id/=expected_id)return
  if(size(v)<11+maxval(m%layer))return
  if(any(.not.ieee_is_finite(v)))return
  if(v(1)/=1d-5.or.v(2)/=30d0.or.v(3)/=4d0.or.minval(v(4:))<=0d0)return
  n=size(m%z);allocate(c%tiles(1))
  c%standard_macropore=.true.;c%allocate_macro_interval_mass=.true.;c%certified_standard_macropore=.true.
  c%initial_time=0d0
  call configure_fmr_macropore_core_iteration(c%macropore_policy,ok);if(.not.ok)return
  c%macropore_policy%max_correctors=80;c%macropore_policy%exchange_relative_tolerance=1d-10
  c%macropore_policy%exchange_floor=1d-12;c%macropore_policy%damping_previous_weight=.5d0
  c%macropore_policy%solver_mass_tolerance_cm=1d-9;c%macropore_policy%internal_exchange_tolerance_cm=1d-9
  c%numerical%transaction%temporal_mode=TX_TEMPORAL_EXTERNAL_FULL_HALF
  c%numerical%transaction%temporal_tolerance=1d0;c%numerical%transaction%mass_tolerance=1d-9
  c%numerical%transaction%retry_scale=.5d0;c%numerical%transaction%max_retries=4
  c%numerical%max_committed_substeps=16;c%numerical%progress_tolerance=0d0
  associate(t=>c%tiles(1))
   ! Logical column identity is separate from the int64 material digest. The
   ! existing accepted-trace worker identifier is a positive default integer.
   t%tile_id=PUBLIC08_COLUMN_ID;t%ordinary_implicit_cauchy=.true.
   t%template%template_id=50801_int64;t%template%physics_topology_id=50802_int64
   t%template%vertical_layout_id=50803_int64;t%template%state_layout_id=50804_int64
   t%template%solver_interface_id=50805_int64
   t%template%optional_state_layout_id=FMR_OPTIONAL_STATE_LAYOUT_RUTTER_BOESTEN_MACROPORE
   t%template%numerical_continuation_layout_id=FMR_NUMERICAL_CONTINUATION_NONE
   t%template%compatible_backend_id=FMR_BACKEND_SERIALIZED_REFERENCE
   associate(p=>t%parameters)
    p%parameter_set_id=expected_id;p%active_nodes=n;p%z=m%z;p%dz=m%dz
    allocate(p%node_distance(n));p%node_distance(1)=.5d0*m%dz(1)
    do i=2,n;p%node_distance(i)=.5d0*(m%dz(i-1)+m%dz(i));enddo
    p%cofgen=m%hydraulics%cofgen(:24,:);p%bottom_mode=3;p%swkimpl=0;p%swkmean=1;p%swsophy=0
    p%macropore_active=.true.;allocate(p%macropore,source=m%macro)
    p%max_iterations=int(v(2));p%max_backtracking=int(v(3));p%min_step_duration=v(1)
    p%compartment_balance_tolerance=v(4);p%total_balance_tolerance=v(5)
    p%head_abs_tolerance=v(6);p%head_rel_tolerance=v(7);p%ponding_tolerance=v(8)
    call configure_fmr_macropore_core_residual_budget(p%compartment_balance_tolerance,p%total_balance_tolerance,ok)
    if(.not.ok)return
    p%root_extraction_active=.true.;p%boesten_evaporation_active=.true.
    allocate(p%boesten_evaporation);p%boesten_evaporation%cofred=m%values(12)
    p%drainage_response_active=.true.;allocate(p%drainage_response_levels(1),p%drainage_trial_distribution)
    p%drainage_response_levels(1)%variant=FMR_DRAIN_VARIANT_DRAMET3
    p%drainage_response_levels(1)%dramet3=f%drain_parameters
    p%drainage_response_levels(1)%dramet3_channel=f%channel_control
    associate(q=>p%drainage_trial_distribution)
     q%active_nodes=n;q%dz=m%dz;q%zbotcp=m%z-.5d0*m%dz;q%saturated_conductivity=p%cofgen(3,:)
     q%drain_spacing=f%drain_spacing_cm;q%horizontal_anisotropy_factor=v(11+m%layer)
    end associate
   end associate
   associate(p=>t%initial_state)
    p%active_nodes=n;p%pressure_head=m%head;p%water_content=m%theta
    p%ponding_depth=0d0;p%groundwater_level=m%values(2)
    allocate(p%macropore,source=m%initial_macro)
    allocate(p%rutter)
    call initialize_rutter_canopy_state(f%initial_canopy%canopy_storage_cm,p%rutter,s);if(s/=0)return
   end associate
   t%initial_boesten_spev=f%initial_boesten%spev;t%initial_boesten_saev=f%initial_boesten%saev
   t%initial_rutter_canopy_storage_cm=f%initial_canopy%canopy_storage_cm
   associate(p=>t%base_forcing)
    p%top_flux=0d0;p%bottom_flux=0d0
    allocate(p%legacy_swbotb3_implicit_control,source=f%bottom_control)
    allocate(p%drainage_response_controls(1));allocate(p%root_extraction_sink(n));p%root_extraction_sink=0d0
    allocate(p%subsurface_irrigation_source(n));p%subsurface_irrigation_source=0d0
    allocate(p%substep_root);p%substep_root%parameters=f%root_parameters
    p%substep_root%request%potential_transpiration=f%dry_demand(3)
    p%substep_root%request%rooted_nodes=f%crop%rooted_nodes
    p%substep_root%request%cumulative_root_fraction=f%crop%cumulative_root_fraction
    allocate(p%rutter,p%boesten_evaporation)
    ! The first source query is clipped at this exact declared local DTMAX.
    ! Subtracting the large calendar origin invents an incomplete tiny tail.
    window_end=m%values(3)
    call initialize_interception_window(expected_id,0d0,window_end,f%gross_rain*window_end,p%rutter%source_window,s)
    if(s/=0)return
    p%rutter%matrix_source_area_partition=.true.
    p%rutter%process%vegetation_cover_fraction=f%crop%canopy%vegetation_cover_fraction
    p%rutter%process%canopy_storage_capacity_cm=f%crop%canopy_capacity_cm
    p%rutter%process%interception_evaporation_capacity_cm_per_day=f%wet_demand(2)
    p%rutter%process%potential_transpiration_dry_cm_per_day=f%dry_demand(3)
    p%rutter%process%potential_transpiration_wet_cm_per_day=f%wet_demand(1)
    p%rutter%potential_bare_soil_evaporation_cm_per_day=f%dry_demand(1)
    p%rutter%potential_pond_evaporation_cm_per_day=f%dry_demand(2)
    p%rutter%ponding_max_cm=v(9);p%rutter%runoff_resistance_day=v(10);p%rutter%runoff_exponent=v(11)
    p%boesten_evaporation%precipitation_rate_cm_per_day=f%gross_rain
    p%boesten_evaporation%potential_bare_soil_evaporation_cm_per_day=f%dry_demand(1)
    p%boesten_evaporation%potential_pond_evaporation_cm_per_day=f%dry_demand(2)
    p%boesten_evaporation%ponding_max_cm=v(9);p%boesten_evaporation%runoff_resistance_day=v(10)
    p%root_potential_transpiration=f%dry_demand(3)
   end associate
  end associate
  configuration=c;status=0
 end subroutine
end module
