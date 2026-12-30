program winter_supply_driver
 use iso_fortran_env,only:real64
 use mod_b2_surface_phase_pool
 use mod_b2_phase_trial_bounds
 use mod_b2_canopy_interval
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::s
 type(b2_phase_pool_forcing_t)::f
 type(b2_canopy_interval_result_t)::a
 real(real64)::lo,hi,q,storage,caught,capacity
 logical::ok,deficit
 integer::j
 p%phase%available=.true.;p%phase%owner='actual-material-supply-control'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=2
 p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 s%water%liquid=1.04549258d-10;s%water%temperature=16.2033d0
 f%rain=3.7277449015d-4;f%material_ice_in=3.671182985d-10
 f%rain_c=16;f%material_ice_c=0;f%vapor_donor_c=16
 f%vapor_export=3.9062510455d-4
 call bound_b2_phase_trial_heat(p,s,f,lo,hi,ok,16.2033d0,q,supply_deficit=deficit)
 if(ok.or..not.deficit)error stop 'actual finite supply deficit not distinguished'
 f%vapor_export=3.7d-4
 call bound_b2_phase_trial_heat(p,s,f,lo,hi,ok,16.2033d0,q,supply_deficit=deficit)
 if(.not.ok.or.deficit)error stop 'valid material source refused'
 call bound_b2_phase_trial_heat(p,s,f,lo,hi,ok,51d0,q,supply_deficit=deficit)
 if(ok.or.deficit)error stop 'temperature refusal misclassified as supply'
 ! The conservative lagged wet-demand anchor is a numerical guess only.
 ! Prove its overflow lower bound using the unchanged native signed ODE.
 do j=0,100
  capacity=.21d0;storage=capacity*j/100;caught=.001d0*j
  call trial_b2_canopy_signed_interval(storage,caught,storage+caught+capacity,0d0,capacity,a)
  if(a%status/=B2_CANOPY_OK.or.a%overflow_mm/=0)error stop 'anchor is not zero-overflow'
  if(abs(a%storage_end_mm-storage-caught+a%evaporation_mm-a%dew_mm+a%overflow_mm)>1d-12) &
   error stop 'anchor native water balance'
 enddo
 print *,'B2_NATIVE_SUPPLY_REFUSAL_AND_ANCHOR=PASS'
end program
