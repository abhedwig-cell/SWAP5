! Sequential accepted-step I/O only; caller owns every physical value and label.
module mod_operational_b2_step_output
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 public::open_operational_step_output,append_operational_step_output,flush_operational_step_output
 public::close_operational_step_output
 integer,save::step_unit=0
 logical,save::opened=.false.
contains
 subroutine open_operational_step_output(filename,header,status)
  character(*),intent(in)::filename,header
  integer,intent(out)::status
  integer::ios
  status=1
  if(opened)return
  open(newunit=step_unit,file=filename,status='new',action='write',iostat=ios)
  if(ios/=0)return
  write(step_unit,'(a)',iostat=ios)header
  if(ios/=0)then
   close(step_unit,iostat=ios)
   return
  endif
  opened=.true.;status=0
 end subroutine
 subroutine append_operational_step_output(record,status)
  real(real64),intent(in)::record(13)
  integer,intent(out)::status
  integer::ios
  status=1
  if(.not.opened)return
  if(.not.all(ieee_is_finite(record)))return
  write(step_unit,'(*(g0,:,","))',iostat=ios)record
  if(ios/=0)return
  status=0
 end subroutine
 subroutine flush_operational_step_output(status)
  integer,intent(out)::status
  integer::ios
  status=0
  if(.not.opened)return
  flush(step_unit,iostat=ios)
  if(ios/=0)status=1
 end subroutine
 subroutine close_operational_step_output(status)
  integer,intent(out)::status
  integer::ios
  call flush_operational_step_output(status)
  if(status/=0.or..not.opened)return
  close(step_unit,iostat=ios)
  if(ios/=0)then
   status=1;return
  endif
  opened=.false.
 end subroutine
end module
