program legacy_optional_probe
  ! Memory/ABI contract test: real production HeadCalc, explicit analytical
  ! legacy fixture. This is not an original-donor physical-equivalence claim.
  use mod_a23bu_worker_execution_context, only: a23bu_worker_context_t
  use mod_reference_richards_legacy_binding, only: headcalc
  use variables, only: swbotb, h, hm1, theta, thetm1, hbot, qtop, qbot, fldecdt
  implicit none
  type(a23bu_worker_context_t) :: worker
  swbotb = 5
  h = -100d0
  hm1 = h
  theta = 0.30d0
  thetm1 = theta
  hbot = -100d0
  qtop = -1d0
  qbot = -1d0
  ! In particular physical_config and evaluation_context are absent, rather
  ! than present objects containing inactive options.
  call headcalc(worker=worker)
  if (worker%diagnostics%headcalc_calls /= 1) error stop 'No real HeadCalc call'
  if (fldecdt .or. worker%control%request_dt_reduction) error stop 'Steady legacy fixture rejected'
  if (any(h /= -100d0) .or. any(theta /= 0.30d0)) error stop 'Changed steady legacy state'
  if (qtop /= -1d0 .or. qbot /= -1d0) error stop 'Changed prescribed throughflow'
  print '(a)', 'ARCH_MOD03_REAL_HEADCALC_ABSENT_TYPED_OPTIONALS=PASS'
end program legacy_optional_probe
