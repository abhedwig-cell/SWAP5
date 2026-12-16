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
  real(real64)::wet_vapor_mm=0d0,dry_condensation_mm=0d0
 end type
 public::trial_b2_canopy_interval,trial_b2_canopy_signed_interval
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
  logical::recovered
  call trial_canopy_interval_core(s0,rain,demand,capacity,result,recovered)
 end subroutine
 pure subroutine trial_canopy_interval_core(s0,rain,demand,capacity,result,recovered)
  real(real64),intent(in)::s0,rain,demand,capacity
  type(b2_canopy_interval_result_t),intent(out)::result
  logical,intent(out)::recovered
  real(real64)::x,p,q,endstore,meanstore,u,y,delta,netfill
  result=b2_canopy_interval_result_t()
  recovered=.false.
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
   if(endstore>capacity.and.rain<=demand)then
    ! Nonpositive rate at capacity cannot cross it. Cancellation in the
    ! original equivalent solution may lie one ULP above C and falsely
    ! enter a crossing division by rain-demand=0. Translate about C;
    ! both correction terms are nonpositive. This is not a storage clip.
    endstore=capacity+(s0-capacity)*exp(-x)+(rain-demand)*p
    meanstore=capacity+(s0-capacity)*p+(rain-demand)*q
    recovered=.true.
   else if(endstore<=capacity)then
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
   if(recovered)result%overflow_mm=0
  endif
  result%wet_vapor_mm=result%evaporation_mm-result%dew_mm
  result%status=B2_CANOPY_OK
 end subroutine
! Signed wet demand and dry-area deposition use one exact bounded linear ODE.
 ! dry_demand <=0; positive wet demand retains the original native quadrature.
 pure subroutine trial_b2_canopy_signed_interval(s0,rain,wet_demand,dry_demand,capacity,result)
  real(real64),intent(in)::s0,rain,wet_demand,dry_demand,capacity
  type(b2_canopy_interval_result_t),intent(out)::result
  real(real64)::a,b,d,u,initial_rate,cap_rate,store,meanstore,z,p,q,logratio
  logical::recovered
  result=b2_canopy_interval_result_t()
  recovered=.false.
  if(any(.not.ieee_is_finite([s0,rain,wet_demand,dry_demand,capacity])))return
  if(capacity<=0.or.s0<0.or.s0>capacity.or.rain<0.or.dry_demand>0)return
  a=rain-dry_demand;b=wet_demand-dry_demand
  if(.not.ieee_is_finite(a).or..not.ieee_is_finite(b))return
  if(b>=0)then
   call trial_canopy_interval_core(s0,a,b,capacity,result,recovered)
   if(result%status/=B2_CANOPY_OK)return
  else
   d=-b/capacity
   if(.not.ieee_is_finite(d))return
   initial_rate=a+d*s0;cap_rate=a-b
   if(.not.ieee_is_finite(initial_rate).or..not.ieee_is_finite(cap_rate))return
   if(initial_rate==0)then
    store=s0;meanstore=s0
   else
    ! Analytic first hit; log(rate_at_capacity/rate_at_start)/d avoids
    ! evaluating an exponentially growing unconstrained store past capacity.
    if(s0==capacity)then
     u=0
    else
     logratio=log(cap_rate)-log(initial_rate)
     u=logratio/d
    endif
    if(u<=1)then
     store=capacity
     if(d<1d-4)then
      call moments(-d*u,p,q)
      meanstore=u*(s0*p+a*u*q)+(1-u)*capacity
     else
      meanstore=((capacity-s0)-a*u)/d+(1-u)*capacity
     endif
    else
     if(d<1d-4)then
      call moments(-d,p,q)
      store=s0*exp(d)+a*p;meanstore=s0*p+a*q
     else
      ! u>1 guarantees this endpoint lies below the finite capacity.
      z=log(initial_rate)+d-log(d)
      if(z>log(huge(z)))return
      store=exp(z)-a/d
      meanstore=(store-s0-a)/d
     endif
    endif
   endif
   result%mean_wet_fraction=max(0d0,min(1d0,meanstore/capacity))
   result%storage_end_mm=max(0d0,min(capacity,store))
   result%status=B2_CANOPY_OK
  endif
  result%wet_vapor_mm=result%mean_wet_fraction*wet_demand
  result%dry_condensation_mm=-(1-result%mean_wet_fraction)*dry_demand
  result%evaporation_mm=result%mean_wet_fraction*max(0d0,wet_demand)
  result%dew_mm=-result%mean_wet_fraction*min(0d0,wet_demand)-(1-result%mean_wet_fraction)*dry_demand
  result%overflow_mm=max(0d0,s0+rain+result%dew_mm-result%evaporation_mm-result%storage_end_mm)
  ! With constant rates the autonomous linear ODE is monotone. An end
  ! strictly below capacity cannot have hit capacity and overflowed earlier.
  ! Budget-subtraction roundoff is NOT an exported material stream.
  if(result%storage_end_mm<capacity)result%overflow_mm=0
  if(recovered)result%overflow_mm=0
 end subroutine
end module
