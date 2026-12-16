program ground_closure_contract
 use iso_fortran_env,only:real64
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_operational_b2_ground_closure
 use mod_operational_b2_wet_callback
 use mod_operational_b2_ground_callback
 use mod_restricted_surface_evaporation
 implicit none
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::y,again
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::g,c
 type(b2_phase_pool_forcing_t)::incoming
 type(b2_phase_pool_result_t)::ground
 type(b2_phase_canopy_result_t)::canopy
 type(operational_ground_closure_info_t)::info
 type(boesten_evaporation_forcing_t)::wetting
 type(boesten_evaporation_result_t)::wet_expected
 real(real64)::drain,t0,t1
 logical::ok
 integer::i,status
 real(real64)::seed(5)
 type(b2_surface_request_t)::request
 type(b2_surface_result_t)::forced
 open(91,file='physical.dat',access='stream',form='unformatted',status='replace')
 p%phase%available=.true.;p%phase%owner='local-surface-contract-not-field-qualification'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.07d0;p%pond_capacity=0;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.3d0;p%ice_k=2.2d0;p%water_k=.6d0
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%seconds=900;r%air_c=15;r%air_q=.005d0;r%sw_down=300;r%lw_down=340
 r%dynamic_transfer=.true.;r%transfer_parameters%canopy_active=.false.
 r%transfer_parameters%reference_height_m=31;r%transfer_parameters%wind_m_s=2
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-500d0];r%hydraulic%water_content=[.3d0]
 r%root_donor_c=[10d0];r%heat_conductance=12;r%heat_intercept_c=8;r%hydraulic_capacity_mm=.5d0
 r%boesten_parameters%cofred=.54d0
 do i=1,5
  if(i==2)then
   incoming%rain=.2d0;incoming%rain_c=15;incoming%soil_donor_c=10
   r%rain_mm=.2d0;r%rain_temperature_c=15
  elseif(i==3)then
   r%rain_mm=0;r%rain_temperature_c=0;incoming=b2_phase_pool_forcing_t()
   r%air_c=-3;r%air_q=.0015d0;r%sw_down=0;r%lw_down=250
   r%heat_conductance=6;r%heat_intercept_c=-1;r%root_donor_c=-2
   g%water%ice=10;g%water%temperature=-5;g%snow_ice=10
  elseif(i==4)then
   g=b2_phase_pool_state_t();incoming=b2_phase_pool_forcing_t()
   incoming%snow=.05d0;incoming%snow_c=-3
   r%air_c=15;r%air_q=.005d0;r%sw_down=300;r%lw_down=340
   r%heat_conductance=12;r%heat_intercept_c=8;r%root_donor_c=10
  elseif(i==5)then
   g=b2_phase_pool_state_t();g%water%ice=10;g%snow_ice=10
   incoming=b2_phase_pool_forcing_t();incoming%rain=.2d0;incoming%rain_c=15
   r%rain_mm=.2d0;r%rain_temperature_c=15
   r%boesten_state%spev=4;r%boesten_state%saev=1.08d0
  endif
  call cpu_time(t0)
  call trial_operational_ground_one_newton(p,g,c,r,y,ground,canopy,drain,ok,incoming,info)
 call capture(y,ground,canopy)
  call cpu_time(t1)
  print *, 'GROUND_CASE',i,ok,info%status,info%evaluations,info%energy_residual_j_m2,t1-t0
  if(.not.ok)error stop 'local ground did not close'
  if(.not.ground%ledger%admissible.or..not.canopy%phase%ledger%admissible)error stop 'native phase ledger'
  if(abs(info%energy_residual_j_m2)>1d-5*r%seconds)error stop 'local ground energy certificate'
  if(i<=2)then
   if(.not.info%bare_soil.or.info%pool_vapor_mm/=0)error stop 'soil vapor owner'
  elseif(i==3)then
   if(info%bare_soil.or.info%soil_vapor_mm/=0.or.ground%candidate%water%ice<=0)error stop 'snow vapor owner'
  elseif(i==4)then
   ! The native provider may fully melt and hand back this incoming pack.
   ! Retain its actual gross phase export and signed melt heat, not a phase guess.
   if(abs(ground%candidate%water%liquid+ground%candidate%water%ice+drain+info%pool_vapor_mm-.05d0)>1d-12) &
    error stop 'incoming ice mass ledger'
  else
   if(info%bare_soil.or.drain<=0)error stop 'melt rewetting case did not drain'
   wetting%wetting_rate=drain*8640d0/r%seconds
   call evaluate_boesten_evaporation_reduction(r%boesten_parameters,r%boesten_state,wetting,r%seconds/86400d0,wet_expected)
   if(wet_expected%status/=BOESTEN_EVAP_AVAILABLE)error stop 'actual native wetting unavailable'
   if(y%boesten_candidate%spev/=wet_expected%candidate_state%spev.or. &
    y%boesten_candidate%saev/=wet_expected%candidate_state%saev)error stop 'melt did not update native soil carry'
   if(r%boesten_state%spev/=4.or.r%boesten_state%saev/=1.08d0)error stop 'trial mutated empirical origin'
  endif
  if(i==2.and.abs(drain-.2d0)>1d-12)error stop 'native rain throughflow'
  again=y
  call trial_operational_ground_one_newton(p,g,c,r,y,ground,canopy,drain,ok,incoming,info)
 call capture(y,ground,canopy)
  if(.not.ok.or.any(y%temperature/=again%temperature))error stop 'local retry changed immutable input'
 enddo
 ! A genuine coupled leaf/store + ground solve, with native root uptake.
 r=b2_surface_request_t();g=b2_phase_pool_state_t();c=b2_phase_pool_state_t();incoming=b2_phase_pool_forcing_t()
 c%water%liquid=.1d0;c%water%temperature=17
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%seconds=900;r%air_c=20;r%air_q=.009d0;r%sw_down=400;r%lw_down=350;r%cover=.8d0;r%lai=3
 r%canopy_capacity_mm=1;r%storage_mm=.1d0;r%rain_mm=.2d0
 r%canopy_water_temperature0_c=17;r%rain_temperature_c=15
 r%ra=40;r%rb=25;r%rf=150;r%stomatal=100
 r%heat_conductance=8;r%heat_intercept_c=17;r%hydraulic_capacity_mm=1
 r%boesten_parameters%cofred=.54d0
 r%root_parameters%active_nodes=2;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
 r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
 r%root_request%rooted_nodes=2;r%root_request%cumulative_root_fraction=[0d0,.4d0,1d0]
 r%hydraulic%active_nodes=2;r%hydraulic%pressure_head=[-500d0,-500d0];r%hydraulic%water_content=[.3d0,.3d0]
 r%root_donor_c=[17d0,17d0]
 incoming%rain=.2d0;incoming%rain_c=15
 call trial_operational_ground_one_newton(p,g,c,r,y,ground,canopy,drain,ok,incoming,info)
 call capture(y,ground,canopy)
 print *, 'COUPLED_LEAF',ok,info%status,info%energy_residual_j_m2,y%temperature
 if(.not.ok)error stop 'coupled leaf failed'
 if(.not.ground%ledger%admissible.or..not.canopy%phase%ledger%admissible)error stop 'coupled E13'
 again=y
 call trial_operational_ground_one_newton(p,g,c,r,y,ground,canopy,drain,ok,incoming,info)
 call capture(y,ground,canopy)
 if(.not.ok.or.any(y%temperature/=again%temperature))error stop 'coupled repeat'
 call trial_operational_ground_one_newton(p,g,c,r,y,ground,canopy,drain,ok,incoming,info,previous_surface=again)
 call capture(y,ground,canopy)
 if(.not.ok.or..not.y%previous_seed_attempted)error stop 'explicit previous-first numerical recipe'
 if(.not.ground%ledger%admissible.or..not.canopy%phase%ledger%admissible)error stop 'hint native E13'
 if(c%water%liquid/=.1d0.or.c%water%temperature/=17.or.g%water%ice/=0)error stop 'hint mutated base'
 ! An unavailable hint is rejected as a numerical hint and enters the exact
 ! original complete solve. It cannot provide any physical stock or flux.
 again%produced=.false.
 call trial_operational_ground_one_newton(p,g,c,r,y,ground,canopy,drain,ok,incoming,info,previous_surface=again)
 call capture(y,ground,canopy)
 if(.not.ok.or.any(y%temperature/=again%temperature))error stop 'unavailable hint default fallback'
 request=r;request%canopy_phase_precip_mm=r%cover*r%rain_mm
 request%air_phase_parameters=p;request%saturation_model=2;request%dew_model=1
 request%air_condensate_export=.true.;request%ground_phase_active=.true.;request%canopy_phase_active=.true.
 request%canopy_temperature_c=c%water%temperature
 allocate(request%operational_wet_context,request%operational_ground_context)
 wetting%wetting_rate=0
 block
 type(b2_phase_pool_forcing_t)::caught
 caught%rain=r%cover*incoming%rain;caught%rain_c=incoming%rain_c
 call prepare_operational_wet_context(p,c,r%canopy_capacity_mm,caught,request%operational_wet_context,status)
 if(status/=0)error stop 'component wet context'
 call prepare_operational_ground_context(p,g,incoming,r%cover,r%seconds,r%hydraulic_capacity_mm, &
 r%root_donor_c(1),r%boesten_parameters,r%boesten_state,request%operational_ground_context,status)
 if(status/=0)error stop 'component ground context'
 end block
 call select_operational_wet_mode(request%operational_wet_context,1)
 call select_operational_ground_mode(request%operational_ground_context,1)
 seed(1:4)=y%temperature;seed(5)=1000*y%node_q
 call trial_b2_shared_surface(request,forced,initial_guess=seed,dry_condensation_branch=2, &
 air_condensation_branch=2,reduced_search_enabled=.false.,saturated_regime_retry=.false.)
 print *,'COMPOSED_COMPONENT',forced%produced,forced%status,forced%solver_reason,forced%temperature
 r%sw_down=1d8
 call trial_operational_ground_one_newton(p,g,c,r,y,ground,canopy,drain,ok,incoming,info)
 call capture(y,ground,canopy)
 if(ok.or.y%produced.or.info%observable_certificate)error stop 'unclosed energy exported as produced'
 print '(a)','PASS actual local shared atmosphere + phase canopy/ground, warm/dry/rain/cold snow; no soil solves'
 close(91)
