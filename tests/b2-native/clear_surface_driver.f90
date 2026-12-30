! Focused unchanged-law clear-air diagnostic reduction, not a regional replay.
program clear_surface_driver
 use iso_fortran_env,only:real64,output_unit
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 implicit none
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::y,root,bisection
 type(b2_phase_pool_parameters_t)::p
 real(real64)::land,started,reference_cpu,interpolated_cpu
 p%phase%available=.true.;p%phase%owner='focused native dry dew'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=100;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.25d0;p%ice_k=2.2d0;p%water_k=.6d0
 r%air_phase_parameters=p;r%dew_model=1;r%saturation_model=2
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%ground_phase_active=.true.;r%ground_ice=.true.;r%ground_vapor_capacity_mm=10
 r%ground_temperature_c=-1;r%canopy_phase_active=.true.;r%canopy_ice=.true.;r%canopy_temperature_c=0
 r%seconds=60;r%air_c=4;r%air_q=.0043d0;r%sw_down=0;r%lw_down=300
 r%lai=3;r%cover=.8d0;r%canopy_capacity_mm=1;r%storage_mm=.08d0;r%stomatal=100
 r%ra=100;r%rb=60;r%rf=100
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-9000d0];r%hydraulic%water_content=[.3d0]
 r%root_donor_c=[-2d0]
 r%root_parameters%active_nodes=1;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
 r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
 r%root_request%rooted_nodes=1;r%root_request%cumulative_root_fraction=[0d0,1d0]
 allocate(r%root_configuration)
 r%root_configuration%drought_switch=1;r%root_configuration%rooted_nodes=1
 r%root_configuration%feddes=r%root_parameters;r%root_configuration%feddes_request=r%root_request
 r%root_configuration%root_cumulative_fraction=r%root_request%cumulative_root_fraction
 r%prepare_root_environment=.true.

 r%lw_down=320;r%air_condensate_export=.true.
 call trial_b2_shared_surface(r,y)
 if(.not.y%produced.or.y%condensate_air_mm/=0)error stop 'clear native fixture'
 call trace_b2_clear_air_reduction(r,output_unit,y%temperature,root)
 if(.not.root%produced.or.root%condensate_air_mm/=0)error stop 'clear diagnostic missing certified root'
 if(maxval(abs(root%residual))>=1d-5)error stop 'original raw certificate'
 land=root%interception_mm+root%soil_mm+root%transpiration_mm-root%dew_mm
 if(abs(land-root%reference_vapor_mm)>1d-9)error stop 'clear exterior water'
 if(abs(sum(root%vapor_surface_w_m2)+root%surface_sensible_w_m2-root%h-root%vapor_air_w_m2)>1d-5) &
  error stop 'clear independent node enthalpy'
 r%lai=0;r%cover=0;r%storage_mm=0;r%canopy_capacity_mm=0;r%stomatal=0
 r%canopy_phase_active=.false.;r%canopy_water_temperature0_c=-.07d0;r%air_q=.002d0
 call trial_b2_shared_surface(r,y)
 if(.not.y%produced.or.y%condensate_air_mm/=0)error stop 'bare clear native fixture'
 call trace_b2_clear_air_reduction(r,output_unit,y%temperature,root)
 if(.not.root%produced.or.root%condensate_air_mm/=0)error stop 'bare clear certified root'
 if(maxval(abs(root%residual))>=1d-5.or.root%transpiration_mm/=0.or.root%interception_mm/=0) &
  error stop 'bare original native gates'
 ! Actual Jan9 Bratislava atmospheric boundary. One inactive native root cell
 ! isolates the numerical surface (not the original full soil/crop trajectory).
 r%seconds=3600;r%air_c=-5.9794808295930579d0;r%air_q=.0017267251387238503d0
 r%pressure_pa=100877.4375d0;r%air_density=1.3139880118273992d0
 r%lw_down=210.93927083333332d0;r%sw_down=0
 r%cover=.28387460881418047d0;r%lai=.742d0;r%storage_mm=.006943921026130043d0
 r%canopy_capacity_mm=.21072800000000003d0;r%stomatal=151.65452830188676d0
 r%ground_temperature_c=-2.9181836509621757d0;r%ground_bare_soil=.true.
 r%ground_vapor_capacity_mm=.0005510604245269555d0
 r%ground_albedo=.15d0;r%ground_emissivity=.98d0;r%boesten_parameters%cofred=.54d0
 r%canopy_phase_active=.true.;r%canopy_ice=.true.;r%canopy_temperature_c=-9.6334851315843899d0
 r%dynamic_transfer=.true.;r%transfer_parameters%bonan_ground_and_beta=.true.
 r%transfer_parameters%height_m=.12d0;r%transfer_parameters%reference_height_m=28.663197801595224d0
 r%transfer_parameters%source_height_m=.09476d0;r%transfer_parameters%wind_m_s=1.4458385573087251d0
 r%transfer_parameters%lai=r%lai;r%transfer_parameters%leaf_width_m=.05d0
 r%transfer_parameters%ground_air_layer_reference_m=.05d0;r%transfer_parameters%blh_m=24.879638671875d0
 call trial_b2_shared_surface(r,y,reduced_search_enabled=.false.)
 if(y%produced)error stop 'fixture needs measured failed full Newton control'
 r%reduced_bisection_reference=.true.
 call cpu_time(started);call trial_b2_shared_surface(r,bisection)
 call cpu_time(reference_cpu);reference_cpu=reference_cpu-started
 if(.not.bisection%produced.or.bisection%condensate_air_mm/=0)error stop 'bisection native reference'
 r%reduced_bisection_reference=.false.
 call cpu_time(started)
 call trial_b2_shared_surface(r,y)
 call cpu_time(interpolated_cpu);interpolated_cpu=interpolated_cpu-started
 if(.not.y%produced.or.y%solver_attempt/=4.or.y%condensate_air_mm/=0.or.y%dry_condensation_mm<=0) &
  error stop 'original clear graph numerical safeguard'
 if(maxval(abs(y%residual))>=1d-5)error stop 'clear safeguard raw gates'
 if(y%dry_condensation_branch/=bisection%dry_condensation_branch.or. &
  y%dry_phase_class/=bisection%dry_phase_class)error stop 'interpolation changed physical branch'
 print '(a)','REDUCED_COMPARISON_FIELDS reference_evaluations interpolated_evaluations reference_cpu_s interpolated_cpu_s '// &
  'max_temperature_difference_C node_q_difference_kg_kg max_vapor_enthalpy_difference_W_m2 dry_condensation_difference_mm'
 print *, 'REDUCED_COMPARISON',bisection%reduced_probe_evaluations,y%reduced_probe_evaluations,reference_cpu,interpolated_cpu, &
  maxval(abs(y%temperature-bisection%temperature)),y%node_q-bisection%node_q, &
  maxval(abs(y%vapor_surface_w_m2-bisection%vapor_surface_w_m2)),y%dry_condensation_mm-bisection%dry_condensation_mm
 call trial_b2_shared_surface(r,root)
 if(.not.root%produced.or.any(root%temperature/=y%temperature).or.root%node_q/=y%node_q) &
  error stop 'clear safeguard repeated pure trial'
 ! Actual Lemvig bare Jan11 boundary: raw Newton is small but violates the
 ! original clear saturation gate; the competing fog candidate has C<0.
 r%seconds=7.03125d0;r%air_c=.52367712005212752d0;r%air_q=.0037689567543566227d0
 r%pressure_pa=103283.09375d0;r%air_density=1.3117248645032757d0;r%lw_down=245.29246527777778d0
 r%lai=0;r%cover=0;r%storage_mm=0;r%canopy_capacity_mm=0;r%stomatal=0
 r%canopy_phase_active=.false.;r%ground_bare_soil=.false.;r%ground_albedo=.65d0
 r%ground_temperature_c=-3.0197830284610787d0;r%ground_vapor_capacity_mm=1.9674956702674136d0
 r%transfer_parameters%canopy_active=.false.;r%transfer_parameters%lai=0
 r%transfer_parameters%height_m=0;r%transfer_parameters%source_height_m=0;r%transfer_parameters%leaf_width_m=0
 r%transfer_parameters%reference_height_m=29.469923694064757d0
 r%transfer_parameters%wind_m_s=.24032127049641333d0;r%transfer_parameters%blh_m=68.6904296875d0
 r%transfer_parameters%ground_air_layer_reference_m=0
 call trial_b2_shared_surface(r,y,reduced_search_enabled=.false.)
 if(y%produced)error stop 'bare fixture needs original regime refusal'
 call trial_b2_shared_surface(r,y)
 print *, 'BARE_REGIME_RESULT',y%produced,y%status,y%solver_attempt,y%solver_reason,y%temperature,y%node_q,y%condensate_air_mm,y%residual
 if(.not.y%produced.or.y%solver_attempt<=1.or.y%condensate_air_mm/=0)error stop 'bare clear regime safeguard'
 if(maxval(abs(y%residual))>=1d-5)error stop 'bare clear original raw gates'
 print '(a)','B2_NATIVE_CLEAR_AIR_REDUCTION=PASS'
end program
