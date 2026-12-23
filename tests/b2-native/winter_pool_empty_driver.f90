program winter_pool_empty_driver
 use iso_fortran_env,only:real64
 use mod_b2_surface_phase_pool
 use mod_b2_phase_trial_bounds
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base
 type(b2_phase_pool_forcing_t)::f
 type(b2_phase_pool_result_t)::result
 real(real64)::lo,hi,q
 logical::available
 p%phase%available=.true.;p%phase%owner='actual-frost-exhaust-empty-endpoint'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=2
 p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 base%water%ice=.1d0;base%water%temperature=-12;base%snow_ice=.1d0;f%vapor_export=.1d0
 call bound_b2_phase_trial_heat(p,base,f,lo,hi,available,-12d0,q)
 if(.not.available)stop 10
 f%heat_j_m2=q
 call trial_b2_surface_phase_pool(p,base,f,result)
 if(.not.result%produced.or..not.result%empty_endpoint)stop 11
 if(result%candidate%water%ice+result%candidate%water%liquid/=0)stop 12
 if(abs(result%candidate%water%temperature+12d0)>1d-9)stop 13
 if(.not.result%ledger%admissible.or.result%ice_vapor_export/=.1d0)stop 14
 base%water%ice=0;base%water%liquid=.1d0;base%water%temperature=5;base%snow_ice=0
 call bound_b2_phase_trial_heat(p,base,f,lo,hi,available,10d0,q)
 f%heat_j_m2=q
 call trial_b2_surface_phase_pool(p,base,f,result)
 if(.not.result%produced.or..not.result%empty_endpoint.or..not.result%ledger%admissible)stop 15
 if(abs(result%candidate%water%temperature-10d0)>1d-9)stop 16
 f%vapor_export=.2d0
 call trial_b2_surface_phase_pool(p,base,f,result)
 if(result%produced.or.result%status/=B2_POOL_SUPPLY)stop 17
 print *,'B2_NATIVE_ZERO_POOL_ENDPOINT=PASS'
end program
