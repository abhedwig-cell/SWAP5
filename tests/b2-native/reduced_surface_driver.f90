! Native atmospheric boundary values from the retained Jan20 Helsinki trace.
! One inactive native root cell isolates the numerical surface contract;
! this is not a reconstruction or acceptance of the full52-cell soil state.
program reduced_surface_driver
 use iso_fortran_env,only:real64
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 implicit none
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::reference,y,again
 type(b2_phase_pool_parameters_t)::p
 real(real64)::land
 p%phase%available=.true.;p%phase%owner='focused native Jan20 atmospheric contract'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=100;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.25d0;p%ice_k=2.2d0;p%water_k=.6d0
 r%air_phase_parameters=p;r%dew_model=1;r%saturation_model=2;r%air_condensate_export=.true.
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%seconds=7.03125d0;r%air_c=-13.429181108371665d0;r%air_q=.0012042979942634702d0
 r%pressure_pa=101095.625d0;r%air_density=1.3550320729764198d0
 r%sw_down=123.04791666666667d0;r%lw_down=200.08928819444444d0
 r%cover=.041523639953164326d0;r%lai=.2230657740355d0
 r%storage_mm=.0071822592940963071d0;r%canopy_capacity_mm=.033459866105324997d0
 r%stomatal=851.93688118802913d0
 r%ground_phase_active=.true.;r%ground_ice=.true.;r%ground_temperature_c=-16.912335472804770d0
 r%ground_vapor_capacity_mm=23.320816380484537d0;r%ground_albedo=.65d0;r%ground_emissivity=.98d0
 r%canopy_phase_active=.true.;r%canopy_ice=.true.;r%canopy_temperature_c=-11.695003570186730d0
 r%dynamic_transfer=.true.;r%transfer_parameters%bonan_ground_and_beta=.true.
 r%transfer_parameters%height_m=10;r%transfer_parameters%reference_height_m=27.735612093480196d0
 r%transfer_parameters%source_height_m=7.8966666666666665d0
 r%transfer_parameters%wind_m_s=.64968783684647158d0;r%transfer_parameters%lai=r%lai
 r%transfer_parameters%leaf_width_m=.05d0;r%transfer_parameters%blh_m=17.781005859375d0
 r%transfer_parameters%ground_air_layer_reference_m=.25d0
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-9000d0];r%hydraulic%water_content=[.3d0]
 r%root_donor_c=[-2d0]
 r%root_parameters%active_nodes=1;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
 r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
 r%root_request%rooted_nodes=1;r%root_request%cumulative_root_fraction=[0d0,1d0]
 call trial_b2_shared_surface(r,reference,reduced_search_enabled=.false.)
 if(reference%produced)error stop 'native merit-barrier control unexpectedly passed'
 call trial_b2_shared_surface(r,y)
 if(.not.y%produced.or.y%solver_attempt/=4)then
  print *,y%status,y%solver_reason,y%solver_attempt,y%solver_last_temperature,y%solver_last_residual
  error stop 'certified native reduced safeguard'
 endif
 if(maxval(abs(y%residual))>=1d-5)error stop 'original raw physical gate'
 if(y%dry_condensation_mm/=0.or.y%dry_potential_vapor_mm<=0)error stop 'wrong dry active branch'
 if(y%condensate_air_mm<=0.or..not.y%air_condensate%produced)error stop 'native air phase certificate'
 if(y%transpiration_mm/=0)error stop 'isolation requires native inactive root'
 land=y%interception_mm+y%soil_mm+y%transpiration_mm-y%dew_mm
 if(abs(land-y%reference_vapor_mm-y%condensate_air_mm)>1d-9)error stop 'exterior mass'
 if(abs(sum(y%vapor_surface_w_m2)+y%surface_sensible_w_m2-y%h-y%vapor_air_w_m2- &
  y%condensate_air_w_m2)>1d-5)error stop 'exterior node material enthalpy'
 call trial_b2_shared_surface(r,again)
 if(any(y%temperature/=again%temperature).or.y%node_q/=again%node_q.or. &
  y%condensate_air_mm/=again%condensate_air_mm)error stop 'reduced trial mutated state'
 print '(a)','B2_NATIVE_REDUCED_SATURATED_SURFACE=PASS'
 print '(a,6es25.16)','ROOT ',y%temperature,y%node_q,y%condensate_air_mm
 print '(a,7es25.16,1x,l1)','ROOT_ra_rb_rf_ustar_invL_beta_Sc_outsideHF ',y%transfer%ra,y%transfer%rb, &
  y%transfer%rf,y%transfer%ustar,y%transfer%inv_obukhov_m,y%transfer%beta,y%transfer%schmidt,y%transfer%outside_hf_range
end program
