! Explicit research saturation models. Pressure Pa, temperature Celsius.
! Murphy & Koop2005 doi:10.1256/qj.04.94 Eq7(ice),Eq10(liquid).
! PW31-equilibrium mode shifts ICE entropy by a FIXED reference normalization
! so both pressures agree at native melting T=0C, not at273.16K. No ET fitting.
module mod_b2_saturation_vapor
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 integer,parameter,public::B2_SAT_LEGACY=0,B2_SAT_MK_AUDIT=1,B2_SAT_PW31=2
 integer,parameter,public::B2_SAT_OK=0,B2_SAT_DOMAIN=1,B2_SAT_NUMERIC=2
 real(real64),parameter,public::B2_MK_LIQUID_MIN_K=123d0,B2_MK_LIQUID_MAX_K=332d0
 public::b2_saturation_specific_humidity,b2_saturation_pressure
contains
 pure real(real64) function log_mk_liquid(t)result(value)
  real(real64),intent(in)::t
  value=54.842763d0-6763.22d0/t-4.210d0*log(t)+.000367d0*t+ &
   tanh(.0415d0*(t-218.8d0))*(53.878d0-1331.22d0/t-9.44523d0*log(t)+.014025d0*t)
 end function
 pure real(real64) function log_mk_ice(t)result(value)
  real(real64),intent(in)::t
  value=9.550426d0-5723.265d0/t+3.53068d0*log(t)-.00728332d0*t
 end function
 pure subroutine b2_saturation_pressure(model,t_c,ice,pressure,status)
  integer,intent(in)::model
  real(real64),intent(in)::t_c
  logical,intent(in)::ice
  real(real64),intent(out)::pressure
  integer,intent(out)::status
  real(real64)::t,value
  pressure=0;status=B2_SAT_DOMAIN
  if(.not.ieee_is_finite(t_c))return
  if(model<B2_SAT_LEGACY.or.model>B2_SAT_PW31)return
  t=t_c+273.15d0
  if(model==B2_SAT_LEGACY.and..not.ice)then
   if(t_c<=-237.3d0.or.t_c>65)return
   pressure=610.78d0*exp(17.2694d0*t_c/(t_c+237.3d0))
  elseif(ice)then
   if(t<=110d0.or.t>273.16d0)return
   value=log_mk_ice(t)
   if(model==B2_SAT_PW31)value=(value-log_mk_ice(273.15d0))+log_mk_liquid(273.15d0)
   pressure=exp(value)
  else
   if(t<=B2_MK_LIQUID_MIN_K.or.t>=B2_MK_LIQUID_MAX_K)return
   pressure=exp(log_mk_liquid(t))
  endif
  status=B2_SAT_NUMERIC
  if(.not.ieee_is_finite(pressure).or.pressure<=0)return
  status=B2_SAT_OK
 end subroutine
 pure subroutine b2_saturation_specific_humidity(model,t_c,air_pressure_pa,ice,q,status)
  integer,intent(in)::model
  real(real64),intent(in)::t_c,air_pressure_pa
  logical,intent(in)::ice
  real(real64),intent(out)::q
  integer,intent(out)::status
  real(real64)::e
  q=0;status=B2_SAT_DOMAIN
  if(.not.ieee_is_finite(air_pressure_pa).or.air_pressure_pa<=0)return
  call b2_saturation_pressure(model,t_c,ice,e,status)
  if(status/=B2_SAT_OK)return
  status=B2_SAT_DOMAIN;if(e>=air_pressure_pa)return
  q=.622d0*e/(air_pressure_pa-.378d0*e)
  status=B2_SAT_NUMERIC;if(.not.ieee_is_finite(q).or.q<0.or.q>=1)return
  status=B2_SAT_OK
 end subroutine
end module
