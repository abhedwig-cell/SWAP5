program science03_birth_kernel_coherence20
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_material_age_cache
  implicit none
  type(material_age_cache_t)::cache
  type(material_age_cache_build_t)::built
  type(material_age_cache_value_t)::value,derivative,left_value,right_value
  real(real64),allocatable::ages(:),weights(:)
  real(real64)::begin_day,end_day,q,tolerance,lower,upper,curvature,left_day,right_day,apparent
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
    enddo
    do j=1,2
      if(j==1)then
        left_day=begin_day;right_day=nearest(begin_day,1d0)
      else
        left_day=nearest(end_day,-1d0);right_day=end_day
      endif
      call evaluate_material_age_cache(cache,1001_int64,1010_int64,1004_int64,1_int64,1,1_int64, &
        left_day,left_value,20000-work)
      work=work+left_value%work_used
      call evaluate_material_age_cache(cache,1001_int64,1010_int64,1004_int64,1_int64,1,1_int64, &
        right_day,right_value,20000-work)
      work=work+right_value%work_used
      call evaluate_material_age_cache_mean(cache,1001_int64,1010_int64,1004_int64,1_int64,1,1_int64, &
        right_day,right_day-left_day,derivative,20000-work)
      work=work+derivative%work_used
      call require(left_value%valid.and.right_value%valid.and.derivative%valid,'adjacent endpoint queries')
      apparent=(right_value%value-left_value%value)/(right_day-left_day)
      write(*,*)'BIRTH_COHERENCE ',frame,j,left_day,right_day,left_value%value,right_value%value, &
        left_value%error_allowance,right_value%error_allowance,apparent,derivative%value,derivative%error_allowance
    enddo
    deallocate(ages,weights)
  enddo
  close(10)
  call require(work<=20000,'whole study native work')
  write(*,*)'BIRTH_COHERENCE_STUDY_PASS ',work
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
