program test_swbotb2_owner
  use, intrinsic :: iso_fortran_env, only: real64, int64
  use mod_fmr_legacy_swbotb2_bottom_boundary_provider, only: b110_legacy_swbotb2_application_control_t, &
       B110_SWBOTB2_OK, B110_SWBOTB2_INVALID_CONTROL, B110_SWBOTB2_TIME_NOT_COVERED, B110_SWBOTB2_DRY_HEAD_CM
  implicit none
  type(b110_legacy_swbotb2_application_control_t) :: owner, copy
  integer :: status, mode
  real(real64) :: q
  real(real64), parameter :: years(3) = [1000._real64,1365._real64,1731._real64]
  call assert_true(.not. owner%ready(),'uninitialized')
  call check('uninitialized',0._real64,1._real64,-100._real64,0,0._real64,B110_SWBOTB2_INVALID_CONTROL)
  call owner%initialize_sine(0._real64,1000._real64,years,0.125_real64,0.25_real64,0._real64,status)
  call assert_true(status==B110_SWBOTB2_OK.and.owner%ready(),'sine initialized')
  call check('calendar-start',0._real64,1._real64,-100._real64,2,0.375_real64,B110_SWBOTB2_OK)
  call check('calendar-half',182.5_real64,183.5_real64,-100._real64,2,-0.125_real64,B110_SWBOTB2_OK)
  call check('calendar-crossing',365._real64,366._real64,-100._real64,2,0.375_real64,B110_SWBOTB2_OK)
  call check('uncovered',731._real64,732._real64,-100._real64,0,0._real64,B110_SWBOTB2_TIME_NOT_COVERED)
  call check('dry-current-state',0._real64,1._real64,B110_SWBOTB2_DRY_HEAD_CM-1._real64,-2,0._real64,B110_SWBOTB2_OK)
  call check('dry-threshold',0._real64,1._real64,B110_SWBOTB2_DRY_HEAD_CM,2,0.375_real64,B110_SWBOTB2_OK)
  call check('after-dry-control-retained',0._real64,1._real64,-100._real64,2,0.375_real64,B110_SWBOTB2_OK)
  call owner%initialize_sine(0._real64,1000._real64,years,11._real64,0.25_real64,0._real64,status)
  call assert_true(status==B110_SWBOTB2_INVALID_CONTROL.and..not.owner%ready(),'invalid reinitialization clears control')
  call owner%initialize_table(10._real64,1000._real64,[1000._real64,1002._real64,1004._real64], &
       [-0.5_real64,0.5_real64,1.5_real64],status)
  call assert_true(status==B110_SWBOTB2_OK.and.owner%ready(),'table initialized')
  call check('table-left-clamp',7._real64,8._real64,-100._real64,2,-0.5_real64,B110_SWBOTB2_OK)
  call check('table-trial-end',10._real64,11._real64,-100._real64,2,0._real64,B110_SWBOTB2_OK)
  call check('table-knot',10._real64,12._real64,-100._real64,2,0.5_real64,B110_SWBOTB2_OK)
  call check('table-right-clamp',14._real64,15._real64,-100._real64,2,1.5_real64,B110_SWBOTB2_OK)
  call check('table-time-invalid',10._real64,10._real64,-100._real64,0,0._real64,B110_SWBOTB2_INVALID_CONTROL)
  copy=owner
  call owner%initialize_table(10._real64,1000._real64,[1000._real64,1000._real64],[-0.5_real64,0.5_real64],status)
  call assert_true(status==B110_SWBOTB2_INVALID_CONTROL.and..not.owner%ready(),'duplicate knot refusal')
  call assert_true(copy%ready(),'copy is independent')
  call copy%evaluate(10._real64,11._real64,-100._real64,mode,q,status)
  call assert_true(mode==2.and.q==0._real64.and.status==B110_SWBOTB2_OK,'independent copy evaluation')
  write(*,'(a)') 'SWBOTB2_STANDALONE_OWNER_PASS'
contains
  subroutine assert_true(ok,label)
    logical,intent(in)::ok
    character(*),intent(in)::label
    if(.not.ok)then
      write(*,'(a)') 'FAIL '//label
      stop 1
    end if
  end subroutine
  subroutine check(label,t0,t1,h,expected_mode,expected_q,expected_status)
    character(*),intent(in)::label
    real(real64),intent(in)::t0,t1,h,expected_q
    integer,intent(in)::expected_mode,expected_status
    call owner%evaluate(t0,t1,h,mode,q,status)
    call assert_true(mode==expected_mode.and.status==expected_status.and.abs(q-expected_q)<=1.e-15_real64,label)
    write(*,'(a,1x,i0,1x,i0,1x,z16.16)')label,mode,status,transfer(q,0_int64)
  end subroutine
end program
