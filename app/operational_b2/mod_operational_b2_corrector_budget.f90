! Numeric work history for ONE immutable native interval. No physical values
! or result references are stored. Native TC5 invalidates even a coincident dt.
module mod_operational_b2_corrector_budget
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 integer,parameter,public::ORIGINAL_CORRECTOR_CAP=8,EXTENDED_CORRECTOR_CAP=32
 logical,save::active=.false.,lineage=.false.,previous_valid=.false.
 real(real64),save::origin_clock=0,origin_dt=0,previous_error=0
 integer,save::previous_count=0
 public::reset_corrector_budget,invalidate_corrector_budget,continue_corrector_budget
contains
 subroutine reset_corrector_budget(enabled,clock,dt)
  logical,intent(in)::enabled
  real(real64),intent(in)::clock,dt
  active=enabled;lineage=.false.;previous_valid=.false.;previous_count=0;previous_error=0
  origin_clock=clock;origin_dt=dt
  if(.not.enabled)return
  if(.not.all(ieee_is_finite([clock,dt])))return
  lineage=clock>=0.and.dt>0
 end subroutine
 subroutine invalidate_corrector_budget()
  if(.not.active)return
  lineage=.false.;previous_valid=.false.;previous_count=0;previous_error=0
 end subroutine
 logical function continue_corrector_budget(enabled,clock,dt,count,error_root,error_water, &
  produced_current,ports_admitted,feedback_matched)result(again)
  logical,intent(in)::enabled,produced_current,ports_admitted,feedback_matched
  real(real64),intent(in)::clock,dt,error_root,error_water
  integer,intent(in)::count
  real(real64)::error
  logical::valid,improving
  ! Default work policy is the original literal eight. No history is touched.
  again=count<ORIGINAL_CORRECTOR_CAP
  if(.not.enabled)return
  if(.not.active)return
  if(.not.lineage)return
  if(.not.all(ieee_is_finite([clock,dt])))then
   call invalidate_corrector_budget();return
  endif
  if(clock/=origin_clock.or.dt/=origin_dt.or.count/=previous_count+1.or.count<1)then
   call invalidate_corrector_budget();return
  endif
  valid=produced_current.and.ports_admitted.and.feedback_matched
  valid=valid.and.all(ieee_is_finite([error_root,error_water]))
  error=0
  if(valid)then
   valid=min(error_root,error_water)>=0
   if(valid)error=max(error_root,error_water)
  endif
  improving=.false.
  if(valid.and.previous_valid)improving=error<previous_error
  ! First matched CURRENT at check8 may fund exactly one bootstrap check9.
  ! NEXT check7 is not promoted; check9 must establish the second CURRENT and
  ! strict decline. A valid but stagnant/rebounding check7->8 still refuses.
  if(count==ORIGINAL_CORRECTOR_CAP.and.valid.and..not.previous_valid)improving=.true.
  if(count>=ORIGINAL_CORRECTOR_CAP)again=count<EXTENDED_CORRECTOR_CAP.and.improving
  previous_count=count;previous_valid=valid;previous_error=error
 end function
end module
