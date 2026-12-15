program winter_canopy_rounding_driver
 use iso_fortran_env,only:real64
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base
 type(b2_phase_canopy_result_t)::result
 real(real64),parameter::capacity=.21072800000000003d0
 real(real64)::heat
 integer::i
 p%phase%available=.true.;p%phase%owner='actual-Lem-full-canopy-roundtrip'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=2
 p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 base%water%liquid=capacity;base%water%temperature=5.159405565208286d0
 do i=1,20
  heat=0
  call trial_b2_phase_canopy(p,base,capacity,.0142d0,0d0,6.264080794239362d0,0d0, &
   5.299116988558373d0,.00005095017566452327d0,heat,result)
  if(.not.result%produced)stop 10
  if(result%phase%candidate%water%liquid+result%phase%candidate%water%ice/=capacity)stop 11
  if(.not.result%phase%ledger%admissible)stop 12
  base=result%phase%candidate
 enddo
 print *,'B2_NATIVE_FULL_CANOPY_EXACT_CAPACITY=PASS',base%water%liquid,result%phase%ledger%energy_column
end program
