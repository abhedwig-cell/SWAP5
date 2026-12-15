program canopy_driver
 use, intrinsic :: iso_fortran_env, only: real64
 use mod_b2_canopy_interval
 implicit none
 real(real64)::s,r,d,c
 integer::ios
 type(b2_canopy_interval_result_t)::a
 do
  read(*,*,iostat=ios)s,r,d,c
  if(ios/=0)exit
  call trial_b2_canopy_interval(s,r,d,c,a)
  write(*,'(i0,5(1x,es25.16e3))')a%status,a%mean_wet_fraction,a%storage_end_mm, &
   a%evaporation_mm,a%dew_mm,a%overflow_mm
 enddo
end program
