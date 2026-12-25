program test_macropore_core_profile_independent
  use, intrinsic :: iso_fortran_env, only: real64
  use mod_macropore_runtime_policy, only: macropore_runtime_policy_t
  use mod_fmr_macropore_core_profile, only: configure_fmr_macropore_core_iteration, &
       configure_fmr_macropore_core_residual_budget
  implicit none
  type(macropore_runtime_policy_t) :: p
  logical :: ok
  real(real64) :: compartment,total

  call configure_fmr_macropore_core_iteration(p,ok)
  if (.not.ok.or..not.p%enabled.or..not.p%inner_richards_exchange_enabled.or. &
       .not.p%perched_jacobian_enabled.or.p%emit_stage_diagnostics.or..not.p%valid()) &
       error stop 'real core profile iteration selection failed'
  p=macropore_runtime_policy_t()
  p%source_reduction_retry_enabled=.true.
  call configure_fmr_macropore_core_iteration(p,ok)
  if (ok.or.p%enabled.or.p%inner_richards_exchange_enabled.or.p%perched_jacobian_enabled.or. &
       .not.p%emit_stage_diagnostics.or..not.p%source_reduction_retry_enabled) &
       error stop 'refused core profile mutated policy'
  compartment=1.0e-10_real64
  total=1.0e-13_real64
  call configure_fmr_macropore_core_residual_budget(compartment,total,ok)
  if (.not.ok.or.compartment/=1.0e-12_real64.or.total/=1.0e-13_real64) &
       error stop 'core profile residual budget failed'
  compartment=-1.0_real64
  total=1.0e-10_real64
  call configure_fmr_macropore_core_residual_budget(compartment,total,ok)
  if (ok.or.compartment/=-1.0_real64.or.total/=1.0e-10_real64) &
       error stop 'invalid budget changed'
  print '(a)', 'MACROPORE_CORE_PROFILE_INDEPENDENT_EXECUTOR_FREE_LINK_PASS'
end program test_macropore_core_profile_independent
