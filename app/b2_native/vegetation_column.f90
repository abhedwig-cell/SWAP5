! I/O scaffolding copied from seasonal_main SHA256 9272602a33e90df327334b21f5c5811dc8bc0de0f0c734e26135674ffc512569; native physics remains in shared process owners.
! Native experimental chronological B2 application. No public run_water dispatch.
program b2_vegetation_column
 use iso_fortran_env,only:real64,int64,int8,iostat_end
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_b110_source_sink_provider
 use mod_b110_surface_evaporation_capacity_provider
 use mod_surface_evaporation_capacity_contract,only:surface_evaporation_capacity_provider_t
 use mod_b2_darcian_surface_capacity_provider
 use mod_reference_richards_legacy_binding
 use mod_b2_shared_surface_energy
 use mod_b2_seasonal_coupled_interval
 use mod_b2_forcing_step_controller
 use mod_b2_winter_heat
 use mod_b2_winter_state
 use mod_b2_surface_phase_pool
 use mod_frozen_liquid_hydraulics75
 use mod_b2_frozen_pore_hydraulics
 use mod_b2_interval_state
 use mod_b2_restart_file
 use mod_soil_energy08
 use mod_linear_mixture_sensible_storage
 use mod_restricted_soil_temperature,only:initialize_soil_temperature_from_texture,evaluate_soil_temperature_material,evaluate_soil_phase_material
 use mod_soil_temperature_contract,only:soil_temperature_parameters_t,SOIL_TEMP_OK
 use mod_wofost_rate_table
 use mod_crop_root_profile_static
 use mod_b2_vegetation_column_owner
 use mod_b2_kernel_state_adapter
 use mod_b2_crop_day_preparation
 use mod_kernel_transactions
 use mod_wofost_one_day_structural_evolution,only:wofost_one_day_forcing_t,wofost_one_day_rate_packet_t
 use mod_fmr_wofost_crop_transaction
 use mod_wofost_crop_owner_state
 implicit none
 type(b2_vegetation_column_owner_t)::vegetation
 type(b2_forcing_step_controller_t)::step_controller
 type(kernel_committed_state_t)::physical_kernel
 type(kernel_checkpoint_t)::physical_before
 type(wofost_one_day_forcing_t),allocatable::crop_weather(:)
 type(fmr_wofost_crop_transaction_state_t)::crop_snapshot
 type(wofost_crop_owner_state_t)::crop_owner
 real(real64),allocatable::density(:)
 character(2048)::vegetation_path,weather_path
 integer::weather_count,prepared_day,day_index,crop_log
 logical::crop_available,daily_rates_available
 type(wofost_one_day_rate_packet_t)::daily_rates
 real(real64)::daily_stats(7),completed_crop_day,last_logged_day=-1d0
 character(40)::pgass_text,gass_text
 type(soil_water_parameter_set_t),target::geometry
 type(b110_default_mvg_parameters_t),target::hp
 type(b110_default_mvg_provider_t),target::hyd
 type(b110_source_sink_provider_t),target::source
 class(surface_evaporation_capacity_provider_t),allocatable::capacity
 type(reference_richards_legacy_solver_t)::solver
 type(reference_richards_legacy_workspace_t)::workspace
 type(soil_water_solve_request_t)::request
 type(b2_surface_request_t)::atmosphere
 type(soil_energy08_request_t)::heat
 type(soil_temperature_parameters_t)::thermal
 type(wofost_rate_table_t)::roots
 type(b2_interval_state_t)::state,candidate
 type(b2_seasonal_result_t)::result
 type(b2_seasonal_parameters_t)::season
 type(b2_winter_state_t)::winter,canopy_checkpoint,next_canopy
 type(b2_winter_heat_result_t)::seed,stageheat
 type(soil_energy08_request_t)::seed_heat
 type(b2_phase_pool_state_t)::canopy0
 real(real64)::snow,snow_t,step_snow
 integer(int64)::winter_before,canopy_before
 character(2048)::phase_path,winter_restart,canopy_restart,crop_restart
 real(real64)::stop_after_seconds=-1d0
 logical::controlled_stop=.false.
 real(real64),allocatable,target::drain(:,:),zero(:)
 real(real64),allocatable::cof(:,:),sand(:),silt(:),clay(:),organic(:),sat(:),h0(:),t0(:),theta0(:)
 real(real64),allocatable::kk(:),cc(:),dk(:),capacity_heat(:),conductivity(:),xb(:),yb(:),zbottom(:)
 real(real64)::rootdepth,cofred,cap_lai,rsc,width,attenuation,d,z0m,z0h,fm,fh,uh,kh
 real(real64)::start_s,duration_s,air,q,pressure,sw,lw,rain,wind,zref,height,lai,cover,blh,rain_t
 real(real64)::maxstep,seconds,end_s,expected_start,delta,s0,tc0,spev,saev,solid,old_time
 real(real64)::component_le(3),root_gas_j_m2
 real(real64),parameter::cg=.001212d0,cw=4.18d0
 integer::air_export_flag,n,nforcing,nknots,unit,forcing_unit,ledger,profiles,status,ios,i,j,record,retries,statunit,parameter_unit
 integer(int64)::before
 logical::ok,restarting,phase_v2,phase_v3,phase_v4,phase_v5
 character(2048)::case_path,forcing_path,out,restart_path,arg
 character(32)::capacity_mode,transfer_mode,numerical_mode,root_environment_mode,thermal_mode,micro_pressure_mode,heat_origin_mode
 character(32)::reduced_surface_mode,surface_seed_mode,heat_seed_mode,hydraulic_iteration_mode,timestep_mode,diagnostics_mode,canopy_exchange_mode,joint_surface_mode,transfer_geometry_mode
 character(32)::zero_end_phase_mode
 character(160)::configuration_words
 integer(int64)::configuration_fingerprint
 real(real64)::actual_ra,actual_rb,actual_rf,actual_g_w_m2
 character(128)::magic,label,first_weather_label
 character(64)::identity
 call get_command_argument(1,case_path);call get_command_argument(2,forcing_path);call get_command_argument(3,out)
 call get_command_argument(4,arg);maxstep=900
 if(len_trim(arg)>0)then
  read(arg,*,iostat=ios)maxstep
  if(ios/=0)error stop 'invalid maxstep argument'
 endif
 if(len_trim(case_path)==0.or.len_trim(forcing_path)==0.or.len_trim(out)==0)error stop 'usage: b2_native CASE FORCING NEW_OUTPUT [maxstep_seconds] [restart]'
 if(.not.ieee_is_finite(maxstep).or.maxstep<5.or.maxstep>3600)error stop 'maxstep must be5..3600 seconds'
 call get_command_argument(5,restart_path);restarting=len_trim(restart_path)>0.and.trim(restart_path)/='-'
 call get_command_argument(6,capacity_mode)
 if(len_trim(capacity_mode)==0)capacity_mode='arithmetic'
 if(trim(capacity_mode)/='arithmetic'.and.trim(capacity_mode)/='darcian')error stop 'capacity_mode must be arithmetic or darcian'
 if(restarting.and.trim(capacity_mode)=='darcian')error stop 'Darcian vegetation restart is not admitted'
 call get_command_argument(7,transfer_mode)
 if(len_trim(transfer_mode)==0)transfer_mode='rsl'
 if(trim(transfer_mode)/='rsl')error stop 'seasonal route requires native rsl transfer'
 call get_command_argument(12,numerical_mode)
 if(len_trim(numerical_mode)==0)numerical_mode='strict'
 call bind_b2_seasonal_numerics(trim(numerical_mode),season%numerical,status)
 if(status/=0)error stop 'native numerical profile must be strict or budget'
 call get_command_argument(13,root_environment_mode)
 if(len_trim(root_environment_mode)==0)root_environment_mode='prepared'
 if(trim(root_environment_mode)/='prepared'.and.trim(root_environment_mode)/='recompute')error stop 'root environment must be prepared or recompute'
 atmosphere%prepare_root_environment=trim(root_environment_mode)=='prepared'
 call get_command_argument(14,thermal_mode)
 if(len_trim(thermal_mode)==0)thermal_mode='phase'
 if(trim(thermal_mode)/='phase'.and.trim(thermal_mode)/='total-water')error stop 'thermal mode must be phase or total-water'
 call get_command_argument(15,micro_pressure_mode)
 if(len_trim(micro_pressure_mode)==0)micro_pressure_mode='source'
 if(trim(micro_pressure_mode)/='source'.and.trim(micro_pressure_mode)/='precise')error stop 'micro pressure mode must be source or precise'
 call get_command_argument(16,heat_origin_mode)
 if(len_trim(heat_origin_mode)==0)heat_origin_mode='reference-origin'
 if(trim(heat_origin_mode)/='cached-origin'.and.trim(heat_origin_mode)/='reference-origin')error stop 'heat origin must be cached-origin or reference-origin'
 ! Execution path only: the native cache checks the exact request and retains
 ! identical physical laws/certificates. This is excluded from physical CRC.
 season%numerical%cache_heat_origin=trim(heat_origin_mode)=='cached-origin'
 call get_command_argument(17,reduced_surface_mode)
 if(len_trim(reduced_surface_mode)==0)reduced_surface_mode='bisection'
 if(trim(reduced_surface_mode)/='bisection'.and.trim(reduced_surface_mode)/='interpolated')error stop 'reduced surface mode must be bisection or interpolated'
 ! Same native reduced residual/gates; request-local numerical path only.
 atmosphere%reduced_bisection_reference=trim(reduced_surface_mode)=='bisection'
 call get_command_argument(18,surface_seed_mode)
 if(len_trim(surface_seed_mode)==0)surface_seed_mode='reference-surface'
 if(trim(surface_seed_mode)/='reference-surface'.and.trim(surface_seed_mode)/='previous-surface')error stop 'surface seed must be reference-surface or previous-surface'
 ! Previous OUTER results provide only a numerical initial guess. The native
 ! compositor owns request-local reset/validation; no physical state is reused.
 season%numerical%seed_surface_outer=trim(surface_seed_mode)=='previous-surface'
 call get_command_argument(19,heat_seed_mode)
 if(len_trim(heat_seed_mode)==0)heat_seed_mode='reference-heat'
 if(trim(heat_seed_mode)/='reference-heat'.and.trim(heat_seed_mode)/='previous-heat')error stop 'heat seed must be reference-heat or previous-heat'
 ! Numerical iterate only; native heat T0/material/origin remain unchanged.
 season%numerical%seed_heat_outer=trim(heat_seed_mode)=='previous-heat'
 call get_command_argument(20,hydraulic_iteration_mode)
 if(len_trim(hydraulic_iteration_mode)==0)hydraulic_iteration_mode='reference-hydraulic'
 if(trim(hydraulic_iteration_mode)/='reference-hydraulic'.and.trim(hydraulic_iteration_mode)/='relaxed-hydraulic')error stop 'hydraulic iteration must be reference-hydraulic or relaxed-hydraulic'
 ! Only the root/hydraulic fixed-point iterate is safeguarded; accepted native
 ! candidates, initial physical state and certificates remain authoritative.
 season%numerical%damp_root_hydraulics=trim(hydraulic_iteration_mode)=='relaxed-hydraulic'
 call get_command_argument(21,timestep_mode)
 if(len_trim(timestep_mode)==0)timestep_mode='source-step'
 if(trim(timestep_mode)/='source-step'.and.trim(timestep_mode)/='retained-step')error stop 'timestep mode must be source-step or retained-step'
 call get_command_argument(22,diagnostics_mode)
 if(len_trim(diagnostics_mode)==0)diagnostics_mode='full-trace'
 if(trim(diagnostics_mode)/='full-trace'.and.trim(diagnostics_mode)/='quiet-trace')error stop 'diagnostics must be full-trace or quiet-trace'
 call get_command_argument(23,canopy_exchange_mode)
 if(len_trim(canopy_exchange_mode)==0)canopy_exchange_mode='source-exchange'
 if(trim(canopy_exchange_mode)/='source-exchange'.and.trim(canopy_exchange_mode)/='certified-exchange')error stop 'canopy exchange must be source-exchange or certified-exchange'
 ! Numerical interface certification only; native actual flow/root/energy gates
 ! remain in the owning compositor. No physical CRC parameter is introduced.
 season%numerical%certify_canopy_exchange=trim(canopy_exchange_mode)=='certified-exchange'
 call get_command_argument(24,joint_surface_mode)
 if(len_trim(joint_surface_mode)==0)joint_surface_mode='reference-outer'
 if(trim(joint_surface_mode)/='reference-outer'.and.trim(joint_surface_mode)/='joint-surface')error stop 'joint surface must be reference-outer or joint-surface'
 season%numerical%joint_surface_step=trim(joint_surface_mode)=='joint-surface'
 call get_command_argument(25,transfer_geometry_mode)
 if(len_trim(transfer_geometry_mode)==0)transfer_geometry_mode='source-transfer'
 if(trim(transfer_geometry_mode)/='source-transfer'.and.trim(transfer_geometry_mode)/='prepared-transfer')error stop 'transfer geometry must be source-transfer or prepared-transfer'
 season%numerical%prepare_transfer_geometry=trim(transfer_geometry_mode)=='prepared-transfer'
 call get_command_argument(26,zero_end_phase_mode)
 if(len_trim(zero_end_phase_mode)==0)zero_end_phase_mode='source-phase-flow'
 if(trim(zero_end_phase_mode)/='source-phase-flow'.and.trim(zero_end_phase_mode)/='zero-end-phase-flow')error stop 'phase throughflow must be source-phase-flow or zero-end-phase-flow'
 season%zero_end_phase_throughflow=trim(zero_end_phase_mode)=='zero-end-phase-flow'
 ! These execution paths are numerical only; physical CRC inputs stay unchanged.
 configuration_fingerprint=0
 if(trim(capacity_mode)/='arithmetic'.or.trim(transfer_mode)/='neutral')then
  configuration_words='B2-PHYSICAL-ROUTES-V2:'//trim(capacity_mode)//':'//trim(transfer_mode)
  configuration_fingerprint=b2_crc64(transfer(configuration_words,[0_int8],len(configuration_words)))
 endif
 if(trim(numerical_mode)=='budget')then
  configuration_words='B2-SEASONAL-NUMERICS-V1:budget:'//trim(capacity_mode)//':'//trim(transfer_mode)
  configuration_fingerprint=b2_crc64(transfer(configuration_words,[0_int8],len(configuration_words)))
 endif
 ! NEW_OUTPUT is an existing caller-created directory. This new file prevents overwrite.
 open(newunit=statunit,file=trim(out)//'/run_status.txt',status='new',action='write',iostat=ios)
 if(ios/=0)error stop 'NEW_OUTPUT must exist and contain no prior run_status.txt'
 write(statunit,'(a)')'INCOMPLETE_EXPERIMENTAL_NOT_QUALIFIED';close(statunit)
 open(newunit=parameter_unit,file=trim(out)//'/numerical_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(numerical_mode);close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/root_environment_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(root_environment_mode);close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/micro_pressure_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(micro_pressure_mode);close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/heat_origin_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(heat_origin_mode);close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/reduced_surface_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(reduced_surface_mode);close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/surface_seed_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(surface_seed_mode);close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/heat_seed_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(heat_seed_mode);close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/hydraulic_iteration_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(hydraulic_iteration_mode);close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/timestep_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(timestep_mode);close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/diagnostics_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(diagnostics_mode);close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/canopy_exchange_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(canopy_exchange_mode);close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/joint_surface_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(joint_surface_mode);close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/transfer_geometry_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(transfer_geometry_mode);close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/zero_end_phase_throughflow_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(zero_end_phase_mode);close(parameter_unit)
 open(newunit=unit,file=trim(case_path),status='old',action='read',iostat=ios)
 if(ios/=0)error stop 'cannot read case'
 read(unit,'(a)',iostat=ios)magic
 if(ios/=0.or.trim(magic)/='SWAP5_B2_VEGETATION_CASE_V1')error stop 'vegetation case schema'
 read(unit,*,iostat=ios)identity
 if(ios/=0)error stop 'case identity'
 read(unit,*,iostat=ios)n,nforcing,nknots
 if(ios/=0.or.n<2.or.n>256.or.nforcing<1.or.nforcing>1000000.or.nknots<0.or.nknots>10000)error stop 'case dimensions'
 read(unit,*,iostat=ios)s0,tc0,spev,saev
 if(ios/=0)error stop 'case initial storage'
 read(unit,*,iostat=ios)rootdepth,cofred,cap_lai,rsc,width,attenuation
 if(ios/=0)error stop 'case canopy parameters'
 if(cofred<=0.or.min(rootdepth,cap_lai,rsc,width,attenuation)<0)error stop 'invalid source canopy parameters'
 atmosphere%root_parameters%active_nodes=n
 ! No inactive or fabricated Feddes header exists in the vegetation schema.
 allocate(xb(nknots),yb(nknots))
 do i=1,nknots
  read(unit,*,iostat=ios)xb(i),yb(i)
  if(ios/=0)error stop 'case root knots'
 enddo
 if(nknots>0)then
  call construct_wofost_rate_table(xb,yb,roots,status)
  if(status/=0)error stop 'native source root table rejected'
 endif
 geometry%active_nodes=n;geometry%parameter_set_id=1
 allocate(geometry%z(n),geometry%dz(n),geometry%node_distance(n),zbottom(n),cof(24,n), &
 sand(n),silt(n),clay(n),organic(n),density(n),sat(n),h0(n),t0(n),theta0(n),kk(n),cc(n),dk(n),capacity_heat(n),conductivity(n))
 cof=0
 do i=1,n
  read(unit,*,iostat=ios)geometry%dz(i),h0(i),t0(i),sand(i),silt(i),clay(i),organic(i), &
   cof(1,i),cof(2,i),cof(4,i),cof(6,i),cof(5,i),cof(3,i),density(i)
  if(ios/=0)error stop 'case soil row'
  if(.not.all(ieee_is_finite([geometry%dz(i),h0(i),t0(i),cof(1:6,i)])))error stop 'nonfinite soil input'
  if(geometry%dz(i)<=0.or.cof(6,i)<=1.or.cof(4,i)<=0.or.cof(3,i)<=0)error stop 'invalid hydraulic parameters'
  cof(7,i)=1-1/cof(6,i);cof(8,i)=cof(4,i);cof(10,i)=cof(3,i);cof(11,i)=.999d0
  cof(12,i)=.99d0*cof(3,i);cof(22,i)=-1d6;cof(23,i)=1d-12
  sat(i)=cof(2,i)
  zbottom(i)=-sum(geometry%dz(:i));geometry%z(i)=zbottom(i)+geometry%dz(i)/2
  if(i==1)then
   geometry%node_distance(i)=geometry%dz(i)/2
  else
   geometry%node_distance(i)=(geometry%dz(i-1)+geometry%dz(i))/2
  endif
 enddo
 read(unit,*,iostat=ios)arg
 if(ios/=iostat_end)error stop 'unexpected trailing case content'
 close(unit)
 ! Every source vegetation route binds its own native root owner below.
 call initialize_b110_default_mvg_parameters(hp,cof)
 call bind_b110_default_mvg_provider(hyd,hp,maxstep/86400d0)
 call hyd%evaluate(h0,theta0,kk,cc,dk)
 call initialize_soil_temperature_from_texture(geometry%dz,geometry%node_distance,sat,sand,silt,clay,organic,thermal,status)
 if(status/=SOIL_TEMP_OK)error stop 'native texture thermal material rejected'
 call evaluate_soil_temperature_material(thermal,theta0,capacity_heat,conductivity,status)
 if(status/=SOIL_TEMP_OK)error stop 'initial native DeVries rejected'
 allocate(heat%material(n),heat%dz(n),heat%water0(n),heat%water1(n),heat%temperature0(n),heat%conductance(n-1))
 allocate(heat%water_face(n+1),heat%gas_face(n+1),heat%water_in(n),heat%water_out(n),heat%gas_in(n),heat%gas_out(n))
 allocate(heat%water_source_t(n),heat%gas_source_t(n),heat%water_source_available(n),heat%gas_source_available(n))
 do i=1,n
  solid=capacity_heat(i)-cw*theta0(i)-cg*(sat(i)-theta0(i))
  call initialize_linear_mixture_sensible_storage_parameters(sat(i),solid,cw,cg,0d0,heat%material(i),status)
  if(status/=0)error stop 'native heat inventory parameters rejected'
 enddo
 heat%dz=geometry%dz;heat%water_face=0;heat%gas_face=0;heat%water_in=0;heat%water_out=0
 heat%gas_in=0;heat%gas_out=0;heat%water_source_t=0;heat%gas_source_t=0
 heat%water_source_available=.false.;heat%gas_source_available=.false.
 heat%heat_available=.true.;heat%contact_available=.true.;heat%contact=0;heat%contact_t=0
 heat%water_boundary_t=tc0;heat%gas_boundary_t=tc0
 allocate(drain(1,n),zero(n));drain=0;zero=0
 call bind_b110_source_sink_provider(source,drain,zero,zero)
 if(trim(capacity_mode)=='arithmetic')then
  allocate(b110_surface_evaporation_capacity_provider_t::capacity)
  select type(capacity)
  type is(b110_surface_evaporation_capacity_provider_t)
   call bind_b110_surface_evaporation_capacity_provider(capacity,geometry,hp,1,.false.,.false.,ok)
  end select
 else
  allocate(b2_darcian_surface_capacity_provider_t::capacity)
  select type(capacity)
  type is(b2_darcian_surface_capacity_provider_t)
   call bind_b2_darcian_surface_capacity_provider(capacity,geometry,hp,.false.,.false.,ok)
  end select
 endif
 if(.not.ok)error stop 'native capacity bind rejected'
 open(newunit=parameter_unit,file=trim(out)//'/capacity_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(capacity_mode);close(parameter_unit)
 request%parameters=>geometry;request%evaluation%constitutive=>hyd;request%evaluation%source_sink=>source
 request%boundary%bottom_mode=7
 request%numerical%max_iterations=100;request%numerical%max_backtracking=20
 request%numerical%conductivity_mean_method=1;request%numerical%min_step_duration=5d0/86400d0
 request%numerical%compartment_balance_tolerance=1d-9;request%numerical%total_balance_tolerance=1d-9
 request%numerical%head_abs_tolerance=1d-7;request%numerical%head_rel_tolerance=1d-7;request%numerical%ponding_tolerance=1d-10
 state%identity=identity;state%water%active_nodes=n;state%water%pressure_head=h0;state%water%water_content=theta0
 state%water%groundwater_level=-10000;state%soil_temperature_c=t0
 state%canopy_storage_mm=s0;state%canopy_temperature_c=tc0;state%boesten%spev=spev;state%boesten%saev=saev
 ! Opt-in physical routing must reject a restart from the former phase flow.
 ! The default-false route retains the previous configuration words exactly.
 if(season%zero_end_phase_throughflow)then
  configuration_words='B2_ZERO_END_PHASE_THROUGHFLOW_V1'
  configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer(configuration_words,[0_int8],len(configuration_words))))
 endif
 state%configuration_fingerprint=configuration_fingerprint
 if(.not.validate_b2_interval_state(state))error stop 'initial accepted state invalid'
 atmosphere%experimental_enabled=.true.;atmosphere%caloric_mode=.true.;atmosphere%caloric_inputs_available=.true.
 atmosphere%boesten_parameters%cofred=cofred
 call get_command_argument(8,phase_path);call get_command_argument(9,vegetation_path);call get_command_argument(10,weather_path)
 if(restarting)then
  i=len_trim(restart_path)
  if(i<9)error stop 'native composite restart requires .b2state suffix'
  if(restart_path(i-7:i)/='.b2state')error stop 'native composite restart requires .b2state suffix'
  winter_restart=restart_path(:i-8)//'.winter';canopy_restart=restart_path(:i-8)//'.canopy'
  crop_restart=restart_path(:i-8)//'.crop'
 endif
 call get_command_argument(11,arg)
 if(len_trim(arg)>0.and.trim(arg)/='-')then
  read(arg,*,iostat=ios)stop_after_seconds
  if(ios/=0.or..not.ieee_is_finite(stop_after_seconds))error stop 'invalid explicit checkpoint bound'

 endif
 open(newunit=unit,file=trim(phase_path),status='old',action='read',iostat=ios)
 if(ios/=0)error stop 'seasonal phase packet unavailable'
 read(unit,'(a)')magic
 phase_v5=trim(magic)=='SWAP5_B2_SEASONAL_PHASE_V5'
 phase_v4=phase_v5.or.trim(magic)=='SWAP5_B2_SEASONAL_PHASE_V4'
 phase_v3=phase_v4.or.trim(magic)=='SWAP5_B2_SEASONAL_PHASE_V3'
 phase_v2=phase_v3.or.trim(magic)=='SWAP5_B2_SEASONAL_PHASE_V2'
 if(.not.phase_v2.and.trim(magic)/='SWAP5_B2_SEASONAL_PHASE_V1')error stop 'seasonal phase schema'
 atmosphere%transfer_parameters%bonan_ground_and_beta=phase_v2
 read(unit,'(a)')arg
 if(trim(arg)/=identity)error stop 'phase packet identity mismatch'
 read(unit,*)winter%surface%water%liquid,winter%surface%water%ice,winter%surface%water%temperature,winter%surface%snow_ice
 read(unit,*)canopy0%water%liquid,canopy0%water%ice,canopy0%water%temperature
 canopy0%snow_ice=canopy0%water%ice
 read(unit,*)season%pool%phase%ice_cp,season%pool%phase%tmin,season%pool%phase%tmax,season%pool%retention,season%pool%pond_capacity
 read(unit,*)season%pool%snow_density,season%pool%ice_density,season%pool%water_density,season%pool%snow_k,season%pool%ice_k,season%pool%water_k
 read(unit,*)season%ice_impedance,season%snow_albedo,season%pond_albedo,season%emissivity
 if(phase_v2)then
  read(unit,*,iostat=ios)atmosphere%transfer_parameters%ground_air_layer_reference_m, &
   atmosphere%transfer_parameters%beta_lower,atmosphere%transfer_parameters%beta_upper
  if(ios/=0)error stop 'explicit Bonan ground/beta parameters unavailable'
 endif
 if(phase_v3)then
  read(unit,*,iostat=ios)season%soil_phase_tmin_c,season%soil_phase_tmax_c
  if(ios/=0)error stop 'explicit soil phase domain unavailable'
  if(.not.all(ieee_is_finite([season%soil_phase_tmin_c,season%soil_phase_tmax_c])))error stop 'nonfinite soil phase domain'
  if(season%soil_phase_tmin_c< -50.or.season%soil_phase_tmin_c>=0.or. &
   season%soil_phase_tmax_c<=0.or.season%soil_phase_tmax_c>65)error stop 'unsupported explicit soil phase domain'
  season%extended_soil_phase_domain=.true.
 endif
 if(phase_v4)then
  read(unit,*,iostat=ios)atmosphere%saturation_model,air_export_flag,atmosphere%dew_model
  if(ios/=0)error stop 'explicit saturation/export/dew parameters unavailable'
  if(atmosphere%saturation_model<0.or.atmosphere%saturation_model>2.or. &
   air_export_flag<0.or.air_export_flag>1.or.atmosphere%dew_model<0.or.atmosphere%dew_model>1) &
   error stop 'unsupported saturation/export/dew enum'
  if(air_export_flag==1.and.atmosphere%saturation_model/=2)error stop 'air condensate export requires equilibrium saturation'
  atmosphere%air_condensate_export=air_export_flag==1
 endif
 if(phase_v5)then
  if(.not.phase_v3.or.atmosphere%saturation_model/=2)error stop 'V5 surface phase domain requires explicit soil domain and MK2'
  if(.not.all(ieee_is_finite([season%pool%phase%tmin,season%pool%phase%tmax])))error stop 'nonfinite V5 surface phase domain'
  if(season%pool%phase%tmax<=50.or.season%pool%phase%tmax>58.or. &
   season%pool%phase%tmax/=season%soil_phase_tmax_c)error stop 'V5 pool and soil upper bounds must agree in50..58C'
 endif
 season%extended_surface_phase_domain=phase_v5
 read(unit,*,iostat=ios)arg
 if(ios/=iostat_end)error stop 'extra seasonal phase words'
 close(unit);season%pool%phase%available=.true.;season%pool%phase%owner='EXPLICIT_SEASONAL_CASE_PACKET'
 ! Physical material and transfer hypotheses are part of restart identity.
 configuration_words='B2-VEGETATION-PHASE-K-V1:'//trim(thermal_mode)//':'//trim(numerical_mode)//':'//trim(capacity_mode)//':'//trim(transfer_mode)
 configuration_fingerprint=b2_crc64(transfer(configuration_words,[0_int8],len(configuration_words)))
 configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer([season%pool%phase%ice_cp, &
  season%pool%phase%tmin,season%pool%phase%tmax,season%pool%retention,season%pool%pond_capacity, &
  season%pool%snow_density,season%pool%ice_density,season%pool%water_density,season%pool%snow_k, &
  season%pool%ice_k,season%pool%water_k,season%ice_impedance,season%snow_albedo,season%pond_albedo, &
  season%emissivity,season%ice_pore_shape],[0_int8])))
 if(phase_v2)then
  configuration_words='B2-TRANSFER-BONAN-GROUND-BETA-V2'
  configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer(configuration_words,[0_int8],len(configuration_words))))
  configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer([ &
   atmosphere%transfer_parameters%ground_air_layer_reference_m,atmosphere%transfer_parameters%beta_lower, &
   atmosphere%transfer_parameters%beta_upper],[0_int8])))
 endif
 if(phase_v3)then
  configuration_words='B2-VEGETATION-SOIL-PHASE-DOMAIN-V3:ENABLED'
  configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer(configuration_words,[0_int8],len(configuration_words))))
  configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer([season%soil_phase_tmin_c, &
   season%soil_phase_tmax_c],[0_int8])))
 endif
 if(phase_v4)then
  configuration_words='B2-VEGETATION-SATURATION-EXPORT-DEW-V4'
  configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer(configuration_words,[0_int8],len(configuration_words))))
  configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer([atmosphere%saturation_model, &
   air_export_flag,atmosphere%dew_model],[0_int8])))
 endif
 if(phase_v5)then
  configuration_words='B2-VEGETATION-SURFACE-PHASE-DOMAIN-V5:ENABLED'
  configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer(configuration_words,[0_int8],len(configuration_words))))
  configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer([merge(1,0,season%extended_surface_phase_domain)],[0_int8])))
  configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer([season%pool%phase%tmin,season%pool%phase%tmax],[0_int8])))
 endif
 ! B2 seasonal uses the native PW31 finite hard-cap instantaneous-overflow
 ! owner. Generic Point81 callers retain their default-false capability.
 ! Explicit physical composition: homogeneous capacity changes release actual
 ! initial donor-phase material internally to ground under native ledgers.
 season%release_canopy_capacity=.true.
 configuration_words='B2_HOMOGENEOUS_CAPACITY_RELEASE_V1'
 configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer(configuration_words,[0_int8],len(configuration_words))))
 configuration_words='B2_INSTANTANEOUS_POOL_OVERFLOW_V1'
 configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer(configuration_words,[0_int8],len(configuration_words))))
 state%configuration_fingerprint=configuration_fingerprint
 if(restarting)then
  call read_b2_restart(trim(restart_path),identity,state,status,configuration_fingerprint)
  if(status/=0)error stop 'restart identity or physical phase/material/transfer/numerical configuration rejected'
  if(state%water%active_nodes/=n)error stop 'restart geometry differs'
 endif
 if(stop_after_seconds>0.and.stop_after_seconds<=state%time_seconds)error stop 'checkpoint bound must follow accepted state'
 if(trim(timestep_mode)=='retained-step')then
  if(.not.b2_whole_forcing_hour(state%time_seconds))error stop 'retained-step requires whole-forcing-hour cold clocks'
  if(stop_after_seconds>0)then
   if(.not.b2_whole_forcing_hour(stop_after_seconds))error stop 'retained-step requires whole-forcing-hour control endpoints'
  endif
 endif
 open(newunit=parameter_unit,file=trim(out)//'/thermal_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(thermal_mode);close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/surface_phase_domain_mode.txt',status='new',action='write')
 if(phase_v5)then
  write(parameter_unit,'(a)')'declared-V5-phase-bounds'
 else
  write(parameter_unit,'(a)')'source-50C'
 endif
 close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/surface_water_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')'PW31-instantaneous-free-liquid-overflow-Point81';close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/capacity_release_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')'B2_HOMOGENEOUS_CAPACITY_RELEASE_V1';close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/saturation_dew_mode.txt',status='new',action='write')
 write(parameter_unit,'(*(g0,:,","))')atmosphere%saturation_model,merge(1,0,atmosphere%air_condensate_export),atmosphere%dew_model
 close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/transfer_model.txt',status='new',action='write')
 if(phase_v2)then
  write(parameter_unit,'(a)')'BONAN_GROUND_BOUNDED_BETA_V2_EXPERIMENTAL'
  write(parameter_unit,'(*(g0,:,","))')atmosphere%transfer_parameters%ground_air_layer_reference_m, &
   atmosphere%transfer_parameters%beta_lower,atmosphere%transfer_parameters%beta_upper
 else
  write(parameter_unit,'(a)')'CORRECTED_U3_REFERENCE_V1'
 endif
 close(parameter_unit)

 winter%identity=identity
 if(restarting)then
  call read_b2_winter_restart(trim(winter_restart),identity,winter,status)
  if(status/=0)error stop 'winter cold restart rejected'
  call read_b2_winter_restart(trim(canopy_restart),identity,canopy_checkpoint,status)
  if(status/=0)error stop 'canopy cold restart rejected'
  if(winter%accepted_steps/=state%accepted_steps.or.canopy_checkpoint%accepted_steps/=state%accepted_steps)error stop 'restart generation mismatch'
  if(winter%time_seconds/=state%time_seconds.or.canopy_checkpoint%time_seconds/=state%time_seconds)error stop 'restart time mismatch'
  if(size(winter%ice_theta)/=n.or.size(canopy_checkpoint%ice_theta)/=n)error stop 'restart winter geometry mismatch'
  if(any(winter%liquid_theta/=canopy_checkpoint%liquid_theta).or.any(winter%ice_theta/=canopy_checkpoint%ice_theta))error stop 'restart paired soil mismatch'
  if(any(abs(winter%liquid_theta+winter%ice_theta-state%water%water_content)>1d-12))error stop 'restart total soil mismatch'
  canopy0=canopy_checkpoint%surface
 else
  heat%water0=state%water%water_content;heat%water1=heat%water0;heat%temperature0=state%soil_temperature_c
  seed_heat=heat;seed_heat%conductance=0;seed_heat%contact=0;seed_heat%heat_into=0
  if(season%extended_soil_phase_domain)then
   call trial_b2_winter_heat(geometry,hp,seed_heat,1d0,identity,seed, &
    soil_phase_domain_c=[season%soil_phase_tmin_c,season%soil_phase_tmax_c])
  else
   call trial_b2_winter_heat(geometry,hp,seed_heat,1d0,identity,seed)
  endif
  if(.not.seed%produced)error stop 'initial native soil phase partition rejected'
  winter%liquid_theta=seed%liquid_theta;winter%ice_theta=seed%ice_theta
  call invert_b2_liquid_content(hp,1d0,winter%liquid_theta,state%water%pressure_head,status)
  if(status/=0)error stop 'initial liquid pressure inversion rejected'
  state%water%ponding_depth=winter%surface%water%liquid/10
  canopy_checkpoint=winter;canopy_checkpoint%surface=canopy0
 endif
 if(canopy0%water%liquid+canopy0%water%ice/=state%canopy_storage_mm)error stop 'canopy initial mass mismatch'
 if(canopy0%water%temperature/=state%canopy_temperature_c)error stop 'canopy initial temperature mismatch'
 call load_daily_weather()
 call vegetation%initialize(trim(vegetation_path),geometry%dz,hp,cof,organic,sand,density, &
  b2_vegetation_calendar_day(first_weather_label),status)
 if(status/=0)error stop 'source native vegetation parameters rejected'
 if(restarting)then
  call restore_b2_kernel_state(state,geometry%dz,heat%material,1_int64,state%time_seconds/86400d0,physical_kernel,status, &
   winter,canopy_checkpoint,season%pool%phase%ice_cp)
  if(status/=0)error stop 'native physical restart rejected'
  call vegetation%read_restart(trim(crop_restart),identity,physical_kernel,status)
 else
  call initialize_b2_kernel_state(state,geometry%dz,heat%material,1_int64,0d0,physical_kernel,status, &
   winter,canopy_checkpoint,season%pool%phase%ice_cp)
 endif
 if(status/=0)then
  write(*,*)'VEGETATION_NATIVE_RESTART_OR_INIT_STATUS',status
  error stop 'native vegetation physical kernel initialization rejected'
 endif
 open(newunit=parameter_unit,file=trim(out)//'/initial_phase_state.csv',status='new',action='write')
 write(parameter_unit,'(a)')'time_seconds,ground_liquid_mm,ground_ice_mm,ground_T_C,ground_snow_ice_mm,canopy_liquid_mm,canopy_ice_mm,canopy_T_C,canopy_snow_ice_mm'
 write(parameter_unit,'(*(g0,:,","))')state%time_seconds,winter%surface%water%liquid,winter%surface%water%ice, &
  winter%surface%water%temperature,winter%surface%snow_ice,canopy_checkpoint%surface%water%liquid, &
  canopy_checkpoint%surface%water%ice,canopy_checkpoint%surface%water%temperature,canopy_checkpoint%surface%snow_ice
 close(parameter_unit)

 prepared_day=0
 open(newunit=crop_log,file=trim(out)//'/crop_daily.csv',status='new',action='write')
 write(crop_log,'(a)')'day_index,crop_state_available,DVS,root_biomass_kg_ha,leaf_biomass_kg_ha,stem_biomass_kg_ha,storage_biomass_kg_ha,PGASS_available,GASS_available,physiology_disabled,native_PGASS_kgCH2O_ha_day,native_GASS_kgCH2O_ha_day,TPOT_cm,TACT_cm,deepest_root_O2_factor_daymean,rootzone_drought_factor_daymean,drought_loss_cm,O2_loss_cm,frost_loss_cm'
 open(newunit=forcing_unit,file=trim(forcing_path),status='old',action='read',iostat=ios)
 if(ios/=0)error stop 'forcing unavailable'
 read(forcing_unit,'(a)')magic
 if(trim(magic)/='SWAP5_B2_VEGETATION_FORCING_V1')error stop 'vegetation forcing schema'
 open(newunit=ledger,file=trim(out)//'/intervals.csv',status='new',action='write')
 write(ledger,'(a)')'timestamp,start_seconds,seconds,rain_mm,snow_mm,wet_vapor_mm,soil_vapor_mm,transpiration_mm,Rn_W_m2,H_W_m2,vapor_air_W_m2,whole_storage_J_m2,whole_external_J_m2,whole_residual_J_m2,water_residual_mm,ground_liquid_mm,ground_ice_mm,ground_T_C,canopy_liquid_mm,canopy_ice_mm,canopy_T_C,runoff_mm,top_flux_cm_day,bottom_flux_cm_day,outer_iterations,retries,ra_s_m,rb_s_m,rf_s_m,Tnode_C,node_q,air_C,phase_temperature_error,gas_external_J_m2,bottom_conduction_J_m2,bottom_liquid_J_m2,rain_enthalpy_J_m2,snow_enthalpy_J_m2,runoff_enthalpy_J_m2,potential_transpiration_mm,LE_W_m2,G_W_m2,Rn_wet_W_m2,Rn_dry_W_m2,Rn_soil_W_m2,H_wet_W_m2,H_dry_W_m2,H_soil_W_m2,LE_wet_signed_W_m2,LE_dry_W_m2,LE_soil_signed_W_m2,canopy_height_m,LAI,cover,BLH_m,wind_m_s,zref_m,dry_leaf_T_C,soil_skin_T_C,mean_wet_fraction,pressure_Pa,air_q_kg_kg,air_density_kg_m3,rain_T_C,canopy_capacity_mm,ground_snow_ice_mm,canopy_snow_ice_mm,ground_SWE_mm,ground_thermal_resistance_m2_K_W,canopy_mean_wet_fraction,surface_solver_attempt,RSL_beta_unbounded,RSL_beta,RSL_ustar_m_s,RSL_invL_m1,RSL_Sc,RSL_z1_m,RSL_Uz1_m_s,RSL_ground_log_s_m,RSL_ground_canopy_s_m,RSL_beta_bounded,RSL_sparse_beta_extension,RSL_outside_hf_range,RSL_extended_stable,RSL_bonan_ground_active,RSL_reference_within_BLH,RSL_stability_residual_m1,reference_vapor_mm,condensate_air_mm,condensate_air_W_m2,condensate_air_liquid_mm,condensate_air_ice_mm,condensate_air_specific_J_kg,dry_condensation_mm,dry_condensate_liquid_mm,dry_condensate_ice_mm,dry_condensate_specific_J_kg,canopy_evaporation_mm,canopy_condensation_mm,canopy_capacity_release_mm,canopy_capacity_release_liquid_mm,canopy_capacity_release_ice_mm,canopy_capacity_release_snow_ice_mm,canopy_capacity_release_T_C,canopy_capacity_release_J_m2,joint_surface_attempts,joint_surface_proposals,joint_surface_native_evaluations,joint_surface_isolation_checks,joint_surface_last_reason,canopy_exchange_certificate_used,joint_surface_pool_checks,joint_surface_dry_onset_proposals,zero_end_phase_throughflow_evaluations,zero_end_phase_throughflow_used,zero_end_phase_throughflow_ice_mm,zero_end_phase_throughflow_heat_j_m2'
 open(newunit=profiles,file=trim(out)//'/profiles.csv',status='new',action='write')
 write(profiles,'(a)')'time_seconds,node,H_liquid_cm,theta_total,theta_liquid,theta_ice,T_C,root_sink_cm_day'
 call write_profile(.true.)
 open(newunit=parameter_unit,file=trim(out)//'/parameters.csv',status='new',action='write')
 write(parameter_unit,'(a)')'node,dz_cm,theta_sat,solid_cp_J_cm3_K,liquid_cp_J_cm3_K,gas_cp_J_cm3_K,ice_cp_J_cm3_K,ice_lambda_W_m_K,ice_pore_shape'
 do i=1,n
  write(parameter_unit,'(*(g0,:,","))')i,geometry%dz(i),sat(i),heat%material(i)%solid_heat_capacity_j_cm3_k,cw,cg,season%pool%phase%ice_cp/1000,season%pool%ice_k,season%ice_pore_shape
 enddo
 close(parameter_unit);expected_start=-1
 do record=1,nforcing
  read(forcing_unit,*,iostat=ios)label,start_s,duration_s,air,q,pressure,sw,lw,rain,wind,zref,blh,rain_t,snow,snow_t
  if(ios/=0)error stop 'seasonal forcing row'
  if(.not.all(ieee_is_finite([start_s,duration_s,air,q,pressure,sw,lw,rain,wind,zref,blh,rain_t,snow,snow_t])))error stop 'nonfinite forcing'
  if(duration_s<=0.or.start_s<0.or.rain<0.or.snow<0.or.wind<=0)error stop 'seasonal forcing domain'
  ! Native accepted vegetation supplies height, LAI and cover below.
  if(expected_start>=0)then
   if(abs(start_s-expected_start)>1d-6)error stop 'seasonal forcing gap'
  endif
  if(trim(timestep_mode)=='retained-step')then
   if(.not.b2_whole_forcing_hour(start_s).or.duration_s/=3600d0)error stop 'retained-step requires original whole3600s forcing rows'
  endif
  expected_start=start_s+duration_s;end_s=expected_start
  if(end_s<=state%time_seconds+1d-7)cycle
  if(state%time_seconds<start_s-1d-7.or.state%time_seconds>=end_s)error stop 'restart forcing alignment'
  if(trim(timestep_mode)=='retained-step')then
   call begin_b2_forcing_hour(step_controller,start_s,duration_s,maxstep,status)
   if(status/=0)error stop 'retained-step forcing controller rejected source row'
  endif
  day_index=int(floor(state%time_seconds/86400d0))+1
  if(day_index/=prepared_day)then
   if(day_index>weather_count)error stop 'missing authentic crop daily weather'
   crop_weather(day_index)%grass_soil_temperature_c=state%soil_temperature_c(1)
   call vegetation%prepare_day(physical_kernel,crop_weather(day_index),atmosphere,status)
   if(status/=0)error stop 'native source crop day preparation rejected'
   if(allocated(atmosphere%root_configuration)) &
    atmosphere%root_configuration%precise_micro_pressure_search=trim(micro_pressure_mode)=='precise'
   call emit_completed_crop_day()
   prepared_day=day_index
  endif
  height=atmosphere%transfer_parameters%height_m;lai=atmosphere%lai;cover=atmosphere%cover
  if(zref<height)error stop 'actual meteorological reference below native canopy'
  atmosphere%air_c=air;atmosphere%air_q=q;atmosphere%pressure_pa=pressure
  atmosphere%air_density=pressure/(287.05d0*(air+273.15d0)*(1+.609133d0*q))
  atmosphere%sw_down=sw;atmosphere%lw_down=lw;atmosphere%cover=cover;atmosphere%lai=lai
  ! The selected original crop packet owns interception capacity.
  atmosphere%rain_temperature_c=rain_t
  atmosphere%dynamic_transfer=.true.
  atmosphere%transfer_parameters%canopy_active=lai>0
  atmosphere%transfer_parameters%height_m=height;atmosphere%transfer_parameters%reference_height_m=zref
  atmosphere%transfer_parameters%source_height_m=(2d0/3+.123d0)*height
  atmosphere%transfer_parameters%wind_m_s=wind;atmosphere%transfer_parameters%lai=lai
  atmosphere%transfer_parameters%leaf_width_m=width;atmosphere%transfer_parameters%blh_m=blh
  ! Stomatal conductance comes from the source-native crop day view.
  do while(state%time_seconds<end_s-1d-7)
   call vegetation%bind_interval_root_history(atmosphere,status)
   if(status/=0)error stop 'native accepted root history binding rejected'
   if(trim(timestep_mode)=='retained-step')then
    call propose_b2_forcing_step(step_controller,end_s-state%time_seconds,seconds,status)
    if(status/=0)error stop 'retained-step proposal rejected'
   else
    seconds=min(maxstep,end_s-state%time_seconds)
   endif
   if(stop_after_seconds>0)seconds=min(seconds,stop_after_seconds-state%time_seconds)
   retries=0
   do
    before=b2_state_fingerprint(state);winter_before=b2_winter_fingerprint(winter);canopy_before=b2_winter_fingerprint(canopy_checkpoint)
    old_time=state%time_seconds;request%base_state=state%water;request%step_duration=seconds/86400
    call bind_b110_default_mvg_provider(hyd,hp,request%step_duration)
    heat%water0=state%water%water_content;heat%water1=heat%water0;heat%temperature0=state%soil_temperature_c
    if(trim(thermal_mode)=='phase')then
     call evaluate_soil_phase_material(thermal,heat%water0,winter%ice_theta,season%pool%ice_k,season%ice_pore_shape, &
      season%pool%phase%ice_cp,capacity_heat,conductivity,status)
    else
     call evaluate_soil_temperature_material(thermal,heat%water0,capacity_heat,conductivity,status)
    endif
    if(status/=0)error stop 'native thermal material'
    do i=1,n-1
     heat%conductance(i)=2/(geometry%dz(i)/conductivity(i)+geometry%dz(i+1)/conductivity(i+1))*seconds/86400
    enddo
    heat%contact(1)=2*conductivity(1)/geometry%dz(1)*seconds/86400;heat%contact(2)=0
    atmosphere%seconds=seconds;atmosphere%rain_mm=rain*seconds/duration_s;step_snow=snow*seconds/duration_s
    atmosphere%storage_mm=state%canopy_storage_mm;atmosphere%canopy_water_temperature0_c=state%canopy_temperature_c
    atmosphere%boesten_state=state%boesten
    if(trim(thermal_mode)=='phase')then
     if(trim(diagnostics_mode)=='full-trace')then
      call trial_b2_seasonal_interval(solver,workspace,request,atmosphere,heat,capacity,hp,season,winter,canopy0,step_snow,snow_t,result,6,thermal)
     else
      call trial_b2_seasonal_interval(solver,workspace,request,atmosphere,heat,capacity,hp,season,winter,canopy0,step_snow,snow_t,result,thermal_material=thermal)
     endif
    else
     if(trim(diagnostics_mode)=='full-trace')then
      call trial_b2_seasonal_interval(solver,workspace,request,atmosphere,heat,capacity,hp,season,winter,canopy0,step_snow,snow_t,result,6)
     else
      call trial_b2_seasonal_interval(solver,workspace,request,atmosphere,heat,capacity,hp,season,winter,canopy0,step_snow,snow_t,result)
     endif
    endif
    if(b2_state_fingerprint(state)/=before.or.b2_winter_fingerprint(winter)/=winter_before.or.b2_winter_fingerprint(canopy_checkpoint)/=canopy_before)error stop 'trial mutated accepted state'
    if(result%produced)exit
    retries=retries+1
    if(seconds/2<5)then
     write(*,*)'INCOMPLETE',label,state%time_seconds,result%status,seconds
     write(*,*)'INCOMPLETE_SURFACE_NUMERICS',result%surface%solver_reason,result%surface%solver_iterations
     write(*,*)'INCOMPLETE_SURFACE_ONE_SIDED_COLUMNS',result%surface%solver_one_sided_columns
     write(*,*)'INCOMPLETE_SURFACE_LAST_X',result%surface%solver_last_x
     write(*,*)'INCOMPLETE_SURFACE_LAST_RESIDUAL',result%surface%solver_last_residual
     write(*,*)'INCOMPLETE_SURFACE_LAST_STEP',result%surface%solver_last_step
     write(*,*)'INCOMPLETE_SURFACE_LAST_CANDIDATE',result%surface%solver_last_candidate
     write(*,*)'INCOMPLETE_JOINT_SURFACE_NATIVE_REJECTIONS',result%joint_surface_native_rejections
     write(*,*)'INCOMPLETE_JOINT_SURFACE_SHARED_REASON7_REJECTIONS',result%joint_surface_shared_reason7_rejections
     write(*,*)'INCOMPLETE_JOINT_SURFACE_BRANCH_REJECTIONS',result%joint_surface_branch_rejections
     write(*,*)'INCOMPLETE_JOINT_SURFACE_MERIT_REJECTIONS',result%joint_surface_merit_rejections
     write(*,*)'INCOMPLETE_JOINT_SURFACE_BASELINE_REJECTIONS',result%joint_surface_baseline_rejections
     write(*,*)'INCOMPLETE_JOINT_SURFACE_PROBE_LIMIT_HITS',result%joint_surface_probe_limit_hits
     write(*,*)'INCOMPLETE_JOINT_SURFACE_POOL_CHECKS',result%joint_surface_pool_checks
     write(*,*)'INCOMPLETE_JOINT_SURFACE_DRY_ONSET_PROPOSALS',result%joint_surface_dry_onset_proposals
     write(*,*)'INCOMPLETE_ZERO_END_PHASE_THROUGHFLOW_EVALUATIONS',result%zero_end_phase_throughflow_evaluations
     write(*,*)'INCOMPLETE_ZERO_END_PHASE_THROUGHFLOW_USED',merge(1,0,result%zero_end_phase_throughflow_used)
     write(*,*)'INCOMPLETE_ZERO_END_PHASE_THROUGHFLOW_ICE_MM',result%zero_end_phase_throughflow_ice_mm
     write(*,*)'INCOMPLETE_ZERO_END_PHASE_THROUGHFLOW_HEAT_J_M2',result%zero_end_phase_throughflow_heat_j_m2
     write(*,*)'INCOMPLETE_JOINT_SURFACE_LAST_FAILED_NATIVE_STATUS',result%joint_surface_last_failed_native_status
     write(*,*)'INCOMPLETE_JOINT_SURFACE_LAST_FAILED_SHARED_REASON',result%joint_surface_last_failed_shared_reason
     write(*,*)'INCOMPLETE_JOINT_SURFACE_LAST_BRANCH_REASON',result%joint_surface_last_branch_reason
     call checkpoint('last_accepted');error stop 'seasonal bounded retry exhausted'
    endif
    seconds=seconds/2
   enddo
   call stage_b2_interval_candidate(state,result%accepted_water,result%heat%temperature_c, &
    result%canopy%phase%candidate%water%liquid+result%canopy%phase%candidate%water%ice, &
    result%canopy%phase%candidate%water%temperature,result%surface%boesten_candidate,seconds,result%produced,candidate,status)
   if(status/=0)error stop 'shared seasonal stage'
   stageheat%produced=.true.;stageheat%liquid_theta=result%heat%liquid_theta;stageheat%ice_theta=result%heat%ice_theta
   call stage_b2_winter_candidate(canopy_checkpoint,stageheat,result%canopy%phase,seconds,next_canopy,status)
   if(status/=0)error stop 'canopy seasonal stage'
   ! All three candidates validated before any accepted component is changed.
   call commit_b2_seasonal_kernel_candidate(physical_kernel,candidate,next_canopy,result,atmosphere,step_snow,physical_before,status,numerical_mode)
   if(status/=0)error stop 'native kernel refused seasonal candidate'
   call vegetation%admit_interval(physical_before,physical_kernel,result%surface,seconds,status)
   if(status/=0)error stop 'native crop refused actual accepted physical interval'
   call snapshot_b2_kernel_state(physical_kernel,state,ok)
   if(.not.ok)error stop 'native accepted physical snapshot unavailable'
   winter=result%winter_candidate;canopy_checkpoint=next_canopy
   canopy0=canopy_checkpoint%surface
   if(trim(timestep_mode)=='retained-step')then
    call record_b2_accepted_forcing_step(step_controller,seconds,retries>0,status)
    if(status/=0)error stop 'retained-step accepted-duration contract rejected'
   endif
   actual_g_w_m2=result%surface%g
   if(.not.result%warm_dispatched)actual_g_w_m2=result%heat%g_down_j_m2/seconds
   write(ledger,'(*(g0,:,","))')trim(label),old_time,seconds,atmosphere%rain_mm,step_snow, &
    result%surface%interception_mm-result%surface%dew_mm,result%surface%soil_mm,result%surface%transpiration_mm, &
    result%surface%rn,result%surface%h,result%surface%vapor_air_w_m2,result%whole_storage_change_j_m2, &
    result%whole_external_j_m2,result%whole_enthalpy_residual_j_m2,result%water_residual_mm, &
    winter%surface%water%liquid,winter%surface%water%ice,winter%surface%water%temperature, &
    canopy0%water%liquid,canopy0%water%ice,canopy0%water%temperature,result%ground%runoff, &
    result%water%top_flux,result%water%bottom_flux,result%iterations,retries, &
    result%surface%transfer%ra,result%surface%transfer%rb,result%surface%transfer%rf, &
    result%surface%temperature(4),result%surface%node_q,air,result%phase_temperature_error, &
    result%gas_external_j_m2,result%bottom_conduction_j_m2,result%bottom_liquid_j_m2, &
    result%rain_enthalpy_j_m2,result%snow_enthalpy_j_m2,result%runoff_enthalpy_j_m2, &
    result%surface%potential_transpiration_mm,result%surface%le,actual_g_w_m2,result%surface%component_rn_w_m2, &
    result%surface%component_h_w_m2,result%surface%component_le_w_m2,height,lai,cover,blh,wind,zref, &
    result%surface%temperature(2),result%surface%temperature(3),result%surface%mean_wet_fraction, &
    pressure,q,atmosphere%air_density,rain_t,atmosphere%canopy_capacity_mm, &
    winter%surface%snow_ice,canopy0%snow_ice,result%ground%swe, &
    result%ground%resistance_m2_k_w,result%surface%mean_wet_fraction,result%surface%solver_attempt, &
    result%surface%transfer%beta_unbounded,result%surface%transfer%beta,result%surface%transfer%ustar, &
    result%surface%transfer%inv_obukhov_m,result%surface%transfer%schmidt,result%surface%transfer%ground_layer_height_m, &
    result%surface%transfer%ground_layer_wind_m_s,result%surface%transfer%ground_log_resistance, &
    result%surface%transfer%ground_canopy_resistance,merge(1,0,result%surface%transfer%beta_was_bounded), &
    merge(1,0,result%surface%transfer%sparse_beta_extension),merge(1,0,result%surface%transfer%outside_hf_range), &
    merge(1,0,result%surface%transfer%extended_stable),merge(1,0,result%surface%transfer%bonan_ground_layer_active), &
    merge(1,0,result%surface%transfer%reference_within_blh),result%surface%transfer%stability_residual &
    ,result%surface%reference_vapor_mm,result%surface%condensate_air_mm,result%surface%condensate_air_w_m2, &
    result%surface%condensate_air_liquid_mm,result%surface%condensate_air_ice_mm,result%surface%condensate_air_specific_j_kg, &
    result%surface%dry_condensation_mm,result%surface%dry_condensate_liquid_mm,result%surface%dry_condensate_ice_mm, &
    result%surface%dry_condensate_specific_j_kg,result%surface%interception_mm,result%surface%dew_mm, &
    result%capacity_release%liquid_mm+result%capacity_release%ice_mm,result%capacity_release%liquid_mm, &
    result%capacity_release%ice_mm,result%capacity_release%snow_ice_mm,result%capacity_release%temperature_c, &
    result%capacity_release%enthalpy_out_j_m2, &
    result%joint_surface_attempts,result%joint_surface_proposals, &
    result%joint_surface_native_evaluations,result%joint_surface_isolation_checks, &
    result%joint_surface_last_reason,merge(1,0,result%canopy_exchange_certificate_used),result%joint_surface_pool_checks,result%joint_surface_dry_onset_proposals, &
    result%zero_end_phase_throughflow_evaluations,merge(1,0,result%zero_end_phase_throughflow_used), &
    result%zero_end_phase_throughflow_ice_mm,result%zero_end_phase_throughflow_heat_j_m2
   call write_profile(.false.)
   if(abs(state%time_seconds/86400d0-real(nint(state%time_seconds/86400d0),real64))<1d-10)then
    call vegetation%finish_active_day(status,physical_kernel)
    if(status/=0)error stop 'native accepted crop daily transaction rejected'
    call emit_completed_crop_day()
    flush(crop_log)
   endif
   if(stop_after_seconds>0.and.state%time_seconds>=stop_after_seconds-1d-7)then
    controlled_stop=.true.;exit
   endif
  enddo
  if(controlled_stop)exit
 enddo
 if(.not.controlled_stop)then
 read(forcing_unit,*,iostat=ios)arg
 if(ios/=iostat_end)error stop 'unexpected seasonal forcing rows'
 endif
 close(forcing_unit);close(ledger);close(profiles);close(crop_log)
 call checkpoint('final')
 open(newunit=statunit,file=trim(out)//'/run_status.txt',status='replace',action='write')
 if(controlled_stop)then
  write(statunit,'(a)')'CHECKPOINTED_PREFIX_EXPERIMENTAL_NOT_QUALIFIED'
 else
  write(statunit,'(a)')'COMPLETE_EXPERIMENTAL_NOT_QUALIFIED'
 endif
 close(statunit)
 if(controlled_stop)then
  write(*,*)'CHECKPOINTED_PREFIX_EXPERIMENTAL_NOT_QUALIFIED',state%accepted_steps,state%time_seconds
 else
  write(*,*)'COMPLETE_SEASONAL_EXPERIMENTAL_NOT_QUALIFIED',state%accepted_steps,state%time_seconds
 endif
contains
 subroutine emit_completed_crop_day()
  call vegetation%snapshot_daily_completion(crop_snapshot,daily_rates,daily_stats,completed_crop_day,crop_available)
  if(.not.crop_available.or.completed_crop_day<=last_logged_day)return
  call crop_snapshot%snapshot_owner(crop_owner,crop_available)
  if(.not.crop_available)error stop 'native completed crop receipt unavailable'
  pgass_text='';gass_text=''
  if(daily_rates%prepared_pgass_available)write(pgass_text,'(es24.16)')daily_rates%prepared_pgass_kg_ch2o_ha_day
  if(daily_rates%actual_gass_available)write(gass_text,'(es24.16)')daily_rates%actual_gass_kg_ch2o_ha_day
  if(allocated(crop_owner%biomass))then
  write(crop_log,'(*(g0,:,","))')nint(completed_crop_day),1,crop_owner%current_development_stage(),crop_owner%biomass%root_biomass, &
   crop_owner%biomass%living_leaf_biomass(),crop_owner%biomass%stem_biomass,crop_owner%biomass%storage_biomass, &
   merge(1,0,daily_rates%prepared_pgass_available),merge(1,0,daily_rates%actual_gass_available), &
   merge(1,0,daily_rates%physiology_disabled),trim(pgass_text),trim(gass_text),daily_stats
  else
   ! An accepted annual germination owner has a native DVS/lifecycle but no
   ! biomass until emergence. Keep missing biomass explicit in this output
   ! receipt; constructing TDWI here would incorrectly alter the crop state.
   if(crop_owner%crop_emerged)error stop 'native emerged crop biomass unavailable'
   write(crop_log,'(*(g0,:,","))')nint(completed_crop_day),0,crop_owner%current_development_stage(),'','','','', &
    merge(1,0,daily_rates%prepared_pgass_available),merge(1,0,daily_rates%actual_gass_available), &
    merge(1,0,daily_rates%physiology_disabled),trim(pgass_text),trim(gass_text),daily_stats
  endif
  last_logged_day=completed_crop_day;flush(crop_log)
 end subroutine
 subroutine load_daily_weather()
  integer::u,io,count,k,doy,ordinal,epoch
  real(real64)::lat,tmin,tavg,tday,rad
  character(128)::head,date
  open(newunit=u,file=trim(weather_path),status='old',action='read',iostat=io)
  if(io/=0)error stop 'authentic daily weather unavailable'
  read(u,'(a)',iostat=io)head
  if(io/=0.or.trim(head)/='B2_CROP_DAILY_WEATHER_V1')error stop 'crop daily weather schema'
  read(u,*,iostat=io)count
  if(io/=0.or.count<1.or.count>10000)error stop 'crop daily weather count'
  allocate(crop_weather(count));weather_count=count
  do k=1,count
   read(u,*,iostat=io)date,doy,lat,tmin,tavg,tday,rad
   if(io/=0)error stop 'crop daily weather row'
   ordinal=b2_vegetation_calendar_day(date)
   if(k==1)then
    epoch=ordinal;first_weather_label=date
   endif
   if(ordinal/=epoch+k-1.or.ordinal<1)error stop 'crop weather calendar gap'
   call prepare_b2_crop_day_weather(doy,lat,tmin,tavg,tday,rad,state%soil_temperature_c(1),1d0,1d0,crop_weather(k),status)
   if(status/=0)error stop 'native crop weather construction rejected'
  enddo
  read(u,'(a)',iostat=io)head
  if(io/=iostat_end)error stop 'unexpected crop daily weather rows'
  close(u)
 end subroutine
 subroutine checkpoint(stem)
  character(*),intent(in)::stem
  call write_b2_restart(trim(out)//'/'//stem//'.b2state',state,status)
  if(status/=0)error stop 'shared seasonal restart write'
  call write_b2_winter_restart(trim(out)//'/'//stem//'.winter',winter,status)
  if(status/=0)error stop 'winter seasonal restart write'
  call write_b2_winter_restart(trim(out)//'/'//stem//'.canopy',canopy_checkpoint,status)
  if(status/=0)error stop 'canopy seasonal restart write'
  call vegetation%write_restart(trim(out)//'/'//stem//'.crop',identity,physical_kernel,status)
  if(status/=0)error stop 'native vegetation composite restart write'
 end subroutine
 subroutine write_profile(initial)
  logical,intent(in)::initial
  real(real64)::actual_root
  integer::node
  do node=1,n
   actual_root=0
   if(.not.initial)actual_root=result%surface%root_sink_cm_day(node)
   write(profiles,'(*(g0,:,","))')state%time_seconds,node,state%water%pressure_head(node),state%water%water_content(node), &
    winter%liquid_theta(node),winter%ice_theta(node),state%soil_temperature_c(node),actual_root
  enddo
 end subroutine
end program
