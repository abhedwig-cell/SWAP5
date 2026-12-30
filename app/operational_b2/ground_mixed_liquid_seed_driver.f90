program inverse_ground_chart_contract
 use iso_fortran_env,only:real64
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_air_condensate_export
 use mod_operational_b2_ground_callback
 use mod_operational_b2_wet_callback
 use mod_operational_b2_ground_pond
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::g,c
 type(b2_phase_pool_forcing_t)::incoming,caught
 type(ground_pond_owner_t)::owner
 type(ground_pond_snapshot_t)::snapshot
 type(ground_pond_projection_t)::projection
 type(b2_surface_request_t)::r,trial
 type(b2_surface_result_t)::reference,y,again
 real(real64)::x(5),hc,hv
 integer::status
 p%phase%available=.true.;p%phase%owner='SCOPED_COMPONENT_NOT_FULL_HELS_REQUEST'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 ! Actual Helsinki original empty-ground temperature. Atmospheric/root
 ! parameters below are a declared coupled component, not field reconstruction.
 call initialize_empty_ground_pond(owner,p,repeat('c',64),1,0d0,0d0,0d0,status, &
  empty_temperature_c=12.375251080575028d0)
 if(status/=0)error stop 'native empty origin'
 call observe_ground_pond(owner,0d0,0d0,0d0,snapshot,projection,status)
 call ground_pond_snapshot_state(snapshot,g,projection,status)
 if(status/=0)error stop 'native original state'
 c%water%liquid=.1d0;c%water%temperature=17
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%seconds=144.00000013411045d0;r%air_c=20;r%air_q=.009d0;r%sw_down=400;r%lw_down=350
 r%cover=.8d0;r%lai=3;r%storage_mm=.1d0;r%canopy_capacity_mm=1
 r%canopy_water_temperature0_c=17;r%canopy_temperature_c=17;r%canopy_phase_active=.true.
 r%ground_phase_active=.true.;r%ground_temperature_c=g%water%temperature
 r%ra=40;r%rb=25;r%rf=102540009024193.28d0;r%stomatal=100
 r%heat_conductance=8;r%heat_intercept_c=g%water%temperature;r%hydraulic_capacity_mm=.5d0
 r%boesten_parameters%cofred=.54d0
 r%root_parameters%active_nodes=2;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
 r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
 r%root_request%rooted_nodes=2;r%root_request%cumulative_root_fraction=[0d0,.4d0,1d0]
 r%hydraulic%active_nodes=2;r%hydraulic%pressure_head=[-500d0,-500d0];r%hydraulic%water_content=[.3d0,.3d0]
 r%root_donor_c=[17d0,17d0]
 r%air_phase_parameters=p;r%saturation_model=2;r%dew_model=1;r%air_condensate_export=.true.
 r%phase_temperature_bounds_c=[-50d0,58d0]
 r%operational_combined_pond=.true.;allocate(r%operational_pond_origin);r%operational_pond_origin=snapshot
 allocate(r%operational_ground_context,r%operational_wet_context)
 call prepare_operational_ground_context(p,g,incoming,r%cover,r%seconds,r%hydraulic_capacity_mm, &
  17d0,r%boesten_parameters,r%boesten_state,r%operational_ground_context,status, &
  pond_cm=0d0,combined_pond=.true.,origin=snapshot,actual_water_ports=.false.)
 if(status/=0)error stop 'native ground context'
 call prepare_operational_wet_context(p,c,1d0,caught,r%operational_wet_context,status)
 if(status/=0)error stop 'native wet context'
 call select_operational_ground_mode(r%operational_ground_context,2)
 call select_operational_wet_mode(r%operational_wet_context,1)
 call observe_b2_condensate_enthalpy(p,0d0,.5d0,hc,hv,status)
 if(status/=0)error stop 'native material coordinate'
 x=[17d0,17d0,hc/4180d0,20d0,9d0]
 r%operational_material_coordinate_hint=.true.
 call solve(r,reference)
 print *, 'ORIGINAL_MIXED',reference%produced,reference%status,reference%solver_reason,reference%solver_last_residual
 if(reference%produced.or.reference%solver_reason/=3)error stop 'fixture must expose exact singular ground column'
 if(test_liquid_children/=0)error stop 'default feature entered'
 r%operational_ground_mixed_liquid_retry=.true.
 call solve(r,y)
 print *, 'INVERSE_GROUND_RESULT',y%produced,y%status,y%solver_reason,y%temperature,y%residual
 if(.not.y%produced.or.maxval(abs(y%residual))>=1d-5)error stop 'fresh child did not close'
 if(test_liquid_children/=1)error stop 'not exactly one temperature child'
 if(y%temperature(3)<=0.or.y%operational_ground%coordinate_mode/=1)error stop 'native liquid chart not selected'
 if(.not.y%operational_ground%phase%produced.or..not.y%operational_ground%phase%ledger%admissible.or. &
  .not.y%operational_wet%canopy%phase%ledger%admissible)error stop 'FULL native phase lost'
 again=y
 call solve(r,y)
 if(.not.y%produced.or.any(y%temperature/=again%temperature))error stop 'discard repeat'
 if(test_liquid_children/=2)error stop 'repeat child graph unbounded'
 trial=r;trial%operational_actual_ground_ports=.true.
 call solve(trial,y)
 if(y%produced.or.test_liquid_children/=2)error stop 'actual port guard bypass'
 trial=r;trial%hydraulic%ponding_depth=.1d0
 call solve(trial,y)
 if(y%produced.or.test_liquid_children/=2)error stop 'pond guard bypass'
 trial=r;trial%operational_native_runoff_mm=.001d0
 call solve(trial,y)
 if(y%produced.or.test_liquid_children/=2)error stop 'native runoff guard bypass'
 if(g%water%liquid/=0.or.g%water%ice/=0.or.c%water%liquid/=.1d0.or.c%water%temperature/=17) &
  error stop 'immutable origin mutated'
 print *, 'PASS scoped coupled numerical child; exact native endpoints are a separate captured-Hels proof'
contains
 subroutine solve(request,result)
  type(b2_surface_request_t),intent(in)::request
  type(b2_surface_result_t),intent(out)::result
  call trial_b2_shared_surface(request,result,initial_guess=x,dry_condensation_branch=1,air_condensation_branch=1, &
   reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
   opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.)
 end subroutine
end program
