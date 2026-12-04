program reversal_kernel_probe
  use,intrinsic::iso_fortran_env,only:int64,real64,real128
  use mod_macropore_reversal_kernel
  implicit none
  type(reversal_kernel_t)::kernel,failed,uncertain
  type(reversal_kernel_report_t)::prep,r,bad
  integer(int64),allocatable::words(:)
  character(2048)::path
  integer::unit,bytes,j,start,nd,nn,cap,spent
  real(real128)::G2,beta,c0(2),c1(2),roots(5)
  call get_command_argument(1,path)
  inquire(file=trim(path),size=bytes);allocate(words(bytes/8))
  open(newunit=unit,file=trim(path),access='stream',form='unformatted',status='old');read(unit)words;close(unit)
  call require(words(2)==3.and.words(3)==2.and.words(4)==2.and.words(6)==8,'original source shape')
  nd=2;nn=2
  start=7+nd+5*nd*nn+nn+5+1+nn+3*nn+2+nd+nn+2*(7+8*nd)+7
  do j=1,2
    c0(j)=real(transfer(words(start+j),0._real64),real128)
    c1(j)=real(transfer(words(start+nd+j),0._real64),real128)
  enddo
  G2=1-sum(c1);beta=sum(c0)-sum(c1)
  write(*,'(a,2es46.36e4)')'KERNEL_PARAMETERS ',G2,beta
  spent=6 ! four original capacity words plus two source/binding views
  call prepare_reversal_kernel(G2,beta,1._real128,kernel,prep,20000-spent)
  call require(prep%available,'prepared')
  write(*,'(a,i9)')'KERNEL_PREP ',prep%work_used
  spent=spent+prep%work_used
  roots=[0._real128,.25_real128,.5_real128,1._real128,1e-200_real128]
  do j=1,size(roots)
    call evaluate_reversal_kernel(kernel,roots(j),0._real128,r,20000-spent)
    spent=spent+r%work_used
    call require(r%available,'kernel point')
    write(*,'(a,3i9,3es46.36e4)')'KERNEL_POINT ',j,r%status,r%work_used,roots(j),r%value,r%error_allowance
  enddo
  call prepare_reversal_kernel(G2,beta,1._real128,failed,bad,prep%work_used-1)
  spent=spent+bad%work_used
  call require(.not.bad%available.and.bad%status==2.and.bad%work_used==prep%work_used,'real prep refusal')
  call evaluate_reversal_kernel(failed,.5_real128,0._real128,r,20000-spent)
  spent=spent+r%work_used
  call require(.not.r%available,'failed preparation cannot return value')
  call evaluate_reversal_kernel(kernel,.5_real128,0._real128,bad,13)
  spent=spent+bad%work_used
  call require(.not.bad%available.and.bad%status==2.and.bad%work_used==14,'real last-point refusal')
  call evaluate_reversal_kernel(kernel,.5_real128,0._real128,r,20000-spent)
  spent=spent+r%work_used
  call require(r%available,'recovery')
  write(*,'(a,2es46.36e4)')'KERNEL_RECOVERY ',r%value,r%error_allowance
  call evaluate_reversal_kernel(kernel,-1._real128,0._real128,r,20000-spent)
  spent=spent+r%work_used
  call require(.not.r%available,'invalid orientation')
  call prepare_reversal_kernel(G2,beta,1._real128,uncertain,bad,20000-spent,1e-8_real128,1e-8_real128)
  spent=spent+bad%work_used;call require(bad%available,'uncertain prepared parameters')
  call evaluate_reversal_kernel(uncertain,.5_real128,0._real128,r,20000-spent)
  spent=spent+r%work_used;call require(r%available,'uncertain parameter envelope')
  write(*,'(a,2es46.36e4)')'KERNEL_UNCERTAIN ',r%value,r%error_allowance
  write(*,'(a,i9)')'KERNEL_ALL_TEST_WORK ',spent
  call require(spent<=20000,'one whole unit route visit bound')
  write(*,'(a)')'KERNEL_REFUSAL_RECOVERY_PASS'
contains
  subroutine require(valid,label)
    logical,intent(in)::valid
    character(*),intent(in)::label
    if(.not.valid)then
      write(*,*)'REVERSAL_KERNEL_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
