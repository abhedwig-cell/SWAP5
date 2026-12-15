! EXPERIMENTAL_NOT_QUALIFIED. Constant rates over one caller-owned interval.
! Units: all water quantities mm per ground area of the represented canopy.
! Pure trial: caller alone commits storage on acceptance. No saved state or I/O.
module mod_b2_canopy_interval
 use, intrinsic :: iso_fortran_env, only: real64
 use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
 implicit none
 private
 integer,parameter,public::B2_CANOPY_OK=0,B2_CANOPY_INPUT=1
 type,public::b2_canopy_interval_result_t
  integer::status=B2_CANOPY_INPUT
  real(real64)::mean_wet_fraction=0d0,storage_end_mm=0d0
  real(real64)::evaporation_mm=0d0,dew_mm=0d0,overflow_mm=0d0
 end type
 public::trial_b2_canopy_interval
contains
 pure subroutine moments(x,phi,psi)
  real(real64),intent(in)::x
  real(real64),intent(out)::phi,psi
  if(x<1d-4)then
   phi=1-x/2+x*x/6-x**3/24+x**4/120
   psi=.5d0-x/6+x*x/24-x**3/120+x**4/720
  else
   phi=(1-exp(-x))/x;psi=(1-phi)/x
  endif
 end subroutine

 pure subroutine trial_b2_canopy_interval(s0,rain,demand,capacity,result)
  real(real64),intent(in)::s0,rain,demand,capacity
  type(b2_canopy_interval_result_t),intent(out)::result
  real(real64)::x,p,q,endstore,meanstore,u,y,delta,netfill
  result=b2_canopy_interval_result_t()
  if(any(.not.ieee_is_finite([s0,rain,demand,capacity])))return
  if(capacity<=0.or.s0<0.or.s0>capacity.or.rain<0)return
  if(.not.ieee_is_finite(s0+rain+abs(demand)))return
  if(demand<0)then
   ! Explicit dew approximation: deposition wets the full exposed surface,
   ! including initially dry foliage; no wet-fraction limitation of dew.
   ! Condensate and rain share the same finite store and overflow routing.
   result%mean_wet_fraction=1
   result%dew_mm=-demand
   result%storage_end_mm=min(capacity,s0+rain-demand)
   result%overflow_mm=max(0d0,s0+rain-demand-capacity)
  else
   x=demand/capacity
   if(.not.ieee_is_finite(x))return
   call moments(x,p,q)
   endstore=s0*exp(-x)+rain*p
   if(endstore<=capacity)then
    meanstore=s0*p+rain*q
   else
    ! First crossing of full storage; thereafter input exceeds wet demand.
    delta=capacity-s0
    if(delta==0)then
     u=0
    else if(x==0)then
     u=delta/rain
    else
     netfill=rain-demand
     ! log(1+y)/y series avoids loss when crossing is very fast.
     y=x*delta/netfill
     if(y<1d-4)then
      u=delta/netfill*(1-y/2+y*y/3-y**3/4+y**4/5)
     else
      u=log(1+y)/x
     endif
    endif
    u=max(0d0,min(1d0,u))
    call moments(x*u,p,q)
    meanstore=u*(s0*p+rain*u*q)+(1-u)*capacity
    endstore=capacity
   endif
   result%mean_wet_fraction=max(0d0,min(1d0,meanstore/capacity))
   result%storage_end_mm=endstore
   result%evaporation_mm=result%mean_wet_fraction*demand
   result%overflow_mm=max(0d0,s0+rain-result%evaporation_mm-endstore)
  endif
  result%status=B2_CANOPY_OK
 end subroutine
end module
