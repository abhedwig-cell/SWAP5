program ground_closure_contract
 use iso_fortran_env,only:real64
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_operational_b2_ground_closure
 implicit none
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::y,again
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::g,c
 type(b2_phase_pool_forcing_t)::incoming
 type(b2_phase_pool_result_t)::ground
 type(b2_phase_canopy_result_t)::canopy
 type(operational_ground_closure_info_t)::info
 real(real64)::drain,t0,t1
 logical::ok
 integer::i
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
 do i=1,4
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
  else
   if(info%bare_soil.or.info%soil_vapor_mm/=0)error stop 'incoming ice owner'
   if(abs(ground%candidate%water%liquid+ground%candidate%water%ice+drain+info%pool_vapor_mm-.05d0)>1d-12) &
    error stop 'incoming ice mass ledger'
  endif
  if(i==2.and.abs(drain-.2d0)>1d-12)error stop 'native rain throughflow'
  again=y
  call trial_operational_ground_closure(p,g,c,r,y,ground,canopy,drain,ok,incoming,info)
  if(.not.ok.or.any(y%temperature/=again%temperature))error stop 'local retry changed immutable input'
 enddo
 print '(a)','PASS actual local shared atmosphere + phase canopy/ground, warm/dry/rain/cold snow; no soil solves'
end program
