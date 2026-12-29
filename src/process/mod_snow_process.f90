module mod_snow_process
  use iso_fortran_env, only: real64, int64, real128
  use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
  implicit none
  private

  integer, parameter, public :: SNOW_OK = 0
  integer, parameter, public :: SNOW_INVALID_INTERVAL = 1
  integer, parameter, public :: SNOW_UNADMITTED_DURATION = 2

  type, public :: snow_parameters_t
    integer :: suppress_sublimation = 0
    real(real64) :: melt_coefficient = 0.0_real64
  end type snow_parameters_t

  type, public :: snow_state_t
    real(real64) :: snow_water_storage = 0.0_real64
    real(real64) :: liquid_water_storage = 0.0_real64
  end type snow_state_t

  type, public :: snow_forcing_t
    real(real64) :: snowfall_input = 0.0_real64
    real(real64) :: rain_on_snow_input = 0.0_real64
    real(real64) :: soil_surface_temperature = 0.0_real64
    real(real64) :: mean_air_temperature = 0.0_real64
    real(real64) :: potential_soil_evaporation = 0.0_real64
    real(real64) :: reduced_soil_evaporation = 0.0_real64
    real(real64) :: ponding_evaporation = 0.0_real64
  end type snow_forcing_t

  type, public :: snow_flux_result_t
    real(real64) :: melt = 0.0_real64
    real(real64) :: sublimation = 0.0_real64
    real(real64) :: potential_soil_evaporation = 0.0_real64
    real(real64) :: reduced_soil_evaporation = 0.0_real64
    real(real64) :: ponding_evaporation = 0.0_real64
  end type snow_flux_result_t

  ! Component-local mass terms only. F-KT remains authoritative for the
  ! complete interval balance and decides whether all component contributions
  ! required by the composed physical model are present.
  type, public :: snow_mass_contribution_t
    logical :: available = .false.
    real(real64) :: storage_start = 0.0_real64
    real(real64) :: storage_end = 0.0_real64
    real(real64) :: storage_change = 0.0_real64
    real(real64) :: snowfall_external_in = 0.0_real64
    real(real64) :: rain_external_in = 0.0_real64
    real(real64) :: sublimation_external_out = 0.0_real64
    real(real64) :: melt_internal_transfer = 0.0_real64
    real(real64) :: unrounded_residual = 0.0_real64
  end type snow_mass_contribution_t

  type, public :: snow_diagnostics_t
    type(snow_mass_contribution_t) :: mass
    logical :: snow_deficit_clamped = .false.
    integer :: status = SNOW_OK
  end type snow_diagnostics_t


  ! Read-only source-bound phase observations; existing public layouts stay literal.
  integer, parameter, public :: SNOW_PHASE18_OK=0, SNOW_PHASE18_DOMAIN=1801
  integer, parameter, public :: SNOW_PHASE18_DURATION=1802, SNOW_PHASE18_CLIPPED=1803
  integer, parameter, public :: SNOW_PHASE18_MASS=1804
  type, public :: snow_phase_observation18_t
    logical :: available=.false., deficit_clipped=.false., warm_soil_bypass=.false.
    integer :: status=SNOW_PHASE18_DOMAIN
    real(real64) :: total0_cm=0d0, total1_cm=0d0, liquid0_cm=0d0, liquid1_cm=0d0
    real(real64) :: ice0_cm=0d0, ice1_cm=0d0
    real(real64) :: ice_melt_cm=0d0, liquid_drainage_cm=0d0, liquid_export_cm=0d0
    real(real64) :: sublimation_cm=0d0, snowfall_cm=0d0, rain_cm=0d0
    real(real64) :: degree_day_potential_melt_cm=0d0, rain_potential_melt_cm=0d0
    real(real64) :: original_isothermal_temperature_c=0d0
    real(real128) :: ice_mass_residual_cm=0.0_real128, liquid_mass_residual_cm=0.0_real128
  end type snow_phase_observation18_t

  public :: evaluate_snow_reference_call, evaluate_snow_phase_reference_call

