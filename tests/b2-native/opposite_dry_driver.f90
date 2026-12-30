! PARTIAL scalar-context inactive-Feddes fixture, NOT the actual grass ar.
! Actual grass H/theta/RLD/O2/rootdonors/Boesten are NOT reconstructed here.
program opposite_dry_driver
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
 call trial_b2_shared_surface(r,old,opposite_dry_branch_retry=.false.)
 call trial_b2_shared_surface(r,y)
 print *,'PARTIAL_ROUTES',old%produced,old%status,old%solver_reason,y%produced,y%status,y%solver_attempt
 if(old%produced.or.old%solver_reason/=9)error stop 'partial reference refusal not exercised'
 if(.not.y%produced.or.y%solver_attempt/=7)error stop 'productive recertification not exercised'
 if(y%dry_potential_vapor_mm<0.or.y%condensate_air_mm/=0)error stop 'production strict signs'
 seed=[r%canopy_temperature_c,21.747010113592673d0,r%ground_temperature_c,22.268372451487835d0,15.788333322227448d0]
 call trial_b2_shared_surface(r,bad,initial_guess=seed,dry_condensation_branch=2,air_condensation_branch=1)
 print *,'PARTIAL_EXPLICIT_DRY2',bad%produced,bad%solver_reason,bad%dry_potential_vapor_mm,bad%temperature,bad%node_q,bad%residual
 if(bad%solver_reason/=7.or.bad%dry_potential_vapor_mm<=0)error stop 'fixture needs native wrong-positive dry2 root'
 seed=bad%solver_last_x;seed(2)=bad%temperature(2)
 call trial_b2_shared_surface(r,again,initial_guess=seed,dry_condensation_branch=1,air_condensation_branch=1,reduced_search_enabled=.false.)
 print *,'PARTIAL_FULL_NATIVE_RECERT',again%produced,again%status,again%dry_potential_vapor_mm,again%temperature,again%node_q,again%residual
 if(.not.again%produced.or.again%dry_potential_vapor_mm<0.or.again%condensate_air_mm/=0)error stop 'native opposite recert'
 if(maxval(abs(again%residual))>=1d-5)error stop 'native original residual gate'
 print *,'B2_OPPOSITE_DRY_PARTIAL_COMPONENT=PASS'
end program
