program seasonal_probe
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_b110_source_sink_provider
 use mod_b2_trial_root_sink_provider
 use mod_b2_soil_heat_response
 use mod_process_hydraulic_view,only:build_process_hydraulic_view
 use mod_b2_seasonal_coupled_interval
 use mod_b2_surface_phase_pool
 use mod_b2_winter_state
 use mod_b2_winter_heat
 use mod_b2_frozen_pore_hydraulics,only:invert_b2_liquid_content,B2_FP_OK
 use mod_b2_coupled_interval
 use mod_b2_shared_surface_energy
 use mod_b110_surface_evaporation_capacity_provider
 use mod_soil_energy08
 use mod_linear_mixture_sensible_storage
 use mod_root_water_uptake_process
 use mod_b110_dynamic_top_boundary_solver_adapter
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_DYNAMIC_PROVIDER
 use mod_reference_richards_legacy_binding
 implicit none
 type(soil_water_parameter_set_t),target::p
 type(b110_default_mvg_parameters_t),target::hp
 type(b110_default_mvg_provider_t),target::hyd
 type(b110_source_sink_provider_t),target::source
 type(b2_trial_root_sink_provider_t),target::root
 type(b110_dynamic_top_boundary_solver_provider_t),target::top
 type(reference_richards_legacy_solver_t)::solver
 type(reference_richards_legacy_workspace_t)::workspace
 type(soil_water_solve_request_t)::r,saved_request
 type(soil_water_solve_result_t)::v
 type(root_water_uptake_parameters_t)::rp
 type(root_water_uptake_request_t)::rq
 type(b2_surface_request_t)::atmosphere,invalid_atmosphere
 type(soil_energy08_request_t)::heat_base
 type(b2_seasonal_result_t)::result,again
 type(b2_seasonal_result_t)::zero_seed
 type(b2_seasonal_parameters_t)::season
 type(b2_winter_state_t)::winter,canopy_base_state,canopy_staged
 type(b2_phase_pool_state_t)::canopy0
 type(soil_energy08_request_t)::seed_request
 type(b2_winter_heat_result_t)::seed
 type(b110_surface_evaporation_capacity_provider_t)::capacity
 type(b2_soil_heat_response_t)::response
 type(b2_surface_result_t)::pre_surface
 logical::ok
 character(40)::arg,cache_arg,heat_arg,hydraulic_arg,capacity_arg,exchange_arg,domain_arg,joint_arg
 real(real64)::stock,external,c0,c1
 real(real64)::seconds
 real(real64)::snowfall
 integer::i
 real(real64)::cof(24,4),kk(4),cc(4),dd(4),step,endpoint(4),mass,delta
 real(real64),target::drain(1,4),irrigation(4),zero(4)
 integer::status
 call configure_parameters(p,cof)
 call initialize_b110_default_mvg_parameters(hp,cof)
 seconds=60d0
 call get_command_argument(1,arg)
 if(len_trim(arg)>0)read(arg,*)seconds
 step=seconds/86400d0
 call bind_b110_default_mvg_provider(hyd,hp,step)
 drain=0d0;irrigation=0d0;zero=0d0
 call bind_b110_source_sink_provider(source,drain,irrigation,zero)
 rp%active_nodes=4;rp%hlim3h=-200d0;rp%hlim3l=-800d0;rp%hlim4=-8000d0
 rp%adcrh=.5d0;rp%adcrl=.1d0
 rq%rooted_nodes=4;rq%potential_transpiration=.5d0;rq%cumulative_root_fraction=[0d0,.25d0,.5d0,.75d0,1d0]
 call bind_b2_trial_root_sink_provider(root,rp,rq,status)
 if(status/=0)error stop 'root bind'
 r%parameters=>p;r%base_state%active_nodes=4
 r%base_state%pressure_head=[-4100d0,-4100d0,-4100d0,-4100d0]
 allocate(r%base_state%water_content(4))
 call hyd%evaluate(r%base_state%pressure_head,r%base_state%water_content,kk,cc,dd)
 r%base_state%groundwater_level=-10000d0
 r%boundary%top_mode=FSI_TOP_MODE_DYNAMIC_PROVIDER;r%boundary%bottom_mode=7
 r%numerical%max_iterations=100;r%numerical%max_backtracking=20
 r%numerical%conductivity_mean_method=1;r%numerical%min_step_duration=1d-10
 r%numerical%compartment_balance_tolerance=1d-10;r%numerical%total_balance_tolerance=1d-10
 r%numerical%head_abs_tolerance=1d-7;r%numerical%head_rel_tolerance=1d-7;r%numerical%ponding_tolerance=1d-10
 call bind_b110_dynamic_top_boundary_solver_provider(top,p,hp,1,0d0,step,0d0,0d0,0d0,0d0,0d0,0d0,0d0,1d0,1d0,implicit_conductivity=.true.)
 r%step_duration=step
 r%evaluation%constitutive=>hyd;r%evaluation%source_sink=>source;r%evaluation%root_sink=>root;r%evaluation%dynamic_top_boundary=>top
 call bind_b110_surface_evaporation_capacity_provider(capacity,p,hp,1,.false.,.false.,ok)
 if(.not.ok)error stop 'capacity bind'
 atmosphere%experimental_enabled=.true.;atmosphere%seconds=seconds
 atmosphere%air_c=20;atmosphere%air_q=.009d0;atmosphere%sw_down=400;atmosphere%lw_down=350
 atmosphere%cover=.8d0;atmosphere%lai=3;atmosphere%canopy_capacity_mm=1
 atmosphere%storage_mm=.1d0;atmosphere%rain_mm=.01d0
 atmosphere%ra=40;atmosphere%rb=25;atmosphere%rf=150;atmosphere%stomatal=100
 atmosphere%boesten_parameters%cofred=.54d0
 atmosphere%root_parameters=rp;atmosphere%root_request=rq
 call setup_heat(4,seconds,heat_base)
 heat_base%dz=p%dz
 heat_base%water0=r%base_state%water_content;heat_base%water1=heat_base%water0
 heat_base%temperature0=5;heat_base%contact(2)=0
 atmosphere%air_c=-5;atmosphere%air_q=.0015d0;atmosphere%sw_down=30;atmosphere%lw_down=250
 atmosphere%rain_mm=0;atmosphere%caloric_mode=.true.;atmosphere%caloric_inputs_available=.true.
 atmosphere%rain_temperature_c=-5;atmosphere%canopy_water_temperature0_c=-2
 season%pool%phase%available=.true.;season%pool%phase%owner='native-seasonal-contract'
 season%pool%phase%ice_cp=2100;season%pool%phase%tmin=-50;season%pool%phase%tmax=50
 season%pool%retention=.05d0;season%pool%pond_capacity=2
 season%pool%snow_density=200;season%pool%ice_density=917;season%pool%water_density=1000
 season%pool%snow_k=.2d0;season%pool%ice_k=2.2d0;season%pool%water_k=.6d0
 season%ice_impedance=2;season%snow_albedo=.65d0;season%pond_albedo=.15d0;season%emissivity=.98d0
 winter%identity=repeat('a',64);winter%liquid_theta=r%base_state%water_content
 allocate(winter%ice_theta(4));winter%ice_theta=0
 winter%surface%water%ice=20;winter%surface%water%temperature=-2;winter%surface%snow_ice=20
 canopy0%water%ice=.1d0;canopy0%water%temperature=-2;canopy0%snow_ice=.1d0
 snowfall=.2d0
 call get_command_argument(2,arg)
 if(trim(arg)=='bare')then
  r%base_state%pressure_head=-75
  call hyd%evaluate(r%base_state%pressure_head,r%base_state%water_content,kk,cc,dd)
  heat_base%water0=r%base_state%water_content;heat_base%water1=heat_base%water0
  heat_base%temperature0=[-15.9843878067553d0,-14.794830036176d0,-13.6052722655966d0,-12.4157144950172d0]
  seed_request=heat_base;seed_request%conductance=0;seed_request%contact=0;seed_request%heat_into=0
  call trial_b2_winter_heat(p,hp,seed_request,seconds,winter%identity,seed)
  if(.not.seed%produced)error stop 'native frozen initial partition'
  winter%liquid_theta=seed%liquid_theta;winter%ice_theta=seed%ice_theta
  winter%surface=b2_phase_pool_state_t();canopy0=b2_phase_pool_state_t();snowfall=0
 endif
 if(trim(arg)=='bare-vegetation')then
  winter%surface=b2_phase_pool_state_t();canopy0=b2_phase_pool_state_t();snowfall=0
  atmosphere%cover=0;atmosphere%lai=0;atmosphere%canopy_capacity_mm=0;atmosphere%storage_mm=0
  call bind_b2_seasonal_numerics('budget',season%numerical,status)
  if(status/=0)error stop 'native budget binding'
 endif
 if(trim(arg)=='pond-overflow')then
  r%base_state%pressure_head=0
  call hyd%evaluate(r%base_state%pressure_head,r%base_state%water_content,kk,cc,dd)
  winter%liquid_theta=r%base_state%water_content;winter%ice_theta=0
  heat_base%water0=r%base_state%water_content;heat_base%water1=heat_base%water0;heat_base%temperature0=5
  winter%surface=b2_phase_pool_state_t();winter%surface%water%liquid=1;winter%surface%water%temperature=5
  canopy0=b2_phase_pool_state_t();snowfall=0
  atmosphere%air_c=20;atmosphere%air_q=.009d0;atmosphere%sw_down=100;atmosphere%lw_down=350
  atmosphere%cover=0;atmosphere%lai=0;atmosphere%canopy_capacity_mm=0;atmosphere%storage_mm=0
  atmosphere%rain_mm=10;atmosphere%rain_temperature_c=5
  call bind_b2_seasonal_numerics('budget',season%numerical,status)
  if(status/=0)error stop 'native pond budget binding'
 endif
 if(trim(arg)=='continuous'.or.trim(arg)=='continuous-fog')then
  atmosphere%saturation_model=2;atmosphere%dew_model=1;atmosphere%air_condensate_export=.true.
 endif
 if(trim(arg)=='continuous-fog')atmosphere%air_q=.004d0
 if(trim(arg)=='frozen-column')then
  atmosphere%saturation_model=2;atmosphere%dew_model=1;atmosphere%air_condensate_export=.true.;atmosphere%air_q=.004d0
  heat_base%temperature0=-2
  seed_request=heat_base;seed_request%conductance=0;seed_request%contact=0;seed_request%heat_into=0
  call trial_b2_winter_heat(p,hp,seed_request,seconds,winter%identity,seed)
  if(.not.seed%produced)error stop 'native frozen control initial partition'
  winter%liquid_theta=seed%liquid_theta;winter%ice_theta=seed%ice_theta
  if(maxval(winter%ice_theta)<=0)error stop 'frozen control lacks native ice'
 endif
 if(trim(arg)=='root-cycle')then
  p%dz=1;p%z=[-.5d0,-1.5d0,-2.5d0,-3.5d0];p%node_distance=[.5d0,1d0,1d0,1d0]
  r%base_state%pressure_head=[-.1d0,-.1d0,-.1d0,-75d0]
  call hyd%evaluate(r%base_state%pressure_head,r%base_state%water_content,kk,cc,dd)
  heat_base%dz=p%dz;heat_base%water0=r%base_state%water_content;heat_base%water1=heat_base%water0
  heat_base%temperature0=[-1d0,-.6d0,-.1d0,.1d0]
  seed_request=heat_base;seed_request%conductance=0;seed_request%contact=0;seed_request%heat_into=0
  call trial_b2_winter_heat(p,hp,seed_request,seconds,winter%identity,seed)
  if(.not.seed%produced)error stop 'root cycle native initial partition'
  winter%liquid_theta=seed%liquid_theta;winter%ice_theta=seed%ice_theta
  call invert_b2_liquid_content(hp,step,winter%liquid_theta,r%base_state%pressure_head,status)
  if(status/=B2_FP_OK)error stop 'root cycle native pressure'
  winter%surface=b2_phase_pool_state_t();winter%surface%water%ice=20;winter%surface%water%temperature=-2
  winter%surface%snow_ice=20;canopy0=b2_phase_pool_state_t();snowfall=0
  atmosphere%saturation_model=2;atmosphere%dew_model=1;atmosphere%air_condensate_export=.true.
  call bind_b2_seasonal_numerics('budget',season%numerical,status)
 endif
 if(trim(arg)=='supply-recovery')then
  winter%surface=b2_phase_pool_state_t();winter%surface%water%liquid=1d-10
  winter%surface%water%temperature=15
  canopy0=b2_phase_pool_state_t();canopy0%water%liquid=1;canopy0%water%temperature=15
  heat_base%temperature0=15;snowfall=0
  atmosphere%air_c=20;atmosphere%air_q=.004d0;atmosphere%sw_down=400;atmosphere%lw_down=350
  atmosphere%rain_mm=.0005d0;atmosphere%rain_temperature_c=15
  atmosphere%saturation_model=2;atmosphere%dew_model=1;atmosphere%air_condensate_export=.true.
  call bind_b2_seasonal_numerics('budget',season%numerical,status)
  season%numerical%recover_ground_supply=.false.
  call trial_b2_seasonal_interval(solver,workspace,r,atmosphere,heat_base,capacity,hp,season,winter,canopy0, &
   snowfall,-5d0,again,6)
  print *,'SUPPLY_REFERENCE',again%produced,again%status
  if(again%produced.or.again%status/=7)error stop 'supply reference did not reject'
  season%numerical%recover_ground_supply=.true.
 endif
 if(trim(arg)=='capacity-release'.or.trim(arg)=='capacity-ice-release'.or.trim(arg)=='capacity-zero-release')then
  if(trim(arg)=='capacity-release')then
   winter%surface=b2_phase_pool_state_t();canopy0=b2_phase_pool_state_t()
   canopy0%water%liquid=1;canopy0%water%temperature=15
   heat_base%temperature0=15;snowfall=0
   atmosphere%air_c=20;atmosphere%air_q=.009d0;atmosphere%sw_down=400;atmosphere%lw_down=350
   atmosphere%rain_mm=.001d0;atmosphere%rain_temperature_c=15;atmosphere%canopy_capacity_mm=.05d0
  else
   canopy0%water%ice=2;canopy0%water%temperature=-2;canopy0%snow_ice=.6d0
   atmosphere%canopy_capacity_mm=1
   if(trim(arg)=='capacity-zero-release')then
    atmosphere%canopy_capacity_mm=0;atmosphere%cover=0;atmosphere%lai=0
   endif
  endif
  atmosphere%saturation_model=2;atmosphere%dew_model=1;atmosphere%air_condensate_export=.true.
  atmosphere%canopy_water_temperature0_c=canopy0%water%temperature
  call bind_b2_seasonal_numerics('budget',season%numerical,status)
  call trial_b2_seasonal_interval(solver,workspace,r,atmosphere,heat_base,capacity,hp,season,winter,canopy0, &
   snowfall,-5d0,again,6)
  print *,'CAPACITY_REFERENCE',again%produced,again%status
  if(again%produced)error stop 'capacity reference did not refuse'
  if(trim(arg)/='capacity-zero-release'.and.again%status/=6)error stop 'capacity reference wrong refusal'
  season%release_canopy_capacity=.true.
  invalid_atmosphere=atmosphere;invalid_atmosphere%canopy_capacity_mm=ieee_value(0d0,ieee_quiet_nan)
  call trial_b2_seasonal_interval(solver,workspace,r,invalid_atmosphere,heat_base,capacity,hp,season,winter,canopy0, &
   snowfall,-5d0,again)
  if(again%produced.or.again%status/=1)error stop 'invalid structural capacity accepted'
 endif
 if(trim(arg)=='canopy-nullspace')then
  winter%surface=b2_phase_pool_state_t();canopy0=b2_phase_pool_state_t()
  canopy0%water%liquid=9.5105627908539419d-14;canopy0%water%temperature=15.647058833119763d0
  atmosphere%canopy_capacity_mm=.0035205771213248113d0
  heat_base%temperature0=25;snowfall=0
  atmosphere%air_c=20;atmosphere%air_q=.009d0;atmosphere%sw_down=400;atmosphere%lw_down=350
  atmosphere%rain_mm=0;atmosphere%rain_temperature_c=20
  atmosphere%saturation_model=2;atmosphere%dew_model=1;atmosphere%air_condensate_export=.true.
  call bind_b2_seasonal_numerics('budget',season%numerical,status)
 endif
 if(trim(arg)=='hot-domain')then
  winter%surface=b2_phase_pool_state_t();canopy0=b2_phase_pool_state_t();snowfall=0
  heat_base%temperature0=55
  atmosphere%air_c=50;atmosphere%air_q=.01d0;atmosphere%sw_down=100;atmosphere%lw_down=550
  atmosphere%cover=0;atmosphere%lai=0;atmosphere%canopy_capacity_mm=0;atmosphere%storage_mm=0
  atmosphere%rain_mm=0;atmosphere%rain_temperature_c=50
  atmosphere%saturation_model=2;atmosphere%dew_model=1;atmosphere%air_condensate_export=.true.
  season%extended_soil_phase_domain=.true.;season%soil_phase_tmin_c=-50;season%soil_phase_tmax_c=58
  season%pool%phase%tmax=58
  call bind_b2_seasonal_numerics('budget',season%numerical,status)
 endif
 if(trim(arg)=='joint-warm'.or.trim(arg)=='empty-ground-owner'.or.trim(arg)=='zero-end-phase-flow'.or. &
  trim(arg)=='zero-end-phase-flow-cold'.or.trim(arg)=='zero-end-phase-flow-frozen'.or. &
  trim(arg)=='zero-end-phase-flow-release'.or. &
  (trim(arg)=='joint-pool-warm'.or.trim(arg)=='joint-pool-flow'.or.trim(arg)=='joint-pool-partial').or.trim(arg)=='joint-pool-cold')then
  winter%surface=b2_phase_pool_state_t();canopy0=b2_phase_pool_state_t();snowfall=0
  canopy0%water%liquid=.05d0;canopy0%water%temperature=15
  atmosphere%canopy_capacity_mm=.2d0;heat_base%temperature0=15
  atmosphere%air_c=20;atmosphere%air_q=.009d0;atmosphere%sw_down=400;atmosphere%lw_down=350
  atmosphere%rain_mm=0;atmosphere%rain_temperature_c=20
  atmosphere%saturation_model=2;atmosphere%dew_model=1;atmosphere%air_condensate_export=.true.
  call bind_b2_seasonal_numerics('budget',season%numerical,status)
 endif
 if(trim(arg)=='zero-end-phase-flow'.or.trim(arg)=='zero-end-phase-flow-cold'.or.trim(arg)=='zero-end-phase-flow-frozen' &
  .or.trim(arg)=='zero-end-phase-flow-release')then
  season%zero_end_phase_throughflow=.true.;snowfall=1d-8
  winter%surface%water%temperature=15
  if(trim(arg)=='zero-end-phase-flow-cold'.or.trim(arg)=='zero-end-phase-flow-frozen')then
   canopy0%water%liquid=0;canopy0%water%ice=.05d0;canopy0%water%temperature=-2
   canopy0%snow_ice=.05d0
   atmosphere%air_c=-2;atmosphere%air_q=.002d0;atmosphere%sw_down=30;atmosphere%lw_down=280
   if(trim(arg)=='zero-end-phase-flow-cold')heat_base%contact(1)=.0015d0*seconds
  endif
  if(trim(arg)=='zero-end-phase-flow-release')then
   season%release_canopy_capacity=.true.
   canopy0%water%liquid=0;canopy0%water%ice=.2001d0;canopy0%water%temperature=-2
   canopy0%snow_ice=0
  endif
 endif
 if(trim(arg)=='empty-ground-owner')then
  season%numerical%initial_ground_pool_owner=.true.;season%numerical%recover_empty_ground=.false.
  call trial_b2_seasonal_interval(solver,workspace,r,atmosphere,heat_base,capacity,hp,season,winter,canopy0, &
   snowfall,-5d0,again)
  if(again%produced.or.again%status/=8.or.again%empty_ground_handbacks/=0)error stop 'empty owner reference not refused'
  print *,'EMPTY_GROUND_OWNER_REFERENCE',again%status,again%iterations
  season%numerical%recover_empty_ground=.true.
 endif
 if((trim(arg)=='joint-pool-warm'.or.trim(arg)=='joint-pool-flow'.or.trim(arg)=='joint-pool-partial').or.trim(arg)=='joint-pool-cold')then
  winter%surface%water%liquid=1;winter%surface%water%temperature=15
  canopy0%water%liquid=.2d0
  atmosphere%rain_mm=1.1d0*seconds/3600d0
  atmosphere%rain_temperature_c=15
  atmosphere%sw_down=.4d0;atmosphere%lw_down=351
 endif
 if(trim(arg)=='joint-pool-warm'.or.trim(arg)=='joint-pool-partial')then
  r%base_state%pressure_head=0
  if(trim(arg)=='joint-pool-partial')r%base_state%pressure_head=-75
  call hyd%evaluate(r%base_state%pressure_head,r%base_state%water_content,kk,cc,dd)
  winter%liquid_theta=r%base_state%water_content
  heat_base%water0=r%base_state%water_content;heat_base%water1=heat_base%water0
 endif
 if(trim(arg)=='joint-pool-partial')then
  canopy0%water%liquid=.05d0;atmosphere%rain_mm=0;atmosphere%sw_down=400
 endif
 if(trim(arg)=='joint-pool-cold')then
  winter%surface%water%liquid=0;winter%surface%water%ice=20
  winter%surface%water%temperature=-2;winter%surface%snow_ice=20
 endif
 if(trim(arg)=='dry-onset-native')then
  ! Actual May-hour meteorology/PFT scalars; explicitly laboratory4-node
  ! soil and macro roots, not an annual-crop restart or field reconstruction.
  winter%surface=b2_phase_pool_state_t();canopy0=b2_phase_pool_state_t();snowfall=0
  canopy0%water%liquid=.0028417592484258226d0;canopy0%water%temperature=16.627894801562668d0
  r%base_state%pressure_head=-100
  call hyd%evaluate(r%base_state%pressure_head,r%base_state%water_content,kk,cc,dd)
  winter%liquid_theta=r%base_state%water_content;winter%ice_theta=0
  heat_base%water0=r%base_state%water_content;heat_base%water1=heat_base%water0
  heat_base%temperature0=23d0
  atmosphere%air_c=21.394961215924866d0;atmosphere%air_q=.0055906856432557106d0
  atmosphere%pressure_pa=97984.7265625d0;atmosphere%air_density=1.156d0
  atmosphere%sw_down=.39527777777777778d0;atmosphere%lw_down=351.49274305555554d0
  atmosphere%rain_mm=.3d0*seconds/3600;atmosphere%rain_temperature_c=atmosphere%air_c
  atmosphere%lai=.17683619416429922d0;atmosphere%cover=.078938832111231094d0
  atmosphere%canopy_capacity_mm=.006189266795750473d0;atmosphere%stomatal=1390
  atmosphere%saturation_model=2;atmosphere%dew_model=1;atmosphere%air_condensate_export=.true.
  atmosphere%dynamic_transfer=.true.
  atmosphere%transfer_parameters%height_m=.10127999835544171d0
  atmosphere%transfer_parameters%source_height_m=.079976798701d0
  atmosphere%transfer_parameters%reference_height_m=31.737721582591782d0
  atmosphere%transfer_parameters%wind_m_s=1.2165872559627462d0
  atmosphere%transfer_parameters%lai=atmosphere%lai;atmosphere%transfer_parameters%leaf_width_m=.05d0
  atmosphere%transfer_parameters%blh_m=448.8828125d0
  atmosphere%transfer_parameters%bonan_ground_and_beta=.true.
  atmosphere%transfer_parameters%ground_air_layer_reference_m=.05d0
  call get_command_argument(11,cache_arg);delta=1.5d0
  if(len_trim(cache_arg)>0)read(cache_arg,*)delta
  heat_base%contact(1)=delta*seconds/1d4
  call bind_b2_seasonal_numerics('budget',season%numerical,status)
  season%numerical%initial_canopy_guess_available=.true.
  season%numerical%initial_canopy_guess_c=atmosphere%air_c
 endif
 if(trim(arg)=='pre-supply-recovery')then
  r%base_state%pressure_head=0
  call hyd%evaluate(r%base_state%pressure_head,r%base_state%water_content,kk,cc,dd)
  winter%liquid_theta=r%base_state%water_content;winter%ice_theta=0
  heat_base%water0=r%base_state%water_content;heat_base%water1=heat_base%water0;heat_base%temperature0=5
  winter%surface=b2_phase_pool_state_t();winter%surface%water%liquid=1;winter%surface%water%temperature=5
  canopy0=b2_phase_pool_state_t();snowfall=0
  atmosphere%air_c=20;atmosphere%air_q=.009d0;atmosphere%sw_down=100;atmosphere%lw_down=350
  atmosphere%cover=0;atmosphere%lai=0;atmosphere%canopy_capacity_mm=0;atmosphere%storage_mm=0
  atmosphere%rain_mm=0;atmosphere%rain_temperature_c=5
  atmosphere%saturation_model=2;atmosphere%dew_model=1;atmosphere%air_condensate_export=.true.
  call bind_b2_seasonal_numerics('budget',season%numerical,status)
  saved_request=r
  season%numerical%initial_ground_vapor_mm=ieee_value(0d0,ieee_quiet_nan)
  call trial_b2_seasonal_interval(solver,workspace,r,atmosphere,heat_base,capacity,hp,season,winter,canopy0, &
   snowfall,-5d0,again)
  if(again%produced.or.again%status/=1)error stop 'invalid initial numerical demand accepted'
  season%numerical%initial_ground_vapor_mm=-1
  call trial_b2_seasonal_interval(solver,workspace,r,atmosphere,heat_base,capacity,hp,season,winter,canopy0, &
   snowfall,-5d0,again)
  if(again%produced.or.again%status/=1)error stop 'negative initial numerical demand accepted'
  season%numerical%initial_ground_vapor_mm=2;season%numerical%recover_ground_supply=.false.
  call trial_b2_seasonal_interval(solver,workspace,r,atmosphere,heat_base,capacity,hp,season,winter,canopy0, &
   snowfall,-5d0,again,6)
  print *,'PRE_SUPPLY_REFERENCE',again%produced,again%status,again%ground%status
  if(again%produced.or.again%status/=7.or.again%ground%status/=B2_POOL_SUPPLY)error stop 'native pre-supply reference'
  if(any(r%base_state%pressure_head/=saved_request%base_state%pressure_head))error stop 'failed pre-supply mutated base H'
  if(any(r%base_state%water_content/=saved_request%base_state%water_content))error stop 'failed pre-supply mutated base water'
  if(winter%surface%water%liquid/=1.or.winter%surface%water%temperature/=5)error stop 'failed pre-supply mutated pond'
  season%numerical%recover_ground_supply=.true.
 endif
 call get_command_argument(10,joint_arg)
 if(trim(joint_arg)=='joint-surface')season%numerical%joint_surface_step=.true.
 call get_command_argument(9,domain_arg)
 if(trim(domain_arg)=='declared-surface')season%extended_surface_phase_domain=.true.
 call get_command_argument(3,cache_arg)
 if(trim(cache_arg)=='cached-origin')season%numerical%cache_heat_origin=.true.
 call get_command_argument(4,cache_arg)
 if(trim(cache_arg)=='previous-surface')season%numerical%seed_surface_outer=.true.
 call get_command_argument(5,heat_arg)
 if(trim(heat_arg)=='previous-heat')season%numerical%seed_heat_outer=.true.
 call get_command_argument(6,hydraulic_arg)
 if(trim(hydraulic_arg)=='relaxed-hydraulic')season%numerical%damp_root_hydraulics=.true.
 call get_command_argument(7,capacity_arg)
 if(trim(capacity_arg)=='release-capacity')season%release_canopy_capacity=.true.
 call get_command_argument(8,exchange_arg)
 if(trim(exchange_arg)=='certified-exchange')season%numerical%certify_canopy_exchange=.true.
 atmosphere%canopy_water_temperature0_c=canopy0%water%temperature
 saved_request=r
 if(trim(arg)=='dry-onset-native')then
  season%numerical%joint_surface_step=.true.;season%numerical%joint_dry_onset=.false.
  call trial_b2_seasonal_interval(solver,workspace,r,atmosphere,heat_base,capacity,hp,season,winter,canopy0, &
   snowfall,-5d0,zero_seed)
  print *,'DRY_ONSET_REFERENCE',zero_seed%produced,zero_seed%status,zero_seed%iterations, &
   zero_seed%joint_surface_branch_rejections,zero_seed%joint_surface_dry_onset_proposals
  season%numerical%joint_dry_onset=.true.
 endif
 call trial_b2_seasonal_interval(solver,workspace,r,atmosphere,heat_base,capacity,hp,season,winter,canopy0, &
  snowfall,-5d0,result,6)
 print *, 'SEASONAL_RESULT',result%produced,result%status,result%iterations,result%water%status, &
 result%heat%status,result%ground%status,result%canopy%status,result%surface%status
 print *, 'PHASE_STREAMS',result%surface%dry_condensation_mm,result%surface%condensate_air_mm
 if(season%numerical%damp_root_hydraulics)print *,'ROOT_HYDRAULIC',result%root_hydraulic_relaxation_active, &
  result%root_hydraulic_weight,result%root_endpoint_error_mm
 if(season%numerical%seed_heat_outer)print *,'HEAT_PREVIOUS_SEED',result%heat_seed_attempts,result%heat_seed_accepted
 if(season%numerical%seed_surface_outer)then
  print *,'SURFACE_PREVIOUS_SEED',result%surface_seed_attempts,result%surface_seed_accepted
  if(result%surface_seed_attempts==0.or.result%surface_seed_accepted==0)error stop 'surface hint unused'
 endif
 if(season%numerical%certify_canopy_exchange)print *,'CANOPY_CERTIFICATE',result%canopy_exchange_certificate_used, &
  result%canopy_exchange_water_defect_mm,result%canopy_exchange_energy_defect_j_m2,result%canopy_exchange_root_defect_mm, &
  result%canopy_exchange_fresh_water_residual_mm,result%canopy_exchange_fresh_enthalpy_residual_j_m2
 print *, 'BUDGET',result%water_residual_mm,result%whole_enthalpy_residual_j_m2,result%phase_temperature_error
 if(season%numerical%joint_surface_step)print *,'JOINT_SURFACE_METRICS',result%joint_surface_attempts, &
  result%joint_surface_proposals,result%joint_surface_native_evaluations,result%joint_surface_isolation_checks, &
  result%joint_surface_last_reason,result%root_endpoint_error_mm
 if(.not.result%produced)error stop 'native seasonal coupling'
 if(trim(arg)=='zero-end-phase-flow'.or.trim(arg)=='zero-end-phase-flow-cold'.or.trim(arg)=='zero-end-phase-flow-frozen' &
  .or.trim(arg)=='zero-end-phase-flow-release')then
  if(trim(arg)/='zero-end-phase-flow-frozen')then
   if(.not.result%zero_end_phase_throughflow_used.or.result%zero_end_phase_throughflow_ice_mm<=0) &
   error stop 'zero-end native positive ice conversion unexercised'
   if(result%zero_end_phase_throughflow_evaluations<1)error stop 'zero-end native owner unused'
   if(result%ground%candidate%water%liquid/=0.or.result%ground%candidate%water%ice/=0.or. &
   result%ground%candidate%snow_ice/=0.or.result%water%candidate_state%ponding_depth/=0)error stop 'not actual zero-end'
   if(result%ground%caloric%transfer(3,1,1)/=result%zero_end_phase_throughflow_ice_mm)error stop 'native ice receipt mismatch'
  else
   if(result%zero_end_phase_throughflow_used)error stop 'frozen branch misclassified as warm melt'
   if(result%ground%ice_vapor_export<=0.and.result%ground%candidate%water%ice<=0)error stop 'native ice vanished'
  endif
  if(trim(arg)=='zero-end-phase-flow-cold'.or.trim(arg)=='zero-end-phase-flow-frozen')then
   if(result%canopy%phase%candidate%water%ice<=0)error stop 'genuine canopy ice discarded'
  endif
  if(trim(arg)=='zero-end-phase-flow-release')then
   if(.not.result%capacity_release%released.or.result%capacity_release%ice_mm<=0)error stop 'generic release ice unexercised'
   if(result%zero_end_phase_throughflow_ice_mm<result%capacity_release%ice_mm)error stop 'generic release ice omitted'
  endif
  mass=10*sum((result%water%candidate_state%water_content-r%base_state%water_content)*p%dz)+ &
   result%canopy%phase%candidate%water%liquid+result%canopy%phase%candidate%water%ice- &
   canopy0%water%liquid-canopy0%water%ice-snowfall+result%surface%soil_mm+ &
   result%surface%interception_mm-result%surface%dew_mm+result%surface%transpiration_mm-result%water%bottom_flux*step*10
  stock=1d4*sum(p%dz*((1.2d0+4.18d0*result%water%candidate_state%water_content+ &
   .0012d0*(.423d0-result%water%candidate_state%water_content))*result%heat%temperature_c- &
   (1.2d0+4.18d0*r%base_state%water_content+.0012d0*(.423d0-r%base_state%water_content))*heat_base%temperature0)) &
   +4180*(result%canopy%phase%candidate%water%liquid*result%canopy%phase%candidate%water%temperature- &
    canopy0%water%liquid*canopy0%water%temperature) &
   +result%canopy%phase%candidate%water%ice*(-333580d0+2100*result%canopy%phase%candidate%water%temperature) &
   -canopy0%water%ice*(-333580d0+2100*canopy0%water%temperature)
  external=(result%surface%rn-result%surface%h-result%surface%vapor_air_w_m2- &
   result%surface%condensate_air_w_m2)*seconds+result%gas_external_j_m2- &
   result%bottom_conduction_j_m2-result%bottom_liquid_j_m2+snowfall*(-333580d0-2100*5d0)
  if(abs(mass)>1d-7.or.abs(stock-external)>max(.02d0,seconds*1d-3))error stop 'independent zero-end whole budget'
  print *,'ZERO_END_PHASE_FLOW_NATIVE',result%zero_end_phase_throughflow_evaluations, &
   result%zero_end_phase_throughflow_ice_mm,result%zero_end_phase_throughflow_heat_j_m2, &
   result%surface%soil_mm,result%surface%transpiration_mm,result%canopy%phase%candidate%water%ice,mass,stock-external
  print *,'ZERO_END_RAW_H',result%water%candidate_state%pressure_head
  print *,'ZERO_END_RAW_THETA',result%water%candidate_state%water_content
  print *,'ZERO_END_ROOT_SINK',result%surface%root_sink_cm_day
  print *,'ZERO_END_SOIL_ICE',result%heat%ice_theta
  print *,'ZERO_END_CANOPY_STATE',result%canopy%phase%candidate%water%liquid, &
   result%canopy%phase%candidate%water%ice,result%canopy%phase%candidate%water%temperature,result%canopy%phase%candidate%snow_ice
  print *,'ZERO_END_GROUND_CALORIC',result%ground%caloric%m0,result%ground%caloric%m1, &
   result%ground%caloric%source_in,result%ground%caloric%source_out,result%ground%caloric%source_t, &
   result%ground%caloric%transfer,result%ground%caloric%heat,result%ground%ledger%u0,result%ground%ledger%u1
  print *,'ZERO_END_CANOPY_CALORIC',result%canopy%phase%caloric%m0,result%canopy%phase%caloric%m1, &
   result%canopy%phase%caloric%source_in,result%canopy%phase%caloric%source_out,result%canopy%phase%caloric%source_t, &
   result%canopy%phase%caloric%transfer,result%canopy%phase%caloric%heat,result%canopy%phase%ledger%u0,result%canopy%phase%ledger%u1
 endif
 if(trim(arg)=='dry-onset-native')then
  print *,'DRY_ONSET_NATIVE_PROPOSALS',result%joint_surface_dry_onset_proposals
  if(result%joint_surface_dry_onset_proposals<1)error stop 'native onset transition unexercised'
 endif
 if(trim(arg)=='empty-ground-owner')then
  if(result%empty_ground_handbacks/=1)error stop 'empty owner handback unexercised'
  season%numerical%initial_ground_pool_owner=.false.
  call trial_b2_seasonal_interval(solver,workspace,r,atmosphere,heat_base,capacity,hp,season,winter,canopy0, &
   snowfall,-5d0,zero_seed)
  if(.not.zero_seed%produced.or.zero_seed%empty_ground_handbacks/=0)error stop 'ordinary bare control refused'
  if(any(result%water%candidate_state%pressure_head/=zero_seed%water%candidate_state%pressure_head))error stop 'empty owner rawH words'
  if(any(result%water%candidate_state%water_content/=zero_seed%water%candidate_state%water_content))error stop 'empty owner water words'
  if(any(result%heat%temperature_c/=zero_seed%heat%temperature_c))error stop 'empty owner heat words'
  if(any(result%surface%temperature/=zero_seed%surface%temperature))error stop 'empty owner surface words'
  if(any(result%canopy%phase%caloric%m1/=zero_seed%canopy%phase%caloric%m1))error stop 'empty owner canopy words'
  if(any(result%canopy%phase%ledger%u1/=zero_seed%canopy%phase%ledger%u1))error stop 'empty owner energy words'
  if(winter%surface%water%liquid/=0.or.winter%surface%water%ice/=0)error stop 'original ground changed'
  season%numerical%initial_ground_pool_owner=.true.
  print *,'EMPTY_GROUND_OWNER_RECOVERY',result%empty_ground_handbacks,result%iterations
 endif
 if(trim(arg)=='pre-supply-recovery')then
  if(result%ground_pre_supply_retries/=1)error stop 'pre-supply retry count'
  season%numerical%initial_ground_vapor_mm=0
  call trial_b2_seasonal_interval(solver,workspace,r,atmosphere,heat_base,capacity,hp,season,winter,canopy0, &
   snowfall,-5d0,zero_seed)
  if(.not.zero_seed%produced.or.zero_seed%ground_pre_supply_retries/=0)error stop 'zero-seed native control'
  if(any(result%water%candidate_state%pressure_head/=zero_seed%water%candidate_state%pressure_head))error stop 'pre-supply raw word parity'
  if(any(result%water%candidate_state%water_content/=zero_seed%water%candidate_state%water_content))error stop 'pre-supply theta word parity'
  if(any(result%heat%temperature_c/=zero_seed%heat%temperature_c))error stop 'pre-supply heat word parity'
  if(any(result%surface%temperature/=zero_seed%surface%temperature))error stop 'pre-supply surface word parity'
  if(result%ground%candidate%water%liquid/=zero_seed%ground%candidate%water%liquid)error stop 'pre-supply retained word parity'
  if(result%ground%candidate%water%temperature/=zero_seed%ground%candidate%water%temperature)error stop 'pre-supply T word parity'
  if(any(result%ground%caloric%m1/=zero_seed%ground%caloric%m1))error stop 'pre-supply inventory word parity'
  if(any(result%ground%caloric%source_in/=zero_seed%ground%caloric%source_in))error stop 'pre-supply input word parity'
  if(any(result%ground%caloric%source_out/=zero_seed%ground%caloric%source_out))error stop 'pre-supply output word parity'
  if(any(result%ground%caloric%heat/=zero_seed%ground%caloric%heat))error stop 'pre-supply heat word parity'
  season%numerical%initial_ground_vapor_mm=2
  mass=10*sum((result%water%candidate_state%water_content-r%base_state%water_content)*p%dz)+ &
   result%ground%candidate%water%liquid-1+result%surface%soil_mm-result%water%bottom_flux*step*10
  stock=1d4*sum(p%dz*((1.2d0+4.18d0*result%water%candidate_state%water_content+ &
   .0012d0*(.423d0-result%water%candidate_state%water_content))*result%heat%temperature_c- &
   (1.2d0+4.18d0*r%base_state%water_content+.0012d0*(.423d0-r%base_state%water_content))*5d0))+ &
   4180*(result%ground%candidate%water%liquid*result%ground%candidate%water%temperature-5d0)
  external=(result%surface%rn-result%surface%h-result%surface%vapor_air_w_m2- &
   result%surface%condensate_air_w_m2)*seconds+result%gas_external_j_m2- &
   result%bottom_conduction_j_m2-result%bottom_liquid_j_m2-result%runoff_enthalpy_j_m2
  if(abs(mass)>1d-7.or.abs(stock-external)>max(.02d0,seconds*1d-3))error stop 'independent pre-supply budget'
  print *,'INDEPENDENT_PRE_SUPPLY',mass,stock-external,result%ground_pre_supply_retries
 endif
 if(trim(arg)=='joint-warm'.or.trim(arg)=='empty-ground-owner'.or. &
  (trim(arg)=='joint-pool-warm'.or.trim(arg)=='joint-pool-flow'.or.trim(arg)=='joint-pool-partial').or.trim(arg)=='joint-pool-cold')then
  if(season%numerical%joint_surface_step.and.trim(arg)/='joint-pool-cold')then
   if(result%joint_surface_proposals<=0.or.result%joint_surface_isolation_checks<=0)error stop 'joint proposal unexercised'
   if(result%joint_surface_native_evaluations>64)error stop 'joint native work exceeded'
  endif
  mass=10*sum((result%water%candidate_state%water_content-r%base_state%water_content)*p%dz)+ &
   result%ground%candidate%water%liquid+result%canopy%phase%candidate%water%liquid-canopy0%water%liquid+ &
   result%surface%soil_mm+result%surface%interception_mm-result%surface%dew_mm+ &
   result%surface%transpiration_mm-result%water%bottom_flux*step*10
  if((trim(arg)=='joint-pool-warm'.or.trim(arg)=='joint-pool-flow'.or.trim(arg)=='joint-pool-partial').or.trim(arg)=='joint-pool-cold')mass=mass+result%ground%candidate%water%ice- &
   winter%surface%water%liquid-winter%surface%water%ice-atmosphere%rain_mm+result%ground%runoff
  stock=1d4*sum(p%dz*((1.2d0+4.18d0*result%water%candidate_state%water_content+ &
   .0012d0*(.423d0-result%water%candidate_state%water_content))*result%heat%temperature_c- &
   (1.2d0+4.18d0*r%base_state%water_content+.0012d0*(.423d0-r%base_state%water_content))*heat_base%temperature0)) &
   +4180*(result%canopy%phase%candidate%water%liquid*result%canopy%phase%candidate%water%temperature- &
    canopy0%water%liquid*canopy0%water%temperature)
  if((trim(arg)=='joint-pool-warm'.or.trim(arg)=='joint-pool-flow'.or.trim(arg)=='joint-pool-partial').or.trim(arg)=='joint-pool-cold')stock=stock+4180*(result%ground%candidate%water%liquid* &
   result%ground%candidate%water%temperature-winter%surface%water%liquid*winter%surface%water%temperature)+ &
   result%ground%candidate%water%ice*(-333580d0+2100*result%ground%candidate%water%temperature)- &
   winter%surface%water%ice*(-333580d0+2100*winter%surface%water%temperature)
  external=(result%surface%rn-result%surface%h-result%surface%vapor_air_w_m2- &
   result%surface%condensate_air_w_m2)*seconds+result%gas_external_j_m2- &
   result%bottom_conduction_j_m2-result%bottom_liquid_j_m2
  if((trim(arg)=='joint-pool-warm'.or.trim(arg)=='joint-pool-flow'.or.trim(arg)=='joint-pool-partial').or.trim(arg)=='joint-pool-cold')external=external+4180*atmosphere%rain_mm*atmosphere%rain_temperature_c- &
   result%runoff_enthalpy_j_m2
  if(abs(mass)>1d-7.or.abs(stock-external)>max(.02d0,seconds*1d-3))error stop 'independent joint budget'
  print *,'INDEPENDENT_JOINT_WARM',mass,stock-external
  if((trim(arg)=='joint-pool-warm'.or.trim(arg)=='joint-pool-flow'.or.trim(arg)=='joint-pool-partial'))then
   if(result%ground%candidate%water%liquid<=0.or.result%ground%candidate%water%ice/=0)error stop 'warm pool endpoint missing'
   if(season%numerical%joint_surface_step.and.result%joint_surface_pool_checks<=0)error stop 'native pool check unexercised'
   if(result%joint_surface_pool_checks>128)error stop 'native pool work exceeded'
   if(trim(arg)=='joint-pool-flow'.and.season%numerical%joint_surface_step)then
    if(result%joint_surface_branch_rejections<1)error stop 'native pool refusal unexercised'
   endif
   if(winter%surface%water%liquid/=1.or.winter%surface%water%temperature/=15)error stop 'joint changed original pool'
   if(canopy0%water%liquid/=merge(.05d0,.2d0,trim(arg)=='joint-pool-partial').or.canopy0%water%temperature/=15) &
    error stop 'joint changed original canopy'
   if(trim(arg)=='joint-pool-partial'.and.result%surface%transpiration_mm<=0)error stop 'pool active root unexercised'
   print *,'INDEPENDENT_JOINT_POOL',mass,stock-external,result%joint_surface_pool_checks, &
    result%ground%candidate%water%liquid,result%ground%candidate%water%temperature
  endif
  if(trim(arg)=='joint-pool-cold')then
   if(result%ground%candidate%water%ice<=0)error stop 'cold pool control lost ice'
   if(result%joint_surface_proposals/=0.or.result%joint_surface_pool_checks/=0)error stop 'cold phase admitted warm proposal'
   print *,'INDEPENDENT_JOINT_COLD_POOL',mass,stock-external,result%ground%candidate%water%ice
  endif
 endif
 if(trim(arg)=='hot-domain')then
  if(result%surface%temperature(3)<=50.or.result%surface%temperature(3)>58)error stop 'hot native skin outside declared interval'
  mass=10*sum((result%water%candidate_state%water_content-r%base_state%water_content)*p%dz)+ &
   result%surface%soil_mm-result%water%bottom_flux*step*10
  stock=1d4*sum(p%dz*((1.2d0+4.18d0*result%water%candidate_state%water_content+ &
   .0012d0*(.423d0-result%water%candidate_state%water_content))*result%heat%temperature_c- &
   (1.2d0+4.18d0*r%base_state%water_content+.0012d0*(.423d0-r%base_state%water_content))*heat_base%temperature0))
  external=(result%surface%rn-result%surface%h-result%surface%vapor_air_w_m2- &
   result%surface%condensate_air_w_m2)*seconds+result%gas_external_j_m2- &
   result%bottom_conduction_j_m2-result%bottom_liquid_j_m2
  if(abs(mass)>1d-7.or.abs(stock-external)>max(.02d0,seconds*1d-3))error stop 'independent declared hot budget'
  print *,'INDEPENDENT_HOT_SURFACE',mass,stock-external
  print *,'HOT_DECLARED_SURFACE',result%surface%temperature(3),result%water_residual_mm,result%whole_enthalpy_residual_j_m2
 endif
 if(trim(arg)=='canopy-nullspace')then
  if(season%numerical%certify_canopy_exchange.and..not.result%canopy_exchange_certificate_used)error stop 'native exchange certificate unused'
  if(result%canopy%phase%candidate%water%liquid<=0)error stop 'positive microstore erased'
  if(any(result%heat%ice_theta/=0).or.result%canopy%phase%candidate%water%ice/=0)error stop 'warm nullspace phase changed'
  mass=10*sum((result%water%candidate_state%water_content-r%base_state%water_content)*p%dz)+ &
   result%ground%candidate%water%liquid+result%canopy%phase%candidate%water%liquid-canopy0%water%liquid+ &
   result%surface%soil_mm+result%surface%interception_mm-result%surface%dew_mm+ &
   result%surface%transpiration_mm+result%ground%runoff-result%water%bottom_flux*step*10
  if(abs(mass)>1d-7)error stop 'independent observable water'
  stock=1d4*sum(p%dz*((1.2d0+4.18d0*result%water%candidate_state%water_content+ &
   .0012d0*(.423d0-result%water%candidate_state%water_content))*result%heat%temperature_c- &
   (1.2d0+4.18d0*r%base_state%water_content+.0012d0*(.423d0-r%base_state%water_content))*25d0))+ &
   4180*(result%ground%candidate%water%liquid*result%ground%candidate%water%temperature+ &
   result%canopy%phase%candidate%water%liquid*result%canopy%phase%candidate%water%temperature- &
   canopy0%water%liquid*canopy0%water%temperature)
  external=(result%surface%rn-result%surface%h-result%surface%vapor_air_w_m2- &
   result%surface%condensate_air_w_m2)*seconds-result%bottom_conduction_j_m2-result%bottom_liquid_j_m2+ &
   result%gas_external_j_m2-result%runoff_enthalpy_j_m2
  if(abs(stock-external)>max(.02d0,seconds*1d-3))error stop 'independent observable caloric'
  print *,'INDEPENDENT_OBSERVABLE_CANOPY',mass,stock-external,result%canopy%phase%candidate%water%liquid
 endif
 if(trim(arg)=='supply-recovery'.and.result%ground_supply_retries<=0)error stop 'supply recovery not exercised'
 if(trim(arg)=='supply-recovery')then
  if(any(result%heat%ice_theta/=0).or.result%ground%candidate%water%ice/=0.or. &
   result%canopy%phase%candidate%water%ice/=0)error stop 'warm supply fixture phase changed'
  mass=10*sum((result%water%candidate_state%water_content-r%base_state%water_content)*p%dz)+ &
   result%ground%candidate%water%liquid-1d-10+result%canopy%phase%candidate%water%liquid-1 &
   -atmosphere%rain_mm+result%ground%runoff+result%surface%soil_mm+ &
   result%surface%interception_mm-result%surface%dew_mm+result%surface%transpiration_mm-result%water%bottom_flux*step*10
  if(abs(mass)>1d-7)error stop 'independent supply water budget'
  stock=1d4*sum(p%dz*((1.2d0+4.18d0*result%water%candidate_state%water_content+ &
   .0012d0*(.423d0-result%water%candidate_state%water_content))*result%heat%temperature_c- &
   (1.2d0+4.18d0*r%base_state%water_content+.0012d0*(.423d0-r%base_state%water_content))*15d0))+ &
   4180*(result%ground%candidate%water%liquid*result%ground%candidate%water%temperature-1d-10*15+ &
   result%canopy%phase%candidate%water%liquid*result%canopy%phase%candidate%water%temperature-15)
  external=(result%surface%rn-result%surface%h-result%surface%vapor_air_w_m2- &
   result%surface%condensate_air_w_m2)*seconds+atmosphere%rain_mm*4180*15- &
   result%bottom_conduction_j_m2-result%bottom_liquid_j_m2+result%gas_external_j_m2- &
   result%ground%runoff*result%ground%liquid_specific_j_kg
  if(abs(stock-external)>max(.02d0,seconds*1d-3))error stop 'independent supply caloric budget'
  print *,'INDEPENDENT_SUPPLY_RECOVERY',mass,stock-external,result%ground_supply_retries
 endif
 if(trim(arg)=='continuous-fog'.or.trim(arg)=='frozen-column')then
  if(result%surface%dry_condensation_mm<=0.or.result%surface%condensate_air_mm<=0)error stop 'nondegenerate native phase streams missing'
  mass=10*sum((result%water%candidate_state%water_content-r%base_state%water_content)*p%dz)+ &
   result%ground%candidate%water%liquid+result%ground%candidate%water%ice-20+ &
   result%canopy%phase%candidate%water%liquid+result%canopy%phase%candidate%water%ice-.1d0- &
   atmosphere%rain_mm-snowfall+result%surface%soil_mm+result%surface%interception_mm-result%surface%dew_mm+ &
   result%surface%transpiration_mm+result%ground%runoff-result%water%bottom_flux*step*10
  if(abs(mass)>1d-7)error stop 'independent cold pool water budget'
  stock=1d4*sum(p%dz*(1.2d0*(result%heat%temperature_c-heat_base%temperature0)+ &
   4.18d0*(result%heat%liquid_theta*result%heat%temperature_c-winter%liquid_theta*heat_base%temperature0)+ &
   result%heat%ice_theta*(-333.58d0+2.1d0*result%heat%temperature_c)- &
   winter%ice_theta*(-333.58d0+2.1d0*heat_base%temperature0)+ &
   .0012d0*((.423d0-result%water%candidate_state%water_content)*result%heat%temperature_c- &
   (.423d0-r%base_state%water_content)*heat_base%temperature0)))+ &
   4180*(result%ground%candidate%water%liquid*result%ground%candidate%water%temperature+ &
   result%canopy%phase%candidate%water%liquid*result%canopy%phase%candidate%water%temperature)+ &
   result%ground%candidate%water%ice*(-333580+2100*result%ground%candidate%water%temperature)+ &
   result%canopy%phase%candidate%water%ice*(-333580+2100*result%canopy%phase%candidate%water%temperature)- &
   20.1d0*(-333580-4200)
  external=(result%surface%rn-result%surface%h-result%surface%vapor_air_w_m2- &
   result%surface%condensate_air_w_m2)*seconds+result%rain_enthalpy_j_m2+result%snow_enthalpy_j_m2- &
   result%bottom_conduction_j_m2-result%bottom_liquid_j_m2+result%gas_external_j_m2-result%runoff_enthalpy_j_m2
  if(abs(stock-external)>max(.02d0,seconds*1d-4))error stop 'independent cold pool caloric budget'
  print *,'INDEPENDENT_COLD_POOL',mass,stock-external
 endif
 if(trim(arg)=='root-cycle')then
  if(.not.result%root_hydraulic_relaxation_active)error stop 'root relaxation not exercised'
  if(result%root_endpoint_error_mm>1d-8)error stop 'raw candidate root mismatch'
  mass=10*sum((result%water%candidate_state%water_content-r%base_state%water_content)*p%dz)+ &
   result%ground%candidate%water%liquid+result%ground%candidate%water%ice-20+ &
   result%canopy%phase%candidate%water%liquid+result%canopy%phase%candidate%water%ice-0d0- &
   atmosphere%rain_mm-snowfall+result%surface%soil_mm+result%surface%interception_mm-result%surface%dew_mm+ &
   result%surface%transpiration_mm+result%ground%runoff-result%water%bottom_flux*step*10
  if(abs(mass)>1d-7)error stop 'independent cold pool water budget'
  stock=1d4*sum(p%dz*(1.2d0*(result%heat%temperature_c-heat_base%temperature0)+ &
   4.18d0*(result%heat%liquid_theta*result%heat%temperature_c-winter%liquid_theta*heat_base%temperature0)+ &
   result%heat%ice_theta*(-333.58d0+2.1d0*result%heat%temperature_c)- &
   winter%ice_theta*(-333.58d0+2.1d0*heat_base%temperature0)+ &
   .0012d0*((.423d0-result%water%candidate_state%water_content)*result%heat%temperature_c- &
   (.423d0-r%base_state%water_content)*heat_base%temperature0)))+ &
   4180*(result%ground%candidate%water%liquid*result%ground%candidate%water%temperature+ &
   result%canopy%phase%candidate%water%liquid*result%canopy%phase%candidate%water%temperature)+ &
   result%ground%candidate%water%ice*(-333580+2100*result%ground%candidate%water%temperature)+ &
   result%canopy%phase%candidate%water%ice*(-333580+2100*result%canopy%phase%candidate%water%temperature)- &
   20d0*(-333580-4200)
  external=(result%surface%rn-result%surface%h-result%surface%vapor_air_w_m2- &
   result%surface%condensate_air_w_m2)*seconds+result%rain_enthalpy_j_m2+result%snow_enthalpy_j_m2- &
   result%bottom_conduction_j_m2-result%bottom_liquid_j_m2+result%gas_external_j_m2-result%runoff_enthalpy_j_m2
  if(abs(stock-external)>max(.02d0,seconds*1d-4))error stop 'independent cold pool caloric budget'
  print *,'INDEPENDENT_ROOT_FIXED_POINT',mass,stock-external
 endif
 if(trim(arg)=='capacity-release'.or.trim(arg)=='capacity-ice-release'.or.trim(arg)=='capacity-zero-release')then
  if(.not.result%capacity_release%released.or..not.result%capacity_release%ledger%admissible)error stop 'capacity release unused'
  if(result%capacity_release%candidate%water%temperature/=canopy0%water%temperature)error stop 'capacity donor changed'
  mass=10*sum((result%water%candidate_state%water_content-r%base_state%water_content)*p%dz)+ &
   result%ground%candidate%water%liquid+result%ground%candidate%water%ice- &
   winter%surface%water%liquid-winter%surface%water%ice+ &
   result%canopy%phase%candidate%water%liquid+result%canopy%phase%candidate%water%ice- &
   canopy0%water%liquid-canopy0%water%ice-atmosphere%rain_mm-snowfall+ &
   result%surface%soil_mm+result%surface%interception_mm-result%surface%dew_mm+ &
   result%surface%transpiration_mm+result%ground%runoff-result%water%bottom_flux*step*10
  if(abs(mass)>1d-7)error stop 'independent capacity event water'
  stock=1d4*sum(p%dz*(1.2d0*(result%heat%temperature_c-heat_base%temperature0)+ &
   4.18d0*(result%heat%liquid_theta*result%heat%temperature_c-winter%liquid_theta*heat_base%temperature0)+ &
   result%heat%ice_theta*(-333.58d0+2.1d0*result%heat%temperature_c)- &
   winter%ice_theta*(-333.58d0+2.1d0*heat_base%temperature0)+ &
   .0012d0*((.423d0-result%water%candidate_state%water_content)*result%heat%temperature_c- &
   (.423d0-r%base_state%water_content)*heat_base%temperature0)))+ &
   4180*(result%ground%candidate%water%liquid*result%ground%candidate%water%temperature+ &
   result%canopy%phase%candidate%water%liquid*result%canopy%phase%candidate%water%temperature- &
   winter%surface%water%liquid*winter%surface%water%temperature-canopy0%water%liquid*canopy0%water%temperature)+ &
   result%ground%candidate%water%ice*(-333580+2100*result%ground%candidate%water%temperature)+ &
   result%canopy%phase%candidate%water%ice*(-333580+2100*result%canopy%phase%candidate%water%temperature)- &
   winter%surface%water%ice*(-333580+2100*winter%surface%water%temperature)- &
   canopy0%water%ice*(-333580+2100*canopy0%water%temperature)
  external=(result%surface%rn-result%surface%h-result%surface%vapor_air_w_m2- &
   result%surface%condensate_air_w_m2)*seconds+result%rain_enthalpy_j_m2+result%snow_enthalpy_j_m2- &
   result%bottom_conduction_j_m2-result%bottom_liquid_j_m2+result%gas_external_j_m2-result%runoff_enthalpy_j_m2
  if(abs(stock-external)>max(.02d0,seconds*1d-4))error stop 'independent capacity event caloric'
  print *,'INDEPENDENT_CAPACITY_EVENT',mass,stock-external,result%capacity_release%enthalpy_out_j_m2
 endif
 if(trim(cache_arg)=='reference-surface'.or.trim(cache_arg)=='previous-surface'.or. &
  trim(heat_arg)=='reference-heat'.or.trim(heat_arg)=='previous-heat')then
  print *,'SURFACE_NUMERICAL_METRICS',result%surface_cpu_s,result%water_cpu_s,result%heat_cpu_s
  print *,'HEAT_NEWTON_WORK',result%heat_newton_iterations
  print *,'SOIL_PHASE_COMPARE',result%heat%liquid_theta,result%heat%ice_theta
  print *,'SURFACE_PHYSICAL_COMPARE',result%heat%temperature_c,result%ground%candidate%water%liquid, &
   result%ground%candidate%water%ice,result%ground%candidate%water%temperature, &
   result%canopy%phase%candidate%water%liquid,result%canopy%phase%candidate%water%ice, &
   result%canopy%phase%candidate%water%temperature,result%surface%soil_mm,result%surface%interception_mm-result%surface%dew_mm, &
   sum(result%surface%root_sink_cm_day)*step*10,result%surface%transpiration_mm,result%surface%condensate_air_mm
 endif
 if(trim(arg)=='pond-overflow')then
  if(result%ground%runoff<=0)error stop 'actual runoff missing'
  if(result%ground%pond_liquid/=2.or.result%water%candidate_state%ponding_depth/=.2d0)error stop 'native pond head cap mismatch'
  delta=workspace%converged_surface_result%runoff_depth*10-result%ground%runoff
  if(abs(delta)>1d-7)error stop 'native boundary versus PW31 runoff mismatch'
  mass=10*sum((result%water%candidate_state%water_content-r%base_state%water_content)*p%dz)+ &
   result%ground%candidate%water%liquid-1-atmosphere%rain_mm+result%ground%runoff+ &
   result%surface%soil_mm-result%water%bottom_flux*step*10
  if(abs(mass)>1d-7)error stop 'independent capped-pond water budget'
  stock=1d4*sum(p%dz*((1.2d0+4.18d0*result%water%candidate_state%water_content+ &
   .0012d0*(.423d0-result%water%candidate_state%water_content))*result%heat%temperature_c- &
   (1.2d0+4.18d0*r%base_state%water_content+.0012d0*(.423d0-r%base_state%water_content))*5d0))+ &
   4180*(result%ground%candidate%water%liquid*result%ground%candidate%water%temperature-5d0)
  external=(result%surface%rn-result%surface%h-result%surface%vapor_air_w_m2)*seconds+ &
   atmosphere%rain_mm*4180*5-result%bottom_conduction_j_m2-result%bottom_liquid_j_m2+ &
   result%gas_external_j_m2-result%ground%runoff*result%ground%liquid_specific_j_kg
  if(abs(stock-external)>max(.02d0,seconds*1d-3))error stop 'independent capped-pond caloric budget'
  print *,'INDEPENDENT_CAPPED_POND',mass,stock-external,delta,result%ground%runoff
 endif

 ! Every returned component must stage, including absent canopy's empty E13.
 canopy_base_state=winter;canopy_base_state%surface=canopy0
 seed%produced=result%heat%produced;seed%liquid_theta=result%heat%liquid_theta;seed%ice_theta=result%heat%ice_theta
 call stage_b2_winter_candidate(canopy_base_state,seed,result%canopy%phase,seconds,canopy_staged,status)
 if(status/=B2_WS_OK)error stop 'native canopy component did not stage'
 call trial_b2_seasonal_interval(solver,workspace,r,atmosphere,heat_base,capacity,hp,season,winter,canopy0, &
  snowfall,-5d0,again)
 if(.not.again%produced)error stop 'discarded seasonal retry'
 if(trim(arg)=='empty-ground-owner')then
  if(result%empty_ground_handbacks/=again%empty_ground_handbacks)error stop 'empty owner repeated work'
  if(any(result%water%candidate_state%pressure_head/=again%water%candidate_state%pressure_head))error stop 'empty owner repeated rawH'
  if(result%canopy%phase%candidate%water%ice/=again%canopy%phase%candidate%water%ice)error stop 'empty owner repeated canopy ice'
 endif
 if(trim(arg)=='pre-supply-recovery')then
  if(result%ground_pre_supply_retries/=again%ground_pre_supply_retries)error stop 'pre-supply repeated retry'
  if(any(result%water%candidate_state%pressure_head/=again%water%candidate_state%pressure_head))error stop 'pre-supply repeat raw H'
  if(any(result%surface%temperature/=again%surface%temperature))error stop 'pre-supply repeat surface'
 endif
 if(season%numerical%joint_surface_step)then
  if(any(r%base_state%pressure_head/=saved_request%base_state%pressure_head))error stop 'joint mutated original H'
  if(any(r%base_state%water_content/=saved_request%base_state%water_content))error stop 'joint mutated original water'
  if(any(result%water%candidate_state%pressure_head/=again%water%candidate_state%pressure_head))error stop 'joint repeated raw H'
  if(any(result%surface%temperature/=again%surface%temperature))error stop 'joint repeated surface'
  if(result%canopy%phase%candidate%water%liquid/=again%canopy%phase%candidate%water%liquid)error stop 'joint repeated canopy'
  if(result%joint_surface_native_evaluations/=again%joint_surface_native_evaluations)error stop 'joint repeated work'
  if(result%root_endpoint_error_mm/=again%root_endpoint_error_mm)error stop 'joint repeated endpoint'
  if(result%joint_surface_pool_checks/=again%joint_surface_pool_checks)error stop 'joint repeated pool work'
  if(result%ground%candidate%water%liquid/=again%ground%candidate%water%liquid)error stop 'joint repeated ground'
  if(result%ground%candidate%water%temperature/=again%ground%candidate%water%temperature)error stop 'joint repeated ground T'
 endif
 if(any(result%heat%temperature_c/=again%heat%temperature_c))error stop 'seasonal repeat temperature'
 if(trim(arg)=='hot-domain')then
  if(any(result%water%candidate_state%pressure_head/=again%water%candidate_state%pressure_head))error stop 'hot repeated raw H'
  if(result%surface%temperature(3)/=again%surface%temperature(3))error stop 'hot repeated skin'
 endif
 if(result%ground%candidate%water%ice/=again%ground%candidate%water%ice)error stop 'seasonal repeat snow'
 if(season%numerical%certify_canopy_exchange)then
  if(result%canopy_exchange_certificate_used.neqv.again%canopy_exchange_certificate_used)error stop 'repeat certificate flag'
  if(result%canopy%phase%candidate%water%liquid/=again%canopy%phase%candidate%water%liquid)error stop 'repeat certified microstore'
  if(result%canopy%phase%candidate%water%temperature/=again%canopy%phase%candidate%water%temperature)error stop 'repeat certified nativeT'
  if(result%canopy_exchange_root_defect_mm/=again%canopy_exchange_root_defect_mm)error stop 'repeat certificate root'
 endif
 if(season%release_canopy_capacity)then
  if(result%capacity_release%released.neqv.again%capacity_release%released)error stop 'repeat capacity event'
  if(result%capacity_release%enthalpy_out_j_m2/=again%capacity_release%enthalpy_out_j_m2)error stop 'repeat capacity enthalpy'
  if(result%ground%candidate%snow_ice/=again%ground%candidate%snow_ice)error stop 'repeat capacity snow origin'
  if(result%canopy%phase%candidate%water%liquid/=again%canopy%phase%candidate%water%liquid)error stop 'repeat capacity liquid'
  if(result%canopy%phase%candidate%water%ice/=again%canopy%phase%candidate%water%ice)error stop 'repeat capacity ice'
 endif
 if(trim(arg)=='root-cycle')then
  if(any(result%water%candidate_state%pressure_head/=again%water%candidate_state%pressure_head))error stop 'root repeated raw H'
  if(any(result%surface%root_sink_cm_day/=again%surface%root_sink_cm_day))error stop 'root repeated sink'
  if(result%root_endpoint_error_mm/=again%root_endpoint_error_mm)error stop 'root repeated endpoint'
 endif
 print *, 'B2_NATIVE_SEASONAL_FULL_RICHARDS=PASS',result%heat%temperature_c, &
 result%ground%candidate%water%temperature,result%canopy%phase%candidate%water%temperature
