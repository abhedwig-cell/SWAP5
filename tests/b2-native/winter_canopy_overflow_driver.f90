program winter_canopy_overflow_driver
 use iso_fortran_env,only:real64
 use mod_b2_canopy_interval
 implicit none
 type(b2_canopy_interval_result_t)::a
 integer::j
 real(real64)::dry_demand
 do j=1,100
  dry_demand=-j*1d-8
  call trial_b2_canopy_signed_interval(.0045802163131677546d0,0d0,-1.4958756427424499d-6, &
   dry_demand,.21d0,a)
  if(a%status/=B2_CANOPY_OK)error stop 'native allocation rejected'
  if(a%storage_end_mm<.21d0.and.a%overflow_mm>0)then
   print *,'UNDERFILLED_NUMERICAL_OVERFLOW',j,dry_demand,a%storage_end_mm,a%overflow_mm
   error stop 'underfilled monotone ODE cannot overflow'
  endif
 enddo
 print *,'B2_CANOPY_ZERO_UNDERFILLED_OVERFLOW=PASS'
end program
