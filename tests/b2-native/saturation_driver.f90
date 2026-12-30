program saturation_driver
 use iso_fortran_env,only:real64
 use mod_b2_saturation_vapor
 implicit none
 real(real64)::water,ice,w0,i0,normal,prior_w,prior_i,t,q,expected
 integer::status,j
 call b2_saturation_pressure(B2_SAT_MK_AUDIT,.01d0,.false.,water,status);call good(status)
 call b2_saturation_pressure(B2_SAT_MK_AUDIT,.01d0,.true.,ice,status);call good(status)
 ! Independent measured triple-point boundary in Murphy/Koop2005 Sect2a.
 if(abs(water-611.657d0)>.01d0.or.abs(ice-611.657d0)>.01d0)error stop 'published triple point'
 call b2_saturation_pressure(B2_SAT_MK_AUDIT,0d0,.false.,w0,status);call good(status)
 call b2_saturation_pressure(B2_SAT_MK_AUDIT,0d0,.true.,i0,status);call good(status)
 if(w0<=i0)error stop 'unmodified MK phase-datum audit'
 call b2_saturation_pressure(B2_SAT_PW31,0d0,.true.,normal,status);call good(status)
 if(normal/=w0)error stop 'native PW31 melting pressure discontinuity'
 prior_w=0;prior_i=0
 do j=-50,0
  t=real(j,real64)
  call b2_saturation_pressure(B2_SAT_PW31,t,.false.,water,status);call good(status)
  call b2_saturation_pressure(B2_SAT_PW31,t,.true.,ice,status);call good(status)
  if(water<=prior_w.or.ice<=prior_i.or.ice>water)error stop 'phase saturation monotonic/order'
  call b2_saturation_pressure(B2_SAT_MK_AUDIT,t,.true.,normal,status);call good(status)
  expected=normal*w0/i0
  if(abs(ice-expected)>2d-14*expected)error stop 'fixed entropy normalization changed with T'
  prior_w=water;prior_i=ice
 enddo
 call b2_saturation_specific_humidity(B2_SAT_LEGACY,20d0,101325d0,.false.,q,status);call good(status)
 water=610.78d0*exp(17.2694d0*20/(20+237.3d0))
 expected=.622d0*water/(101325d0-.378d0*water)
 if(q/=expected)error stop 'legacy liquid pressure convention changed'
 call b2_saturation_pressure(B2_SAT_MK_AUDIT,59d0,.false.,water,status)
 if(status==B2_SAT_OK)error stop 'unjustified hot MK extrapolation'
 call b2_saturation_pressure(B2_SAT_MK_AUDIT,-151d0,.false.,water,status)
 if(status==B2_SAT_OK)error stop 'unjustified cold MK extrapolation'
 call b2_saturation_pressure(B2_SAT_MK_AUDIT,1d0,.true.,ice,status)
 if(status==B2_SAT_OK)error stop 'ice above declared phase domain'
 call b2_saturation_specific_humidity(B2_SAT_PW31,20d0,1000d0,.false.,q,status)
 if(status==B2_SAT_OK)error stop 'vapor pressure above total pressure'
 print '(a)','B2_NATIVE_SATURATION_MODELS=PASS'
 print '(a,3es24.15)','PHASE_DATUM ',w0,i0,w0/i0
contains
 subroutine good(value)
  integer,intent(in)::value
  if(value/=B2_SAT_OK)error stop 'native saturation status'
 end subroutine
end program
