program winter_snow_tracer_driver
 use iso_fortran_env,only:real64
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_b2_phase_trial_bounds
 use mod_b2_canopy_interval
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base
 type(b2_phase_pool_forcing_t)::f
 type(b2_canopy_interval_result_t)::allocation
 type(b2_phase_canopy_result_t)::result
 real(real64)::heat,lo,hi,demand
 real(real64),parameter::capacity=.033459866105324997d0,snow=.00051904549941455405d0
 logical::available
 integer::i
 p%phase%available=.true.;p%phase%owner='actual-Hels-450s-full-snow-tracer'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=2
 p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 ! Actual last accepted 23h+15m state before the retained dt450 stage refusal.
 base%water%ice=.0010097679701679034d0;base%snow_ice=base%water%ice
 base%water%temperature=-15.722724208973039d0
 do i=1,100
  demand=.0009285d0+real(i,real64)*1d-8
  call trial_b2_canopy_interval(base%water%ice,snow,demand,capacity,allocation)
  f=b2_phase_pool_forcing_t();f%snow=snow;f%snow_c=-15.468294962337779d0
  f%vapor_donor_c=-15.468625735164515d0;f%vapor_export=allocation%evaporation_mm-allocation%dew_mm
  call bound_b2_phase_trial_heat(p,base,f,lo,hi,available,-15.722651580168948d0,heat)
  if(.not.available)error stop 'native heat bound unavailable'
  call trial_b2_phase_canopy(p,base,capacity,0d0,snow,0d0,f%snow_c,f%vapor_donor_c,demand,heat,result)
  if(.not.result%produced.or..not.result%phase%ledger%admissible)error stop 'native phase/E13 refusal'
  if(result%phase%candidate%snow_ice/=result%phase%candidate%water%ice)error stop 'all-snow canonical tracer changed'
 enddo
 print *,'B2_NATIVE_SNOW_TRACER_ICE_BOUND=PASS',result%phase%candidate%snow_ice,result%phase%ledger%energy_column
end program
