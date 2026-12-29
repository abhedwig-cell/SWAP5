module arch06_receipt_observer
 use,intrinsic::iso_fortran_env,only:real64
 use mod_soil_water_solver_contract,only:physical_trial_receipt_provider_t,physical_trial_receipt_t, &
  soil_water_physical_state_t,soil_water_top_boundary_result_t
 implicit none
 logical::available=.false.
 integer::observations=0
 logical::bad_balance=.false.
 type,extends(physical_trial_receipt_provider_t)::observer_t
 contains
  procedure::evaluate=>observe
 end type
contains
 subroutine observe(self,candidate,top,bottom_flux,step_days,source_rate,sink_rate,root_sink_rate,receipt)
  class(observer_t),intent(in)::self
  type(soil_water_physical_state_t),intent(in)::candidate
  type(soil_water_top_boundary_result_t),intent(in)::top
  real(real64),intent(in)::bottom_flux,step_days,source_rate(:),sink_rate(:),root_sink_rate(:)
  type(physical_trial_receipt_t),intent(out)::receipt
  observations=observations+1
  receipt%available=available;receipt%integrated_residual_cm=0d0
  if(bad_balance)receipt%integrated_residual_cm=.125d0
 end subroutine
end module

program legacy_receipt_rollback
 ! Manufactured constitutive/forcing fixture: publication and retry semantics.
 ! The authentic original-provider refusal/private/native proof is separate.
 use arch06_receipt_observer
 use mod_soil_water_solver_contract,only:hydraulic_evaluation_context_t,soil_water_numerical_config_t
 use mod_reference_richards_legacy_binding,only:headcalc
 use mod_reference_richards_workspace,only:reference_richards_workspace_t
 use mod_a23bu_worker_execution_context,only:a23bu_worker_context_t,a23bu_reset_attempt_control
 use variables
 use MOD_grid,only:numnod
 use MOD_top,only:q0,hsurf,flrunoff,ftoph
 implicit none
 type(observer_t),target::provider
 type(hydraulic_evaluation_context_t)::evaluation
 type(soil_water_numerical_config_t)::numerical
 type(reference_richards_workspace_t)::workspace
 type(a23bu_worker_context_t)::worker,direct_worker
 real(real64),allocatable::origin(:),retry_state(:)
 integer::history_before(3),iterations_before
 numerical%max_iterations=20;numerical%max_backtracking=4
 numerical%conductivity_implicit_mode=0;numerical%conductivity_mean_method=1
 numerical%min_step_duration=1d-6
 numerical%compartment_balance_tolerance=1d-12;numerical%total_balance_tolerance=1d-12
 numerical%head_abs_tolerance=1d-12;numerical%head_rel_tolerance=1d-12;numerical%ponding_tolerance=1d-12
 numerical%require_physical_trial_receipt=.true.;numerical%physical_trial_receipt_tolerance_cm=1d-10
 evaluation%physical_trial_receipt=>provider
 call initial()
 origin=snapshot();history_before=[merge(1,0,worker%history%flwarn),worker%history%iwarn,worker%history%nstep]
 call headcalc(worker=worker,fsi_workspace=workspace,history=worker%history, &
  evaluation_context=evaluation,numerical_config=numerical)
 if(.not.fldecdt.or..not.worker%control%request_dt_reduction)error stop 'No real receipt refusal'
 if(observations<1.or.worker%diagnostics%linear_solves<1)error stop 'Refusal bypassed real Newton solve'
 if(any(snapshot()/=origin))error stop 'Refused original compatibility trial changed bound physical words'
 if(any(history_before/=[merge(1,0,worker%history%flwarn),worker%history%iwarn,worker%history%nstep])) &
  error stop 'Refusal changed accepted private solver history'
 available=.true.;fldecdt=.false.;call a23bu_reset_attempt_control(worker)
 call headcalc(worker=worker,fsi_workspace=workspace,history=worker%history, &
  evaluation_context=evaluation,numerical_config=numerical)
 if(fldecdt.or.worker%control%request_dt_reduction)error stop 'Valid replacement solve rejected'
 retry_state=snapshot()
 call initial()
 call headcalc(worker=direct_worker,fsi_workspace=workspace,history=direct_worker%history, &
  evaluation_context=evaluation,numerical_config=numerical)
 if(fldecdt.or.direct_worker%control%request_dt_reduction)error stop 'Independent direct solve rejected'
 if(any(snapshot()/=retry_state))error stop 'Immediate retry differs from independent direct solve'
 call initial()
 origin=snapshot();fldtmin=.true.;bad_balance=.true.
 ! The fixture does not own TTUTIL calendar formatting. Suppress only the
 ! historical warning formatter to isolate the actual minimum-step escape.
 worker%history%flwarn=.false.
 call a23bu_reset_attempt_control(worker)
 call headcalc(worker=worker,fsi_workspace=workspace,history=worker%history, &
  evaluation_context=evaluation,numerical_config=numerical)
 if(.not.fldecdt.or..not.worker%control%request_dt_reduction)error stop 'Minimum-step escape bypassed required physical receipt'
 if(any(snapshot()/=origin))error stop 'Unverified floor trial published physical state'
 if(workspace%converged_physical_trial_receipt%available)error stop 'Floor exported unavailable physical receipt'
 print *, 'ARCH_MOD06_MINIMUM_STEP_REQUIRED_RECEIPT_REFUSAL_WITHOUT_PUBLICATION=PASS'
 print *, 'ARCH_MOD06_LEGACY_PHYSICAL_REFUSAL_HISTORY_AND_IMMEDIATE_RETRY_EXACT=PASS',size(origin),observations
contains
 subroutine initial()
  swbotb=5;hbot=-100d0;h=[-101d0,-102d0,-103d0,-104d0];hm1=h
  theta=.30d0;thetm1=theta;k=1d0;kmean=1d0;dimoca=0d0
  pond=0d0;pondm1=0d0;gwl=-2d0;gwlm1=-2d0;gwlinp=-5d0
  qtop=-1d0;qbot=-1d0;runots=0d0;epd=0d0;reva=0d0;runon=0d0;dtold=.25d0
  itnumb=0;numbit=0;fllowgwl=.false.;fldecdt=.false.;fldtmin=.false.
  q0=0d0;hsurf=0d0;ftoph=.false.;flrunoff=.false.
 end subroutine
 function snapshot()result(values)
  real(real64),allocatable::values(:)
  values=[h,theta,hm1,thetm1,k,kmean,dimoca,pond,pondm1,gwl,gwlm1,gwlinp,dtold,qtop,qbot,hbot, &
   real(reshape(itnumb,[size(itnumb)]),real64),real(numbit,real64),real(merge(1,0,fllowgwl),real64), &
   q0,hsurf,runots,real(merge(1,0,ftoph),real64),real(merge(1,0,flrunoff),real64),epd,reva,runon]
 end function
end program
