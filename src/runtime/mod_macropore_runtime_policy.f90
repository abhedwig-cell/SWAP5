module mod_macropore_runtime_policy
  use, intrinsic :: iso_fortran_env, only: real64
  implicit none
  private

  type, public :: macropore_runtime_policy_t
    ! Text-only stage observations. No accepted flux trace or state is disabled.
    logical :: emit_stage_diagnostics=.true.
    logical :: perched_jacobian_enabled=.false.
    logical :: anchored_cauchy_step_ceiling=.false.
    ! Opt-in first proposal at an immutable Rutter source-window start.
    logical :: source_window_step_proposal=.false.
    logical :: enabled=.false.
    logical :: inner_richards_exchange_enabled=.false.
    logical :: source_reduction_retry_enabled=.false.
    integer :: max_correctors=40
    real(real64) :: exchange_relative_tolerance=1.0e-8_real64
    real(real64) :: exchange_floor=1.0e-12_real64
    real(real64) :: damping_previous_weight=0.5_real64
    real(real64) :: solver_mass_tolerance_cm=1.0e-10_real64
    real(real64) :: internal_exchange_tolerance_cm=1.0e-10_real64
  contains
    procedure,public::valid=>runtime_policy_valid
  end type macropore_runtime_policy_t

contains

  pure logical function runtime_policy_valid(self) result(ok)
    class(macropore_runtime_policy_t),intent(in)::self
    ok=self%max_correctors>0 .and. self%exchange_relative_tolerance>0.0_real64 .and. &
       self%exchange_floor>0.0_real64 .and. self%damping_previous_weight>=0.0_real64 .and. &
       self%damping_previous_weight<1.0_real64 .and. self%solver_mass_tolerance_cm>0.0_real64 .and. &
       self%internal_exchange_tolerance_cm>0.0_real64
  end function runtime_policy_valid

end module mod_macropore_runtime_policy
