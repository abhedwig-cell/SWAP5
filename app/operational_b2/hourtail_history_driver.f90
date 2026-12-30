program hourtail_native_chain
 use iso_fortran_env,only:real64
 use mod_operational_b2_hourtail_history
 use variables
 use MOD_swap_base,only:swsolve,swmacro,swmetdetail,swrain,swrunon
 use MOD_irrigation,only:dt_irr_event
 use MOD_swap_mp,only:fldecmprat
 use plant_interface,only:sw_inter,dt_interc_event
 implicit none
 real(real64)::saved,actual,met(2,1),clock,expected
 character(16)::mode
 integer::j
 call get_command_argument(1,mode)
 if(trim(mode)=='OFF')then
  open(91,file='off.dat',status='replace',access='stream',form='unformatted')
  do j=1,3
   call origin(.001d0,merge(2,merge(30,4,j==3),j==1))
   call observe_hourtail_clip(.false.,t1900,.04d0,dt)
   call TimeControl(3)
   write(91)dt,tcum,t1900,t,isteps,fldaystart,fldayend,fldtmin
  enddo
  close(91)
  print *, 'PASS OFF native Numbit adaptation'
  stop
 endif
 ! Mid-iteration plateau and repeat correctors preserve the FIRST proposal.
 call origin(.001d0,4)
 call observe_hourtail_clip(.true.,t1900,.04d0,dt)
 call observe_hourtail_clip(.true.,t1900,dt,dt)
 call observe_hourtail_clip(.true.,t1900,dt,dt)
 call TimeControl(3)
 if(dt/=.04d0)error stop 'plateau did not recover first proposal'
 saved=t1900
 call TimeControl(3)
 if(dt/=.04d0.or.t1900/=saved+.04d0)error stop 'one-shot changed normal next step'
 ! Easy native growth remains available, and larger native growth wins.
 call origin(.001d0,2)
 call observe_hourtail_clip(.true.,t1900,.04d0,dt)
 call TimeControl(3)
 if(dt/=.04d0)error stop 'easy growth proposal lost'
 call origin(.001d0,2)
 call observe_hourtail_clip(.true.,t1900,.0015d0,dt)
 call TimeControl(3)
 if(dt/=.002d0)error stop 'larger native adaptation lost'
 ! Native hard shrink is never undone.
 call origin(.001d0,30)
 call observe_hourtail_clip(.true.,t1900,.04d0,dt)
 call TimeControl(3)
 if(dt/=.0005d0)error stop 'native shrink overridden'
 ! An accepted step cut elsewhere is not the recorded hour clip.
 call origin(.001d0,4)
 call observe_hourtail_clip(.true.,t1900,.04d0,dt)
 dt=.0005d0
 call TimeControl(3)
 if(dt/=.0005d0)error stop 'other accepted cut overridden'
 ! TC5 invalidates even if a DTMIN/re-cap recreates exactly the old clip.
 call origin(.0000005d0,4)
 actual=dt
 call observe_hourtail_clip(.true.,t1900,.04d0,dt)
 fldecdt=.true.
 call TimeControl(5)
 if(fldecdt.or.dt/=dtmin)error stop 'native TC5 behavior changed'
 dt=actual
 call observe_hourtail_clip(.true.,t1900,dtmin,dt)
 call TimeControl(3)
 if(dt/=dtmin)error stop 'TC5 coincident reclip rearmed history'
 ! Changed same-S0 observations cannot rearm, even an initially unarmed one.
 call origin(.001d0,4)
 call observe_hourtail_clip(.true.,t1900,dt,dt)
 call observe_hourtail_clip(.true.,t1900,.04d0,dt)
 call TimeControl(3)
 if(dt/=.001d0)error stop 'same-S0 changed observation rearmed history'
 call origin(.001d0,4)
 call observe_hourtail_clip(.true.,t1900,.04d0,dt)
 dt=.0005d0
 call observe_hourtail_clip(.true.,t1900,dt,dt)
 call TimeControl(3)
 if(dt/=.0005d0)error stop 'armed changed observation rearmed history'
 ! A stale/restarted clock cannot recover another step's proposal.
 call origin(.001d0,4)
 call observe_hourtail_clip(.true.,t1900-1d0,.04d0,dt)
 call TimeControl(3)
 if(dt/=.001d0)error stop 'stale clock accepted'
 ! Recovery occurs BEFORE the original native day/event cap.
 call origin(.001d0,4)
 tcum=.998d0
 call observe_hourtail_clip(.true.,t1900,.04d0,dt)
 call TimeControl(3)
 expected=1d0-tcum
 if(dt/=expected.or.dt>=.04d0)error stop 'native post-recovery event cap bypassed'
 ! Execute the literal GENERATED Dispatch cap fragment before/after TC3.
 call origin(.04d0,4)
 clock=3500d0;met(:,1)=[0d0,3600d0]
 call generated_hour_cap(dt,t1900,met,clock,1)
 if(dt/=100d0/86400d0)error stop 'hour forcing straddled'
 call TimeControl(3)
 if(dt/=.04d0)error stop 'generated capture not consumed by native TC3'
 clock=3600d0;met(:,1)=[3600d0,3600d0]
 call generated_hour_cap(dt,t1900,met,clock,1)
 if(dt*86400d0>3600d0)error stop 'new genuine hour forcing straddled'
 ! Solver2 and reset/default states retain their native paths.
 call origin(.001d0,4)
 call observe_hourtail_clip(.true.,t1900,.04d0,dt)
 dt=1d0
 call recover_hourtail_history(t1900,.001d0,dt,dtmax,.false.)
 if(dt/=1d0)error stop 'disabled/solver2 eligibility changed'
 print *, 'PASS native TC3/TC5 generated hourtail chain; no physical kernel called'
contains
 subroutine origin(step,iterations)
  real(real64),intent(in)::step
  integer,intent(in)::iterations
  call reset_hourtail_history()
  dt=step;dtmin=1d-6;dtmax=.04d0
  t1900=1000.25d0;tstart=1000d0;timjan1=0;tcum=.25d0
  isteps=0;msteps=1000000;numbit=iterations;maxit=30;numbit_crit=3
  fact_dt_increase=2;fact_dt_decrease=.5d0;fact_dt_fldect=3
  swsolve=1;swmacro=0;swmetdetail=0;swrain=0;swrunon=0
  fldecdt=.false.;fldecmprat=.false.;fldtmin=.false.
  fldaystart=.false.;fldayend=.false.;flprintshort=.false.;flprintdt=.false.
  floutput=.false.;flzerointr=.false.;flzerocumu=.false.;floutputshort=.false.
  nprintday=1;nprintcount=0;dt_irr_event=1;sw_inter=0;dt_interc_event=1
 end subroutine
 ! GENERATED_HOUR_CAP_SUBROUTINE
end program
