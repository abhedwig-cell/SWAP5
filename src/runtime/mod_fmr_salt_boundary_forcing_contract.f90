module mod_fmr_salt_boundary_forcing_contract
  use, intrinsic :: iso_fortran_env, only: real64, int64
  use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
  implicit none
  private
  public :: fmr_c_drain_salt_covers_interval
  public :: fmr_c_drain_salt_matches_trial
  public :: fmr_soil_salt_boundary_matches_trial

  integer, parameter, public :: FMR_C_DRAIN_UNIT_MG_CM3 = 1
  type, public :: fmr_c_drain_salt_forcing_t
    logical :: available = .false.
    real(real64) :: concentration_mg_cm3 = 0.0_real64
    real(real64) :: valid_t0 = 0.0_real64, valid_t1 = 0.0_real64
    integer(int64) :: source_id = 0_int64, revision = -1_int64
    integer :: unit_id = 0
  end type fmr_c_drain_salt_forcing_t

  ! Resolved dissolved concentrations at the soil interfaces. The boundary
  ! owner handles surface-pool mixing and schedules these values over a trial.
  type, public :: fmr_soil_salt_boundary_forcing_t
    logical :: available = .false.
    logical :: matrix_top_outflow_carries_solute = .false.
    real(real64) :: matrix_top_mg_cm3 = 0.0_real64, matrix_bottom_mg_cm3 = 0.0_real64
    real(real64), allocatable :: macropore_top_mg_cm3(:), macropore_bottom_mg_cm3(:)
    real(real64) :: valid_t0 = 0.0_real64, valid_t1 = 0.0_real64
    integer(int64) :: source_id = 0_int64, revision = -1_int64
    integer :: unit_id = 0
  end type fmr_soil_salt_boundary_forcing_t
contains

  pure logical function fmr_c_drain_salt_covers_interval(forcing, t0, t1) result(valid)
    type(fmr_c_drain_salt_forcing_t), intent(in) :: forcing
    real(real64), intent(in) :: t0, t1
    valid = .false.
    if (.not. forcing%available) return
    if (forcing%unit_id /= FMR_C_DRAIN_UNIT_MG_CM3) return
    if (forcing%source_id <= 0_int64 .or. forcing%revision < 0_int64) return
    if (.not. ieee_is_finite(forcing%concentration_mg_cm3) .or. forcing%concentration_mg_cm3 < 0.0_real64) return
    if (.not. ieee_is_finite(forcing%valid_t0) .or. .not. ieee_is_finite(forcing%valid_t1)) return
    if (.not. ieee_is_finite(t0) .or. .not. ieee_is_finite(t1) .or. t1 <= t0) return
    valid = forcing%valid_t0 <= t0 .and. forcing%valid_t1 >= t1 .and. forcing%valid_t1 > forcing%valid_t0
  end function fmr_c_drain_salt_covers_interval

  pure logical function fmr_c_drain_salt_matches_trial(forcing, forcing_handle, t0, t1) result(valid)
    type(fmr_c_drain_salt_forcing_t), intent(in) :: forcing
    integer(int64), intent(in) :: forcing_handle
    real(real64), intent(in) :: t0, t1
    valid = .false.
    if (forcing_handle <= 0_int64 .or. forcing%source_id /= forcing_handle) return
    valid = fmr_c_drain_salt_covers_interval(forcing, t0, t1)
  end function fmr_c_drain_salt_matches_trial

  pure logical function fmr_soil_salt_boundary_matches_trial(forcing, forcing_handle, t0, t1, active_domains) result(valid)
    type(fmr_soil_salt_boundary_forcing_t), intent(in) :: forcing
    integer(int64), intent(in) :: forcing_handle
    real(real64), intent(in) :: t0, t1
    integer, intent(in), optional :: active_domains
    integer :: nd

    valid = .false.
    if (.not. forcing%available .or. forcing%unit_id /= FMR_C_DRAIN_UNIT_MG_CM3) return
    if (forcing_handle <= 0_int64 .or. forcing%source_id /= forcing_handle .or. forcing%revision < 0_int64) return
    if (.not. all(ieee_is_finite([forcing%matrix_top_mg_cm3, forcing%matrix_bottom_mg_cm3, &
         forcing%valid_t0, forcing%valid_t1, t0, t1]))) return
    if (min(forcing%matrix_top_mg_cm3, forcing%matrix_bottom_mg_cm3) < 0.0_real64) return
    if (t1 <= t0 .or. forcing%valid_t1 <= forcing%valid_t0 .or. forcing%valid_t0 > t0 .or. forcing%valid_t1 < t1) return
    if (present(active_domains)) then
      nd = active_domains
      if (nd <= 0 .or. .not. allocated(forcing%macropore_top_mg_cm3) .or. &
          .not. allocated(forcing%macropore_bottom_mg_cm3)) return
      if (size(forcing%macropore_top_mg_cm3) /= nd .or. size(forcing%macropore_bottom_mg_cm3) /= nd) return
      if (any(.not. ieee_is_finite(forcing%macropore_top_mg_cm3)) .or. &
          any(.not. ieee_is_finite(forcing%macropore_bottom_mg_cm3))) return
      if (any(forcing%macropore_top_mg_cm3 < 0.0_real64) .or. &
          any(forcing%macropore_bottom_mg_cm3 < 0.0_real64)) return
    else
      if (allocated(forcing%macropore_top_mg_cm3) .or. allocated(forcing%macropore_bottom_mg_cm3)) return
    end if
    valid = .true.
  end function fmr_soil_salt_boundary_matches_trial

end module mod_fmr_salt_boundary_forcing_contract
