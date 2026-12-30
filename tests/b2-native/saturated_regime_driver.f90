! PARTIAL scalar-context inactive-Feddes fixture, NOT the actual shrub ar.
! Actual shrub H/theta/RLD/O2/rootdonors/Boesten are NOT reconstructed here.
program saturated_regime_driver
 use iso_fortran_env,only:real64
 use mod_b2_shared_surface_energy
 implicit none
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::old,y,again,bad
 real(real64)::seed(5)
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%seconds=7.03125d0;r%air_c=22.677474388096186d0;r%air_q=.013411226682364941d0
 r%pressure_pa=98628.484375d0;r%air_density=1.1520540845448031d0;r%lw_down=391.56465277777778d0
 r%cover=.39439899049561622d0;r%lai=1.1145197998026064;r%storage_mm=.051450902237009273d0
 r%canopy_capacity_mm=.31652362314394022d0;r%stomatal=108.89672383641039d0;r%ground_phase_active=.true.;r%ground_bare_soil=.true.
 r%ground_temperature_c=24.826106924876846d0;r%ground_vapor_capacity_mm=.00016986674112569225d0
 r%rain_mm=.00019531250000000001d0;r%canopy_phase_precip_mm=.000077031052831175051d0
 r%canopy_phase_active=.true.;r%canopy_temperature_c=21.459165018313445d0
 r%saturation_model=2;r%dew_model=1;r%air_condensate_export=.true.
 allocate(r%air_phase_parameters)
 r%air_phase_parameters%phase%available=.true.;r%air_phase_parameters%phase%owner='CONTROLLED-ONE-INACTIVE-ROOT'
 r%air_phase_parameters%phase%ice_cp=2100;r%air_phase_parameters%phase%tmin=-50;r%air_phase_parameters%phase%tmax=50
 r%air_phase_parameters%retention=.05d0;r%air_phase_parameters%pond_capacity=2
 r%air_phase_parameters%snow_density=200;r%air_phase_parameters%ice_density=917;r%air_phase_parameters%water_density=1000
 r%air_phase_parameters%snow_k=.2d0;r%air_phase_parameters%ice_k=2.2d0;r%air_phase_parameters%water_k=.6d0
 r%dynamic_transfer=.true.;r%transfer_parameters%bonan_ground_and_beta=.true.
 r%transfer_parameters%height_m=.12d0;r%transfer_parameters%reference_height_m=32.009718371389390d0
 r%transfer_parameters%source_height_m=.094759999999999997d0;r%transfer_parameters%wind_m_s=1.4571062993697377d0
 r%transfer_parameters%lai=1.1145197998026064;r%transfer_parameters%leaf_width_m=.05d0;r%transfer_parameters%blh_m=46.478271484375000d0
 r%transfer_parameters%ground_air_layer_reference_m=.05d0
 r%boesten_parameters%cofred=.54d0
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-9000d0];r%hydraulic%water_content=[.3d0];r%root_donor_c=[17d0]
 r%root_parameters%active_nodes=1;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
 r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
 r%root_request%rooted_nodes=1;r%root_request%cumulative_root_fraction=[0d0,1d0]
 allocate(r%root_configuration)
 r%root_configuration%drought_switch=1;r%root_configuration%rooted_nodes=1
 r%root_configuration%feddes=r%root_parameters;r%root_configuration%feddes_request=r%root_request
 r%root_configuration%root_cumulative_fraction=r%root_request%cumulative_root_fraction
 ! Boundary scalar context from actual trace; root array below remains manufactured.
 r%air_c=15.503686652661770d0;r%air_q=.0087650185450911522d0
 r%pressure_pa=98048.5d0;r%air_density=1.177046816156897d0;r%lw_down=314.25847222222222d0
 r%cover=.36237184837822667d0;r%lai=1d0;r%storage_mm=.34530014414058352d0
 r%canopy_capacity_mm=.5d0;r%rain_mm=0;r%stomatal=433.26d0
 r%ground_temperature_c=17.504105601276805d0;r%ground_vapor_capacity_mm=.023517357816216812d0
 r%canopy_temperature_c=9.0309072882980814d0;r%canopy_phase_precip_mm=0
 r%transfer_parameters%height_m=.4d0;r%transfer_parameters%reference_height_m=31.123116182780777d0
 r%transfer_parameters%source_height_m=.31586666666666668d0
 r%transfer_parameters%wind_m_s=.087183759857468679d0;r%transfer_parameters%lai=1d0
 r%transfer_parameters%blh_m=33.630615234375d0
 r%air_phase_parameters%phase%tmax=58;r%phase_temperature_bounds_c=[-50d0,58d0]
 call trial_b2_shared_surface(r,old,saturated_regime_retry=.false.)
 call trial_b2_shared_surface(r,y)
 print *,'PARTIAL_SATURATED_ROUTES',old%produced,old%status,old%solver_reason,y%produced,y%status,y%solver_attempt
 if(old%produced.or.old%solver_reason/=9)error stop 'component old refusal not exercised'
 if(.not.y%produced.or.y%solver_attempt/=8)error stop 'new native saturated retry not exercised'
 if(y%dry_potential_vapor_mm>=0.or.y%condensate_air_mm<=0)error stop 'original strict signs'
 if(maxval(abs(y%residual))>=1d-5)error stop 'original native residual gate'
 call trial_b2_shared_surface(r,again)
 if(any(again%temperature/=y%temperature).or.again%node_q/=y%node_q.or. &
  again%condensate_air_mm/=y%condensate_air_mm)error stop 'discard repeat'
 print *,'PARTIAL_NATIVE_SATURATED_ROOT',y%temperature,y%node_q,y%dry_potential_vapor_mm,y%condensate_air_mm,y%residual
 print *,'B2_SATURATED_REGIME_PARTIAL_COMPONENT=PASS'
end program
