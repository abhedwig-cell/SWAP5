program warm_double_sign_component
 use iso_fortran_env,only:real64
 use, intrinsic::ieee_arithmetic
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_air_condensate_export,only:observe_b2_condensate_enthalpy
 use mod_operational_b2_wet_callback
 use mod_operational_b2_ground_callback
 use mod_operational_b2_ground_pond
 implicit none
 type(b2_surface_request_t)::r,bad
 type(b2_surface_result_t)::old,y,poison
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::wet,ground
 type(b2_phase_pool_forcing_t)::caught,incoming
 type(ground_pond_owner_t)::owner
 type(ground_pond_snapshot_t)::snapshot
 type(ground_pond_projection_t)::projection
 real(real64)::x(5),hc,hv
 integer::status,i
 p%phase%available=.true.;p%phase%owner='MANUFACTURED_PUBLIC_WARM_GRAPH_COMPONENT_NOT_FIELD'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 call initialize_empty_ground_pond(owner,p,repeat('w',64),1,0d0,0d0,0d0,status)
 if(status/=0)error stop 'native empty origin'
 call observe_ground_pond(owner,0d0,0d0,0d0,snapshot,projection,status)
 if(status/=0)error stop 'native snapshot'
 call ground_pond_snapshot_state(snapshot,ground,projection,status)
 wet%water%liquid=.1d0;wet%water%temperature=17
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%seconds=900;r%air_c=20;r%air_q=.009d0;r%sw_down=400;r%lw_down=350
 r%air_density=1.2d0;r%pressure_pa=101325
 r%cover=.8d0;r%lai=3;r%storage_mm=wet%water%liquid;r%canopy_capacity_mm=1
 r%canopy_water_temperature0_c=wet%water%temperature
 r%ra=40;r%rb=25;r%rf=150;r%stomatal=100
 r%hydraulic%active_nodes=2;r%hydraulic%pressure_head=[-500d0,-500d0];r%hydraulic%water_content=[.3d0,.3d0]
 r%root_parameters%active_nodes=2;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
 r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
 r%root_request%rooted_nodes=2;r%root_request%cumulative_root_fraction=[0d0,.4d0,1d0]
 r%root_donor_c=[17d0,17d0];r%hydraulic_capacity_mm=1
 r%boesten_parameters%cofred=.54d0;r%heat_conductance=8;r%heat_intercept_c=17
 r%canopy_phase_active=.true.;r%ground_phase_active=.true.
 r%air_phase_parameters=p;r%saturation_model=2;r%dew_model=1
 r%air_condensate_export=.true.;r%phase_temperature_bounds_c=[-50d0,58d0]
 r%operational_combined_pond=.true.;r%operational_pond_origin=snapshot
 allocate(r%operational_wet_context,r%operational_ground_context)
 call prepare_operational_wet_context(p,wet,r%canopy_capacity_mm,caught,r%operational_wet_context,status)
 if(status/=0)error stop 'native wet context'
 call prepare_operational_ground_context(p,ground,incoming,r%cover,r%seconds,r%hydraulic_capacity_mm, &
  17d0,r%boesten_parameters,r%boesten_state,r%operational_ground_context,status, &
  pond_cm=0d0,combined_pond=.true.,origin=snapshot,actual_water_ports=.false.)
 if(status/=0)error stop 'native ground context'
 call select_operational_wet_mode(r%operational_wet_context,2)
 call select_operational_ground_mode(r%operational_ground_context,1)
 r%operational_material_coordinate_hint=.true.
 call observe_b2_condensate_enthalpy(p,20d0,0d0,hc,hv,status);x(1)=hc/4180d0
 call observe_b2_condensate_enthalpy(p,22d0,0d0,hc,hv,status);x(2)=hc/4180d0
 ! A positive soil-to-node gradient avoids the unrelated exact-empty,
 ! zero-vapor gauge at an initial skin/node equality.
 x(3)=20
 call observe_b2_condensate_enthalpy(p,18d0,0d0,hc,hv,status);x(4)=hc/4180d0
 x(5)=10d0
 call trial_b2_shared_surface(r,old,initial_guess=x,dry_condensation_branch=2,air_condensation_branch=2,diagnostics_unit=6, &
  reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
  opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.)
 print *, 'MANUFACTURED_FULL_DUAL',old%produced,old%status,old%solver_reason,old%solver_last_temperature, &
  old%solver_last_residual,old%dry_potential_vapor_mm,old%condensate_air_mm
 if(old%produced.or.old%solver_reason/=7.or.old%dry_potential_vapor_mm<=0.or.old%condensate_air_mm>=0) &
  error stop 'fixture needs real native warm dual wrong-sign root'
 if(.not.old%operational_wet%canopy%phase%ledger%admissible.or..not.old%operational_ground%phase%ledger%admissible) &
  error stop 'FULL native phases missing'
 r%operational_warm_double_sign_retry=.true.
 do i=1,10
  bad=r;poison=old
  select case(i)
  case(1);bad%operational_warm_double_sign_retry=.false.
  case(2);bad%operational_actual_ground_ports=.true.
  case(3);bad%operational_observed_vapor_mm=[0d0,0d0]
  case(4);poison%solver_last_x(1)=ieee_value(0d0,ieee_quiet_nan)
  case(5);poison%operational_wet%target_ice_fraction=.5d0
  case(6);poison%condensate_air_mm=0
  case(7);poison%dry_potential_vapor_mm=0
  case(8);poison%operational_ground%phase%candidate%water%ice=.01d0
  case(9);deallocate(bad%operational_ground_context)
  case(10);poison%solver_last_residual(1)=1d-4
  end select
  y=poison
  call retry_warm_double_sign_graph(bad,y,0,.false.,.false.,.false.,.true.)
  if(y%produced.or.y%solver_reason/=poison%solver_reason.or.any(y%temperature/=poison%temperature)) &
   error stop 'metadata/domain negative was promoted'
 enddo
 do i=1,5
  y=old
  call retry_warm_double_sign_graph(r,y,merge(1,0,i==1),i==2,i==3,i==5,i/=4)
  if(y%produced.or.y%solver_reason/=old%solver_reason)error stop 'work/reference negative promoted'
 enddo
 bad=r;bad%sw_down=1d8;y=old
 call retry_warm_double_sign_graph(bad,y,0,.false.,.false.,.false.,.true.)
 if(y%produced.or.y%solver_reason/=old%solver_reason.or.any(y%temperature/=old%temperature)) &
  error stop 'failed child replaced original refusal'
 y=old
 call retry_warm_double_sign_graph(r,y,0,.false.,.false.,.false.,.true.)
 print *, 'NATIVE_CLEAR_CHILD',y%produced,y%status,y%solver_reason,y%dry_condensation_branch, &
  y%air_condensation_branch,y%temperature,y%residual,y%dry_potential_vapor_mm,y%condensate_air_mm
 if(.not.y%produced.or.y%dry_condensation_branch/=1.or.y%air_condensation_branch/=1)error stop 'CLEAR child not produced'
 if(any(abs(y%residual)>=1d-5).or.y%dry_potential_vapor_mm<0.or.y%condensate_air_mm/=0)error stop 'final native gates'
 if(.not.y%operational_wet%canopy%phase%ledger%admissible.or..not.y%operational_ground%phase%ledger%admissible) &
  error stop 'final native phase missing'
 if(wet%water%liquid/=.1d0.or.operational_wet_mode(r%operational_wet_context)/=2.or. &
  operational_ground_mode(r%operational_ground_context)/=1)error stop 'origin/context mutated'
 print *, 'PASS ONE proposal warm double-sign composition; manufactured fixed transfer/public root model, not field'
end program
