program winter_pool_driver
 use iso_fortran_env,only:real64
 use mod_b2_surface_phase_pool
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::s
 type(b2_phase_pool_forcing_t)::f
 type(b2_phase_pool_result_t)::a,b,c
 p%phase%available=.true.;p%phase%owner='explicit-native-pool-contract'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=2
 p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 s%water%ice=10;s%water%temperature=-2;s%snow_ice=10
 f%rain=1;f%rain_c=5;f%snow=2;f%snow_c=-5;f%heat_j_m2=2d5
 call trial_b2_surface_phase_pool(p,s,f,a)
 call check(a%produced,'snow rain melt native')
 call check(a%candidate%water%ice<12.and.a%candidate%water%liquid>0,'native mixed phase')
 call check(abs(a%ledger%water_column)<1d-12.and.abs(a%ledger%energy_column)<1d-5,'native E13 budgets')
 call trial_b2_surface_phase_pool(p,s,f,b)
 call check(a%candidate%water%ice==b%candidate%water%ice.and.a%candidate%water%liquid==b%candidate%water%liquid,'discarded repeat')
 f%infiltration=20
 call trial_b2_surface_phase_pool(p,s,f,c)
 call check(c%status==B2_POOL_SUPPLY.and..not.c%produced,'liquid supply rejection')
 f%infiltration=0;f%vapor_export=.01d0;f%heat_j_m2=-1000
 call trial_b2_surface_phase_pool(p,s,f,c)
 call check(c%produced,'sublimation drawing cold storage')
 call check(c%ice_vapor_export>0.and.abs(c%ledger%energy_column)<1d-5,'sublimation ledger')
 s%water%ice=0;s%water%liquid=1;s%water%temperature=5;s%snow_ice=0
 f=b2_phase_pool_forcing_t();f%rain=5;f%rain_c=10;f%infiltration=1
 call trial_b2_surface_phase_pool(p,s,f,c)
 call check(c%produced,'warm pond rain')
 call check(abs(c%pond_liquid-2d0)<1d-12.and.abs(c%runoff-3d0)<1d-12,'pond infiltration runoff allocation')
 call check(abs(c%candidate%water%temperature-55d0/6d0)<1d-12,'rain sensible enthalpy')
 print *,'B2_NATIVE_SNOW_POND_PHASE=PASS',a%candidate%water%ice,a%candidate%water%liquid,c%runoff,c%ledger%energy_column
contains
 subroutine check(ok,label)
 logical,intent(in)::ok
 character(*),intent(in)::label
 if(.not.ok)then
  print *,'FAILED ',label,' statuses ',a%status,b%status,c%status,c%native_status
  error stop 1
 endif
 end subroutine
end program
