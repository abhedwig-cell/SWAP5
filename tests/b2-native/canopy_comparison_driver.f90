program canopy_comparison_driver
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_canopy_demand_comparison
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_b2_canopy_interval
 use mod_b2_phase_trial_bounds
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base,before
 type(b2_canopy_demand_comparison_t)::c,again
 type(b2_phase_canopy_result_t)::direct
 type(b2_canopy_interval_result_t)::a
 type(b2_phase_pool_forcing_t)::f
 real(real64)::old,new,cap,q,lo,hi,rain,snow
 integer::i
 logical::ok
 p%phase%available=.true.;p%phase%owner='ACTUAL-FIRST3600-COMPONENT-COMPARISON'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 do i=1,5
  base=b2_phase_pool_state_t();rain=0;snow=0;q=0;cap=.2d0
  select case(i)
  case(1)
   base%water%liquid=9.5105627908539419d-14;base%water%temperature=15.647058833119763d0
   cap=.0035205771213248113d0;old=.12195300978782338d0;new=.12008632190118179d0
   call trial_b2_canopy_signed_interval(base%water%liquid,0d0,new,0d0,cap,a)
   f=b2_phase_pool_forcing_t();f%vapor_export=a%wet_vapor_mm;f%vapor_donor_c=22.433029340221683d0
   call bound_b2_phase_trial_heat(p,base,f,lo,hi,ok,16.319365961952400d0,q)
   if(.not.ok)error stop 'native current Q'
  case(2)
   base%water%liquid=.1d0;base%water%temperature=15;old=.001d0;new=.002d0
  case(3)
   base%water%liquid=.19d0;base%water%temperature=15;rain=.1d0;old=.001d0;new=.002d0
  case(4)
   base%water%ice=.1d0;base%snow_ice=.07d0;base%water%temperature=-10;old=.0001d0;new=.0002d0
  case(5)
   base%water%liquid=.1d0;base%water%temperature=15;old=.001d0;new=old
  end select
  before=base
  call compare_b2_phase_canopy_demands(p,base,cap,rain,snow,0d0,0d0,22.433029340221683d0,old,new,q,c,0d0,0d0,0d0,0d0)
  if(.not.c%comparison_valid)error stop 'native comparison failed'
  call trial_b2_phase_canopy(p,base,cap,rain,snow,0d0,0d0,22.433029340221683d0,new,q,direct,0d0,0d0,0d0,0d0)
  if(.not.direct%produced)error stop 'direct current failed'
  if(direct%phase%candidate%water%liquid/=c%current%phase%candidate%water%liquid.or. &
   direct%phase%candidate%water%ice/=c%current%phase%candidate%water%ice.or. &
   direct%phase%candidate%water%temperature/=c%current%phase%candidate%water%temperature.or. &
   any(direct%phase%ledger%u1/=c%current%phase%ledger%u1))error stop 'current operator altered'
  if(any(direct%phase%caloric%m1/=c%current%phase%caloric%m1).or. &
   any(direct%phase%caloric%source_out/=c%current%phase%caloric%source_out).or. &
   any(direct%phase%caloric%source_in/=c%current%phase%caloric%source_in).or. &
   any(direct%phase%caloric%source_t/=c%current%phase%caloric%source_t).or. &
   any(direct%phase%caloric%heat/=c%current%phase%caloric%heat).or. &
   direct%allocation%mean_wet_fraction/=c%current%allocation%mean_wet_fraction.or. &
   direct%liquid_throughfall/=c%current%liquid_throughfall.or. &
   direct%ice_throughfall/=c%current%ice_throughfall.or. &
   direct%phase%candidate%snow_ice/=c%current%phase%candidate%snow_ice)error stop 'current receipts altered'
  if(base%water%liquid/=before%water%liquid.or.base%water%ice/=before%water%ice.or. &
   base%water%temperature/=before%water%temperature.or.base%snow_ice/=before%snow_ice)error stop 'mutation'
  if(i==1)then
   if(min(c%water_mm(3,1),c%water_mm(3,2))<=0)error stop 'positive microstock erased'
   if(maxval(abs(c%water_difference_mm))>1d-8.or.maxval(abs(c%energy_difference_j_m2))>1d-4)error stop 'witness material'
  else if(i<5)then
   if(maxval(abs(c%water_difference_mm))<1d-8)error stop 'real physical effect hidden'
  else
   if(any(c%water_difference_mm/=0).or.any(c%energy_difference_j_m2/=0))error stop 'identity'
  endif
  print *,i,maxval(abs(c%water_difference_mm)),real(maxval(abs(c%energy_difference_j_m2)),real64), &
   c%current%phase%candidate%water%temperature,c%water_mm(3:5,2)
  call compare_b2_phase_canopy_demands(p,base,cap,rain,snow,0d0,0d0,22.433029340221683d0,old,new,q,again,0d0,0d0,0d0,0d0)
  if(any(c%water_mm/=again%water_mm).or.any(c%energy_j_m2/=again%energy_j_m2))error stop 'repeat'
 enddo
 call compare_b2_phase_canopy_demands(p,base,cap,0d0,0d0,0d0,0d0,0d0,old,new, &
  ieee_value(0d0,ieee_quiet_nan),c,0d0,0d0,0d0,0d0)
 if(c%comparison_valid)error stop 'NaN accepted'
 call compare_b2_phase_canopy_demands(p,base,0d0,0d0,0d0,0d0,0d0,0d0,old,new,0d0,c,0d0,0d0,0d0,0d0)
 if(c%comparison_valid)error stop 'zero capacity accepted'
 call compare_b2_phase_canopy_demands(p,base,cap,0d0,0d0,0d0,0d0,0d0,old,new,0d0,c,-.01d0,0d0,0d0,0d0)
 if(c%comparison_valid)error stop 'inconsistent current dry inputs accepted'
 print *,'CANOPY_DEMAND_COMPARISON=PASS'
end program
