program science03_two_sided_native20
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_value,ieee_quiet_nan
  use mod_macropore_excess_enclosure,only:excess_enclosure_result_t
  use mod_macropore_two_sided_excess
  implicit none
  type(excess_enclosure_result_t)::result,exact,failed
  type(two_sided_excess_report_t)::report
  real(real64),allocatable::x(:),w(:)
  real(real64)::p(11),savep(11),nan
  integer::i,j,n,nq,id,nframes,used=0,needed
  character(2048)::path
  call get_command_argument(1,path)
  open(10,file=trim(path),status='old',action='read')
  read(10,*)nq;allocate(x(nq),w(nq))
  do i=1,nq
    read(10,*)x(i),w(i)
  enddo
  read(10,*)n
  do i=1,n
    read(10,*)id,p,nframes
    call invoke(result,report,20000-used,.true.)
    if(.not.result%valid.or..not.result%selected)error stop 'native support bound refused'
    write(*,'(A,I4,4I8,6ES27.17)')'TWO_SIDED_NATIVE ',id,result%work_used,report%cut_iterations,report%node_boxes, &
      result%midpoint,result%error,report%lower,report%upper,report%cut_lower,report%cut_upper
  enddo
  close(10)
  savep=p;needed=result%work_used
  call invoke(exact,report,needed,.true.)
  if(.not.exact%selected.or.exact%midpoint/=result%midpoint.or.exact%error/=result%error)error stop 'exact budget replay'
  call invoke(failed,report,needed-1,.true.)
  if(failed%status/=2)error stop 'onebelow status'
  call no_publication(failed)
  call invoke(exact,report,20000-used,.true.)
  if(.not.exact%selected.or.exact%midpoint/=result%midpoint.or.exact%error/=result%error)error stop 'direct after refusal'
  call invoke(failed,report,20000-used,.false.);call no_publication(failed)
  nan=ieee_value(0d0,ieee_quiet_nan)
  p(1)=nan;call invoke(failed,report,20000-used,.true.);call no_publication(failed);p=savep
  p(2)=p(1)/2;call invoke(failed,report,20000-used,.true.);call no_publication(failed);p=savep
  p(3)=p(1)*p(7);call invoke(failed,report,20000-used,.true.);call no_publication(failed);p=savep
  p(5)=.4d0;call invoke(failed,report,20000-used,.true.);call no_publication(failed);p=savep
  p(9)=0;call invoke(failed,report,20000-used,.true.);call no_publication(failed);p=savep
  p(11)=1d300;call invoke(failed,report,20000-used,.true.);call no_publication(failed);p=savep
  nframes=0;call invoke(failed,report,20000-used,.true.);call no_publication(failed);nframes=30
  w(1)=-w(1);call invoke(failed,report,20000-used,.true.);call no_publication(failed);w(1)=-w(1)
  x(1)=nan;call invoke(failed,report,20000-used,.true.);call no_publication(failed)
  if(used>20000)error stop 'whole unit work'
  write(*,*)'TWO_SIDED_NATIVE_GUARDS_PASS ',needed,used
contains
  subroutine invoke(r,rep,limit,valid)
    type(excess_enclosure_result_t),intent(out)::r
    type(two_sided_excess_report_t),intent(out)::rep
    integer,intent(in)::limit
    logical,intent(in)::valid
    call enclose_two_sided_past_excess(valid,p(1),p(2),p(3),p(4),p(5),p(6),p(7),p(8),p(9),p(10), &
      x,w,p(11),nframes,r,rep,limit)
    used=used+r%work_used
  end subroutine
  subroutine no_publication(r)
    type(excess_enclosure_result_t),intent(in)::r
    if(r%selected.or.r%upper/=0.or.r%midpoint/=0.or.r%error/=0)error stop 'atomic bound decline'
  end subroutine
end program
