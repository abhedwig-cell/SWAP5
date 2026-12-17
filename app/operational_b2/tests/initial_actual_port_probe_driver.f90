program initial_actual_port_probe_contract
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_shared_surface_energy
 use mod_operational_b2_ground_closure
 use mod_operational_b2_ground_pond
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 implicit none
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::predictor,y,poison
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::g,c
 type(b2_phase_pool_forcing_t)::incoming
 type(b2_phase_pool_result_t)::ground
 type(b2_phase_canopy_result_t)::canopy
 type(operational_ground_closure_info_t)::info
 type(ground_pond_owner_t)::owner
 type(ground_pond_snapshot_t)::snapshot
 type(ground_pond_projection_t)::projection
 type(operational_actual_port_inspection_t)::inspection
 real(real64)::drain,pair(2),request_before(4)
 integer::status,work(3)
 logical::ok,enabled
 character(32)::mode
 call get_command_argument(1,mode);enabled=trim(mode)=='enabled'
 p%phase%available=.true.;p%phase%owner='initial-CURRENT-port-workpolicy-component'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 call initialize_empty_ground_pond(owner,p,repeat('a',64),1,0d0,0d0,0d0,status)
 if(status/=0)error stop 'native origin init'
 call observe_ground_pond(owner,0d0,0d0,0d0,snapshot,projection,status)
 call ground_pond_snapshot_state(snapshot,g,projection,status)
 if(status/=0)error stop 'native origin snapshot'
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%operational_material_coordinate_hint=.true.;r%operational_combined_pond=.true.
 r%operational_constitutive_probes=.true.
 allocate(r%operational_pond_origin);r%operational_pond_origin=snapshot
 r%seconds=900;r%air_c=15;r%air_q=.005d0;r%sw_down=300;r%lw_down=340
 r%ra=40;r%rb=25;r%rf=150;r%stomatal=100
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-500d0];r%hydraulic%water_content=[.3d0]
 r%root_donor_c=[10d0];r%heat_conductance=12;r%heat_intercept_c=8;r%hydraulic_capacity_mm=.5d0
 r%boesten_parameters%cofred=.54d0
 call trial_operational_ground_one_newton(p,g,c,r,predictor,ground,canopy,drain,ok,incoming,info)
 if(.not.ok.or..not.predictor%produced)error stop 'THIS-interval predictor unavailable'
 pair=[predictor%operational_ground%soil_vapor_mm,predictor%operational_ground%surface_liquid_vapor_mm]
 incoming%exfiltration=pair(1)
 r%operational_actual_ground_ports=.true.
 allocate(r%operational_observed_vapor_mm(2));r%operational_observed_vapor_mm=pair
 r%operational_initial_actual_port_probe=enabled
 open(91,file='normal.dat',access='stream',form='unformatted',status='replace')
 call trial_operational_ground_one_newton(p,g,c,r,y,ground,canopy,drain,ok,incoming,info,previous_surface=predictor)
 if(.not.ok.or..not.y%produced.or..not.ground%ledger%admissible)error stop 'no-mismatch ordinary root changed'
 write(91)y%temperature,y%node_q,y%residual,y%soil_mm,y%g,y%rn,y%h,y%le
 write(91)ground%caloric%m0,ground%caloric%m1,ground%caloric%source_in,ground%caloric%source_out, &
  ground%caloric%source_t,ground%caloric%heat
 close(91)
 ! Distinct predictor physical outputs and raw SAME-call certificate metadata
 ! are poisoned. Only its finite numerical T/chi/node/branch seed is usable.
 poison=predictor;poison%soil_mm=12345;poison%operational_ground%soil_vapor_mm=999
 poison%operational_raw_point_available=.true.;poison%operational_raw_point=ieee_value(0d0,ieee_quiet_nan)
 ! Deliberately impossible initial independent actual-vapor pair. No matching
 ! field authority or claim of no root exists is attached to this fixture.
 incoming%exfiltration=0;r%operational_observed_vapor_mm=0
 request_before=[r%seconds,r%heat_conductance,r%heat_intercept_c,r%hydraulic_capacity_mm]
 if(enabled)then
  call trial_operational_ground_one_newton(p,g,c,r,y,ground,canopy,drain,ok,incoming,info,previous_surface=poison)
  if(ok.or.y%produced.or.ground%produced.or.canopy%produced)error stop 'shortcut published physical candidate'
  if(any(request_before/=[r%seconds,r%heat_conductance,r%heat_intercept_c,r%hydraulic_capacity_mm])) &
   error stop 'shortcut mutated CURRENT request'
  if(g%water%liquid/=0.or.g%water%ice/=0.or.r%operational_observed_vapor_mm(1)/=0)error stop 'shortcut changed S0/ports'
  if(test_port_work(3)/=1)error stop 'typed mismatch not exactly one'
 endif
 ! Measure one same-S0 mismatch call against the literal old wrapper search.
 test_port_work=0
 call trial_operational_ground_one_newton(p,g,c,r,y,ground,canopy,drain,ok,incoming,info,previous_surface=predictor)
 work=test_port_work
 if(enabled.and.(ok.or.y%produced))error stop 'NEXT trigger became admission'
 if(enabled.and.(work(1)/=1.or.work(2)/=0.or.work(3)/=1))error stop 'not one FULL attempt/zero FD'
 print *, 'PORT_WORK full_evaluate numerical_evaluate typed_mismatch',work
 ! Invalid predictor: inspector must decline and the literal old search run.
 poison=predictor;poison%produced=.false.
 incoming%exfiltration=pair(1);r%operational_observed_vapor_mm=pair;test_port_work=0
 call trial_operational_ground_one_newton(p,g,c,r,y,ground,canopy,drain,ok,incoming,info,previous_surface=poison)
 if(test_port_work(3)/=0.or.sum(test_port_work(:2))<2)error stop 'invalid seed bypassed ordinary search'
 print *, 'INVALID_SEED_ORDINARY_STATUS',ok,y%status,test_port_work
 print *, 'PASS fresh CURRENT typed port mismatch workpolicy; no physical reuse'
end program
