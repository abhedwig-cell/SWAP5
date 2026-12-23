module arch_receipt_shortcut_provider
  use,intrinsic::iso_fortran_env,only:real64
  use mod_soil_water_solver_contract,only:physical_trial_receipt_provider_t,physical_trial_receipt_t, &
       soil_water_physical_state_t,soil_water_top_boundary_result_t
  implicit none
  integer::observations=0
  type,extends(physical_trial_receipt_provider_t)::unavailable_receipt_t
  contains
    procedure::evaluate=>unavailable
  end type
contains
  subroutine unavailable(self,candidate,top,bottom_flux,step_days,source_rate,sink_rate,root_sink_rate,receipt)
    class(unavailable_receipt_t),intent(in)::self
    type(soil_water_physical_state_t),intent(in)::candidate
    type(soil_water_top_boundary_result_t),intent(in)::top
    real(real64),intent(in)::bottom_flux,step_days,source_rate(:),sink_rate(:),root_sink_rate(:)
    type(physical_trial_receipt_t),intent(out)::receipt
    observations=observations+1
    receipt%available=.false.
  end subroutine
end module

program receipt_shortcut_probe
  ! Actual legacy HeadCalc analytical branch, explicit fixture. Availability
  ! and nonpublication discriminator only; no original-field physics claim.
  use arch_receipt_shortcut_provider
  use mod_soil_water_solver_contract,only:hydraulic_evaluation_context_t,soil_water_numerical_config_t
  use mod_reference_richards_legacy_binding,only:headcalc
  use mod_a23bu_worker_execution_context,only:a23bu_worker_context_t
  use variables,only:swbotb,gwlinp,h,theta,fldecdt,qbot
  implicit none
  type(unavailable_receipt_t),target::provider
  type(hydraulic_evaluation_context_t)::evaluation
  type(soil_water_numerical_config_t)::numerical
  type(a23bu_worker_context_t)::worker
  swbotb=1;gwlinp=0d0
  numerical%max_iterations=8;numerical%max_backtracking=4
  numerical%conductivity_implicit_mode=0;numerical%conductivity_mean_method=1
  numerical%min_step_duration=1d-6
  numerical%compartment_balance_tolerance=1d-12;numerical%total_balance_tolerance=1d-12
  numerical%head_abs_tolerance=1d-12;numerical%head_rel_tolerance=1d-12;numerical%ponding_tolerance=1d-12
  numerical%require_physical_trial_receipt=.true.;numerical%physical_trial_receipt_tolerance_cm=1d-10
  evaluation%physical_trial_receipt=>provider
  call headcalc(worker=worker,evaluation_context=evaluation,numerical_config=numerical)
  print '(a,l1,a,l1,a,i0)','SHORTCUT_REFUSAL=',worker%control%request_dt_reduction,'|GLOBAL_RETRY=',fldecdt,'|CALLBACKS=',observations
  if (.not.worker%control%request_dt_reduction.or..not.fldecdt) error stop 'Required receipt bypassed by saturated shortcut'
  if(any(h/=-100d0).or.any(theta/=0.30d0).or.qbot/=-1d0) error stop 'Unobserved shortcut published candidate'
  print '(a)','ARCH_MOD04_REQUIRED_RECEIPT_SHORTCUT_REFUSES_BEFORE_PUBLICATION=PASS'
end program
