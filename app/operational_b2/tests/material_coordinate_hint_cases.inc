 ! All cases below are native numerical-component tests, never a field state.
 block
 use iso_fortran_env,only:int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_operational_b2_wet_callback
 use mod_operational_b2_ground_callback
 use mod_b2_air_condensate_export,only:observe_b2_condensate_enthalpy
 type(b2_surface_request_t)::request,current,packed
 type(b2_surface_result_t)::plain,hinted,metadata,invalid
 type(b2_phase_pool_state_t)::mixed
 type(b2_phase_pool_forcing_t)::caught
 type(operational_wet_receipt_t)::wet
 real(real64)::seed(5),hc,hv,t,chi,decoded_h,scale
 integer::status,j
 logical::usable
 request=r;request%canopy_phase_precip_mm=r%cover*incoming%rain
 request%air_phase_parameters=p;request%saturation_model=2;request%dew_model=1
 request%air_condensate_export=.true.;request%ground_phase_active=.true.;request%canopy_phase_active=.true.
 request%canopy_temperature_c=c%water%temperature
 allocate(request%operational_wet_context,request%operational_ground_context)
 caught%rain=r%cover*incoming%rain;caught%rain_c=incoming%rain_c
 call prepare_operational_wet_context(p,c,r%canopy_capacity_mm,caught,request%operational_wet_context,status)
 if(status/=0)error stop 'hint current wet context'
 call prepare_operational_ground_context(p,g,incoming,r%cover,r%seconds,r%hydraulic_capacity_mm, &
  r%root_donor_c(1),r%boesten_parameters,r%boesten_state,request%operational_ground_context,status)
 if(status/=0)error stop 'hint current ground context'
 ! TRUE without an actual initial_guess must preserve ordinary auto charts.
 call trial_b2_shared_surface(request,plain)
 current=request;current%operational_material_coordinate_hint=.true.
 call trial_b2_shared_surface(current,hinted)
 if(.not.plain%produced.or..not.hinted%produced)error stop 'ordinary no-seed result'
 if(any(transfer(plain%temperature,[0_int64],4)/=transfer(hinted%temperature,[0_int64],4)).or. &
  any(transfer(plain%residual,[0_int64],5)/=transfer(hinted%residual,[0_int64],5))) &
  error stop 'no initial guess changed ordinary words'
 call trial_b2_shared_surface_from_previous(current,plain,hinted)
 if(.not.hinted%produced.or..not.hinted%previous_seed_attempted.or..not.hinted%previous_seed_accepted) &
  error stop 'actual produced previous hint was not packed'
 if(operational_wet_mode(current%operational_wet_context)/=0.or. &
  operational_ground_mode(current%operational_ground_context)/=0)error stop 'hint mutated CURRENT charts'
 invalid=plain;invalid%produced=.false.
 call trial_b2_shared_surface_from_previous(current,invalid,hinted)
 if(.not.hinted%produced.or.hinted%previous_seed_attempted.or. &
  any(transfer(plain%temperature,[0_int64],4)/=transfer(hinted%temperature,[0_int64],4))) &
  error stop 'invalid previous did not use ordinary fallback'
 ! Explicit modes2 must honor the supplied native coordinates, including a
 ! mixed coordinate different from both S0 and the automatic half-ice seed.
 call select_operational_wet_mode(current%operational_wet_context,2)
 call select_operational_ground_mode(current%operational_ground_context,2)
 seed(1:4)=plain%temperature;seed(5)=1000*plain%node_q
 call observe_b2_condensate_enthalpy(p,0d0,.37d0,hc,hv,status)
 if(status/=0)error stop 'hint native mixed wet encoding'
 seed(1)=hc/B2_LIQUID_CP
 call observe_b2_condensate_enthalpy(p,0d0,.63d0,hc,hv,status)
 if(status/=0)error stop 'hint native mixed ground encoding'
 seed(3)=hc/B2_LIQUID_CP
 test_material_count=0
 call trial_b2_shared_surface(current,hinted,initial_guess=seed,dry_condensation_branch=1, &
  air_condensation_branch=1,reduced_search_enabled=.false.,clear_regime_retry=.false., &
  opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.)
 if(test_material_count==0.or.any(transfer(test_material_seed,[0_int64],2)/= &
  transfer(seed([1,3]),[0_int64],2)))error stop 'encoded material coordinates overwritten'
 current%operational_material_coordinate_hint=.false.;test_material_count=0
 call trial_b2_shared_surface(current,hinted,initial_guess=seed,dry_condensation_branch=1, &
  air_condensation_branch=1,reduced_search_enabled=.false.,clear_regime_retry=.false., &
  opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.)
 if(test_material_count==0.or.all(test_material_seed==seed([1,3])))error stop 'legacy reseeding control not exercised'
 current%operational_material_coordinate_hint=.true.
 call select_operational_wet_mode(current%operational_wet_context,0)
 test_material_count=0
 call trial_b2_shared_surface(current,hinted,initial_guess=seed)
 if(hinted%produced.or.hinted%status/=B2_ENERGY_INPUT.or.test_material_count/=0) &
  error stop 'ambiguous auto chart accepted encoded hint'
 call select_operational_wet_mode(current%operational_wet_context,2)
 seed(1)=ieee_value(0d0,ieee_quiet_nan)
 call trial_b2_shared_surface(current,hinted,initial_guess=seed)
 if(hinted%produced.or.hinted%status/=B2_ENERGY_INPUT)error stop 'nonfinite coordinate accepted'
 ! Private packing-seam tests use actual native callback metadata only. The
 ! metadata bundle below is NOT marked a produced Shared surface or admitted.
 do j=1,2
  scale=1d0
  if(j==2)scale=1d-310
  mixed=b2_phase_pool_state_t();mixed%water%liquid=.63d0*scale;mixed%water%ice=.37d0*scale
  current=request;current%storage_mm=mixed%water%liquid+mixed%water%ice
  caught=b2_phase_pool_forcing_t();current%rain_mm=0;current%canopy_phase_precip_mm=0
  call prepare_operational_wet_context(p,mixed,r%canopy_capacity_mm,caught,current%operational_wet_context,status)
  if(status/=0)error stop 'positive mixed/subnormal context'
  call select_operational_wet_mode(current%operational_wet_context,2)
  call observe_b2_condensate_enthalpy(p,0d0,.37d0,hc,hv,status)
  call trial_operational_wet_callback(current%operational_wet_context,hc/B2_LIQUID_CP, &
   0d0,0d0,0d0,0d0,0d0,0d0,wet)
  if(.not.wet%available.or..not.wet%canopy%phase%ledger%admissible)error stop 'mixed native receipt'
  if(wet%canopy%phase%candidate%water%liquid<=0.or.wet%canopy%phase%candidate%water%ice<=0) &
   error stop 'positive phase stock discarded'
  metadata=b2_surface_result_t();metadata%operational_wet=wet
  metadata%operational_ground=plain%operational_ground
  seed=1
  call pack_operational_material_hint(current,metadata,packed,seed,usable)
  if(.not.usable.or.operational_wet_mode(packed%operational_wet_context)/=2)error stop 'mixed metadata packing'
  call decode_operational_wet_coordinate(packed%operational_wet_context,seed(1),t,chi,decoded_h,status)
  if(status/=0.or.t/=0.or.abs(chi-.37d0)>epsilon(1d0).or.decoded_h/=hc)error stop 'native mixed packing words'
  if(.not.valid_operational_wet_context(packed%operational_wet_context,current%storage_mm, &
   current%canopy_capacity_mm,0d0))error stop 'previous inventory substituted'
  if(.not.valid_operational_wet_context(current%operational_wet_context,current%storage_mm, &
   current%canopy_capacity_mm,0d0))error stop 'CURRENT inventory mutated'
  metadata%operational_wet%coordinate_mode=0
  call pack_operational_material_hint(current,metadata,packed,seed,usable)
  if(usable)error stop 'unknown prior chart packed'
  metadata%operational_wet=wet;metadata%operational_wet%target_c=ieee_value(0d0,ieee_quiet_nan)
  call pack_operational_material_hint(current,metadata,packed,seed,usable)
  if(usable)error stop 'nonfinite metadata packed'
 enddo
 print *, 'PASS CURRENT material-chart hints; legacy/no-seed words, full previous fallback, mixed/subnormal and invalid cases'
 end block
