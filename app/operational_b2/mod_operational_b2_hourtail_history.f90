module mod_operational_b2_hourtail_history
 use iso_fortran_env,only:real64
 use, intrinsic::ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 public::reset_hourtail_history,observe_hourtail_clip,block_hourtail_history,recover_hourtail_history
 logical,save::seen=.false.,ready=.false.,blocked=.false.
 real(real64),save::stamp=0,proposal=0,clip=0
contains
 subroutine reset_hourtail_history()
  seen=.false.;ready=.false.;blocked=.false.
  stamp=0;proposal=0;clip=0
 end subroutine
 subroutine observe_hourtail_clip(enabled,start,precap,clipped)
  logical,intent(in)::enabled
  real(real64),intent(in)::start,precap,clipped
  if(.not.enabled)then
   call reset_hourtail_history();return
  endif
  if(.not.all(ieee_is_finite([start,precap,clipped])))then
   call reset_hourtail_history();return
  endif
  if(min(precap,clipped)<=0)then
   call reset_hourtail_history();return
  endif
  if(seen)then
   if(start==stamp)then
    if(blocked)return
    ! Every same-S0 corrector observes the original already-clipped dt.
    ! A previously unarmed observation also cannot grow/rearm at this stamp.
    if(precap==clip.and.clipped==clip)return
    blocked=.true.;ready=.false.;return
   else
    call reset_hourtail_history()
   endif
  endif
  seen=.true.;stamp=start;proposal=precap;clip=clipped
  if(clipped<precap)then
   ready=.true.
  endif
 end subroutine
 subroutine block_hourtail_history(start)
  real(real64),intent(in)::start
  ! TC5 clears fldecdt before returning. Remember even a coincident re-clip.
  call reset_hourtail_history()
  if(.not.ieee_is_finite(start))return
  seen=.true.;stamp=start;blocked=.true.
 end subroutine
 subroutine recover_hourtail_history(start,accepted,adapted,dtmax,allow_recovery)
  real(real64),intent(in)::start,accepted,dtmax
  real(real64),intent(inout)::adapted
  logical,intent(in)::allow_recovery
  logical::valid
  valid=seen.and.ready.and..not.blocked.and.allow_recovery
  valid=valid.and.all(ieee_is_finite([start,accepted,adapted,dtmax]))
  if(valid)then
   valid=start==stamp.and.accepted==clip.and.min(accepted,adapted,dtmax)>0
   if(valid)adapted=min(dtmax,max(adapted,proposal))
  endif
  ! Consumed BEFORE all native get_dtevent/physical caps; never carried twice.
  call reset_hourtail_history()
 end subroutine
end module
