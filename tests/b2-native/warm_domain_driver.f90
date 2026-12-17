! Actual Kalm August atmospheric boundary, isolated one-cell surface fixture.
! Imposed skin temperatures test domain access, NOT full chronological balance.
program warm_domain_driver
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_saturation_vapor
 implicit none
 type(b2_surface_request_t)::r,ref,bad
 type(b2_surface_result_t)::y,again,original
 real(real64)::e,t
 integer::i,st
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%seconds=7.03125d0;r%air_c=32.710347222892722d0;r%air_q=.0068745850585401058d0
 r%pressure_pa=101631.21875d0;r%air_density=1.1527405704608791d0
 r%sw_down=780.5333333333333d0;r%lw_down=385.82125000000002d0
 r%ra=68.981932387321635d0;r%rb=1;r%rf=77.472873582050880d0
 r%ground_phase_active=.true.;r%ground_bare_soil=.true.;r%ground_vapor_capacity_mm=.0001249617911724954d0
 r%rain_temperature_c=r%air_c;r%saturation_model=2;r%dew_model=1;r%air_condensate_export=.true.
 allocate(r%air_phase_parameters)
 r%air_phase_parameters%phase%available=.true.;r%air_phase_parameters%phase%owner='BOUNDED-WARM-DOMAIN-FIXTURE'
 r%air_phase_parameters%phase%ice_cp=2100;r%air_phase_parameters%phase%tmin=-50;r%air_phase_parameters%phase%tmax=58
 r%air_phase_parameters%retention=.05d0;r%air_phase_parameters%pond_capacity=2
 r%air_phase_parameters%snow_density=200;r%air_phase_parameters%ice_density=917;r%air_phase_parameters%water_density=1000
 r%air_phase_parameters%snow_k=.2d0;r%air_phase_parameters%ice_k=2.2d0;r%air_phase_parameters%water_k=.6d0
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-18641.388852758297d0];r%hydraulic%water_content=[.14714489918044371d0]
 r%root_donor_c=[48.546663628288940d0];r%boesten_parameters%cofred=.54d0
 r%ground_temperature_c=49.9d0
 call trial_b2_shared_surface(r,original)
 if(.not.original%produced)error stop 'old domain fixture'
 ref=r;ref%phase_temperature_bounds_c=[-50d0,50d0]
 call trial_b2_shared_surface(ref,y)
 if(.not.y%produced.or.any(y%temperature/=original%temperature).or.y%node_q/=original%node_q.or. &
  any(y%residual/=original%residual))error stop 'default envelope differs explicit reference'
 do i=1,2
  if(i==1)t=50.1d0
  if(i==2)t=57.9d0
  r%ground_temperature_c=t
  call trial_b2_shared_surface(r,y)
  if(y%produced.or.y%status/=B2_ENERGY_INPUT)error stop 'default50 hot refusal'
  r%phase_temperature_bounds_c=[-50d0,58d0]
  call trial_b2_shared_surface(r,y)
  if(.not.y%produced.or.y%temperature(3)/=t.or.maxval(abs(y%residual))>=1d-5)error stop 'declared warm domain'
  call trial_b2_shared_surface(r,again)
  if(.not.again%produced.or.any(y%temperature/=again%temperature).or.y%node_q/=again%node_q)error stop 'repeat'
  print *, 'WARM_DOMAIN',t,y%temperature,y%node_q,maxval(abs(y%residual)),y%soil_mm
  r%phase_temperature_bounds_c=[-50d0,50d0]
 enddo
 bad=r;bad%phase_temperature_bounds_c=[-50d0,58.1d0]
 call trial_b2_shared_surface(bad,y)
 if(y%produced.or.y%status/=B2_ENERGY_INPUT)error stop 'oversized declared envelope'
 bad=r;bad%phase_temperature_bounds_c(2)=ieee_value(0d0,ieee_quiet_nan)
 call trial_b2_shared_surface(bad,y)
 if(y%produced.or.y%status/=B2_ENERGY_INPUT)error stop 'NaN envelope'
 bad=r;bad%phase_temperature_bounds_c=[-50d0,58d0];bad%ground_temperature_c=50.1d0;bad%ground_ice=.true.
 call trial_b2_shared_surface(bad,y)
 if(y%produced.or.y%status/=B2_ENERGY_INPUT)error stop 'positive ice'
 call b2_saturation_pressure(2,58.9d0,.false.,e,st)
 if(st/=B2_SAT_DOMAIN)error stop 'MK10 extrapolation'
 call b2_saturation_pressure(2,57.9d0,.false.,e,st)
 if(st/=B2_SAT_OK)error stop 'MK10 published domain'
 print *,'B2_WARM_PHASE_DOMAIN=PASS'
end program
