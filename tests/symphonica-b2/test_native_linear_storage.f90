program test_native_linear_storage
  use iso_fortran_env, only: real64, int64
  use mod_rutter_interception_process
  use mod_rutter_event_integrator
  use mod_interception_source_window_runtime
  use mod_rutter_source_window_processor
  implicit none
  real(real64),parameter :: dt=1.0_real64/24, cap=.06_real64, tol=1.e-11_real64
  real(real64),parameter :: ss(3)=[0.0_real64,.01_real64,cap]
  real(real64),parameter :: rr(5)=[0.0_real64,1.e-11_real64,.015_real64,.06_real64,.3_real64]
  real(real64),parameter :: dd(6)=[0.0_real64,1.e-11_real64,.01_real64,.06_real64,.2_real64,1.0_real64]
  type(rutter_interval_input_t) :: f
  type(rutter_state_t) :: s
  type(rutter_interval_result_t) :: a,b
  type(rutter_diagnostics_t) :: g
  type(interception_source_window_t) :: w,w2
  type(rutter_source_state_t) :: st,st2,rest
  type(rutter_source_trial_t) :: trial
  type(rutter_source_restart_t) :: rec
  real(real64) :: e,n,p,err,bal,mx,mxb
  integer :: i,j,k,l,status
  mx=0; mxb=0
  f%wetness_law=RUTTER_WETNESS_LINEAR_STORAGE
  f%vegetation_cover_fraction=1
  f%canopy_storage_capacity_cm=cap
  f%potential_transpiration_dry_cm_per_day=.4_real64
  f%potential_transpiration_wet_cm_per_day=.1_real64
  do i=1,size(ss)
    do j=1,size(rr)
      do k=1,size(dd)
        s%canopy_storage_cm=ss(i)
        f%interval_days=dt
        f%gross_rain_cm_per_day=rr(j)/dt
        f%interception_evaporation_capacity_cm_per_day=dd(k)/dt
        call evaluate_rutter_forcing_interval(s,f,a,g)
        if(.not.g%result_produced)then
          print *,i,j,k,g%status
          error stop 'coarse'
        end if
        bal=ss(i)+rr(j)-a%candidate_state%canopy_storage_cm- &
          dt*(a%net_rain_cm_per_day+a%reservoir_outflow_cm_per_day)
        mxb=max(mxb,abs(bal))
        call require(abs(bal)<tol,'balance')
        f%interval_days=dt/16
        e=0;n=0;p=0
        do l=1,16
          call evaluate_rutter_forcing_interval(s,f,b,g)
          call require(g%result_produced,'substep')
          e=e+b%reservoir_outflow_cm_per_day*f%interval_days
          n=n+b%net_rain_cm_per_day*f%interval_days
          p=p+b%potential_transpiration_cm_per_day*f%interval_days
          s=b%candidate_state
        end do
        err=max(abs(e-a%reservoir_outflow_cm_per_day*dt),abs(n-a%net_rain_cm_per_day*dt), &
          abs(s%canopy_storage_cm-a%candidate_state%canopy_storage_cm), &
          abs(p-a%potential_transpiration_cm_per_day*dt))
        mx=max(mx,err)
        call require(err<tol,'split invariance')
      end do
    end do
  end do
  print '(a,es12.4,a,es12.4)','90 intervals, max split error cm=',mx,', max mass residual cm=',mxb
  f%interval_days=dt
  f%gross_rain_cm_per_day=0
  f%interception_evaporation_capacity_cm_per_day=cap/dt
  s%canopy_storage_cm=cap/2
  call evaluate_rutter_interval(s,f,a,g)
  call require(g%result_produced,'analytic fixture')
  call require(abs(a%candidate_state%canopy_storage_cm-cap/2*exp(-1.0_real64))<tol,'analytic end')
  call require(abs(a%wet_canopy_fraction-(1-exp(-1.0_real64))/2)<tol,'analytic mean')
  call initialize_interception_window(1_int64,0.0_real64,dt,0.03_real64,w,status)
  call require(status==0,'initialize window')
  call initialize_rutter_source_state(w,0.0_real64,st,status)
  call require(status==0,'initialize state')
  call prepare_rutter_source_trial(w,st,dt,f,a,trial,g,status)
  call require(status==0,'prepare discarded trial')
  call prepare_rutter_source_trial(w,st,dt/2,f,b,trial,g,status)
  call require(status==0,'prepare half')
  call accept_rutter_source_trial(w,st,trial,st2,status)
  call require(status==0,'accept half')
  call accept_rutter_source_trial(w,st2,trial,rest,status)
  call require(status/=0,'duplicate rejection')
  call export_rutter_source_restart(w,st2,rec,status)
  call require(status==0.and.rec%schema==3,'schema 3')
  call restore_rutter_source_restart(rec,w2,rest,status)
  call require(status==0,'restore')
  f%wetness_law=RUTTER_WETNESS_LEGACY
  call prepare_rutter_source_trial(w2,rest,dt,f,b,trial,g,status)
  call require(status/=0,'mid-source option change rejected')
  f%wetness_law=RUTTER_WETNESS_LINEAR_STORAGE
  call prepare_rutter_source_trial(w2,rest,dt,f,b,trial,g,status)
  call require(status==0,'prepare resumed')
  call require(abs(a%candidate_state%canopy_storage_cm-b%candidate_state%canopy_storage_cm)<tol,'restart end')
  call accept_rutter_source_trial(w2,rest,trial,st,status)
  call require(status==0,'accept resumed')
  f%wetness_law=RUTTER_WETNESS_LEGACY
  call initialize_rutter_source_state(w,0.0_real64,st,status)
  call prepare_rutter_source_trial(w,st,dt/2,f,b,trial,g,status)
  call require(status==0,'legacy prepare')
  call accept_rutter_source_trial(w,st,trial,st2,status)
  call require(status==0,'legacy accept')
  call export_rutter_source_restart(w,st2,rec,status)
  call require(status==0.and.rec%schema==2,'legacy schema')
  call restore_rutter_source_restart(rec,w2,rest,status)
  call require(status==0,'legacy restore')
  print *, 'PASS analytic, transaction, retry, restart record, legacy default'
contains
  subroutine require(ok,msg)
    logical,intent(in)::ok
    character(*),intent(in)::msg
    if(.not.ok)then
      print *,msg
      error stop 1
    end if
  end subroutine
end program