contains
 subroutine configure_parameters(parameters, cofgen)
    type(soil_water_parameter_set_t), target, intent(out) :: parameters
    real(real64), intent(out) :: cofgen(24,4)
    integer :: i

    parameters%parameter_set_id = 380038_int64
    parameters%active_nodes = 4
    allocate(parameters%z(4), parameters%dz(4), parameters%node_distance(4))
    parameters%z = [-5d0,-15d0,-25d0,-35d0]
    parameters%dz = 10d0
    parameters%node_distance = [5d0,10d0,10d0,10d0]
    cofgen = 0.0_real64
    do i = 1, 4
      cofgen(1,i)=0.032_real64; cofgen(2,i)=0.423_real64; cofgen(3,i)=4.75_real64
      cofgen(4,i)=0.0135_real64; cofgen(5,i)=0.365_real64; cofgen(6,i)=1.455_real64
      cofgen(7,i)=1.0_real64-1.0_real64/cofgen(6,i); cofgen(8,i)=cofgen(4,i)
      cofgen(9,i)=0.0_real64; cofgen(10,i)=cofgen(3,i); cofgen(11,i)=0.999_real64
      cofgen(12,i)=0.99_real64*cofgen(3,i); cofgen(22,i)=-1.0e6_real64; cofgen(23,i)=1.0e-12_real64
    end do
 end subroutine configure_parameters
 subroutine setup_heat(n,seconds,r)
  integer,intent(in)::n
  real(real64),intent(in)::seconds
  type(soil_energy08_request_t),intent(out)::r
  integer::i,status
  r=soil_energy08_request_t()
  allocate(r%material(n),r%dz(n),r%water0(n),r%water1(n),r%temperature0(n),r%conductance(n-1))
  allocate(r%water_face(n+1),r%gas_face(n+1),r%water_in(n),r%water_out(n),r%gas_in(n),r%gas_out(n))
  allocate(r%water_source_t(n),r%gas_source_t(n),r%water_source_available(n),r%gas_source_available(n))
  do i=1,n
   call initialize_linear_mixture_sensible_storage_parameters(.423d0,1.2d0,4.18d0,.0012d0,0d0,r%material(i),status)
   if(status/=0)stop 10
  enddo
  r%dz=1;r%water0=.2d0;r%water1=r%water0;r%temperature0=15
  r%conductance=.000075d0*seconds
  r%contact=.00015d0*seconds;r%contact_t=15;r%contact_available=.true.;r%heat_available=.true.
  r%water_face=0;r%gas_face=0;r%water_in=0;r%water_out=0;r%gas_in=0;r%gas_out=0
  r%water_source_t=0;r%gas_source_t=0;r%water_source_available=.false.;r%gas_source_available=.false.
 end subroutine
end program
