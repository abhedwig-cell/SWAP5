! First source forcing view. Proposals are separated from physical initial state.
module mod_fmr_macropore_v5_forcing_mapping
 use,intrinsic::iso_fortran_env,only:int32,int64,real64,iostat_end
 use,intrinsic::ieee_arithmetic,only:ieee_is_finite
 use mod_fmr_macropore_v5_input_mapping,only:mapped_v5_water_input_t,mapping_packet_integrity
 use mod_fmr_legacy_cauchy_bottom_boundary_provider
 use mod_drainage_dramet3_response
 use mod_crop_fixed_forcing_view
 use mod_crop_fixed_phenology,only:fixed_crop_parameters_t,fixed_crop_state_t,initialize_fixed_crop
 use mod_swap_daily_weather_file_adapter
 use mod_swap_detailed_rain_file_adapter
 use mod_reference_et_demand_process
 use mod_root_water_uptake_process
 use mod_process_hydraulic_view,only:process_hydraulic_view_t
 use mod_rutter_interception_process
 use mod_restricted_surface_evaporation
 implicit none
 private
 type,public::mapped_v5_first_forcing_t
  logical::ready=.false.
  type(fixed_crop_forcing_parameters_t)::crop_parameters
  type(fixed_crop_state_t)::initial_crop
  type(fixed_crop_forcing_view_t)::crop
  type(swap_daily_weather_record_t)::weather
  type(swap_detailed_rain_series_t)::rain
  type(root_water_uptake_parameters_t)::root_parameters
  type(root_water_uptake_flux_result_t)::root_flux
  type(rutter_state_t)::initial_canopy
  type(boesten_evaporation_state_t)::initial_boesten
  type(rutter_interval_result_t)::surface_proposal
  type(boesten_evaporation_result_t)::evaporation_proposal
  type(fmr_cauchy3_control_t)::bottom_control
  type(fmr_cauchy3_proposal_t)::bottom_proposal
  type(dramet3_channel_control_t)::channel_control
  type(dramet3_level_parameters_t)::drain_parameters
  real(real64)::drain_spacing_cm=0d0,channel_head_cm=0d0
  real(real64)::reference_et=0d0,gross_rain=0d0,source_endpoint=0d0
  real(real64)::dry_demand(3)=0d0,wet_demand(2)=0d0
 end type
 public::map_source_bound_v5_first_forcing
