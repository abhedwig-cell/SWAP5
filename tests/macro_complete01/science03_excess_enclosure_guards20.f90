program science03_excess_enclosure_guards20
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_value,ieee_quiet_nan
  use mod_macropore_excess_enclosure
  implicit none
  type(excess_enclosure_result_t)::r,again,failed
  real(real64)::ratio,speed,tau,span,base,dc,dt,weights(2),nan
  integer::used=0,needed
  ratio=1.1d0;speed=1;tau=1d-6;span=1d-6;base=1d-5;dc=.08d0;dt=1d-7;weights=1
  nan=ieee_value(0d0,ieee_quiet_nan)
  call query(r,20000,.true.)
  if(.not.r%valid.or..not.r%selected.or.r%upper<=0.or.r%error<r%midpoint)error stop 'positive enclosure'
  if(dt*r%upper>1d-15/30)error stop 'unchanged fixed allocation'
  needed=r%work_used
  call query(again,needed,.true.)
  if(.not.again%selected.or.again%upper/=r%upper.or.again%error/=r%error)error stop 'exact budget'
  call query(failed,needed-1,.true.)
  if(failed%valid.or.failed%selected.or.failed%status/=2.or.failed%upper/=0)error stop 'onebelow atomic'
  call query(again,20000,.true.)
  if(.not.again%selected.or.again%upper/=r%upper)error stop 'direct retry'
  call query(failed,20000,.false.)
  call unselected(failed)
  ratio=huge(1d0);call query(failed,20000,.true.);call unselected(failed)
  ratio=nan;call query(failed,20000,.true.);call unselected(failed)
  ratio=1.1d0;speed=nan;call query(failed,20000,.true.);call unselected(failed)
  speed=nearest(0d0,1d0);call query(failed,20000,.true.);call unselected(failed)
  speed=huge(1d0);span=2;call query(failed,20000,.true.);call unselected(failed)
  speed=1;span=1d-6;dt=1;call query(failed,20000,.true.)
  if(.not.failed%valid.or.failed%selected.or.failed%upper/=0)error stop 'large error must decline'
  dt=1d-7;ratio=1;call query(again,20000,.true.)
  if(.not.again%selected.or.again%upper/=0.or.again%error/=0)error stop 'ratio one interval'
  weights=[-1d0,3d0];call query(failed,20000,.true.);call unselected(failed)
  weights=[nan,1d0];call query(failed,20000,.true.);call unselected(failed)
  weights=[1d0,2d0];call query(failed,20000,.true.);call unselected(failed)
  if(used>20000)error stop 'whole unit work'
  write(*,'(A,2I8,3ES27.17)')'EXCESS_ENCLOSURE_GUARDS_PASS ',needed,used,r%upper,r%midpoint,r%error
contains
  subroutine query(value,limit,valid)
    type(excess_enclosure_result_t),intent(out)::value
    integer,intent(in)::limit
    logical,intent(in)::valid
    call enclose_positive_past_excess(ratio,valid,speed,tau,span,base,dc,weights,dt,30,0,value,limit)
    used=used+value%work_used
  end subroutine
  subroutine unselected(value)
    type(excess_enclosure_result_t),intent(in)::value
    if(value%valid.or.value%selected.or.value%upper/=0.or.value%midpoint/=0.or.value%error/=0)error stop 'atomic decline'
  end subroutine
end program
