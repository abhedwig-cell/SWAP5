program detached_scalar_budget_contract
 use iso_fortran_env,only:real64,int64
 use mod_b2_shared_surface_energy
 use mod_operational_b2_scalar_hint_budget
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_operational_b2_ground_closure
 implicit none
 type(b2_surface_request_t)::r,copy,physical
 type(b2_surface_result_t)::y,again
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::g,c
 type(b2_phase_pool_forcing_t)::incoming
 type(b2_phase_pool_result_t)::ground
 type(b2_phase_canopy_result_t)::canopy
 type(operational_ground_closure_info_t)::info
 type(scalar_hint_budget_t),target::budget
 integer(int64)::used,limit,kinds(3)
 integer::i,status
 real(real64)::drain
 logical::ok
 p%phase%available=.true.;p%phase%owner='detached-numerical-budget-component'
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
 physical=r
 if(.not.scalar_hint_budget_exhausted(budget))error stop 'default opaque handle ready'
 if(scalar_hint_work_step(budget,1))error stop 'default opaque handle consumed'
 do i=1,3
  call initialize_scalar_hint_budget(budget,merge(1,merge(8,32,i==2),i==1))
  r=physical;r%operational_scalar_hint_work_cap=32;r%operational_numerical_hint_only=.true.
  r%operational_scalar_hint_budget=>budget
  copy=r
  call trial_operational_ground_closure(p,g,c,copy,y,ground,canopy,drain,ok,incoming,info)
  call observe_scalar_hint_budget(budget,used,limit,kinds,status)
  if(ok.or.y%produced.or.ground%produced.or.canopy%phase%produced)error stop 'budget published candidate'
  if(status/=NUM_HINT_UNAVAILABLE.or.y%solver_reason/=NUM_HINT_UNAVAILABLE.or.info%status/=NUM_HINT_UNAVAILABLE) &
   error stop 'budget status lost across nested scalar searches'
  if(used/=limit.or.sum(kinds)/=used)error stop 'aggregate budget accounting'
  if(i>1.and.kinds(2)<1)error stop 'no counted native evaluation'
  if(.not.associated(copy%operational_scalar_hint_budget,r%operational_scalar_hint_budget))error stop 'clone reset budget'
  if(associated(physical%operational_scalar_hint_budget).or.physical%operational_numerical_hint_only)error stop 'physical tagged'
  if(g%water%liquid/=0.or.g%water%ice/=0.or.c%water%liquid/=0.or.drain/=0)error stop 'origin mutated'
  print *, 'DETACHED_EXHAUSTED',used,limit,kinds,status
 enddo
 ! A positive policy alone is not activation: NULL+untagged is literal.
 r=physical
 call trial_operational_ground_one_newton(p,g,c,r,y,ground,canopy,drain,ok,incoming,info)
 if(.not.ok)error stop 'physical baseline'
 again=y;r%operational_scalar_hint_work_cap=1
 call trial_operational_ground_one_newton(p,g,c,r,y,ground,canopy,drain,ok,incoming,info)
 if(.not.ok.or.any(y%temperature/=again%temperature).or.any(y%residual/=again%residual))error stop 'detached NULL parity'
 ! Actual CURRENT remains unbounded; only its failed numerical SEARCH is capped.
 r%sw_down=1d8
 call trial_operational_ground_one_newton(p,g,c,r,y,ground,canopy,drain,ok,incoming,info)
 if(ok.or.y%produced.or.info%observable_certificate.or.y%solver_reason==NUM_HINT_UNAVAILABLE) &
  error stop 'exhaustion replaced original CURRENT refusal'
 if(associated(r%operational_scalar_hint_budget).or.r%operational_numerical_hint_only)error stop 'borrow escaped wrapper'
 print *, 'PASS original CURRENT refusal retained; detached numerical hint only'
end program
