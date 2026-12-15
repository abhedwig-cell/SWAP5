module arch_receipt_top_fixture
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_value,ieee_quiet_nan
  use mod_soil_water_solver_contract,only:physical_trial_receipt_provider_t,physical_trial_receipt_t, &
       soil_water_physical_state_t,soil_water_top_boundary_result_t,SW_TOP_BOUNDARY_REGIME_HEAD
  use MOD_grid,only:dz,disnod
  implicit none
  integer::observations=0
  type,extends(physical_trial_receipt_provider_t)::top_receipt_t
     integer::mode=1
  contains
     procedure::evaluate=>observe
  end type
contains
  subroutine observe(self,candidate,top,bottom_flux,step_days,source_rate,sink_rate,root_sink_rate,receipt)
    class(top_receipt_t),intent(in)::self
    type(soil_water_physical_state_t),intent(in)::candidate
    type(soil_water_top_boundary_result_t),intent(in)::top
    real(real64),intent(in)::bottom_flux,step_days,source_rate(:),sink_rate(:),root_sink_rate(:)
    type(physical_trial_receipt_t),intent(out)::receipt
    observations=observations+1
    if(top%regime/=SW_TOP_BOUNDARY_REGIME_HEAD)error stop 'Legacy head-top fixture not reached'
    receipt%available=.true.
    receipt%integrated_residual_cm=sum((candidate%water_content-0.30_real64)*dz) &
       -step_days*(bottom_flux-top%actual_top_flux+sum(source_rate)-sum(sink_rate)-sum(root_sink_rate))
    if(self%mode==3)print '(a,6es24.16)','VALID_TOP_OBSERVATION=',receipt%integrated_residual_cm, &
        candidate%pressure_head(1),candidate%pressure_head(size(candidate%pressure_head)), &
        bottom_flux,top%actual_top_flux,top%surface_face_conductivity
    if(self%mode==1)return
    receipt%top_flux_fixed_conductivity_derivative_available=.true.
    receipt%d_top_flux_d_head_fixed_conductivity=top%surface_face_conductivity/disnod(1)
    if(self%mode==2)receipt%d_top_flux_d_head_fixed_conductivity=ieee_value(0.0_real64,ieee_quiet_nan)
  end subroutine
end module

program receipt_top_tangent_probe
  use arch_receipt_top_fixture
  use mod_soil_water_solver_contract,only:hydraulic_evaluation_context_t,soil_water_numerical_config_t
  use mod_reference_richards_legacy_binding,only:headcalc
  use mod_reference_richards_workspace,only:reference_richards_workspace_t, &
       poison_reference_workspace,release_reference_workspace
  use mod_a23bu_worker_execution_context,only:a23bu_worker_context_t,a23bu_reset_attempt_control
  use variables,only:swbotb,h,hm1,theta,thetm1,hbot,qtop,qbot,fldecdt
  use MOD_meteo,only:nraidt
  implicit none
  type(top_receipt_t),target::provider
  type(hydraulic_evaluation_context_t)::evaluation
  type(soil_water_numerical_config_t)::numerical
  type(reference_richards_workspace_t)::workspace
  type(a23bu_worker_context_t)::worker
  integer::mode,before
  numerical%max_iterations=8;numerical%max_backtracking=4
  numerical%conductivity_implicit_mode=0;numerical%conductivity_mean_method=1
  numerical%min_step_duration=1d-6
  numerical%compartment_balance_tolerance=1d-12;numerical%total_balance_tolerance=1d-12
  numerical%head_abs_tolerance=1d-12;numerical%head_rel_tolerance=1d-12;numerical%ponding_tolerance=1d-12
  numerical%require_physical_trial_receipt=.true.;numerical%physical_trial_receipt_tolerance_cm=1d-10
  numerical%require_physical_top_linearization=.true.
  evaluation%physical_trial_receipt=>provider
  do mode=1,3
     ! Unit downward throughflow needs matching external rain to conserve the
     ! legacy pond. The earlier finite control omitted it and correctly failed
     ! that independent existing gate, even though its soil receipt was zero.
     swbotb=5;h=0d0;hm1=h;theta=0.30d0;thetm1=theta;hbot=0d0;nraidt=1d0
     qtop=-1d0;qbot=-1d0;fldecdt=.false.
     provider%mode=mode;before=observations
     ! Raw HeadCalc's caller owns this existing attempt-control boundary.
     ! The public typed solve already performs it; do the same in this driver.
     call a23bu_reset_attempt_control(worker)
     worker%diagnostics%linear_solves=0
     call headcalc(worker=worker,fsi_workspace=workspace,evaluation_context=evaluation,numerical_config=numerical)
     print '(a,i0,a,l1,a,l1,a,i0)','TOP_ATTEMPT=',mode,'|GLOBAL_RETRY=',fldecdt, &
        '|WORKER_RETRY=',worker%control%request_dt_reduction,'|LINEAR_SOLVES=',worker%diagnostics%linear_solves
     if(observations<=before)error stop 'No actual legacy head observation'
     if(mode<3)then
        if(.not.fldecdt.or..not.worker%control%request_dt_reduction)error stop 'Missing/nonfinite required tangent admitted'
        if(worker%diagnostics%linear_solves/=0)error stop 'Bad required tangent reached linear solve'
        if(workspace%converged_physical_trial_receipt%available)error stop 'Bad tangent exported successful receipt'
     else
        if(fldecdt.or.worker%control%request_dt_reduction)error stop 'Independent valid legacy head control rejected'
        if(worker%diagnostics%linear_solves<1)error stop 'Valid tangent bypassed real solve'
        if(.not.workspace%converged_physical_trial_receipt%available)error stop 'Successful receipt absent'
        if(abs(workspace%converged_physical_trial_receipt%integrated_residual_cm)>1d-10)error stop 'Steady physical ledger'
     endif
     if(any(h/=0d0).or.any(theta/=0.30d0).or.qbot/=-1d0)error stop 'Steady accepted physical origin mutated'
     print '(a,i0,a,i0)','TOP_MODE=',mode,'|LINEAR_SOLVES=',worker%diagnostics%linear_solves
  enddo
  call poison_reference_workspace(workspace)
  if(.not.workspace%converged_physical_trial_receipt%top_flux_fixed_conductivity_derivative_available)error stop 'Poison did not cover tangent'
  call release_reference_workspace(workspace)
  if(workspace%converged_physical_trial_receipt%available.or.workspace%converged_physical_trial_receipt%top_flux_fixed_conductivity_derivative_available)error stop 'Released diagnostic remained available'
  print '(a)','ARCH_MOD04_REQUIRED_TOP_TANGENT_REFUSAL_BEFORE_LINEAR_SOLVE_AND_LIFECYCLE=PASS'
end program
