program saturation_surface_driver
 use iso_fortran_env,only:real64
 use mod_b2_shared_surface_energy
 use mod_b2_surface_newton_trace
 use mod_b2_saturation_vapor
 implicit none
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::y,again
 integer::model,status,trace_unit
 real(real64)::q,flux
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%ground_phase_active=.true.;r%ground_ice=.true.;r%ground_vapor_capacity_mm=10
 r%ground_albedo=.8d0;r%ground_emissivity=.99d0;r%ground_temperature_c=-5
 r%seconds=900;r%air_c=-3;r%air_q=.0015d0;r%sw_down=0;r%lw_down=250
 r%dynamic_transfer=.true.;r%transfer_parameters%canopy_active=.false.
 r%transfer_parameters%reference_height_m=31;r%transfer_parameters%wind_m_s=2
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-500d0];r%hydraulic%water_content=[.3d0]
 r%root_donor_c=[-2d0]
 do model=0,2
  r%saturation_model=model
  call trial_b2_shared_surface(r,y)
  if(.not.y%produced)error stop 'native saturation-family surface'
  if(maxval(abs(y%residual))>=1d-5)error stop 'unchanged raw residual gate'
  call b2_saturation_specific_humidity(model,r%ground_temperature_c,r%pressure_pa,.true.,q,status)
  if(status/=0)error stop 'native saturation owner'
  flux=r%air_density*(q-y%node_q)/y%transfer%rf
  if(abs(flux-y%soil_mm/r%seconds)>1d-15)error stop 'actual native ice-family flux'
  if(abs(sum(y%vapor_surface_w_m2)-y%vapor_air_w_m2+y%surface_sensible_w_m2-y%h)>1d-5) &
   error stop 'independent node material enthalpy'
  call trial_b2_shared_surface(r,again)
  if(any(y%temperature/=again%temperature).or.y%node_q/=again%node_q)error stop 'repeat mutation'
 enddo
 r%saturation_model=0
 open(newunit=trace_unit,status='scratch',action='readwrite')
 call trace_b2_shared_surface_request(r,trace_unit)
 close(trace_unit)
 do model=1,2
  call trial_b2_shared_surface(r,y,diagnostic_canopy_topology=model)
  if(y%produced.or.y%solver_reason/=6)error stop 'diagnostic root physically admitted'
 enddo
 r%saturation_model=1;r%ground_ice=.false.;r%ground_temperature_c=59
 call trial_b2_shared_surface(r,y)
 if(y%produced)error stop 'MK hot-domain extrapolation'
 r%ground_temperature_c=-5;r%air_condensate_export=.true.
 call trial_b2_shared_surface(r,y)
 if(y%produced)error stop 'unimplemented fog export admitted'
 r%air_condensate_export=.false.;r%dew_model=1
 call trial_b2_shared_surface(r,y)
 if(y%produced)error stop 'unbound continuous dew admitted'
 print '(a)','B2_NATIVE_SATURATION_GRAPH=PASS'
end program
