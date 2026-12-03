program science03_pooled_contact_path_probe
  use,intrinsic::iso_fortran_env,only:real64,real128
  use mod_macropore_pooled_contact_path
  implicit none
  type(pooled_contact_path_t)::path,failed,retried
  type(pooled_contact_report_t)::report,negative,again
  real(real64),allocatable::height(:),c0(:),c1(:),w0(:),w1(:)
  real(real128)::f,c,w,z,a,b,za,zb,q,day,allwater,expected,before(3),after(3),fraction_error
  real(real128)::coefficients(4),coefficient_error
  integer::unit,cases,k,n,i,j,index,direction,paid,buildwork,retrywork
  logical::wet
  character(2048)::input
  call get_command_argument(1,input)
  open(newunit=unit,file=trim(input),status='old',action='read');read(unit,*)cases
  do k=1,cases
    read(unit,*)n
    allocate(height(n),c0(n),c1(n),w0(n),w1(n))
    read(unit,*)height;read(unit,*)c0;read(unit,*)c1;read(unit,*)w0;read(unit,*)w1
    write(*,'(A,2I6)')'PATH_CASE ',k,n
    do i=1,n
      write(*,'(A,I6,5ES27.17)')'PATH_INPUT ',i,height(i),c0(i),c1(i),w0(i),w1(i)
    enddo
    call build_pooled_contact_path(1d0,2d0,height,c0,c1,w0,w1,path,report)
    paid=report%work_used;buildwork=paid
    write(*,*)'PATH_BUILD ',report%valid,report%status,paid,path%interval_count()
    call require(report%valid,'selected pooled path')
    do i=1,n
      call pooled_contact_affine_point_coefficients(path,i,coefficients,coefficient_error,report,20000-paid)
      paid=paid+report%work_used
      call require(report%valid.and.report%work_used==1,'one paid affine coefficient query')
      write(*,'(A,I6,5ES46.35E4,I10)')'PATH_POINT_COEFFICIENTS ',i,coefficients,coefficient_error,paid
    enddo
    do j=0,8
      f=real(j,real128)/8;allwater=0
      do i=1,n
        call evaluate_pooled_contact_path(path,i,f,c,w,z,report,20000-paid);paid=paid+report%work_used
        call require(report%valid.and.paid<=20000,'bounded path query')
        allwater=allwater+w
        write(*,'(A,2I6,4ES46.35E4,I10)')'PATH_QUERY ',j,i,f,c,w,z,paid
      enddo
      expected=(1-f)*sum(real(w0,real128))+f*sum(real(w1,real128))
      call require(abs(allwater-expected)<=64*epsilon(expected)*max(abs(expected),sum(real(c0,real128))), &
        'same affine domain ledger without binary64 sum repacking')
    enddo
    do index=1,path%interval_count()
      do i=1,n
        call pooled_contact_interval(path,index,i,a,b,za,zb,direction,report,20000-paid);paid=paid+report%work_used
        call require(report%valid.and.paid<=20000,'bounded exact seam intervals')
        write(*,'(A,3I6,4ES46.35E4,I10)')'PATH_INTERVAL ',index,i,direction,a,b,za,zb,paid
        if(direction/=0)then
          q=(za+zb)/2
          call pooled_contact_crossing(path,index,i,q,f,day,report,20000-paid);paid=paid+report%work_used
          call require(report%valid.and.paid<=20000,'bounded inverse material birth/death')
          write(*,'(A,2I6,3ES46.35E4,I10)')'PATH_CROSSING ',index,i,q,f,day,paid
          call evaluate_pooled_contact_path(path,i,f,c,w,z,report,20000-paid);paid=paid+report%work_used
          call require(report%valid.and.abs(z-q)<=128*epsilon(q)*height(i),'actual inverse front')
        endif
      enddo
    enddo
    do i=1,n
      do j=0,3
        q=real(height(i),real128)*j/4
        call pooled_contact_point_window(path,i,q,.375_real128,a,b,wet,report,20000-paid)
        paid=paid+report%work_used
        call require(report%valid.and.report%work_used==1.and.paid<=20000,'bounded direct point window')
        write(*,'(A,2I6,4ES46.35E4,L3,I10)')'PATH_POINT_WINDOW ',i,j,q,.375_real128,a,b,wet,paid
        call pooled_contact_point_window(path,i,q,1._real128,a,b,wet,report,20000-paid)
        paid=paid+report%work_used
        call require(report%valid.and.report%work_used==1.and.paid<=20000,'bounded whole point window')
        write(*,'(A,2I6,4ES46.35E4,L3,I10)')'PATH_POINT_WINDOW ',i,j,q,1._real128,a,b,wet,paid
      enddo
    enddo
    call evaluate_pooled_contact_path(path,1,.375_real128,c,w,z,report,20000-paid);paid=paid+report%work_used
    before=[c,w,z]
    call build_pooled_contact_path(1d0,2d0,height,c0,c1,w0,w1,failed,negative,1)
    call require(.not.negative%valid.and..not.failed%ready(),'genuine active build refusal')
    call require(negative%status==CONTACT_PATH_WORK_LIMIT.and.negative%work_used==2,'exact build cap accounting')
    ! A retry is a separate proposal, with its own unchanged20000 cap.
    call build_pooled_contact_path(1d0,2d0,height,c0,c1,w0,w1,retried,again)
    retrywork=again%work_used
    call require(again%valid.and.retrywork==buildwork,'direct retry same build work')
    call evaluate_pooled_contact_path(retried,1,.375_real128,c,w,z,again,20000-retrywork)
    retrywork=retrywork+again%work_used
    call require(again%valid.and.all(before==[c,w,z]),'retry and direct query exact')
    call evaluate_pooled_contact_path(path,1,.375_real128,c,w,z,report,20000-paid);paid=paid+report%work_used
    after=[c,w,z];call require(report%valid.and.all(before==after),'existing immutable scratch path unchanged')
    write(*,*)'PATH_CONTROL ',paid,negative%work_used,retrywork
    deallocate(height,c0,c1,w0,w1)
  enddo
  close(unit)
  ! Cell-volume disappearance is an explicit unsupported topology event.
  call build_pooled_contact_path(1d0,2d0,[1d0,1d0],[.05d0,.05d0],[0d0,.05d0], &
    [0d0,.01d0],[0d0,.01d0],failed,negative)
  call require(.not.failed%ready().and.negative%status==CONTACT_PATH_TOPOLOGY_REQUIRED,'no implicit zero-capacity epoch')
  write(*,*)'PATH_TOPOLOGY_REFUSAL ',negative%work_used
  call build_pooled_contact_path(1d0,2d0,[1d0,1d0],[.05d0,.05d0],[.05d0,.05d0], &
    [2d0**(-200),.05d0],[2d0**(-199),.05d0],failed,negative)
  call require(.not.failed%ready().and.negative%status==CONTACT_PATH_ROUNDOFF_REQUIRED,'no erased sub-real128 pocket')
  write(*,*)'PATH_ROUNDOFF_REFUSAL ',negative%work_used
  call pooled_contact_interval(path,1,1,a,b,za,zb,direction,negative,1)
  call require(.not.negative%valid.and.negative%status==CONTACT_PATH_WORK_LIMIT,'interval cap status propagated')
  call pooled_contact_crossing(path,1,1,.5_real128,f,day,negative,1)
  call require(.not.negative%valid.and.negative%status==CONTACT_PATH_WORK_LIMIT,'crossing cap status propagated')
  write(*,*)'PATH_QUERY_BUDGET_REFUSALS_PASS'
  call build_pooled_contact_path(1d0,2d0,[1d0,1d0],[.05d0,.05d0],[.05d0,.05d0], &
    [0d0,.05d0],[.025d0,.05d0],retried,again)
  call require(again%valid,'endpoint uncertainty control path')
  call pooled_contact_point_window(retried,1,0._real128,1._real128,a,b,wet,negative,1,fraction_error)
  call require(.not.negative%valid.and.negative%status==CONTACT_PATH_ROUNDOFF_REQUIRED,'strict ambiguous contact endpoint refused')
  call build_pooled_contact_path(1d0,2d0,[1d0,1d0],[.05d0,.05d0],[.05d0,.05d0], &
    [2d0**(-60),.05d0],[2d0**(-59),.05d0],retried,again)
  call require(again%valid,'flat front uncertainty control path')
  q=3*2._real128**(-61)/real(.05d0,real128)
  call pooled_contact_point_window(retried,1,q,1._real128,a,b,wet,negative,1,fraction_error)
  call require(negative%valid.and.wet.and.fraction_error>1e-15_real128,'flat front conditioning propagated')
  write(*,'(A,3ES46.35E4)')'PATH_POINT_WINDOW_CONDITIONING_PASS ',a,b,fraction_error
  ! More than256 physical seam intervals must not be silently truncated.
  n=257;allocate(height(n),c0(n),c1(n),w0(n),w1(n))
  height=1;c0=.01d0;c1=c0;w0=0;w1=c1
  call build_pooled_contact_path(1d0,2d0,height,c0,c1,w0,w1,failed,negative)
  call require(.not.failed%ready().and.negative%status==CONTACT_PATH_INTERVAL_LIMIT,'unchanged interval cap')
  write(*,*)'PATH_INTERVAL_CAP_REFUSAL ',negative%work_used
  write(*,*)'POOLED_CONTACT_PATH_PASS'
contains
  subroutine require(ok,label)
    logical,intent(in)::ok
    character(*),intent(in)::label
    if(.not.ok)then
      write(*,*)'CONTACT_PATH_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
