! Controlled one-inactive-root component fixture, NOT the complete actual ar.
! Actual complete native point is certified separately in the chronological proof.
program dry_retry_driver
 use iso_fortran_env,only:real64
 use mod_b2_shared_surface_energy
 implicit none
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::old,y,again,bad
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%seconds=7.03125d0;r%air_c=20.729913857503163d0;r%air_q=.010118832811713219d0
 r%pressure_pa=99047.25d0;r%air_density=1.1669340587122266d0;r%lw_down=372.22715277777780d0
 r%cover=.53256734775503412d0;r%lai=4;r%storage_mm=3.6469736280766083d-26
 r%canopy_capacity_mm=.6d0;r%stomatal=90;r%ground_phase_active=.true.;r%ground_bare_soil=.true.
 r%ground_temperature_c=22.167939649237368d0;r%ground_vapor_capacity_mm=.0033790439033697722d0
 r%canopy_phase_active=.true.;r%canopy_temperature_c=16.275707497781397d0
 r%saturation_model=2;r%dew_model=1;r%air_condensate_export=.true.
 allocate(r%air_phase_parameters)
 r%air_phase_parameters%phase%available=.true.;r%air_phase_parameters%phase%owner='CONTROLLED-ONE-INACTIVE-ROOT'
 r%air_phase_parameters%phase%ice_cp=2100;r%air_phase_parameters%phase%tmin=-50;r%air_phase_parameters%phase%tmax=50
 r%air_phase_parameters%retention=.05d0;r%air_phase_parameters%pond_capacity=2
 r%air_phase_parameters%snow_density=200;r%air_phase_parameters%ice_density=917;r%air_phase_parameters%water_density=1000
 r%air_phase_parameters%snow_k=.2d0;r%air_phase_parameters%ice_k=2.2d0;r%air_phase_parameters%water_k=.6d0
 r%dynamic_transfer=.true.;r%transfer_parameters%bonan_ground_and_beta=.true.
 r%transfer_parameters%height_m=10;r%transfer_parameters%reference_height_m=31.725720088895493d0
 r%transfer_parameters%source_height_m=7.8966666666666665d0;r%transfer_parameters%wind_m_s=.33043490320819724d0
 r%transfer_parameters%lai=4;r%transfer_parameters%leaf_width_m=.05d0;r%transfer_parameters%blh_m=47.478027343750000d0
 r%transfer_parameters%ground_air_layer_reference_m=.25d0
 r%boesten_parameters%cofred=.54d0
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-9000d0];r%hydraulic%water_content=[.3d0];r%root_donor_c=[17d0]
 r%root_parameters%active_nodes=1;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
 r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
 r%root_request%rooted_nodes=1;r%root_request%cumulative_root_fraction=[0d0,1d0]
 allocate(r%root_configuration)
 r%root_configuration%drought_switch=1;r%root_configuration%rooted_nodes=1
 r%root_configuration%feddes=r%root_parameters;r%root_configuration%feddes_request=r%root_request
 r%root_configuration%root_cumulative_fraction=r%root_request%cumulative_root_fraction
 call trial_b2_shared_surface(r,old,dry_complementarity_retry=.false.)
 call trial_b2_shared_surface(r,y)
 print *,'CONTROLLED_ROUTES',old%produced,old%status,old%solver_reason,y%produced,y%status,y%solver_attempt
 if(.not.y%produced)error stop 'controlled admissible clear root'
 if(y%dry_potential_vapor_mm<0.or.y%dry_condensation_branch/=1.or.y%condensate_air_mm/=0)error stop 'wrong clear signs'
 if(maxval(abs(y%residual))>=1d-5)error stop 'original raw gate'
 call trial_b2_shared_surface(r,again)
 if(any(again%temperature/=y%temperature).or.again%node_q/=y%node_q)error stop 'repeat'
 call trial_b2_shared_surface(r,bad,dry_condensation_branch=2,air_condensation_branch=2)
 if(bad%produced)error stop 'wrong explicit fog/dry branch accepted'
 print *,'WRONG_EXPLICIT_BRANCH',bad%status,bad%solver_reason,maxval(abs(bad%solver_last_residual))
 call trial_b2_shared_surface(r,bad,dry_condensation_branch=2,air_condensation_branch=1)
 if(bad%produced.or.bad%solver_reason/=7)error stop 'wrong explicit dry sign admitted'
 print *,'WRONG_EXPLICIT_DRY_SIGN',bad%status,bad%solver_reason,maxval(abs(bad%solver_last_residual))
 print *,'CONTROLLED_CLEAR_ROOT',y%temperature,y%node_q,y%dry_potential_vapor_mm,y%residual
 print *,'B2_DRY_COMPLEMENTARITY_RETRY_COMPONENT=PASS'
end program
