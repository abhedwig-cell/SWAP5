program test_macropore_runtime_policy_independent
  use, intrinsic :: iso_fortran_env, only: real64
  use mod_macropore_runtime_policy, only: macropore_runtime_policy_t
  implicit none
  type(macropore_runtime_policy_t) :: p, independent

  if (.not.p%valid()) error stop 'default policy invalid'
  if (p%enabled) error stop 'default macropores must stay inactive'
  independent=p
  p%enabled=.true.
  if (.not.p%valid().or.independent%enabled) error stop 'configuration copy not independent'
  p%max_correctors=0
  if (p%valid()) error stop 'zero correctors accepted'
  p=independent
  p%exchange_relative_tolerance=0.0_real64
  if (p%valid()) error stop 'zero exchange tolerance accepted'
  p=independent
  p%exchange_floor=0.0_real64
  if (p%valid()) error stop 'zero exchange floor accepted'
  p=independent
  p%damping_previous_weight=-0.1_real64
  if (p%valid()) error stop 'negative damping accepted'
  p=independent
  p%damping_previous_weight=1.0_real64
  if (p%valid()) error stop 'unit damping accepted'
  p=independent
  p%damping_previous_weight=0.0_real64
  if (.not.p%valid()) error stop 'zero damping rejected'
  p=independent
  p%solver_mass_tolerance_cm=0.0_real64
  if (p%valid()) error stop 'zero mass tolerance accepted'
  p=independent
  p%internal_exchange_tolerance_cm=0.0_real64
  if (p%valid()) error stop 'zero internal exchange tolerance accepted'
  if (.not.independent%valid().or.independent%enabled) error stop 'independent policy modified'
  print '(a)', 'MACROPORE_RUNTIME_POLICY_INDEPENDENT_COMPILE_LINK_AND_VALIDATION_PASS'
end program test_macropore_runtime_policy_independent
