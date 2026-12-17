! Native experimental chronological B2 application. No public run_water dispatch.
program b2_seasonal_native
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
 implicit none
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
 character(2048)::phase_path,winter_restart,canopy_restart
 real(real64),allocatable,target::drain(:,:),zero(:)
 real(real64),allocatable::cof(:,:),sand(:),silt(:),clay(:),organic(:),sat(:),h0(:),t0(:),theta0(:)
 real(real64),allocatable::kk(:),cc(:),dk(:),capacity_heat(:),conductivity(:),xb(:),yb(:),zbottom(:)
 real(real64)::rootdepth,cofred,cap_lai,rsc,width,attenuation,d,z0m,z0h,fm,fh,uh,kh
 real(real64)::start_s,duration_s,air,q,pressure,sw,lw,rain,wind,zref,height,lai,cover,blh,rain_t
 real(real64)::maxstep,seconds,end_s,expected_start,delta,s0,tc0,spev,saev,solid,old_time
 real(real64)::component_le(3),root_gas_j_m2
 real(real64)::checkpoint_stop=-1
 real(real64),parameter::cg=.001212d0,cw=4.18d0
 integer::n,nforcing,nknots,unit,forcing_unit,ledger,profiles,status,ios,i,j,record,retries,statunit,parameter_unit,metrics
 integer(int64)::before
 integer::fog_flag
 logical::ok,restarting,phase_v2,phase_v3,phase_v4
 character(2048)::case_path,forcing_path,out,restart_path,arg
 character(32)::capacity_mode,transfer_mode,numerical_mode
 character(32)::prepared_mode
 character(160)::configuration_words
 integer(int64)::configuration_fingerprint
 real(real64)::actual_ra,actual_rb,actual_rf
 character(128)::magic,label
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
 call get_command_argument(7,transfer_mode)
 if(len_trim(transfer_mode)==0)transfer_mode='rsl'
 if(trim(transfer_mode)/='rsl')error stop 'seasonal route requires native rsl transfer'
 call get_command_argument(11,numerical_mode)
 if(len_trim(numerical_mode)==0)numerical_mode='strict'
 if(trim(numerical_mode)/='strict'.and.trim(numerical_mode)/='budget')error stop 'seasonal numerical profile must be strict or budget'
 call bind_b2_seasonal_numerics(trim(numerical_mode),season%numerical,status)
 if(status/=0)error stop 'seasonal numerical profile rejected'
 call get_command_argument(12,prepared_mode)
 if(len_trim(prepared_mode)==0)prepared_mode='prepared'
 if(trim(prepared_mode)/='prepared'.and.trim(prepared_mode)/='unprepared')error stop 'PG62 preparation must be prepared or unprepared'
 season%numerical%prepared_heat=trim(prepared_mode)=='prepared'
 call get_command_argument(13,arg)
 if(len_trim(arg)>0.and.trim(arg)/='-')then
  read(arg,*,iostat=ios)checkpoint_stop
  if(ios/=0)error stop 'invalid checkpoint stop time'
  if(.not.ieee_is_finite(checkpoint_stop).or.checkpoint_stop<=0)error stop 'checkpoint stop time must be positive finite'
 endif
 configuration_fingerprint=0
 if(trim(capacity_mode)/='arithmetic'.or.trim(transfer_mode)/='neutral')then
  configuration_words='B2-PHYSICAL-ROUTES-V2:'//trim(capacity_mode)//':'//trim(transfer_mode)
  configuration_fingerprint=b2_crc64(transfer(configuration_words,[0_int8],len(configuration_words)))
 configuration_words='B2_INSTANTANEOUS_POOL_OVERFLOW_V1'
 configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer(configuration_words,[0_int8],len(configuration_words))))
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
 open(newunit=unit,file=trim(case_path),status='old',action='read',iostat=ios)
 if(ios/=0)error stop 'cannot read case'
 read(unit,'(a)',iostat=ios)magic
 if(ios/=0.or.trim(magic)/='SWAP5_B2_CALORIC_CASE_V1')error stop 'case schema'
 read(unit,*,iostat=ios)identity
 if(ios/=0)error stop 'case identity'
 read(unit,*,iostat=ios)n,nforcing,nknots
 if(ios/=0.or.n<2.or.n>256.or.nforcing<1.or.nforcing>1000000.or.nknots<2.or.nknots>10000)error stop 'case dimensions'
 read(unit,*,iostat=ios)s0,tc0,spev,saev
 if(ios/=0)error stop 'case initial storage'
 read(unit,*,iostat=ios)rootdepth,cofred,cap_lai,rsc,width,attenuation
 if(ios/=0)error stop 'case canopy parameters'
 if(min(rootdepth,cofred,cap_lai,rsc,width,attenuation)<=0)error stop 'positive physical parameters required'
 atmosphere%root_parameters%active_nodes=n
 read(unit,*,iostat=ios)atmosphere%root_parameters%hlim3h,atmosphere%root_parameters%hlim3l, &
 atmosphere%root_parameters%hlim4,atmosphere%root_parameters%adcrh,atmosphere%root_parameters%adcrl
 if(ios/=0)error stop 'case Feddes'
 allocate(xb(nknots),yb(nknots))
 do i=1,nknots
  read(unit,*,iostat=ios)xb(i),yb(i)
  if(ios/=0)error stop 'case root knots'
 enddo
 call construct_wofost_rate_table(xb,yb,roots,status)
 if(status/=0)error stop 'native root table rejected'
 geometry%active_nodes=n;geometry%parameter_set_id=1
 allocate(geometry%z(n),geometry%dz(n),geometry%node_distance(n),zbottom(n),cof(24,n), &
 sand(n),silt(n),clay(n),organic(n),sat(n),h0(n),t0(n),theta0(n),kk(n),cc(n),dk(n),capacity_heat(n),conductivity(n))
 cof=0
 do i=1,n
  read(unit,*,iostat=ios)geometry%dz(i),h0(i),t0(i),sand(i),silt(i),clay(i),organic(i), &
   cof(1,i),cof(2,i),cof(4,i),cof(6,i),cof(5,i),cof(3,i)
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
 call materialize_static_root_profile(roots,zbottom,rootdepth,rootdepth,atmosphere%root_request%rooted_nodes, &
 atmosphere%root_request%cumulative_root_fraction,status)
 if(status/=0)error stop 'native root profile rejected'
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
 state%configuration_fingerprint=configuration_fingerprint
 if(.not.validate_b2_interval_state(state))error stop 'initial accepted state invalid'
 atmosphere%experimental_enabled=.true.;atmosphere%caloric_mode=.true.;atmosphere%caloric_inputs_available=.true.
 atmosphere%boesten_parameters%cofred=cofred
 call get_command_argument(8,phase_path);call get_command_argument(9,winter_restart);call get_command_argument(10,canopy_restart)
 open(newunit=unit,file=trim(phase_path),status='old',action='read',iostat=ios)
 if(ios/=0)error stop 'seasonal phase packet unavailable'
 read(unit,'(a)')magic
 phase_v4=trim(magic)=='SWAP5_B2_SEASONAL_PHASE_V4'
 phase_v3=trim(magic)=='SWAP5_B2_SEASONAL_PHASE_V3'.or.phase_v4
 phase_v2=trim(magic)=='SWAP5_B2_SEASONAL_PHASE_V2'.or.phase_v3
 if(.not.phase_v2.and.trim(magic)/='SWAP5_B2_SEASONAL_PHASE_V1')error stop 'seasonal phase schema'
 read(unit,'(a)')arg
 if(trim(arg)/=identity)error stop 'phase packet identity mismatch'
 read(unit,*)winter%surface%water%liquid,winter%surface%water%ice,winter%surface%water%temperature,winter%surface%snow_ice
 read(unit,*)canopy0%water%liquid,canopy0%water%ice,canopy0%water%temperature
 canopy0%snow_ice=canopy0%water%ice
 read(unit,*)season%pool%phase%ice_cp,season%pool%phase%tmin,season%pool%phase%tmax,season%pool%retention,season%pool%pond_capacity
 read(unit,*)season%pool%snow_density,season%pool%ice_density,season%pool%water_density,season%pool%snow_k,season%pool%ice_k,season%pool%water_k
 read(unit,*)season%ice_impedance,season%snow_albedo,season%pond_albedo,season%emissivity
 if(phase_v2)then
  atmosphere%transfer_parameters%bonan_ground_and_beta=.true.
  read(unit,*,iostat=ios)atmosphere%transfer_parameters%ground_air_layer_reference_m, &
   atmosphere%transfer_parameters%beta_lower,atmosphere%transfer_parameters%beta_upper
  if(ios/=0)error stop 'PhaseV2 ground/beta parameters missing'
  if(.not.all(ieee_is_finite([atmosphere%transfer_parameters%ground_air_layer_reference_m, &
   atmosphere%transfer_parameters%beta_lower,atmosphere%transfer_parameters%beta_upper])))error stop 'nonfinite PhaseV2 ground/beta parameters'
 endif
 if(phase_v3)then
  season%extended_soil_phase_domain=.true.
  read(unit,*,iostat=ios)season%soil_phase_tmin_c,season%soil_phase_tmax_c
  if(ios/=0)error stop 'PhaseV3 soil temperature domain missing'
  if(.not.all(ieee_is_finite([season%soil_phase_tmin_c,season%soil_phase_tmax_c])))error stop 'nonfinite PhaseV3 soil domain'
  if(season%soil_phase_tmin_c< -50.or.season%soil_phase_tmin_c>=0.or. &
   season%soil_phase_tmax_c<=0.or.season%soil_phase_tmax_c>65)error stop 'PhaseV3 soil domain outside native research bounds'
 endif
 if(phase_v4)then
  read(unit,*,iostat=ios)atmosphere%saturation_model,fog_flag,atmosphere%dew_model
  if(ios/=0)error stop 'PhaseV4 saturation/fog/dew modes missing'
  if(atmosphere%saturation_model<0.or.atmosphere%saturation_model>2.or. &
   fog_flag<0.or.fog_flag>1.or.atmosphere%dew_model<0.or.atmosphere%dew_model>1)error stop 'PhaseV4 modes invalid'
  atmosphere%air_condensate_export=fog_flag==1
  if(atmosphere%air_condensate_export.and.atmosphere%saturation_model/=2)error stop 'PhaseV4 fog requires equilibrium saturation'
 endif
 read(unit,*,iostat=ios)arg
 if(ios/=iostat_end)error stop 'extra seasonal phase words'
 close(unit);season%pool%phase%available=.true.;season%pool%phase%owner='EXPLICIT_SEASONAL_CASE_PACKET'
 ! This physical route differs from the earlier total-water warm-conductivity
 ! prototype. Bind all explicit phase properties and numerical mode to restart.
 ! V2 binds dimensionally corrected inverse-Obukhov u_star**3 transport.
 configuration_words='B2-SEASONAL-PHASE-K-V2:'//trim(numerical_mode)//':'//trim(capacity_mode)//':'//trim(transfer_mode)
 configuration_fingerprint=b2_crc64(transfer(configuration_words,[0_int8],len(configuration_words)))
 configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer([season%pool%phase%ice_cp, &
  season%pool%phase%tmin,season%pool%phase%tmax,season%pool%retention,season%pool%pond_capacity, &
  season%pool%snow_density,season%pool%ice_density,season%pool%water_density,season%pool%snow_k, &
  season%pool%ice_k,season%pool%water_k,season%ice_impedance,season%snow_albedo,season%pond_albedo, &
  season%emissivity,season%ice_pore_shape],[0_int8])))
 if(phase_v2)then
  configuration_words='B2_BONAN_GROUND_BETA_V1'
  configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer(configuration_words,[0_int8],len(configuration_words))))
  configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer([ &
   atmosphere%transfer_parameters%ground_air_layer_reference_m,atmosphere%transfer_parameters%beta_lower, &
   atmosphere%transfer_parameters%beta_upper],[0_int8])))
 endif
 if(phase_v3)then
  configuration_words='B2_SOIL_PHASE_DOMAIN_V1'
  configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer(configuration_words,[0_int8],len(configuration_words))))
  configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64([1_int8, &
   transfer([season%soil_phase_tmin_c,season%soil_phase_tmax_c],[0_int8])]))
 endif
 if(phase_v4)then
  configuration_words='B2_SATURATION_FOG_CONTINUOUS_DEW_V1'
  configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer(configuration_words,[0_int8],len(configuration_words))))
  configuration_fingerprint=ieor(configuration_fingerprint,b2_crc64(transfer([atmosphere%saturation_model, &
   merge(1,0,atmosphere%air_condensate_export),atmosphere%dew_model],[0_int8])))
 endif
 open(newunit=parameter_unit,file=trim(out)//'/transfer_model.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(magic)
 if(phase_v2)write(parameter_unit,*)atmosphere%transfer_parameters%ground_air_layer_reference_m, &
  atmosphere%transfer_parameters%beta_lower,atmosphere%transfer_parameters%beta_upper
 if(phase_v3)write(parameter_unit,*)season%soil_phase_tmin_c,season%soil_phase_tmax_c
 if(phase_v4)write(parameter_unit,*)atmosphere%saturation_model,merge(1,0,atmosphere%air_condensate_export),atmosphere%dew_model
 close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/surface_water_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')'PW31-instantaneous-free-liquid-overflow-Point81'
 close(parameter_unit)
 state%configuration_fingerprint=configuration_fingerprint
 if(restarting)then
  call read_b2_restart(trim(restart_path),identity,state,status,configuration_fingerprint)
  if(status/=0)error stop 'restart identity or phase/material/numerical configuration rejected'
  if(state%water%active_nodes/=n)error stop 'restart geometry differs'
 endif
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
 call evaluate_soil_phase_material(thermal,state%water%water_content,winter%ice_theta,season%pool%ice_k, &
  season%ice_pore_shape,season%pool%phase%ice_cp,capacity_heat,conductivity,status)
 if(status/=0)error stop 'initial native phase material rejected'
 open(newunit=parameter_unit,file=trim(out)//'/initial_phase_state.csv',status='new',action='write')
 write(parameter_unit,'(a)')'time_seconds,ground_liquid_mm,ground_ice_mm,ground_T_C,ground_snow_ice_mm,canopy_liquid_mm,canopy_ice_mm,canopy_T_C,canopy_snow_ice_mm'
 write(parameter_unit,'(*(g0,:,","))')state%time_seconds,winter%surface%water%liquid,winter%surface%water%ice, &
  winter%surface%water%temperature,winter%surface%snow_ice,canopy0%water%liquid,canopy0%water%ice, &
  canopy0%water%temperature,canopy0%snow_ice
 close(parameter_unit)
 open(newunit=forcing_unit,file=trim(forcing_path),status='old',action='read',iostat=ios)
 if(ios/=0)error stop 'forcing unavailable'
 read(forcing_unit,'(a)')magic
 if(trim(magic)/='SWAP5_B2_SEASONAL_FORCING_V1')error stop 'seasonal forcing schema'
 open(newunit=ledger,file=trim(out)//'/intervals.csv',status='new',action='write')
 write(ledger,'(a)')'timestamp,start_seconds,seconds,rain_mm,snow_mm,wet_vapor_mm,soil_vapor_mm,transpiration_mm,Rn_W_m2,H_W_m2,vapor_air_W_m2,whole_storage_J_m2,whole_external_J_m2,whole_residual_J_m2,water_residual_mm,ground_liquid_mm,ground_ice_mm,ground_T_C,canopy_liquid_mm,canopy_ice_mm,canopy_T_C,runoff_mm,top_flux_cm_day,bottom_flux_cm_day,outer_iterations,retries,ra_s_m,rb_s_m,rf_s_m,Tnode_C,node_q,air_C,phase_temperature_error,gas_external_J_m2,bottom_conduction_J_m2,bottom_liquid_J_m2,rain_enthalpy_J_m2,snow_enthalpy_J_m2,runoff_enthalpy_J_m2,K_relative_error,water_iterations,water_linear_solves,boesten_SPEV_cm,boesten_SAEV_cm,ground_snow_ice_mm,canopy_snow_ice_mm,ground_SWE_mm,ground_thermal_resistance_m2_K_W,canopy_mean_wet_fraction,surface_solver_attempt,RSL_beta_unbounded,RSL_beta,RSL_ustar_m_s,RSL_invL_m1,RSL_Sc,RSL_z1_m,RSL_Uz1_m_s,RSL_ground_log_s_m,RSL_ground_canopy_s_m,RSL_beta_bounded,RSL_sparse_beta_extension,RSL_outside_hf_range,RSL_extended_stable,RSL_bonan_ground_active,RSL_reference_within_BLH,RSL_stability_residual_m1,reference_vapor_mm,condensate_air_mm,condensate_air_W_m2,condensate_air_liquid_mm,condensate_air_ice_mm,condensate_air_specific_J_kg,dry_condensation_mm,dry_condensate_liquid_mm,dry_condensate_ice_mm,dry_condensate_specific_J_kg,canopy_evaporation_mm,canopy_condensation_mm'
 open(newunit=metrics,file=trim(out)//'/solver_metrics.csv',status='new',action='write')
 write(metrics,'(a)')'start_seconds,seconds,surface_cpu_s,water_cpu_s,heat_cpu_s'
 open(newunit=profiles,file=trim(out)//'/profiles.csv',status='new',action='write')
 write(profiles,'(a)')'time_seconds,node,H_liquid_cm,theta_total,theta_liquid,theta_ice,T_C,root_sink_cm_day,K_J_cm_K_day'
 call write_profile(.true.)
 open(newunit=parameter_unit,file=trim(out)//'/parameters.csv',status='new',action='write')
 write(parameter_unit,'(a)')'node,dz_cm,theta_sat,solid_cp_J_cm3_K,liquid_cp_J_cm3_K,gas_cp_J_cm3_K,ice_cp_J_cm3_K,ice_lambda_W_m_K,ice_pore_shape'
 do i=1,n
  write(parameter_unit,'(*(g0,:,","))')i,geometry%dz(i),sat(i),heat%material(i)%solid_heat_capacity_j_cm3_k,cw,cg, &
   season%pool%phase%ice_cp/1000,season%pool%ice_k,season%ice_pore_shape
 enddo
 close(parameter_unit);expected_start=-1
 do record=1,nforcing
  read(forcing_unit,*,iostat=ios)label,start_s,duration_s,air,q,pressure,sw,lw,rain,wind,zref,height,lai,cover,blh,rain_t,snow,snow_t
  if(ios/=0)error stop 'seasonal forcing row'
  if(.not.all(ieee_is_finite([start_s,duration_s,air,q,pressure,sw,lw,rain,wind,zref,height,lai,cover,blh,rain_t,snow,snow_t])))error stop 'nonfinite forcing'
  if(duration_s<=0.or.start_s<0.or.rain<0.or.snow<0.or.wind<=0.or.height<=0.or.lai<=0.or.cover<=0.or.cover>=1)error stop 'seasonal forcing domain'
  if(zref<height)error stop 'actual meteorological reference below canopy'
  if(expected_start>=0)then
   if(abs(start_s-expected_start)>1d-6)error stop 'seasonal forcing gap'
  endif
  expected_start=start_s+duration_s;end_s=expected_start
  if(end_s<=state%time_seconds+1d-7)cycle
  if(state%time_seconds<start_s-1d-7.or.state%time_seconds>=end_s)error stop 'restart forcing alignment'
  atmosphere%air_c=air;atmosphere%air_q=q;atmosphere%pressure_pa=pressure
  atmosphere%air_density=pressure/(287.05d0*(air+273.15d0)*(1+.609133d0*q))
  atmosphere%sw_down=sw;atmosphere%lw_down=lw;atmosphere%cover=cover;atmosphere%lai=lai
  atmosphere%canopy_capacity_mm=cap_lai*lai;atmosphere%rain_temperature_c=rain_t
  atmosphere%dynamic_transfer=.true.
  atmosphere%transfer_parameters%height_m=height;atmosphere%transfer_parameters%reference_height_m=zref
  atmosphere%transfer_parameters%source_height_m=(2d0/3+.123d0)*height
  atmosphere%transfer_parameters%wind_m_s=wind;atmosphere%transfer_parameters%lai=lai
  atmosphere%transfer_parameters%leaf_width_m=width;atmosphere%transfer_parameters%blh_m=blh
  atmosphere%stomatal=rsc/(lai/(.3d0*lai+1.2d0))
  do while(state%time_seconds<end_s-1d-7)
   seconds=min(maxstep,end_s-state%time_seconds)
   if(checkpoint_stop>0)then
    if(checkpoint_stop<=state%time_seconds)error stop 'checkpoint stop must follow imported state'
    seconds=min(seconds,checkpoint_stop-state%time_seconds)
   endif
   retries=0
   do
    before=b2_state_fingerprint(state);winter_before=b2_winter_fingerprint(winter);canopy_before=b2_winter_fingerprint(canopy_checkpoint)
    old_time=state%time_seconds;request%base_state=state%water;request%step_duration=seconds/86400
    call bind_b110_default_mvg_provider(hyd,hp,request%step_duration)
    heat%water0=state%water%water_content;heat%water1=heat%water0;heat%temperature0=state%soil_temperature_c
    call evaluate_soil_phase_material(thermal,heat%water0,winter%ice_theta,season%pool%ice_k,season%ice_pore_shape, &
     season%pool%phase%ice_cp,capacity_heat,conductivity,status)
    if(status/=0)error stop 'native thermal material'
    do i=1,n-1
     heat%conductance(i)=2/(geometry%dz(i)/conductivity(i)+geometry%dz(i+1)/conductivity(i+1))*seconds/86400
    enddo
    heat%contact(1)=2*conductivity(1)/geometry%dz(1)*seconds/86400;heat%contact(2)=0
    atmosphere%seconds=seconds;atmosphere%rain_mm=rain*seconds/duration_s;step_snow=snow*seconds/duration_s
    atmosphere%storage_mm=state%canopy_storage_mm;atmosphere%canopy_water_temperature0_c=state%canopy_temperature_c
    atmosphere%boesten_state=state%boesten
    call trial_b2_seasonal_interval(solver,workspace,request,atmosphere,heat,capacity,hp,season,winter,canopy0,step_snow,snow_t,result,6,thermal)
    if(b2_state_fingerprint(state)/=before.or.b2_winter_fingerprint(winter)/=winter_before.or.b2_winter_fingerprint(canopy_checkpoint)/=canopy_before)error stop 'trial mutated accepted state'
    if(result%produced)exit
    retries=retries+1
    if(seconds/2<5)then
     write(*,*)'INCOMPLETE',label,state%time_seconds,result%status,seconds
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
   if(status/=0)then
    write(*,*)'CANOPY_STAGE_FAILURE',status,result%canopy%phase%candidate%water,result%canopy%phase%candidate%snow_ice, &
     minval(stageheat%liquid_theta),minval(stageheat%ice_theta),maxval(stageheat%liquid_theta+stageheat%ice_theta)
    call checkpoint('last_accepted')
    error stop 'canopy seasonal stage'
   endif
   ! All three candidates validated before any accepted component is changed.
   call accept_b2_interval_candidate(state,candidate,state%accepted_steps,status)
   if(status/=0)error stop 'shared seasonal accept'
   call accept_b2_winter_candidate(result%winter_candidate,winter,status)
   if(status/=0)error stop 'winter seasonal accept'
   call accept_b2_winter_candidate(next_canopy,canopy_checkpoint,status)
   if(status/=0)error stop 'canopy seasonal accept'
   canopy0=canopy_checkpoint%surface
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
    result%conductivity_relative_error, &
    result%water_iterations,result%water_linear_solves,state%boesten%spev,state%boesten%saev, &
    winter%surface%snow_ice,canopy0%snow_ice,result%ground%swe,result%ground%resistance_m2_k_w, &
    result%surface%mean_wet_fraction,result%surface%solver_attempt, &
    result%surface%transfer%beta_unbounded,result%surface%transfer%beta,result%surface%transfer%ustar, &
    result%surface%transfer%inv_obukhov_m,result%surface%transfer%schmidt, &
    result%surface%transfer%ground_layer_height_m,result%surface%transfer%ground_layer_wind_m_s, &
    result%surface%transfer%ground_log_resistance,result%surface%transfer%ground_canopy_resistance, &
    merge(1,0,result%surface%transfer%beta_was_bounded),merge(1,0,result%surface%transfer%sparse_beta_extension), &
    merge(1,0,result%surface%transfer%outside_hf_range),merge(1,0,result%surface%transfer%extended_stable), &
    merge(1,0,result%surface%transfer%bonan_ground_layer_active),merge(1,0,result%surface%transfer%reference_within_blh), &
    result%surface%transfer%stability_residual, &
    result%surface%reference_vapor_mm,result%surface%condensate_air_mm,result%surface%condensate_air_w_m2, &
    result%surface%condensate_air_liquid_mm,result%surface%condensate_air_ice_mm,result%surface%condensate_air_specific_j_kg, &
    result%surface%dry_condensation_mm,result%surface%dry_condensate_liquid_mm,result%surface%dry_condensate_ice_mm, &
    result%surface%dry_condensate_specific_j_kg,result%surface%interception_mm,result%surface%dew_mm
   write(metrics,'(*(g0,:,","))')old_time,seconds,result%surface_cpu_s,result%water_cpu_s,result%heat_cpu_s
   call write_profile(.false.)
   if(checkpoint_stop>0.and.state%time_seconds>=checkpoint_stop)then
    call checkpoint('final')
    open(newunit=statunit,file=trim(out)//'/run_status.txt',status='replace',action='write')
    write(statunit,'(a)')'PREFIX_COMPLETE_EXPERIMENTAL_NOT_QUALIFIED';close(statunit)
    write(*,*)'CHECKPOINT_PREFIX_EXPERIMENTAL_NOT_QUALIFIED',state%accepted_steps,state%time_seconds
    stop
   endif
  enddo
 enddo
 read(forcing_unit,*,iostat=ios)arg
 if(ios/=iostat_end)error stop 'unexpected seasonal forcing rows'
 close(forcing_unit);close(ledger);close(profiles);close(metrics)
 call checkpoint('final')
 open(newunit=statunit,file=trim(out)//'/run_status.txt',status='replace',action='write')
 write(statunit,'(a)')'COMPLETE_EXPERIMENTAL_NOT_QUALIFIED';close(statunit)
 write(*,*)'COMPLETE_SEASONAL_EXPERIMENTAL_NOT_QUALIFIED',state%accepted_steps,state%time_seconds
contains
 subroutine checkpoint(stem)
  character(*),intent(in)::stem
  call write_b2_restart(trim(out)//'/'//stem//'.b2state',state,status)
  if(status/=0)error stop 'shared seasonal restart write'
  call write_b2_winter_restart(trim(out)//'/'//stem//'.winter',winter,status)
  if(status/=0)error stop 'winter seasonal restart write'
  call write_b2_winter_restart(trim(out)//'/'//stem//'.canopy',canopy_checkpoint,status)
  if(status/=0)error stop 'canopy seasonal restart write'
 end subroutine
 subroutine write_profile(initial)
  logical,intent(in)::initial
  real(real64)::actual_root,actual_k
  integer::node
  do node=1,n
   actual_root=0
   if(.not.initial)actual_root=result%surface%root_sink_cm_day(node)
   actual_k=conductivity(node)
   if(.not.initial)then
    if(allocated(result%soil_conductivity_j_cm_k_day))actual_k=result%soil_conductivity_j_cm_k_day(node)
   endif
   write(profiles,'(*(g0,:,","))')state%time_seconds,node,state%water%pressure_head(node),state%water%water_content(node), &
    winter%liquid_theta(node),winter%ice_theta(node),state%soil_temperature_c(node),actual_root,actual_k
  enddo
 end subroutine
end program
