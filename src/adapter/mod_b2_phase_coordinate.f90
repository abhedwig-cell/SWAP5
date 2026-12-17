! Numerical coordinates for finite PW31 stores: T in pure phase, ice fraction
! at the 0 C plateau. All heat values are observed from native E13, not formulas.
module mod_b2_phase_coordinate
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_surface_phase_pool
 use mod_b2_phase_trial_bounds
 implicit none
 private
 type,public::b2_phase_coordinate_t
  logical::temperature_mode=.true.,secant_ready=.false.
  real(real64)::temperature=0,ice_fraction=0,previous_temperature=0,previous_residual=0
 end type
 public::seed_b2_phase_coordinate,materialize_b2_phase_coordinate,advance_b2_phase_coordinate
contains
 subroutine seed_b2_phase_coordinate(base,c)
  type(b2_phase_pool_state_t),intent(in)::base
  type(b2_phase_coordinate_t),intent(out)::c
  real(real64)::mass
  c=b2_phase_coordinate_t();c%temperature=base%water%temperature;mass=base%water%liquid+base%water%ice
  if(mass>0)c%ice_fraction=base%water%ice/mass
  c%temperature_mode=base%water%temperature/=0.or.mass==0
  c%previous_temperature=c%temperature
 end subroutine
 subroutine materialize_b2_phase_coordinate(p,s,f,c,heat,available)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_phase_pool_state_t),intent(in)::s
  type(b2_phase_pool_forcing_t),intent(in)::f
  type(b2_phase_coordinate_t),intent(in)::c
  real(real64),intent(out)::heat
  logical,intent(out)::available
  real(real64)::lo,hi
  heat=0
  if(s%water%liquid+s%water%ice+f%rain+f%snow+f%exfiltration+f%material_liquid_in+f%material_ice_in==0.and.f%vapor_export==0)then
   available=.true.;return ! Empty, dry boundary carries no fictitious reservoir.
  endif
  if(c%temperature_mode)then
   call bound_b2_phase_trial_heat(p,s,f,lo,hi,available,c%temperature,heat)
  else
   call bound_b2_phase_trial_heat(p,s,f,lo,hi,available,0d0,heat,c%ice_fraction)
  endif
 end subroutine
 subroutine advance_b2_phase_coordinate(p,s,f,heat,residual,exchange_j_k,c,available)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_phase_pool_state_t),intent(in)::s
  type(b2_phase_pool_forcing_t),intent(in)::f
  real(real64),intent(in)::heat,residual,exchange_j_k
  type(b2_phase_coordinate_t),intent(inout)::c
  logical,intent(out)::available
  real(real64)::lo,hi,qplus,capacity,den,epsilon,next_t,dq,dr,qice,qliquid,next_fraction
  available=.false.
  if(.not.all(ieee_is_finite([heat,residual,exchange_j_k])).or.exchange_j_k<0)return
  if(s%water%liquid+s%water%ice+f%rain+f%snow+f%exfiltration+f%material_liquid_in+f%material_ice_in==0.and.f%vapor_export==0)then
   available=.true.;return
  endif
  den=exchange_j_k
  if(c%temperature_mode)then
   epsilon=merge(-.001d0,.001d0,c%temperature<0)
   call bound_b2_phase_trial_heat(p,s,f,lo,hi,available,c%temperature+epsilon,qplus)
   if(.not.available)return
   capacity=(qplus-heat)/epsilon;den=den+max(0d0,capacity)
   if(den<=0)then
    available=.false.;return
   endif
   next_t=c%temperature+residual/den
   dq=c%temperature-c%previous_temperature;dr=residual-c%previous_residual
   if(c%secant_ready.and.abs(dq)>1d-12.and.dr*dq<0)next_t=c%temperature-residual*dq/dr
   ! Numerical trust region only; the physical state must still close E13.
   next_t=max(c%temperature-5d0,min(c%temperature+5d0,next_t))
   c%previous_temperature=c%temperature;c%previous_residual=residual;c%secant_ready=.true.
   if(next_t*c%temperature<0)then
    c%temperature_mode=.false.;c%ice_fraction=merge(1d0,0d0,c%temperature<0)
    c%temperature=0;c%secant_ready=.false.
   else
    do while(next_t<p%phase%tmin.or.next_t>p%phase%tmax)
     next_t=(c%temperature+next_t)/2
    enddo
    c%temperature=next_t
   endif
  else
   call bound_b2_phase_trial_heat(p,s,f,lo,hi,available,0d0,qliquid,0d0)
   if(.not.available)return
   call bound_b2_phase_trial_heat(p,s,f,lo,hi,available,0d0,qice,1d0)
   if(.not.available)return
   if(qice==qliquid)then
    c%temperature_mode=.true.;c%temperature=0;c%secant_ready=.false.;return
   endif
   if(qice>qliquid)then
    available=.false.;return
   endif
   next_fraction=c%ice_fraction+residual/(qice-qliquid)
   if(next_fraction<0.or.next_fraction>1)then
    c%temperature_mode=.true.;c%secant_ready=.false.;c%ice_fraction=max(0d0,min(1d0,next_fraction))
    c%temperature=merge(-.001d0,.001d0,next_fraction>1)
   else
    c%ice_fraction=next_fraction
   endif
  endif
  available=.true.
 end subroutine
end module