contains
 subroutine capture(v,gg,cc)
  type(b2_surface_result_t),intent(in)::v
  type(b2_phase_pool_result_t),intent(in)::gg
  type(b2_phase_canopy_result_t),intent(in)::cc
  write(91)v%produced,v%status
  if(.not.v%produced)return
  write(91)v%temperature,v%node_q,v%residual,v%component_rn_w_m2,v%component_h_w_m2,v%vapor_surface_w_m2
  write(91)v%soil_mm,v%interception_mm,v%dew_mm,v%transpiration_mm,v%potential_transpiration_mm, &
   v%reference_vapor_mm,v%condensate_air_mm,v%g,v%root_liquid_w_m2,v%vapor_air_w_m2,v%root_sink_cm_day
  write(91)gg%candidate%water%liquid,gg%candidate%water%ice,gg%candidate%water%temperature,gg%candidate%snow_ice, &
   gg%runoff,gg%infiltration,gg%pond_liquid,gg%swe,gg%resistance_m2_k_w
  write(91)gg%caloric%m0,gg%caloric%m1,gg%caloric%source_in,gg%caloric%source_out,gg%caloric%source_t,gg%caloric%heat
  write(91)cc%phase%candidate%water%liquid,cc%phase%candidate%water%ice,cc%phase%candidate%water%temperature, &
   cc%phase%candidate%snow_ice,cc%liquid_throughfall,cc%ice_throughfall,cc%snow_ice_throughfall
  write(91)cc%phase%caloric%m0,cc%phase%caloric%m1,cc%phase%caloric%source_in,cc%phase%caloric%source_out, &
   cc%phase%caloric%source_t,cc%phase%caloric%heat
 end subroutine
end program
