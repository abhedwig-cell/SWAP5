program transfer_driver
 use iso_fortran_env,only:real64
 use mod_b2_atmospheric_transfer
 use mod_b2_shared_surface_energy
 implicit none
 type(b2_transfer_parameters_t)::p
 type(b2_transfer_result_t)::neutral,stable,unstable,again,bad,wet,high
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::surface,control,composed,bare,retry
 real(real64)::tvref,tvnode,closure,expected,kinematic_flux,theta_star,obukhov_length
 p%height_m=10;p%reference_height_m=31;p%source_height_m=(2d0/3+.123d0)*10
 p%wind_m_s=2.2d0;p%lai=3.88d0;p%leaf_width_m=.05d0;p%blh_m=12
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,20d0,.009d0,neutral);call valid(neutral)
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,18d0,.009d0,stable);call valid(stable)
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,22d0,.009d0,unstable);call valid(unstable)
 if(stable%inv_obukhov_m<=0.or.unstable%inv_obukhov_m>=0.or.neutral%inv_obukhov_m/=0)error stop 'stability sign'
 if(stable%ra<=neutral%ra.or.unstable%ra>=neutral%ra)error stop 'stability response'
 tvref=293.15d0*(1+.609133d0*.009d0);tvnode=291.15d0*(1+.609133d0*.009d0)
 ! Independent flux -> theta_star -> A29 length reconstruction. In particular
 ! deltaT/ra is NOT theta_star; it must first be divided by u_star.
 kinematic_flux=(tvnode-tvref)/stable%ra
 theta_star=-kinematic_flux/stable%ustar
 obukhov_length=stable%ustar**2*tvref/(.4d0*9.80665d0*theta_star)
 closure=stable%inv_obukhov_m-1/obukhov_length
 if(abs(closure)>1d-11)error stop 'virtual buoyancy closure'
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,20d0,.012d0,wet);call valid(wet)
 if(wet%inv_obukhov_m>=0)error stop 'water vapor missing from buoyancy'
 p%blh_m=1d6
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,18d0,.009d0,again);call valid(again)
 if(again%ra/=stable%ra.or.again%inv_obukhov_m/=stable%inv_obukhov_m)error stop 'BLH changed physics'
 p%reference_height_m=10
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,20d0,.009d0,high);call valid(high)
 if(high%above_scalar_resistance/=0.or.high%ra<=0.or.high%inside_scalar_resistance/=high%ra) &
  error stop 'source to canopy top omitted'
 p%reference_height_m=9
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,20d0,.009d0,bad)
 if(bad%produced)error stop 'reference lowered into canopy'
 p%reference_height_m=31;p%lai=.1d0
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,18d0,.009d0,high);call valid(high)
 if(high%displacement_m<0.or.high%displacement_m>=10)error stop 'sparse displacement'
 p%canopy_active=.false.;p%height_m=0;p%lai=0;p%stem_area_index=0
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,20d0,.009d0,neutral);call valid(neutral)
 expected=log(p%reference_height_m/p%ground_z0h_m)/(.4d0*neutral%ustar)
 if(abs(neutral%ra+neutral%rf-expected)>1d-11)error stop 'bare full scalar path'
 p%wind_m_s=.2d0
 call trial_b2_atmospheric_transfer(p,20d0,.009d0,10d0,.009d0,stable);call valid(stable)
 if(.not.stable%extended_stable)error stop 'strong stable extension not disclosed'
 ! Actual nonlinear surface: old neutral default, dynamic canopy, root composition,
 ! and an exactly bare caloric soil with no invented minimum vegetation.
 r%experimental_enabled=.true.;r%seconds=900;r%air_c=20;r%air_q=.009d0
 r%sw_down=400;r%lw_down=350;r%cover=.8d0;r%lai=3
 r%canopy_capacity_mm=1;r%storage_mm=.1d0;r%rain_mm=.2d0
 r%ra=40;r%rb=25;r%rf=150;r%stomatal=100
 r%heat_conductance=8;r%heat_intercept_c=17;r%hydraulic_capacity_mm=1
 r%boesten_parameters%cofred=.54d0
 r%root_parameters%active_nodes=2;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
 r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
 r%root_request%rooted_nodes=2;r%root_request%cumulative_root_fraction=[0d0,.4d0,1d0]
 r%hydraulic%active_nodes=2;r%hydraulic%pressure_head=[-500d0,-500d0];r%hydraulic%water_content=[.3d0,.3d0]
 call trial_b2_shared_surface(r,control);call energy_valid(control)
 call trial_b2_shared_surface_from_previous(r,control,retry);call energy_valid(retry)
 if(.not.retry%previous_seed_accepted.or.any(retry%temperature/=control%temperature).or. &
  retry%node_q/=control%node_q)error stop 'historical warm surface seed coordinates'
 allocate(r%root_configuration)
 r%root_configuration%drought_switch=1;r%root_configuration%rooted_nodes=2
 r%root_configuration%feddes=r%root_parameters;r%root_configuration%feddes_request=r%root_request
 r%root_configuration%root_cumulative_fraction=r%root_request%cumulative_root_fraction
 r%root_donor_c=[17d0,17d0]
 call trial_b2_shared_surface(r,composed);call energy_valid(composed)
 if(any(control%temperature/=composed%temperature))error stop 'native Feddes composition changed control'
 r%prepare_root_environment=.true.
 call trial_b2_shared_surface(r,retry);call energy_valid(retry)
 if(any(retry%temperature/=composed%temperature).or.any(retry%root_sink_cm_day/=composed%root_sink_cm_day)) &
  error stop 'request-local prepared root path changed reference'
 r%dynamic_transfer=.true.;r%transfer_parameters%height_m=10
 r%transfer_parameters%reference_height_m=31;r%transfer_parameters%source_height_m=7.896666666666667d0
 r%transfer_parameters%wind_m_s=2.2d0;r%transfer_parameters%lai=3;r%transfer_parameters%leaf_width_m=.05d0
 call trial_b2_shared_surface(r,surface);call energy_valid(surface)
 call trial_b2_atmospheric_transfer(r%transfer_parameters,r%air_c,r%air_q, &
  surface%temperature(4),surface%node_q,again)
 if(again%ra/=surface%transfer%ra.or.again%rf/=surface%transfer%rf)error stop 'transfer stale outside Newton'
 r%lai=0;r%cover=0;r%canopy_capacity_mm=0;r%storage_mm=0;r%rain_mm=0
 r%transfer_parameters%height_m=0;r%transfer_parameters%lai=0;r%transfer_parameters%canopy_active=.false.
 r%caloric_mode=.true.;r%caloric_inputs_available=.true.;r%hydraulic_capacity_mm=0
 call trial_b2_shared_surface(r,bare);call energy_valid(bare)
 if(bare%transpiration_mm/=0.or.bare%interception_mm/=0.or.bare%storage_end_mm/=0)error stop 'bare leaf flux'
 if(any(bare%root_sink_cm_day/=0).or.any(bare%component_rn_w_m2(:2)/=0))error stop 'bare roots/radiation'
 if(any(bare%temperature(:2)/=bare%temperature(4)))error stop 'bare inactive temperatures'
 if(abs(bare%rn-bare%h-bare%vapor_air_w_m2-bare%g)>1d-5)error stop 'independent bare caloric ledger'
 ! Actual Bratislava absent-crop seam: a negative massless canopy hint is
 ! irrelevant only for the already validated exact LAI/cover/capacity/store=0.
 r%canopy_water_temperature0_c=-.07184333097d0
 call trial_b2_shared_surface(r,retry);call energy_valid(retry)
 if(any(retry%temperature/=bare%temperature).or.retry%node_q/=bare%node_q.or. &
  any(retry%residual/=bare%residual))error stop 'absent canopy hint changed physics'
 block
  type(b2_surface_request_t)::nonempty
  nonempty=r;nonempty%lai=3;nonempty%cover=.8d0
  nonempty%canopy_capacity_mm=1;nonempty%storage_mm=.1d0
  nonempty%dynamic_transfer=.false.
  call trial_b2_shared_surface(nonempty,retry)
  if(retry%produced.or.retry%status/=B2_ENERGY_INPUT)error stop 'nonempty cold liquid admitted'
  nonempty%storage_mm=0
  call trial_b2_shared_surface(nonempty,retry)
  if(retry%produced.or.retry%status/=B2_ENERGY_INPUT)error stop 'present empty canopy cold liquid admitted'
 end block
 r%canopy_water_temperature0_c=0
 r%snow=.true.;call trial_b2_shared_surface(r,retry)
 if(retry%produced)error stop 'snow silently admitted'
 r%snow=.false.;call trial_b2_shared_surface(r,retry);call energy_valid(retry)
 if(any(retry%temperature/=bare%temperature).or.retry%node_q/=bare%node_q)error stop 'retry state mutation'
 print '(a)','B2_NATIVE_DYNAMIC_TRANSFER_AND_BARE=PASS'
 print '(a,6es24.15)','CANOPY ',surface%transfer%ra,surface%transfer%rb,surface%transfer%rf, &
  surface%transfer%inv_obukhov_m,surface%energy_residual,surface%transpiration_mm
 print '(a,6es24.15)','BARE ',bare%temperature,bare%node_q,bare%energy_residual
contains
 subroutine valid(y)
  type(b2_transfer_result_t),intent(in)::y
  if(.not.y%produced.or.y%status/=0)then
   print *,y%status,y%inv_obukhov_m;error stop 'transfer failed'
  endif
  if(min(y%ra,y%rb,y%rf,y%ustar)<=0)error stop 'nonpositive exchange'
 end subroutine
 subroutine energy_valid(y)
  type(b2_surface_result_t),intent(in)::y
  if(.not.y%produced)then
   print *,y%status,y%iterations,y%residual;error stop 'surface failed'
  endif
  if(maxval(abs(y%residual))>1d-5.or.abs(y%energy_residual)>1d-4)error stop 'energy closure'
  if(abs(sum(y%root_sink_cm_day)*r%seconds/8640-y%transpiration_mm)>1d-12)error stop 'root flux mismatch'
 end subroutine
end program
