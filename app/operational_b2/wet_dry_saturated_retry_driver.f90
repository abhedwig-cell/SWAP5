program wet_dry_sat_component
 use iso_fortran_env,only:real64
 use, intrinsic::ieee_arithmetic
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_air_condensate_export,only:observe_b2_condensate_enthalpy
 use mod_operational_b2_wet_callback
 implicit none
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::old,y,poison
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base
 type(b2_phase_pool_forcing_t)::caught
 real(real64)::x(5),hc,hv
 integer::status
 p%phase%available=.true.;p%phase%owner='CONTROLLED_SAT_COMPONENT_NOT_FIELD'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 base%water%liquid=.097207582032819970d0;base%water%temperature=.95260885383641358d0
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%seconds=864.00000751017888d0;r%air_c=2d0;r%air_q=.0045d0
 r%air_density=1.2d0;r%pressure_pa=101325;r%sw_down=0;r%lw_down=280
 r%cover=.42776157868184106d0;r%lai=1.2404434532479427d0;r%storage_mm=base%water%liquid
 r%canopy_capacity_mm=.35228594072241576d0;r%canopy_water_temperature0_c=base%water%temperature
 r%ra=100;r%rb=50;r%rf=150;r%stomatal=100
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-500d0];r%hydraulic%water_content=[.3d0]
 r%root_parameters%active_nodes=1;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
 r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
 r%root_request%rooted_nodes=1;r%root_request%cumulative_root_fraction=[0d0,1d0]
 r%root_donor_c=[6.0881647190093924d0];r%hydraulic_capacity_mm=1
 r%boesten_parameters%cofred=.54d0
 r%heat_conductance=10;r%heat_intercept_c=6.0881647190093924d0
 r%canopy_phase_active=.true.;r%air_phase_parameters=p;r%saturation_model=2;r%dew_model=1
 r%air_condensate_export=.true.;r%phase_temperature_bounds_c=[-50d0,58d0]
 allocate(r%operational_wet_context)
 call prepare_operational_wet_context(p,base,r%canopy_capacity_mm,caught,r%operational_wet_context,status)
 if(status/=0)error stop 'native wet context'
 call select_operational_wet_mode(r%operational_wet_context,2)
 r%operational_material_coordinate_hint=.true.
 call observe_b2_condensate_enthalpy(p,0d0,.05d0,hc,hv,status)
 if(status/=0)error stop 'wet encoding'
 x(1)=hc/4180d0
 call observe_b2_condensate_enthalpy(p,-.45d0,1d0,hc,hv,status)
 x(2)=hc/4180d0;x(3)=5.59d0;x(4)=-.06d0;x(5)=3.74d0
 call trial_b2_shared_surface(r,old,initial_guess=x,dry_condensation_branch=2,air_condensation_branch=1, &
  reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
  opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.)
 print *, 'ACTUAL_NATIVE_CLEAR',old%produced,old%status,old%solver_reason,old%solver_last_temperature,old%solver_last_residual
 if(old%produced.or.old%solver_reason/=8)error stop 'fixture needs native converged clear supersaturation'
 poison=old;poison%solver_reason=4
 call retry_current_wet_dry_sat_graph(r,poison)
 if(poison%produced.or.poison%solver_reason/=4)error stop 'other failure retried'
 poison=old;poison%solver_last_x(4)=poison%solver_last_x(4)+1
 call retry_current_wet_dry_sat_graph(r,poison)
 if(poison%produced.or.poison%solver_reason/=8)error stop 'incoherent metadata retried'
 poison=old;poison%solver_last_residual(1)=ieee_value(0d0,ieee_quiet_nan)
 call retry_current_wet_dry_sat_graph(r,poison)
 if(poison%produced.or.poison%solver_reason/=8)error stop 'nonfinite metadata retried'
 y=old
 call retry_current_wet_dry_sat_graph(r,y)
 print *, 'NATIVE_SAT_RESULT',y%produced,y%status,y%solver_reason,y%temperature,y%residual,y%condensate_air_mm
 if(.not.y%produced.or.y%air_condensation_branch/=2.or.y%dry_condensation_branch/=2)error stop 'native SAT not produced'
 if(y%condensate_air_mm<=0.or.any(abs(y%residual)>=1d-5))error stop 'native SAT gates'
 if(.not.y%operational_wet%canopy%phase%ledger%admissible)error stop 'native PW E13 missing'
 if(base%water%liquid/=.097207582032819970d0.or.operational_wet_mode(r%operational_wet_context)/=2) &
  error stop 'immutable origin mutated'
 print *, 'PASS CURRENT dry2 SAT graph composition'
end program