contains

  pure subroutine evaluate_snow_reference_call(parameters, committed_state, forcing, t0, t1, &
                                                candidate_state, fluxes, diagnostics)
    type(snow_parameters_t), intent(in) :: parameters
    type(snow_state_t), intent(in) :: committed_state
    type(snow_forcing_t), intent(in) :: forcing
    real(real64), intent(in) :: t0,t1
    type(snow_state_t), intent(out) :: candidate_state
    type(snow_flux_result_t), intent(out) :: fluxes
    type(snow_diagnostics_t), intent(out) :: diagnostics
    type(snow_phase_observation18_t) :: ignored_phase
    call evaluate_snow_core18(parameters,committed_state,forcing,t0,t1,candidate_state,fluxes,diagnostics,ignored_phase,.false.)
  end subroutine evaluate_snow_reference_call

  pure subroutine evaluate_snow_phase_reference_call(parameters, committed_state, forcing, t0, t1, &
                                                     candidate_state, fluxes, diagnostics, phase)
    type(snow_parameters_t), intent(in) :: parameters
    type(snow_state_t), intent(in) :: committed_state
    type(snow_forcing_t), intent(in) :: forcing
    real(real64), intent(in) :: t0,t1
    type(snow_state_t), intent(out) :: candidate_state
    type(snow_flux_result_t), intent(out) :: fluxes
    type(snow_diagnostics_t), intent(out) :: diagnostics
    type(snow_phase_observation18_t), intent(out) :: phase
    call evaluate_snow_core18(parameters,committed_state,forcing,t0,t1,candidate_state,fluxes,diagnostics,phase,.true.)
  end subroutine evaluate_snow_phase_reference_call

  pure subroutine evaluate_snow_core18(parameters, committed_state, forcing, t0, t1, &
                                                candidate_state, fluxes, diagnostics, phase, capture_phase)
    type(snow_parameters_t), intent(in) :: parameters
    type(snow_state_t), intent(in) :: committed_state
    type(snow_forcing_t), intent(in) :: forcing
    real(real64), intent(in) :: t0, t1
    type(snow_state_t), intent(out) :: candidate_state
    type(snow_flux_result_t), intent(out) :: fluxes
    type(snow_diagnostics_t), intent(out) :: diagnostics
    real(real64) :: smelt, smeltr, snow_deficit, snow_loss
    type(snow_phase_observation18_t), intent(out) :: phase
    logical, intent(in) :: capture_phase
    real(real64) :: maximum_liquid_storage, liquid_drainage
    real(real64), parameter :: water_heat_capacity = 4180.0_real64
    real(real64), parameter :: latent_heat_melting = 333580.0_real64
    real(real64), parameter :: snow_temperature = 0.0_real64

    candidate_state = committed_state
    fluxes = snow_flux_result_t()
    diagnostics = snow_diagnostics_t()
    phase = snow_phase_observation18_t()
    fluxes%potential_soil_evaporation = forcing%potential_soil_evaporation
    fluxes%reduced_soil_evaporation = forcing%reduced_soil_evaporation
    fluxes%ponding_evaporation = forcing%ponding_evaporation

    if (t1 <= t0) then
      diagnostics%status = SNOW_INVALID_INTERVAL
      phase%status=SNOW_PHASE18_DURATION
      return
    end if

    ! B1.10 calls Snow(2) once per legacy day and contains no dt factor.
    ! The interface carries generic time, but durations other than one
    ! characterized legacy day remain outside F-PM02 admission.
    if (transfer(t1 - t0, 0_int64) /= transfer(1.0_real64, 0_int64)) then
      diagnostics%status = SNOW_UNADMITTED_DURATION
      phase%status=SNOW_PHASE18_DURATION
      return
    end if

    fluxes%sublimation = 0.0_real64
    if (parameters%suppress_sublimation == 0) then
      if (candidate_state%snow_water_storage > 0.0_real64) then
        fluxes%sublimation = fluxes%potential_soil_evaporation
        fluxes%ponding_evaporation = 0.0_real64
        fluxes%reduced_soil_evaporation = 0.0_real64
        fluxes%potential_soil_evaporation = 0.0_real64
      end if
    end if

    if (forcing%soil_surface_temperature > 0.5_real64 .and. &
        candidate_state%snow_water_storage < 1.0e-6_real64 .and. forcing%snowfall_input > 0.0_real64) then
      candidate_state%snow_water_storage = 0.0_real64
      fluxes%melt = forcing%snowfall_input
      phase%warm_soil_bypass=.true.
      phase%ice_melt_cm=fluxes%melt
      fluxes%sublimation = 0.0_real64
    else
      smelt = parameters%melt_coefficient * (forcing%mean_air_temperature - snow_temperature)
      if (forcing%rain_on_snow_input > 0.0_real64) then
        smeltr = forcing%rain_on_snow_input * water_heat_capacity * &
          (forcing%mean_air_temperature - snow_temperature) / latent_heat_melting
      else
        smeltr = 0.0_real64
      end if

      fluxes%melt = max(0.0_real64, smelt + smeltr)
      phase%ice_melt_cm=fluxes%melt
      phase%degree_day_potential_melt_cm=smelt
      phase%rain_potential_melt_cm=smeltr
      candidate_state%snow_water_storage = candidate_state%snow_water_storage + &
        forcing%snowfall_input - fluxes%sublimation - fluxes%melt - candidate_state%liquid_water_storage
      candidate_state%liquid_water_storage = candidate_state%liquid_water_storage + forcing%rain_on_snow_input
      maximum_liquid_storage = 0.07_real64 * (candidate_state%liquid_water_storage + &
        candidate_state%snow_water_storage)
      liquid_drainage = max(0.0_real64, candidate_state%liquid_water_storage - maximum_liquid_storage)
      candidate_state%liquid_water_storage = candidate_state%liquid_water_storage - liquid_drainage
      candidate_state%snow_water_storage = candidate_state%snow_water_storage + candidate_state%liquid_water_storage
      fluxes%melt = fluxes%melt + liquid_drainage
      phase%liquid_drainage_cm=liquid_drainage

      if (candidate_state%snow_water_storage < 0.0_real64) then
        snow_deficit = -candidate_state%snow_water_storage
        snow_loss = fluxes%melt + fluxes%sublimation
        fluxes%melt = (1.0_real64 - snow_deficit / snow_loss) * fluxes%melt
        fluxes%sublimation = (1.0_real64 - snow_deficit / snow_loss) * fluxes%sublimation
        candidate_state%snow_water_storage = 0.0_real64
        candidate_state%liquid_water_storage = 0.0_real64
        diagnostics%snow_deficit_clamped = .true.
      end if
    end if

    diagnostics%mass%available = .true.
    diagnostics%mass%storage_start = committed_state%snow_water_storage
    diagnostics%mass%storage_end = candidate_state%snow_water_storage
    diagnostics%mass%storage_change = candidate_state%snow_water_storage - committed_state%snow_water_storage
    diagnostics%mass%snowfall_external_in = forcing%snowfall_input
    diagnostics%mass%rain_external_in = forcing%rain_on_snow_input
    diagnostics%mass%sublimation_external_out = fluxes%sublimation
    diagnostics%mass%melt_internal_transfer = fluxes%melt
    ! Preserve the exact arithmetic grouping used by the source-bound F-PM01
    ! characterization. No scientific tolerance or rounding is introduced.
    diagnostics%mass%unrounded_residual = diagnostics%mass%storage_change - &
      (forcing%snowfall_input + forcing%rain_on_snow_input - fluxes%sublimation - fluxes%melt)
    if(capture_phase)call observe_snow_phase18(parameters,committed_state,forcing,candidate_state,fluxes,diagnostics,phase)
  end subroutine evaluate_snow_core18

  pure subroutine observe_snow_phase18(parameters,prior,forcing,candidate,fluxes,diagnostics,phase)
    type(snow_parameters_t),intent(in)::parameters
    type(snow_state_t),intent(in)::prior,candidate
    type(snow_forcing_t),intent(in)::forcing
    type(snow_flux_result_t),intent(in)::fluxes
    type(snow_diagnostics_t),intent(in)::diagnostics
    type(snow_phase_observation18_t),intent(inout)::phase
    phase%deficit_clipped=diagnostics%snow_deficit_clamped
    phase%total0_cm=prior%snow_water_storage;phase%total1_cm=candidate%snow_water_storage
    phase%liquid0_cm=prior%liquid_water_storage;phase%liquid1_cm=candidate%liquid_water_storage
    phase%ice0_cm=prior%snow_water_storage-prior%liquid_water_storage
    phase%ice1_cm=candidate%snow_water_storage-candidate%liquid_water_storage
    phase%snowfall_cm=forcing%snowfall_input;phase%rain_cm=forcing%rain_on_snow_input
    phase%sublimation_cm=fluxes%sublimation;phase%liquid_export_cm=fluxes%melt
    if(diagnostics%status/=SNOW_OK)then
      phase%status=SNOW_PHASE18_DURATION;return
    endif
    if(.not.all(ieee_is_finite([parameters%melt_coefficient,forcing%soil_surface_temperature, &
      forcing%mean_air_temperature,forcing%potential_soil_evaporation,forcing%reduced_soil_evaporation, &
      forcing%ponding_evaporation,phase%total0_cm,phase%total1_cm,phase%liquid0_cm,phase%liquid1_cm, &
      phase%ice0_cm,phase%ice1_cm,phase%ice_melt_cm,phase%liquid_drainage_cm,phase%liquid_export_cm, &
      phase%sublimation_cm,phase%snowfall_cm,phase%rain_cm])))return
    if(parameters%suppress_sublimation/=0.and.parameters%suppress_sublimation/=1)return
    if(parameters%melt_coefficient<0d0.or.forcing%potential_soil_evaporation<0d0)return
    if(phase%deficit_clipped)then
      phase%status=SNOW_PHASE18_CLIPPED;return
    endif
    if(min(phase%total0_cm,phase%total1_cm,phase%liquid0_cm,phase%liquid1_cm, &
      phase%ice0_cm,phase%ice1_cm,phase%ice_melt_cm,phase%liquid_drainage_cm,phase%liquid_export_cm, &
      phase%sublimation_cm,phase%snowfall_cm,phase%rain_cm)<0d0)return
    phase%ice_mass_residual_cm=real(phase%ice1_cm,real128)-real(phase%ice0_cm,real128) &
      -real(phase%snowfall_cm,real128)+real(phase%sublimation_cm,real128)+real(phase%ice_melt_cm,real128)
    phase%liquid_mass_residual_cm=real(phase%liquid1_cm,real128)-real(phase%liquid0_cm,real128) &
      -real(phase%rain_cm,real128)-real(phase%ice_melt_cm,real128)+real(phase%liquid_export_cm,real128)
    ! Explicit water-equivalent representational guard; the SI caloric ledger
    ! remains final mass/energy authority after the declared depth/mass binding.
    if(max(abs(phase%ice_mass_residual_cm),abs(phase%liquid_mass_residual_cm))>1.e-13_real128)then
      phase%status=SNOW_PHASE18_MASS;return
    endif
    phase%available=.true.;phase%status=SNOW_PHASE18_OK
  end subroutine observe_snow_phase18

end module mod_snow_process