contains
 subroutine map_source_bound_v5_first_forcing(crop_path,weather_path,rain_paths,material,result,status)
  character(*),intent(in)::crop_path,weather_path,rain_paths(:)
  type(mapped_v5_water_input_t),intent(in)::material
  type(mapped_v5_first_forcing_t),intent(out)::result
  integer,intent(out)::status
  type(mapped_v5_first_forcing_t)::c
  type(fixed_crop_parameters_t)::development
  type(daily_atmospheric_demand_parameters_t)::parameters
  type(traditional_pm_weather_t)::weather
  type(reference_et_demand_canopy_view_t)::canopy
  type(reference_et_demand_parameters_t)::wet_parameters
  type(reference_et_demand_forcing_t)::wet_forcing
  type(reference_et_demand_result_t)::dry
  type(traditional_pm_daily_result_t)::wet
  type(reference_et_demand_diagnostics_t)::etdiag
  type(rutter_interval_input_t)::rutter
  type(rutter_diagnostics_t)::rdiag
  type(boesten_evaporation_parameters_t)::bp
  type(boesten_evaporation_forcing_t)::bf
  type(root_water_uptake_request_t)::root_request
  type(root_water_uptake_diagnostics_t)::root_diag
  type(process_hydraulic_view_t)::hyd
  integer(int64)::header(8),extra
  integer(int32)::checksum
  real(real64)::v(16),day,tmin,tmax,daily_rain,until,t0,dt,query
  real(real64),allocatable::bt(:),bh(:),dtimes(:),dheads(:)
  real(real64),allocatable::cf(:,:),leaf(:,:),depth(:,:),density(:,:)
  integer::u,s,year,month,date
  logical::available
  result=mapped_v5_first_forcing_t();status=1
  if(.not.material%ready.or.size(rain_paths)/=2)return
  if(.not.mapping_packet_integrity(crop_path))return
  open(newunit=u,file=crop_path,access='stream',form='unformatted',status='old',action='read',iostat=s)
  if(s/=0)return
  read(u,iostat=s)header,v
  if(s/=0)then;close(u);return;endif
  if(any(header(1:7)<1).or.any(header(1:7)>1000).or.header(1)>366.or.header(8)/=material%material_id)then;close(u);return;endif
  if(any(.not.ieee_is_finite(v)))then;close(u);return;endif
  allocate(cf(2,header(2)),leaf(2,header(3)),depth(2,header(4)),density(2,header(5)))
  allocate(bt(header(6)),bh(header(6)),dtimes(header(7)),dheads(header(7)))
  read(u,iostat=s)cf,leaf,depth,density,bt,bh,dtimes,dheads
  if(s/=0)then;close(u);return;endif
  read(u,iostat=s)checksum
  if(s/=0)then;close(u);return;endif
  read(u,iostat=s)extra;close(u);if(s/=iostat_end)return
  development%development_mode=1;development%cycle_days=int(header(1));development%base_temperature_c=0d0
  call construct_fixed_crop_forcing_parameters(development,v(1),v(4),v(2),v(3), &
    cf(1,:),cf(2,:),leaf(1,:),leaf(2,:),depth(1,:),depth(2,:),density(1,:),density(2,:),c%crop_parameters,s)
  if(s/=FIXED_FORCING_OK)return
  call initialize_fixed_crop(c%crop_parameters%phenology(),c%initial_crop,s);if(s/=0)return
  call evaluate_fixed_crop_forcing_view(c%crop_parameters,c%initial_crop,.true., &
    material%z-.5d0*material%dz,c%crop,s);if(s/=0)return
  year=int(material%values(13));month=int(material%values(14));date=int(material%values(15))
  if(real(swap_weather_calendar_day(year,month,date)-swap_weather_calendar_day(1899,12,31),real64)/=material%values(1))return
  call read_swap_daily_weather_file(weather_path,year,month,date,c%weather,s);if(s/=SWAP_WEATHER_FILE_OK)return
  call c%weather%values(day,tmin,tmax,daily_rain,c%reference_et,available);if(.not.available)return
  t0=material%values(1);dt=material%values(3)
  call c%bottom_control%initialize_table(0d0,t0,bt,bh,v(11),.true.,s);if(s/=FMR_CAUCHY3_OK)return
  call c%bottom_control%resolve_proposal(0d0,dt,c%bottom_proposal,s);if(s/=FMR_CAUCHY3_OK)return
  call initialize_dramet3_channel_control(c%channel_control,0d0,t0,dtimes,dheads,s);if(s/=DRAMET3_OK)return
  call c%channel_control%evaluate(dt,query,c%channel_head_cm,s);if(s/=DRAMET3_OK)return
  c%drain_parameters%drain_bottom_cm=v(16);c%drain_parameters%drainage_resistance_day=v(13)
  c%drain_parameters%infiltration_resistance_day=v(14);c%drain_spacing_cm=v(15)
  c%drain_parameters%allocation_mode=DRAMET3_DRAINAGE_ONLY;c%drain_parameters%drain_type=DRAMET3_TUBE
  if(.not.valid_dramet3_parameters(c%drain_parameters))return
  call read_swap_detailed_rain_files(rain_paths,t0,t0+480d0,c%rain,s);if(s/=SWAP_RAIN_FILE_OK)return
  call c%rain%segment(t0,t0+dt,until,c%gross_rain,s)
  if(s/=SWAP_RAIN_FILE_OK.or.until/=t0+dt)return
  c%source_endpoint=until
  parameters%mode=1;parameters%soil_factor_enabled=.true.;parameters%soil_factor=material%values(10)
  parameters%pond_factor=material%values(11)
  canopy%crop_emerged=.true.;canopy%vegetation_cover_fraction=c%crop%canopy%vegetation_cover_fraction
  canopy%crop_factor=c%crop%canopy%crop_factor;canopy%co2_transpiration_factor=1d0
  call evaluate_daily_atmospheric_demand(parameters,weather,c%reference_et,canopy,dry,s);if(s/=0)return
  wet_parameters%pond_evaporation_factor=material%values(11);wet_forcing%reference_et_mm_per_day=c%reference_et
  call evaluate_reference_et_rutter_demand(wet_parameters,wet_forcing,canopy,wet,etdiag)
  if(.not.etdiag%result_produced)return
  c%dry_demand=[dry%potential_soil_evaporation_cm_per_day,dry%potential_pond_evaporation_cm_per_day, &
    dry%potential_transpiration_cm_per_day]
  c%wet_demand=[wet%potential_transpiration_wet_cm_per_day,wet%interception_evaporation_capacity_cm_per_day]
  c%initial_canopy%canopy_storage_cm=v(5)
  rutter%gross_rain_cm_per_day=c%gross_rain;rutter%vegetation_cover_fraction=canopy%vegetation_cover_fraction
  rutter%canopy_storage_capacity_cm=c%crop%canopy_capacity_cm
  rutter%interception_evaporation_capacity_cm_per_day=c%wet_demand(2)
  rutter%potential_transpiration_dry_cm_per_day=c%dry_demand(3)
  rutter%potential_transpiration_wet_cm_per_day=c%wet_demand(1);rutter%interval_days=dt
  call evaluate_rutter_interval(c%initial_canopy,rutter,c%surface_proposal,rdiag);if(.not.rdiag%result_produced)return
  bp%cofred=material%values(12);bf%potential_bare_soil_evaporation=c%dry_demand(1)
  bf%wetting_rate=c%surface_proposal%net_rain_cm_per_day;bf%surface_is_ponded=.false.
  call evaluate_boesten_evaporation_reduction(bp,c%initial_boesten,bf,dt,c%evaporation_proposal)
  if(c%evaporation_proposal%status/=BOESTEN_EVAP_AVAILABLE)return
  c%root_parameters%active_nodes=size(material%z);c%root_parameters%hlim3h=v(6);c%root_parameters%hlim3l=v(7)
  c%root_parameters%hlim4=v(8);c%root_parameters%adcrh=v(9);c%root_parameters%adcrl=v(10)
  root_request%potential_transpiration=c%surface_proposal%potential_transpiration_cm_per_day
  root_request%rooted_nodes=c%crop%rooted_nodes;root_request%cumulative_root_fraction=c%crop%cumulative_root_fraction
  hyd%active_nodes=size(material%z);hyd%pressure_head=material%head
  call evaluate_macro_feddes_drought_uptake(c%root_parameters,hyd,root_request,c%root_flux,root_diag)
  if(root_diag%status/=ROOT_UPTAKE_OK)return
  ! All proposed ET/canopy/root views leave initial stores and crop clock intact.
  c%ready=.true.;result=c;status=0
 end subroutine
end module
