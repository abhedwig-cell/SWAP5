program science03_birth_kernel_study20
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_material_age_cache
  implicit none
  type(material_age_cache_t)::cache,failed
  type(material_age_cache_build_t)::built,bad
  type(material_age_cache_value_t)::value,derivative
  real(real64),allocatable::ages(:),weights(:)
  real(real64)::begin_day,end_day,q,tolerance,lower,upper,curvature
  integer::cases,frame,n,queries,i,j,work,case_no
  logical::ok
  character(2048)::input
  call get_command_argument(1,input)
  open(10,file=trim(input),status='old',action='read')
  read(10,*)cases
  work=0
  do case_no=1,cases
    read(10,*)frame,begin_day,end_day,n,queries,tolerance
    allocate(ages(n),weights(n))
    do i=1,n
      read(10,*)ages(i),weights(i)
    enddo
    call build_material_age_cache(ages,weights,begin_day,end_day,.5d0,tolerance, &
      1001_int64,1010_int64,1004_int64,1_int64,1,1_int64,cache,built,20000-work, &
      tolerance/(end_day-begin_day))
    work=work+built%work_used
    call require(built%valid,'actual positive-root kernel preparation')
    call cache%clock_bounds(lower,upper,curvature,ok)
    call require(ok,'differentiated positive-root envelope')
    write(*,*)'BIRTH_KERNEL_BUILD ',frame,built%work_used,built%degree,built%recent_count,built%approximate_count, &
      cache%error_bound(),cache%mean_error_bound(),lower,upper,curvature
    do j=1,queries
      read(10,*)q
      call evaluate_material_age_cache(cache,1001_int64,1010_int64,1004_int64,1_int64,1,1_int64,q,value,20000-work)
      work=work+value%work_used
      call require(value%valid,'actual point query')
      call evaluate_material_age_cache_mean(cache,1001_int64,1010_int64,1004_int64,1_int64,1,1_int64, &
        q,0d0,derivative,20000-work)
      work=work+derivative%work_used
      call require(derivative%valid,'actual derivative query')
      write(*,*)'BIRTH_KERNEL_POINT ',frame,q,value%value,value%error_allowance,value%work_used, &
        derivative%value,derivative%error_allowance,derivative%work_used
    enddo
    if(case_no==cases)then
      call build_material_age_cache(ages,weights,begin_day,end_day,.5d0,tolerance, &
        1001_int64,1010_int64,1004_int64,1_int64,1,1_int64,failed,bad,built%work_used, &
        tolerance/(end_day-begin_day))
      work=work+bad%work_used
      call require(bad%valid.and.bad%work_used==built%work_used,'exact preparation budget')
      call build_material_age_cache(ages,weights,begin_day,end_day,.5d0,tolerance, &
        1001_int64,1010_int64,1004_int64,1_int64,1,1_int64,failed,bad,built%work_used-1, &
        tolerance/(end_day-begin_day))
      work=work+bad%work_used
      call require(.not.bad%valid.and..not.failed%ready().and.bad%status==2.and.bad%work_used==built%work_used, &
        'onebelow preparation atomic refusal')
      call evaluate_material_age_cache(cache,1001_int64,1010_int64,1004_int64,1_int64,1,1_int64, &
        nearest(begin_day,-1d0),value,20000-work)
      work=work+value%work_used
      call require(.not.value%valid,'outside birth-frame interval refuses')
      call evaluate_material_age_cache(cache,1001_int64,1010_int64,999_int64,1_int64,1,1_int64, &
        begin_day,value,20000-work)
      work=work+value%work_used
      call require(.not.value%valid,'wrong kernel fixture identity refuses')
      call evaluate_material_age_cache(cache,1001_int64,1010_int64,1004_int64,1_int64,1,1_int64, &
        end_day,value,1)
      work=work+value%work_used
      call require(value%valid.and.value%work_used==1,'original endpoint exact query budget')
      write(*,*)'BIRTH_KERNEL_BUDGET_GUARDS_PASS ',built%work_used,work
    endif
    deallocate(ages,weights)
  enddo
  close(10)
  call require(work<=20000,'whole study native work')
  write(*,*)'BIRTH_KERNEL_STUDY_PASS ',work
contains
  subroutine require(condition,label)
    logical,intent(in)::condition
    character(*),intent(in)::label
    if(.not.condition)then
      write(*,*)'BIRTH_KERNEL_STUDY_FAIL ',label,work
      error stop 1
    endif
  end subroutine
end program
