module mod_b2_forcing_step_controller
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 public::b2_forcing_step_controller_t,begin_b2_forcing_hour,propose_b2_forcing_step,record_b2_accepted_forcing_step,b2_whole_forcing_hour
 type::b2_forcing_step_controller_t
  private
  real(real64)::retained_seconds=0
  logical::ready=.false.
 end type
contains
 pure logical function b2_whole_forcing_hour(seconds) result(aligned)
  real(real64),intent(in)::seconds
  real(real64)::remainder
  aligned=.false.
  if(.not.ieee_is_finite(seconds))return
  if(seconds<0)return
  remainder=modulo(seconds,3600d0)
  aligned=min(remainder,3600d0-remainder)<=1d-7
 end function
 subroutine begin_b2_forcing_hour(controller,start_seconds,duration_seconds,maxstep,status)
  type(b2_forcing_step_controller_t),intent(inout)::controller
  real(real64),intent(in)::start_seconds,duration_seconds,maxstep
  integer,intent(out)::status
  status=1
  if(.not.all(ieee_is_finite([start_seconds,duration_seconds,maxstep])))return
  if(.not.b2_whole_forcing_hour(start_seconds).or.duration_seconds/=3600d0)return
  if(maxstep<5.or.maxstep>3600)return
  controller%retained_seconds=maxstep;controller%ready=.true.;status=0
 end subroutine
 subroutine propose_b2_forcing_step(controller,remaining_seconds,seconds,status)
  type(b2_forcing_step_controller_t),intent(in)::controller
  real(real64),intent(in)::remaining_seconds
  real(real64),intent(out)::seconds
  integer,intent(out)::status
  status=1;seconds=0
  if(.not.controller%ready.or..not.ieee_is_finite(remaining_seconds))return
  if(remaining_seconds<=0.or.remaining_seconds>3600)return
  seconds=min(controller%retained_seconds,remaining_seconds);status=0
 end subroutine
 subroutine record_b2_accepted_forcing_step(controller,seconds,reduced,status)
  type(b2_forcing_step_controller_t),intent(inout)::controller
  real(real64),intent(in)::seconds
  logical,intent(in)::reduced
  integer,intent(out)::status
  status=1
  if(.not.controller%ready.or..not.ieee_is_finite(seconds))return
  if(seconds<=0.or.seconds>controller%retained_seconds)return
  ! The unchanged application retry gate never admits a reduced trial <5s.
  ! A short final remainder with no retry remains supported.
  if(reduced.and.seconds<5)return
  if(reduced)controller%retained_seconds=seconds
  status=0
 end subroutine
end module
