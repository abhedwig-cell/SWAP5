program supply_seed_component
 use iso_fortran_env,only:real64
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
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
 type(b2_surface_result_t)::predictor,old,y,again
 real(real64)::x(5),pair(2),delta
 integer::status,points,children
 p%phase%available=.true.;p%phase%owner='SCOPED_COMPONENT_NOT_CAT_ATMOSPHERE'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 call initialize_empty_ground_pond(owner,p,repeat('c',64),1,0d0,0d0,0d0,status,empty_temperature_c=16.272961496197880d0)
 if(status/=0)error stop 'native origin'
 call observe_ground_pond(owner,0d0,0d0,0d0,snapshot,projection,status)
 call ground_pond_snapshot_state(snapshot,g,projection,status)
 c%water%liquid=.64516129032341007d0;c%water%temperature=12.073219665152118d0
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%seconds=863.99999577552080d0;r%air_c=14.743732004998151d0;r%pressure_pa=99792.265625d0
 r%air_q=.012d0;r%sw_down=0;r%lw_down=347.74909722222225d0
 r%cover=1;r%lai=3;r%storage_mm=c%water%liquid;r%canopy_capacity_mm=c%water%liquid
 r%canopy_water_temperature0_c=c%water%temperature;r%canopy_temperature_c=c%water%temperature;r%canopy_phase_active=.true.
 r%ground_phase_active=.true.;r%ground_temperature_c=g%water%temperature
 ! Manufactured constant transfer: not an inferred actual RSL or field fixture.
 r%ra=40;r%rb=10000;r%rf=100;r%stomatal=100
 r%heat_conductance=1000;r%heat_intercept_c=16.381210464920873d0;r%hydraulic_capacity_mm=1
 r%boesten_parameters%cofred=.54d0
 r%root_parameters%active_nodes=2;r%root_parameters%hlim3h=-200;r%root_parameters%hlim3l=-800
 r%root_parameters%hlim4=-8000;r%root_parameters%adcrh=.5d0;r%root_parameters%adcrl=.1d0
 r%root_request%rooted_nodes=2;r%root_request%cumulative_root_fraction=[0d0,.4d0,1d0]
 r%hydraulic%active_nodes=2;r%hydraulic%pressure_head=[-500d0,-500d0];r%hydraulic%water_content=[.3d0,.3d0]
 r%root_donor_c=[16.381210464920873d0,16.381210464920873d0]
 r%air_phase_parameters=p;r%saturation_model=2;r%dew_model=1;r%air_condensate_export=.true.
 r%phase_temperature_bounds_c=[-50d0,58d0]
 r%operational_combined_pond=.true.;allocate(r%operational_pond_origin);r%operational_pond_origin=snapshot
 allocate(r%operational_ground_context,r%operational_wet_context)
 call prepare_operational_wet_context(p,c,r%canopy_capacity_mm,caught,r%operational_wet_context,status)
 if(status/=0)error stop 'wet context'
 call select_operational_wet_mode(r%operational_wet_context,1)
 call context(r,.false.)
 x=[12d0,12d0,16d0,12d0,9d0];r%operational_material_coordinate_hint=.true.
 call solve(r,predictor)
 print *,'PREDICTOR',predictor%produced,predictor%status,predictor%solver_reason,predictor%temperature,predictor%residual
 if(.not.predictor%produced.or..not.predictor%operational_raw_point_available)error stop 'manufactured predictor refused'
 x=predictor%operational_raw_point
 if(predictor%operational_wet%canopy%allocation%mean_wet_fraction/=1)error stop 'not fullwet'
 delta=nearest(c%water%liquid,1d0)-c%water%liquid
 pair=[predictor%operational_ground%soil_vapor_mm-delta,predictor%operational_ground%surface_liquid_vapor_mm+delta]
 if(minval(pair)<=0)error stop 'both positive origins required'
 incoming%exfiltration=pair(1)
 r%operational_actual_ground_ports=.true.;r%operational_observed_vapor_mm=pair
 call context(r,.true.)
 call solve(r,old)
 print *,'ORIGINAL_ACTUAL',old%produced,old%status,old%solver_reason,old%operational_ground%actual_vapor_bound
 if(old%produced.or..not.old%operational_ground%actual_vapor_bound)error stop 'actual funding refusal required'
 if(test_supply_points/=0.or.test_supply_children/=0)error stop 'default feature entered'
 r%operational_wet_supply_seed_retry=.true.;call solve(r,y)
 print *,'RECOVERY',y%produced,y%status,y%solver_reason,y%temperature,y%residual,test_supply_points,test_supply_children
 if(y%produced.or.test_supply_children/=0.or.test_supply_points/=7)error stop 'bounded negative changed'
 if(y%status/=old%status.or.y%solver_reason/=old%solver_reason.or. &
  any(y%solver_last_x/=old%solver_last_x).or.any(y%solver_last_residual/=old%solver_last_residual))error stop 'original failure changed'
 if(any(y%operational_wet%canopy%phase%caloric%m1/=old%operational_wet%canopy%phase%caloric%m1).or. &
  any(y%operational_wet%canopy%phase%caloric%source_out/=old%operational_wet%canopy%phase%caloric%source_out).or. &
  any(y%operational_wet%canopy%phase%caloric%heat/=old%operational_wet%canopy%phase%caloric%heat))error stop 'failed original FULL receipt changed'
 points=test_supply_points;children=test_supply_children
 trial=r;trial%operational_actual_ground_ports=.false.
 call retry_current_wet_supply_seed(trial,x,old,.false.,1,0,1,2,.false.,.false.,.false.,again)
 if(again%produced.or.test_supply_points/=points)error stop 'actual guard'
 call retry_current_wet_supply_seed(r,x,old,.true.,1,0,1,2,.false.,.false.,.false.,again)
 if(again%produced.or.test_supply_points/=points)error stop 'numeric base promoted'
 call retry_current_wet_supply_seed(r,x,old,.false.,2,0,1,2,.false.,.false.,.false.,again)
 if(again%produced.or.test_supply_points/=points)error stop 'noninitial'
 trial=r;trial%operational_wet_supply_seed_child=.true.;call solve(trial,again)
 if(again%produced.or.test_supply_children/=children.or.test_supply_points/=points)error stop 'child recursion'
 if(c%water%liquid/=.64516129032341007d0.or.g%water%liquid/=0.or.g%water%ice/=0.or.any(r%operational_observed_vapor_mm/=pair))error stop 'origin mutated'
 print *,'SUPPLY_SEED_BOUNDED_NEGATIVE_PASS; exact positive Cat is separate opaque shadow'
