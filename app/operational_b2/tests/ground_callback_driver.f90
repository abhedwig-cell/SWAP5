program ground_callback_contract
 use iso_fortran_env,only:real64
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_operational_b2_ground_callback
 use mod_phase_energy13,only:evaluate_phase_energy13,phase_energy13_result_t
 use mod_b2_air_condensate_export,only:observe_b2_condensate_enthalpy
 use mod_pure_water_phase31,only:PW31_LIQUID_CP
 use mod_operational_b2_ground_closure
 use mod_restricted_surface_evaporation
 implicit none
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::y,again
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::g,c
 type(b2_phase_pool_forcing_t)::incoming
 type(b2_phase_pool_result_t)::ground
 type(b2_phase_canopy_result_t)::canopy
 type(operational_ground_context_t)::ctx
 type(operational_ground_receipt_t)::mapped,changed
 type(phase_energy13_result_t)::negative_ledger
 real(real64)::mass_error,energy_error
 real(real64)::coordinate,chi,hc,hv,residual
 integer::status
 type(operational_ground_closure_info_t)::info
 type(boesten_evaporation_forcing_t)::wetting
 type(boesten_evaporation_result_t)::wet_expected
 real(real64)::drain,t0,t1,tiny_stocks(3)
 logical::ok
 integer::i,j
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
  call trial_operational_ground_closure(p,g,c,r,y,ground,canopy,drain,ok,incoming,info)
  call cpu_time(t1)
  print *, 'GROUND_CASE',i,ok,info%status,info%evaluations,info%energy_residual_j_m2,t1-t0
  if(.not.ok)error stop 'local ground did not close'
  if(.not.ground%ledger%admissible.or..not.canopy%phase%ledger%admissible)error stop 'native phase ledger'
  if(abs(info%energy_residual_j_m2)>1d-5)error stop 'local ground energy certificate'
  if(i<=2)then
   if(.not.info%bare_soil.or.info%pool_vapor_mm/=0)error stop 'soil vapor owner'
  elseif(i==3)then
   if(info%bare_soil.or.info%soil_vapor_mm/=0.or.ground%candidate%water%ice<=0)error stop 'snow vapor owner'
  elseif(i==4)then
   if(info%bare_soil.or.info%soil_vapor_mm/=0)error stop 'incoming ice owner'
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
  call prepare_operational_ground_context(p,g,incoming,r%cover,r%seconds,r%hydraulic_capacity_mm, &
   r%root_donor_c(1),r%boesten_parameters,r%boesten_state,ctx,status)
  if(status/=0)error stop 'ground callback context refused'
  coordinate=y%temperature(3)
  call select_operational_ground_mode(ctx,1)
  if(coordinate==0.and.ground%candidate%water%ice>0.and.ground%candidate%water%liquid>0)then
   chi=ground%candidate%water%ice/(ground%candidate%water%ice+ground%candidate%water%liquid+drain)
   call observe_b2_condensate_enthalpy(p,0d0,chi,hc,hv,status)
   if(status/=0)error stop 'native mixed phase coordinate'
   coordinate=hc/PW31_LIQUID_CP
   call select_operational_ground_mode(ctx,2)
  endif
  call trial_operational_ground_callback(ctx,coordinate,canopy,y%ground_potential_vapor_mm,y%temperature(4),mapped)
  if(.not.mapped%available.or..not.mapped%phase%ledger%admissible)error stop 'actual ground map refused'
  if(i/=4)then
   if(abs(mapped%vapor_mm-y%soil_mm)>1d-10.or.abs(mapped%drain_mm-drain)>1d-10)error stop 'ground map changed stable reference'
   residual=(y%ground_nonadvective_w_m2-y%g)*r%seconds-mapped%heat_j_m2
   if(mapped%bare_soil)residual=residual-y%vapor_surface_w_m2(3)*r%seconds+mapped%soil_sensible_source_j_m2
   if(abs(residual)>1d-5)error stop 'ground map does not match native closed reference'
  else
   if(.not.mapped%bare_soil.or.mapped%pool_vapor_mm/=0.or.abs(mapped%drain_mm-.05d0)>1d-12) &
    error stop 'incoming snow positiveT handback failed'
  endif
  again=y
  call trial_operational_ground_closure(p,g,c,r,y,ground,canopy,drain,ok,incoming,info)
  if(.not.ok.or.any(y%temperature/=again%temperature))error stop 'local retry changed immutable input'
 enddo
 ! No tiny-inventory floor: all old ice melts at native Q, then real soil
 ! supplies vapor greater than that tiny old stock in this SAME interval.
 tiny_stocks=[1d-16,1d-28,1d-310]
 do j=1,size(tiny_stocks)
 g=b2_phase_pool_state_t();g%water%ice=tiny_stocks(j);g%snow_ice=tiny_stocks(j)
 incoming=b2_phase_pool_forcing_t()
 call prepare_operational_ground_context(p,g,incoming,0d0,900d0,.5d0,10d0, &
  r%boesten_parameters,r%boesten_state,ctx,status)
 if(status/=0)error stop 'tiny exact stock context'
 call select_operational_ground_mode(ctx,1)
 call trial_operational_ground_callback(ctx,20d0,canopy,.1d0,15d0,mapped)
 if(.not.mapped%available.or..not.mapped%bare_soil)error stop 'old ice handback refused'
 if(mapped%soil_vapor_mm<=g%water%ice.or.mapped%pool_vapor_mm/=0)error stop 'soil capped to vanishing old ice'
 if(mapped%drain_mm/=g%water%ice.or.mapped%phase%caloric%transfer(3,1,1)<=0)error stop 'old ice channel discarded'
 if(mapped%phase%candidate%water%ice/=0.or.mapped%phase%candidate%water%liquid/=0)error stop 'handback not zero-end'
 if(mapped%phase%caloric%source_out(1,1)<=0.or.mapped%heat_j_m2<=0)error stop 'tiny material/heat channel erased'
 enddo
 ! Cover zero is zero rain catch, not permission to discard real old-canopy
 ! overflow. The native phase receipt still exports its material to ground.
 g=b2_phase_pool_state_t();canopy%produced=.true.;canopy%liquid_throughfall=.25d0
 canopy%phase%candidate%water%temperature=10
 call prepare_operational_ground_context(p,g,incoming,0d0,900d0,.5d0,10d0, &
  r%boesten_parameters,r%boesten_state,ctx,status)
 call select_operational_ground_mode(ctx,1)
 call trial_operational_ground_callback(ctx,20d0,canopy,.1d0,15d0,mapped)
 if(.not.mapped%available.or.mapped%drain_mm/=.25d0)error stop 'zero-cover canopy material discarded'
 if(mapped%forcing%material_liquid_in/=.25d0)error stop 'zero-cover material receipt absent'
 canopy%liquid_throughfall=0
 ! Native warm pond flag bypasses dry-stage reduction, never duplicates pond.
 g=b2_phase_pool_state_t()
 call prepare_operational_ground_context(p,g,incoming,0d0,900d0,.5d0,10d0, &
  r%boesten_parameters,r%boesten_state,ctx,status,pond_cm=.1d0)
 if(status/=0)error stop 'warm pond context'
 call select_operational_ground_mode(ctx,1)
 call trial_operational_ground_callback(ctx,20d0,canopy,.1d0,15d0,mapped)
 if(.not.mapped%available.or.mapped%vapor_mm/=.1d0)error stop 'pond incorrectly soil-empirical limited'
 call trial_operational_ground_callback(ctx,-2d0,canopy,.1d0,15d0,mapped)
 if(mapped%available.or.mapped%status/=5)error stop 'unowned cold pond accepted'
 ! Mixed frost can be BORN at exactly zero without an old pool or precip.
 call prepare_operational_ground_context(p,g,incoming,0d0,900d0,.5d0,10d0, &
  r%boesten_parameters,r%boesten_state,ctx,status)
 call select_operational_ground_mode(ctx,2)
 call observe_b2_condensate_enthalpy(p,0d0,.5d0,hc,hv,status)
 if(status/=0)error stop 'native mixed frost seed'
 call trial_operational_ground_callback(ctx,hc/PW31_LIQUID_CP,canopy,-.1d0,-1d0,mapped)
 if(.not.mapped%available.or.mapped%bare_soil.or.mapped%soil_vapor_mm/=0)error stop 'mixed frost onset discarded'
 if(abs(mapped%phase%candidate%water%ice-.05d0)>1d-12.or.mapped%phase%candidate%snow_ice/=0) &
  error stop 'new frost phase/origin incorrect'
 ! Comparison must retain gross native channels, not only net residuals.
 call prepare_operational_ground_context(p,g,incoming,0d0,900d0,.5d0,10d0, &
  r%boesten_parameters,r%boesten_state,ctx,status)
 call select_operational_ground_mode(ctx,1)
 call trial_operational_ground_callback(ctx,0d0,canopy,0d0,15d0,mapped)
 call compare_operational_ground_receipts(mapped,mapped,mass_error,energy_error,ok)
 if(.not.ok.or.mass_error/=0.or.energy_error/=0)error stop 'identical actual receipt comparison'
 changed=mapped
 changed%phase%caloric%source_in(1,1)=.1d0;changed%phase%caloric%source_out(1,1)=.1d0
 call evaluate_phase_energy13(changed%phase%caloric,negative_ledger)
 if(.not.negative_ledger%admissible)error stop 'gross cancelling mass control not natively admissible'
 call compare_operational_ground_receipts(mapped,changed,mass_error,energy_error,ok)
 if(.not.ok.or.mass_error<.09d0)error stop 'gross cancelling mass channels hidden'
 mapped=changed
 changed%phase%caloric%t1(1)=10;changed%phase%caloric%heat(1)=4180
 changed%heat_j_m2=4180;changed%phase%candidate%water%temperature=10;changed%target_c=10
 call evaluate_phase_energy13(changed%phase%caloric,negative_ledger)
 if(.not.negative_ledger%admissible)error stop 'gross cancelling energy control not natively admissible'
 call compare_operational_ground_receipts(mapped,changed,mass_error,energy_error,ok)
 if(.not.ok.or.mass_error/=0.or.energy_error<4179d0)error stop 'gross material heat replacement hidden'
 r%sw_down=1d8
 call trial_operational_ground_closure(p,g,c,r,y,ground,canopy,drain,ok,incoming,info)
 if(ok.or.y%produced.or.info%observable_certificate)error stop 'unclosed energy exported as produced'
 print '(a)','PASS actual local shared atmosphere + phase canopy/ground, warm/dry/rain/cold snow; no soil solves'
end program
