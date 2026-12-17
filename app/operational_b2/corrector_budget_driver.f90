program corrector_work_native_binding
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan,ieee_is_finite
 use mod_operational_b2_corrector_budget
 use variables
 use MOD_swap_base,only:swsolve,swmacro,swmetdetail,swrain,swrunon
 use MOD_swap_mp,only:fldecmprat
 implicit none
 integer::j,test_case,native_i
 real(real64)::er,nan
 logical::again,repeat_test,failed_test,accepted_test
 character(16)::mode
 call get_command_argument(1,mode)
 if(trim(mode)=='OFF')then
  call native_origin()
  repeat_test=.true.
  call operational_b2_check_water(repeat_test)
  if(repeat_test)error stop 'OFF corrector changed'
  call TimeControl(5)
  open(91,file='off.dat',status='replace',access='stream',form='unformatted')
  write(91)dt,dtmin,t1900,tcum,fldecdt,fldecmprat,fldtmin,repeat_test
  close(91)
  print *, 'PASS literal native OFF check_water/TC5 state'
  stop
 endif
 ! Real failed error series enter the extension at8; this does not predict
 ! an unobserved ninth physical result.
 ! REAL_TRACE_TESTS
 call reset_corrector_budget(.true.,100d0,.04d0)
 do j=1,31
  call generated_step(j-1,1d0/real(j*j,real64),0d0,.true.,.false.,.true.,.true.,100d0,.04d0, &
   repeat_test,failed_test,accepted_test)
  if(.not.repeat_test.or.failed_test.or.accepted_test)error stop 'contracting work stopped early'
 enddo
 call generated_step(31,1d-9,0d0,.true.,.false.,.true.,.true.,100d0,.04d0, &
  repeat_test,failed_test,accepted_test)
 ! The value above is already inside the unchanged acceptance gate: check32
 ! must finish before the work policy is consulted.
 if(.not.accepted_test.or.repeat_test.or.failed_test)error stop 'check32 admitted pass blocked'
 call reset_corrector_budget(.true.,100d0,.04d0)
 do j=1,32
  er=1d0/real(j,real64)
  call generated_step(j-1,er,0d0,.true.,.false.,.true.,.true.,100d0,.04d0, &
   repeat_test,failed_test,accepted_test)
  if(j<32.and..not.repeat_test)error stop 'hardcap fixture stopped early'
  if(j==32.and.(.not.failed_test.or.repeat_test.or.accepted_test))error stop 'hard32 exceeded'
 enddo
 ! Bootstrap: seven unadmitted NEXT proposals cannot authorize extra work.
 ! Only the eighth CURRENT may fund one ninth check; the ninth must itself
 ! be CURRENT and strictly improve on8, otherwise the old refusal is kept.
 do test_case=1,10
  call reset_corrector_budget(.true.,100d0,.04d0)
  do j=1,7
   again=continue_corrector_budget(.true.,100d0,.04d0,j,1d0/real(j,real64),0d0,.false.,.true.,.false.)
  enddo
  call generated_step(7,.05d0,0d0,.true.,.false.,.true.,.true.,100d0,.04d0, &
   repeat_test,failed_test,accepted_test)
  if(.not.repeat_test.or.failed_test.or.accepted_test)error stop 'bootstrap8 missing'
  if(test_case==7)then
   call native_origin();call TimeControl(5)
  endif
  nan=ieee_value(0d0,ieee_quiet_nan)
  er=.025d0
  if(test_case==2)er=.05d0
  if(test_case==3)er=.06d0
  if(test_case==4)er=nan
  call generated_step(merge(9,8,test_case==9),er,merge(.01d0,0d0,test_case==4),test_case/=5,test_case==5,.true.,test_case/=6, &
   merge(101d0,100d0,test_case==8),merge(.02d0,.04d0,test_case==10), &
   repeat_test,failed_test,accepted_test)
  if(test_case==1)then
   if(.not.repeat_test.or.failed_test.or.accepted_test)error stop 'bootstrap9 decline rejected'
  else
   if(.not.failed_test.or.repeat_test.or.accepted_test)error stop 'bootstrap9 invalid repeated'
  endif
 enddo
 ! Each extension eligibility fact is independently fail-closed at8.
 do test_case=1,6
  call prime_seven()
  call generated_step(7,merge(.2d0,.05d0,test_case==1),0d0,test_case/=2,test_case==3,test_case/=4,test_case/=5, &
   merge(101d0,100d0,test_case==6),.04d0,repeat_test,failed_test,accepted_test)
  if(.not.failed_test.or.repeat_test.or.accepted_test)error stop 'invalid extension fact accepted'
 enddo
 ! Equal error is stagnation, not contraction. TC5 cannot rearm at the same
 ! clock and dt; a count gap or altered dt is equally ineligible.
 call prime_seven();call generated_step(7,.1d0,0d0,.true.,.false.,.true.,.true.,100d0,.04d0, &
  repeat_test,failed_test,accepted_test)
 if(.not.failed_test)error stop 'equal error extended'
 call prime_seven();call native_origin();call TimeControl(5)
 call generated_step(7,.05d0,0d0,.true.,.false.,.true.,.true.,100d0,.04d0, &
  repeat_test,failed_test,accepted_test)
 if(.not.failed_test)error stop 'TC5 coincident stamp extended'
 call prime_seven();again=continue_corrector_budget(.true.,100d0,.04d0,9,.05d0,0d0,.true.,.true.,.true.)
 if(again)error stop 'count skip extended'
 call prime_seven();again=continue_corrector_budget(.true.,100d0,.02d0,8,.05d0,0d0,.true.,.true.,.true.)
 if(again)error stop 'changed dt extended'
 call prime_seven();nan=ieee_value(0d0,ieee_quiet_nan)
 again=continue_corrector_budget(.true.,100d0,.04d0,8,nan,0d0,.true.,.true.,.true.)
 if(again)error stop 'nonfinite error extended'
 call prime_seven();again=continue_corrector_budget(.true.,100d0,.04d0,8,-.1d0,0d0,.true.,.true.,.true.)
 if(again)error stop 'negative error extended'
 call prime_seven();again=continue_corrector_budget(.false.,100d0,.04d0,8,.05d0,0d0,.true.,.true.,.true.)
 if(again)error stop 'default policy exceeded original8'
 ! Once an extra failed CURRENT loses contraction it refuses immediately.
 call prime_seven();again=continue_corrector_budget(.true.,100d0,.04d0,8,.05d0,0d0,.true.,.true.,.true.)
 if(.not.again)error stop 'eligible8'
 again=continue_corrector_budget(.true.,100d0,.04d0,9,.06d0,0d0,.true.,.true.,.true.)
 if(again)error stop 'extra rebound extended'
 print *, 'PASS real trace eligibility, generated binding, strict lineage/feedback/contraction, cap32 and nativeTC5'
contains
 subroutine prime_seven()
  call reset_corrector_budget(.true.,100d0,.04d0)
  do native_i=1,7
   again=continue_corrector_budget(.true.,100d0,.04d0,native_i,1d0/real(native_i+3,real64),0d0, &
    .true.,.true.,.true.)
  enddo
 end subroutine
 subroutine native_origin()
  dt=.001d0;dtmin=1d-6;dtmax=.04d0;t1900=1000.25d0;tstart=1000d0;timjan1=0;tcum=.25d0
  isteps=0;msteps=1000000;numbit=4;maxit=30;numbit_crit=3
  fact_dt_increase=2;fact_dt_decrease=.5d0;fact_dt_fldect=3
  swsolve=1;swmacro=0;swmetdetail=0;swrain=0;swrunon=0
  fldecdt=.true.;fldecmprat=.false.;fldtmin=.false.
 end subroutine
 ! GENERATED_STEP_SUBROUTINE
end program
