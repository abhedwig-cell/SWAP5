! Native observation only; overlapping local time includes root queries.
module mod_operational_b2_timing
 use iso_fortran_env,only:int64,real64
 use mod_operational_b2_shared_profile,only:print_operational_shared_work
 implicit none
 integer(int64),save::local_ok_ticks=0,local_failed_ticks=0,local_ok_calls=0,local_failed_calls=0
 integer(int64),save::root_ticks=0,local_ticks=0,water_ticks=0,root_calls=0,local_calls=0,water_calls=0,corrector_calls=0
contains
 subroutine observe_operational_ticks(start,kind,succeeded)
  integer(int64),intent(in)::start
  integer,intent(in)::kind
  logical,optional,intent(in)::succeeded
  integer(int64)::now
  call system_clock(now)
  select case(kind)
  case(1)
   root_ticks=root_ticks+now-start;root_calls=root_calls+1
  case(2)
   local_ticks=local_ticks+now-start;local_calls=local_calls+1
   if(present(succeeded))then
    if(succeeded)then
     local_ok_ticks=local_ok_ticks+now-start;local_ok_calls=local_ok_calls+1
    else
     local_failed_ticks=local_failed_ticks+now-start;local_failed_calls=local_failed_calls+1
    endif
   endif
  case(3)
   water_ticks=water_ticks+now-start;water_calls=water_calls+1
  end select
 end subroutine
 subroutine print_operational_timing()
  integer(int64)::rate
  call system_clock(count_rate=rate)
  if(rate<=0)return
  write(*,*)'OPERATIONAL_B2_TIMING_ROOT',root_calls,real(root_ticks,real64)/real(rate,real64)
  write(*,*)'OPERATIONAL_B2_TIMING_LOCAL_INCLUDES_ROOT',local_calls,real(local_ticks,real64)/real(rate,real64)
  write(*,*)'OPERATIONAL_B2_TIMING_LOCAL_SUCCESS',local_ok_calls,real(local_ok_ticks,real64)/real(rate,real64)
  write(*,*)'OPERATIONAL_B2_TIMING_LOCAL_FAILED',local_failed_calls,real(local_failed_ticks,real64)/real(rate,real64)
  write(*,*)'OPERATIONAL_B2_TIMING_NATIVE_WATER',water_calls,real(water_ticks,real64)/real(rate,real64)
  write(*,*)'OPERATIONAL_B2_CORRECTOR_TOTAL',corrector_calls
  call print_operational_shared_work(6)
  flush(6)
 end subroutine
end module
