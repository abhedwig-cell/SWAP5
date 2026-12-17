program canopy_observability
 use iso_fortran_env,only:real64,real128
 use mod_b2_canopy_interval
 use mod_b2_phase_canopy
 use mod_b2_surface_phase_pool
 use mod_b2_phase_trial_bounds
 use mod_phase_energy13
 implicit none
 type(b2_canopy_interval_result_t)::a,b
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base
 type(b2_phase_pool_forcing_t)::f
 type(b2_phase_canopy_result_t)::old,new
 real(real64)::heat(2),lo,hi,storage(2)
 real(real128)::h,vapor(2)
 integer::i,status
 logical::ok
 real(real64),parameter::s0=9.5105627908539419d-14,capacity=.0035205771213248113d0
 real(real64),parameter::old_demand=.12195300978782338d0,new_demand=.12008632190118179d0
 call trial_b2_canopy_signed_interval(s0,0d0,old_demand,0d0,capacity,a)
 call trial_b2_canopy_signed_interval(s0,0d0,new_demand,0d0,capacity,b)
 if(a%status/=B2_CANOPY_OK.or.b%status/=B2_CANOPY_OK)error stop 'native allocation'
 if(a%storage_end_mm<=0.or.b%storage_end_mm<=0)error stop 'real positive retained mass erased'
 print *,'DEMAND',old_demand,new_demand
 print *,'ACTUAL_WET_VAPOR',a%wet_vapor_mm,b%wet_vapor_mm,a%wet_vapor_mm-b%wet_vapor_mm
 print *,'ACTUAL_RETAINED',a%storage_end_mm,b%storage_end_mm,a%storage_end_mm-b%storage_end_mm
 print *,'ACTUAL_OVERFLOW',a%overflow_mm,b%overflow_mm
 print *,'ACTUAL_MEAN_WET',a%mean_wet_fraction,b%mean_wet_fraction
 print *,'SUBTRACTED_REMAINDER',s0-a%wet_vapor_mm,s0-b%wet_vapor_mm
 if(abs(old_demand-new_demand)<=1d-8)error stop 'raw demand negative control'
 if(max(abs(a%wet_vapor_mm-b%wet_vapor_mm),abs(a%storage_end_mm-b%storage_end_mm))>=1d-8)error stop 'physical allocation differs'
 p%phase%available=.true.;p%phase%owner='ACTUAL_MAY14_MICROSTORE_WITNESS'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=2
 p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 base%water%liquid=s0;base%water%temperature=15.647058833119763d0
 do i=1,2
  if(i==1)then
   f%vapor_export=a%wet_vapor_mm
  else
   f%vapor_export=b%wet_vapor_mm
  endif
  f%vapor_donor_c=22.433029340221683d0
  call bound_b2_phase_trial_heat(p,base,f,lo,hi,ok,16.319365961952400d0,heat(i))
  if(.not.ok)error stop 'native caloric target'
  if(i==1)then
   call trial_b2_phase_canopy(p,base,capacity,0d0,0d0,0d0,0d0,f%vapor_donor_c,old_demand,heat(i),old,0d0,0d0,0d0,0d0)
   if(.not.old%produced)error stop 'old native phase'
   call observe_specific_enthalpy_phase_energy13(old%phase%caloric,2,old%phase%caloric%t1(1),.true.,h,status)
   if(status/=PE_OK)error stop 'old vapor caloric observer'
   vapor(i)=real(old%phase%caloric%source_out(2,1),real128)*h
   storage(i)=sum(old%phase%ledger%u1-old%phase%ledger%u0)
  else
   call trial_b2_phase_canopy(p,base,capacity,0d0,0d0,0d0,0d0,f%vapor_donor_c,new_demand,heat(i),new,0d0,0d0,0d0,0d0)
   if(.not.new%produced)error stop 'new native phase'
   call observe_specific_enthalpy_phase_energy13(new%phase%caloric,2,new%phase%caloric%t1(1),.true.,h,status)
   if(status/=PE_OK)error stop 'new vapor caloric observer'
   vapor(i)=real(new%phase%caloric%source_out(2,1),real128)*h
   storage(i)=sum(new%phase%ledger%u1-new%phase%ledger%u0)
  endif
 enddo
 print *,'NATIVE_PHASE_LIQUID',old%phase%candidate%water%liquid,new%phase%candidate%water%liquid
 print *,'NATIVE_PHASE_ICE',old%phase%candidate%water%ice,new%phase%candidate%water%ice
 print *,'NATIVE_PHASE_T',old%phase%candidate%water%temperature,new%phase%candidate%water%temperature
 print *,'NATIVE_CALORIC_HEAT_J',heat,heat(1)-heat(2)
 print *,'NATIVE_CALORIC_STORAGE_J',storage,storage(1)-storage(2)
 print *,'NATIVE_CALORIC_VAPOR_J',real(vapor,real64),real(vapor(1)-vapor(2),real64)
 if(max(abs(heat(1)-heat(2)),abs(storage(1)-storage(2)),abs(real(vapor(1)-vapor(2),real64)))>=1d-4)error stop 'native caloric effects differ'
 print *,'NATIVE_ACTUAL_ALLOCATION_OBSERVABILITY=PASS' 
end program