contains
 subroutine context(request,actual)
  type(b2_surface_request_t),intent(inout)::request
  logical,intent(in)::actual
  if(actual)then
   call prepare_operational_ground_context(p,g,incoming,request%cover,request%seconds,request%hydraulic_capacity_mm, &
    request%root_donor_c(1),request%boesten_parameters,request%boesten_state,request%operational_ground_context,status, &
    pond_cm=0d0,combined_pond=.true.,origin=snapshot,actual_water_ports=.true.,observed_vapor_mm=pair)
  else
   call prepare_operational_ground_context(p,g,incoming,request%cover,request%seconds,request%hydraulic_capacity_mm, &
    request%root_donor_c(1),request%boesten_parameters,request%boesten_state,request%operational_ground_context,status, &
    pond_cm=0d0,combined_pond=.true.,origin=snapshot,actual_water_ports=.false.)
  endif
  if(status/=0)error stop 'ground context'
  call select_operational_ground_mode(request%operational_ground_context,1)
 end subroutine
 subroutine solve(request,result)
  type(b2_surface_request_t),intent(in)::request
  type(b2_surface_result_t),intent(out)::result
  call trial_b2_shared_surface(request,result,initial_guess=x,dry_condensation_branch=1,air_condensation_branch=2, &
   reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
   opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.)
 end subroutine
end program
