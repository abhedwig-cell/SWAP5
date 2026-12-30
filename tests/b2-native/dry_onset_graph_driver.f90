program dry_onset_graph_driver
 use iso_fortran_env,only:real64
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_joint_surface_graph
 implicit none
 type(b2_surface_request_t)::r,saved
 type(b2_surface_result_t)::a,b,y,again,cold
 type(b2_phase_pool_parameters_t)::p
 real(real64)::lo,hi,q,land
 integer::i
 p%phase%available=.true.;p%phase%owner='native dry onset graph'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=100;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.25d0;p%ice_k=2.2d0;p%water_k=.6d0
 r%air_phase_parameters=p;r%dew_model=1;r%saturation_model=2
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%ground_phase_active=.true.;r%ground_temperature_c=2;r%ground_vapor_capacity_mm=10
 r%canopy_phase_active=.true.;r%canopy_temperature_c=2
 r%seconds=60;r%air_c=4;r%air_q=.0043d0;r%sw_down=0;r%lw_down=300
 r%lai=3;r%cover=.8d0;r%canopy_capacity_mm=1;r%storage_mm=.08d0;r%stomatal=100
 r%ra=100;r%rb=60;r%rf=100
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-9000d0];r%hydraulic%water_content=[.3d0]
 r%root_donor_c=[2d0]
 r%root_parameters%active_nodes=1;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
 r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
 r%root_request%rooted_nodes=1;r%root_request%cumulative_root_fraction=[0d0,1d0]
 ! Locate a native onset for a test, then hold ALL forcing constant while
 ! changing only the prescribed wet temperature (the numerical coordinate).
 lo=.003d0;hi=.006d0
 do i=1,28
  q=(lo+hi)/2;r%air_q=q
  call trial_b2_shared_surface(r,y)
  if(.not.y%produced)error stop 'native onset search refused'
  if(y%dry_potential_vapor_mm<0)then;hi=q;else;lo=q;endif
 enddo
 r%air_q=q;saved=r
 r%canopy_temperature_c=1.5d0;call trial_b2_shared_surface(r,a)
 r%canopy_temperature_c=2.5d0;call trial_b2_shared_surface(r,b)
 print *,'NATIVE_ONSET_POINTS',a%produced,b%produced,a%dry_condensation_branch,b%dry_condensation_branch, &
  a%temperature(2),a%temperature(4),b%temperature(2),b%temperature(4)
 if(.not.b2_warm_liquid_dry_onset(a,b))error stop 'warm native onset not eligible'
 if(.not.b2_warm_liquid_dry_onset(b,a))error stop 'reverse warm native onset not eligible'
 if(b2_warm_liquid_dry_onset(a,a))error stop 'unchanged branch mislabeled onset'
 call trial_b2_shared_surface(r,again)
 if(any(b%temperature/=again%temperature).or.b%node_q/=again%node_q)error stop 'discarded native retry changed'
 do i=1,2
  y=a;if(i==2)y=b
  if(maxval(abs(y%residual))>=1d-5)error stop 'native raw residual gate'
  land=y%interception_mm+y%soil_mm+y%transpiration_mm-y%dew_mm
  if(abs(land-y%atmospheric_vapor_mm)>1d-9)error stop 'native independent water'
  if(abs(sum(y%vapor_surface_w_m2)+y%surface_sensible_w_m2-y%h-y%vapor_air_w_m2)>1d-5) &
   error stop 'native independent node enthalpy'
 enddo
 y=a;y%produced=.false.
 if(b2_warm_liquid_dry_onset(y,b))error stop 'unproduced candidate admitted'
 r=saved;r%ground_temperature_c=-1;r%ground_ice=.true.
 r%canopy_temperature_c=0;r%canopy_ice=.true.;r%air_q=.0043d0;r%lw_down=280
 call trial_b2_shared_surface(r,cold)
 if(.not.cold%produced.or.cold%dry_condensate_ice_mm<=0)error stop 'genuine native ice control'
 if(b2_warm_liquid_dry_onset(cold,a).or.b2_warm_liquid_dry_onset(a,cold))error stop 'cold phase crossing admitted'
 print *,'B2_NATIVE_WARM_DRY_ONSET_GRAPH=PASS',a%dry_condensation_mm,b%dry_condensation_mm, &
  maxval(abs(a%residual)),maxval(abs(b%residual))
end program
