program canopy_capacity_roundoff_driver
 use iso_fortran_env,only:real64,int64
 use mod_b2_canopy_interval
 implicit none
 type(b2_canopy_interval_result_t)::r
 real(real64)::s,rain,demand,dry,capacity
 character::mode
 integer::io
 do
  read(*,*,iostat=io)mode,s,rain,demand,dry,capacity
  if(io/=0)exit
  print '(a,a,1x,5(z16.16,1x))','INPUT_WORDS ',mode,transfer(s,0_int64), &
   transfer(rain,0_int64),transfer(demand,0_int64),transfer(dry,0_int64),transfer(capacity,0_int64)
  flush(6)
  if(mode=='U')then
   call trial_b2_canopy_interval(s,rain,demand,capacity,r)
  else if(mode=='S')then
   call trial_b2_canopy_signed_interval(s,rain,demand,dry,capacity,r)
  else
   error stop 'unknown fixture mode'
  endif
  print '(a,i0,1x,7(z16.16,1x))','RESULT ',r%status, &
   transfer(r%mean_wet_fraction,0_int64),transfer(r%storage_end_mm,0_int64), &
   transfer(r%evaporation_mm,0_int64),transfer(r%dew_mm,0_int64),transfer(r%overflow_mm,0_int64), &
   transfer(r%wet_vapor_mm,0_int64),transfer(r%dry_condensation_mm,0_int64)
 enddo
end program
