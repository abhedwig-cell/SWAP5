program transfer_phase_driver
 use iso_fortran_env,only:real64,real128
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_restricted_surface_evaporation
 implicit none
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::y,again
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::s
 type(b2_phase_pool_forcing_t)::f
 type(b2_phase_pool_result_t)::o
 type(b2_phase_canopy_result_t)::canopy
 type(boesten_evaporation_forcing_t)::bf
 type(boesten_evaporation_result_t)::br
 real(real64)::lo,hi,mid,residual,initial,final,external,qs,ei
 integer::i
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%ground_phase_active=.true.;r%ground_ice=.true.;r%ground_vapor_capacity_mm=10
 r%ground_albedo=.8d0;r%ground_emissivity=.99d0
 r%seconds=900;r%air_c=-3;r%air_q=.0015d0;r%sw_down=0;r%lw_down=250
 r%dynamic_transfer=.true.;r%transfer_parameters%canopy_active=.false.
 r%transfer_parameters%reference_height_m=31;r%transfer_parameters%wind_m_s=2
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-500d0];r%hydraulic%water_content=[.3d0]
 r%root_donor_c=[-2d0]
 p%phase%available=.true.;p%phase%owner='focused native ice test'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=100;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.25d0;p%ice_k=2.2d0;p%water_k=.6d0
 s%water%ice=10;s%water%temperature=-5;s%snow_ice=10
 initial=10*(-333580d0-5*2100d0)
 lo=-15;hi=-.01d0
 do i=1,60
  mid=(lo+hi)/2;r%ground_temperature_c=mid
  call trial_b2_shared_surface(r,y)
  if(.not.y%produced)then
   print *,y%status,y%residual;error stop 'native frozen bare surface'
  endif
  f%heat_j_m2=y%ground_nonadvective_w_m2*r%seconds
  f%vapor_export=y%soil_mm;f%vapor_donor_c=y%temperature(4)
  call trial_b2_surface_phase_pool(p,s,f,o)
  if(.not.o%produced)error stop 'native phase pool'
  residual=o%candidate%water%temperature-mid
  if(residual>0)then
   lo=mid
  else
   hi=mid
  endif
  if(abs(residual)<1d-9)exit
 enddo
 if(i>60.or.o%candidate%water%liquid/=0)error stop 'actual pool temperature matching'
 final=o%candidate%water%ice*(-333580d0+2100*o%candidate%water%temperature)
 external=r%seconds*(y%rn-y%h-y%vapor_air_w_m2)
 if(abs(final-initial-external)>.001d0)error stop 'independent whole ice/atmosphere ledger'
 if(maxval(abs(o%ledger%energy_residual))>1d-6)error stop 'native E13 ledger'
 ei=exp(9.550426d0-5723.265d0/(mid+273.15d0)+3.53068d0*log(mid+273.15d0)-.00728332d0*(mid+273.15d0))
 qs=.622d0*ei/(r%pressure_pa-.378d0*ei)
 if(abs(y%soil_mm/r%seconds-r%air_density*(qs-y%node_q)/y%transfer%rf)>1d-13)error stop 'ice saturation transfer'
 call trial_b2_shared_surface(r,again)
 if(any(again%temperature/=y%temperature))error stop 'ice retry mutation'
 if(r%boesten_state%spev/=y%boesten_candidate%spev)error stop 'pool changed dry soil memory'
 print '(a)','B2_NATIVE_PRESCRIBED_PHASE_GROUND=PASS'
 print '(a,5es24.15)','ICE ',mid,y%soil_mm,final-initial,external,final-initial-external
 r%ground_bare_soil=.true.;r%boesten_parameters%cofred=.54d0
 r%boesten_state%spev=4;r%boesten_state%saev=1.08d0
 call trial_b2_shared_surface(r,y)
 if(.not.y%produced)error stop 'prescribed frozen bare soil'
 bf%potential_bare_soil_evaporation=max(0d0,y%ground_potential_vapor_mm/r%seconds)*8640d0
 bf%wetting_rate=0
 call evaluate_boesten_evaporation_reduction(r%boesten_parameters,r%boesten_state,bf,r%seconds/86400d0,br)
 if(br%status/=BOESTEN_EVAP_AVAILABLE)error stop 'actual frozen soil Boesten'
 if(abs(y%soil_mm-min(y%ground_potential_vapor_mm,r%ground_vapor_capacity_mm, &
  br%empirical_bare_soil_evaporation_demand*r%seconds/8640d0))>1d-12)error stop 'frozen Boesten/cap disagreement'
 if(y%boesten_candidate%spev/=br%candidate_state%spev.or.y%boesten_candidate%saev/=br%candidate_state%saev) &
  error stop 'frozen soil memory'
 r%ground_bare_soil=.false.
 print '(a)','B2_NATIVE_PRESCRIBED_FROZEN_BARESTAGE=PASS'
 ! A separate actual canopy PW31 store, with exact finite-capacity quadrature.
 r%seconds=60
 r%lai=3;r%cover=.8d0;r%canopy_capacity_mm=1;r%storage_mm=.8d0
 r%canopy_phase_active=.true.;r%canopy_ice=.true.;r%canopy_phase_precip_mm=.05d0
 r%canopy_water_temperature0_c=-5;r%ground_temperature_c=-5
 r%transfer_parameters%canopy_active=.true.;r%transfer_parameters%height_m=10
 r%transfer_parameters%lai=3;r%transfer_parameters%source_height_m=7.896666666666667d0
 r%transfer_parameters%leaf_width_m=.05d0;r%stomatal=100
 r%root_parameters%active_nodes=1;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
 r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
 r%root_request%rooted_nodes=1;r%root_request%cumulative_root_fraction=[0d0,1d0]
 r%hydraulic%pressure_head=-9000
 s%water%ice=.8d0;s%water%temperature=-5;s%snow_ice=.8d0
 initial=.8d0*(-333580d0-5*2100d0)
 lo=-15;hi=-.01d0
 do i=1,60
  mid=(lo+hi)/2;r%canopy_temperature_c=mid
  call trial_b2_shared_surface(r,y)
  if(.not.y%produced)error stop 'prescribed frozen wet canopy'
  call trial_b2_phase_canopy(p,s,1d0,0d0,.05d0,0d0,-3d0,y%temperature(4), &
   y%canopy_potential_vapor_mm,y%canopy_nonadvective_w_m2*r%seconds,canopy)
  if(.not.canopy%produced)then
   print *, 'CANOPY_POOL_FAILED ',i,mid,canopy%status,canopy%phase%status, &
    canopy%phase%native_status,y%canopy_potential_vapor_mm,y%canopy_nonadvective_w_m2*r%seconds
   error stop 'actual native canopy pool'
  endif
  residual=canopy%phase%candidate%water%temperature-mid
  if(residual>0)then
   lo=mid
  else
   hi=mid
  endif
  if(abs(residual)<1d-9)exit
 enddo
 if(i>60)error stop 'canopy phase temperature matching'
 if(abs(canopy%allocation%mean_wet_fraction-y%mean_wet_fraction)>1d-14.or. &
  abs(canopy%allocation%storage_end_mm-y%storage_end_mm)>1d-14)error stop 'canopy quadrature disagreement'
 final=canopy%phase%candidate%water%ice*(-333580d0+2100*canopy%phase%candidate%water%temperature)
 external=r%seconds*(y%rn-y%h-y%vapor_air_w_m2-y%ground_nonadvective_w_m2+y%vapor_surface_w_m2(3)) &
  +.05d0*(-333580d0-3*2100d0)
 if(abs(final-initial-external)>.001d0)error stop 'independent whole canopy ice ledger'
 print '(a)','B2_NATIVE_PRESCRIBED_PHASE_CANOPY=PASS'
 print '(a,5es24.15)','CANOPY_ICE ',mid,y%interception_mm,final-initial,external,final-initial-external
 r%storage_mm=0;r%canopy_phase_precip_mm=0;r%canopy_ice=.false.;r%canopy_temperature_c=-5
 call trial_b2_shared_surface(r,y)
 if(.not.y%produced)error stop 'empty cold canopy massless probe'
 if(y%canopy_potential_vapor_mm>0.and.y%interception_mm/=0)error stop 'empty canopy evaporation'
 r%storage_mm=.01d0
 call trial_b2_shared_surface(r,again)
 if(again%produced)error stop 'subzero liquid canopy inventory admitted'
 print '(a)','B2_NATIVE_EMPTY_COLD_CANOPY_PROBE=PASS'
 ! Exact PW31 plateau temperatures are constraints, not free Newton DOFs.
 r%storage_mm=.8d0;r%canopy_phase_precip_mm=0;r%canopy_ice=.true.
 r%canopy_temperature_c=0;r%ground_temperature_c=.254d0;r%ground_ice=.false.
 r%air_c=1;r%air_q=.003d0;r%lw_down=300
 call trial_b2_shared_surface(r,y)
 if(.not.y%produced)then
  print *, 'PLATEAU_FAILED',y%solver_reason,y%solver_last_x,y%solver_last_residual
  error stop 'fixed canopy plateau surface'
 endif
 if(y%temperature(1)/=r%canopy_temperature_c.or.y%temperature(3)/=r%ground_temperature_c)then
  print *, 'PLATEAU_DRIFT',y%temperature,r%canopy_temperature_c,r%ground_temperature_c
  error stop 'prescribed phase temperatures drifted'
 endif
 print '(a)','B2_NATIVE_EXACT_PRESCRIBED_PLATEAU=PASS'
 r%canopy_temperature_c=-12.330666820603771d0;r%ground_temperature_c=-12.286063118393361d0
 r%ground_ice=.true.;r%air_c=-13;r%air_q=.0005d0;r%lw_down=200
 call trial_b2_shared_surface(r,y)
 if(.not.y%produced)error stop 'cold fixed-coordinate surface'
 if(y%temperature(1)/=r%canopy_temperature_c.or.y%temperature(3)/=r%ground_temperature_c) &
  error stop 'cold prescribed phase temperatures drifted'
 print '(a)','B2_NATIVE_EXACT_COLD_PRESCRIBED=PASS'
 call trial_b2_shared_surface(r,again,frozen_transfer_jacobian=.true.)
 if(.not.again%produced.or.again%solver_attempt/=2)error stop 'native frozen-transfer Jacobian control'
 if(maxval(abs(again%residual))>=1d-5)error stop 'quasi-Newton weakened physical residual'
 if(again%temperature(4)<min(r%air_c,minval(again%temperature(:3))).or. &
  again%temperature(4)>max(r%air_c,maxval(again%temperature(:3))))error stop 'node outside donor hull'
 print '(a)','B2_NATIVE_FROZEN_TRANSFER_JACOBIAN=PASS'
 call trial_b2_shared_surface(r,again,initial_guess=[r%canopy_temperature_c,r%air_c, &
  r%ground_temperature_c,r%air_c,r%air_q*1000])
 if(.not.again%produced.or.any(again%temperature/=y%temperature))error stop 'equivalent numerical initial guess'
 call trial_b2_shared_surface(r,again,initial_guess=[r%canopy_temperature_c,r%air_c, &
  r%ground_temperature_c,r%air_c,-1d0])
 if(again%produced)error stop 'invalid numerical guess admitted'
end program
