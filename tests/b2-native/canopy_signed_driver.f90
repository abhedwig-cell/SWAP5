program canopy_signed_driver
 use iso_fortran_env,only:real64
 use mod_b2_canopy_interval
 implicit none
 type(b2_canopy_interval_result_t)::a,b,c,old
 real(real64)::wet,dry,rain,s0,cap,fraction,expected
 integer::i,j
 cap=1;s0=.2d0
 ! Exact negative-coefficient exponential and empty-store dry deposition.
 call trial_b2_canopy_signed_interval(s0,0d0,-.3d0,0d0,cap,a)
 expected=s0*exp(.3d0)
 if(abs(a%storage_end_mm-expected)>2d-15)error stop 'signed exponential'
 call trial_b2_canopy_signed_interval(0d0,0d0,0d0,-.1d0,cap,a)
 if(a%storage_end_mm<=0.or.a%mean_wet_fraction<=0)error stop 'empty dry deposition'
 do i=1,7
  select case(i)
  case(1);wet=-100
  case(2);wet=-1
  case(3);wet=-1d-8
  case(4);wet=0
  case(5);wet=1d-8
  case(6);wet=1
  case(7);wet=100
  end select
  do j=0,2
   dry=-.15d0*j;rain=.1d0*j
   call trial_b2_canopy_signed_interval(s0,rain,wet,dry,cap,a)
   if(a%status/=B2_CANOPY_OK)error stop 'signed domain'
   if(abs(s0+rain+a%dew_mm-a%evaporation_mm-a%overflow_mm-a%storage_end_mm)>2d-13)error stop 'mass'
   fraction=.37d0
   call trial_b2_canopy_signed_interval(s0,rain*fraction,wet*fraction,dry*fraction,cap,b)
   call trial_b2_canopy_signed_interval(b%storage_end_mm,rain*(1-fraction),wet*(1-fraction), &
    dry*(1-fraction),cap,c)
   if(abs(c%storage_end_mm-a%storage_end_mm)>2d-12)error stop 'semigroup store'
   if(abs(fraction*b%mean_wet_fraction+(1-fraction)*c%mean_wet_fraction-a%mean_wet_fraction)>2d-12) &
    error stop 'semigroup quadrature'
   if(abs(b%dew_mm+c%dew_mm-a%dew_mm)>2d-12)error stop 'semigroup deposition'
   if(wet>=0.and.dry==0)then
    call trial_b2_canopy_interval(s0,rain,wet,cap,old)
    if(a%mean_wet_fraction/=old%mean_wet_fraction.or.a%storage_end_mm/=old%storage_end_mm) &
     error stop 'native nonnegative identity'
   endif
  enddo
 enddo
 call trial_b2_canopy_signed_interval(.2d0,0d0,-1d9,0d0,1d0,a)
 if(a%status/=0.or.a%storage_end_mm/=1.or.a%mean_wet_fraction<=.99d0)error stop 'large exponential overflow'
 call trial_b2_canopy_signed_interval(0d0,0d0,-1d9,0d0,1d0,a)
 if(a%status/=0.or.a%storage_end_mm/=0.or.a%dew_mm/=0)error stop 'empty wet-only no invented water'
 call trial_b2_canopy_signed_interval(.0045802163131677546d0,0d0,-1.49587564274245d-6, &
  -1d-8,.21d0,a)
 if(a%status/=0.or.a%storage_end_mm>=.21d0.or.a%overflow_mm/=0) &
  error stop 'inactive capacity produced roundoff overflow'
 print '(a)','B2_NATIVE_SIGNED_CANOPY_ODE=PASS'   
end program
