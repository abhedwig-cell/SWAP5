module original_trial_receipt
  ! Opt-in adapter for the existing original physical water owner. No core
  ! dependency on this module, no candidate-to-global publication by observer.
  use, intrinsic :: iso_fortran_env, only: real64
  use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
  use mod_soil_water_solver_contract, only: physical_trial_receipt_provider_t, physical_trial_receipt_t, &
       soil_water_physical_state_t, soil_water_top_boundary_result_t, SW_TOP_BOUNDARY_AVAILABLE, &
       SW_TOP_BOUNDARY_REGIME_HEAD
  use mod_b110_production_soil_water_task2, only: run_b110_production_task2
  use original_trial_receipt_kernel, only: candidate_nonmacro_water_residual, nonmacro_receipt_supported
  use hybrid_step_budget, only: projected_water_residual, linear_pond_top_jacobian
  use hybrid_day_window, only: budget_enabled, budget_total, budget_start, budget_step
  use MOD_grid, only: numnod, dz, disnod, layer
  use MOD_MvG, only: cofgen, iHWCKmodel, fl_use_tables, sw_use_elas
  use mod_b110_default_mvg_provider, only: b110_default_mvg_parameters_t, b110_default_mvg_provider_t, &
       initialize_b110_default_mvg_parameters, bind_b110_default_mvg_provider
  use MOD_swap_base, only: swmacro, swsnow
  use MOD_meteo, only: nraidt
  use MOD_irrigation, only: nird
  use MOD_snow, only: melt
  use variables, only: thetm1, pondm1, dt, swbotb, swkimpl, rsro, rsroexp, pondmx, t1900, fldecdt, runon
  implicit none
  private
  logical, parameter :: continuous_constitutive = .false.
  public :: run_original_task2_with_receipt

  type, extends(physical_trial_receipt_provider_t) :: original_receipt_provider_t
     real(real64), allocatable :: origin_water(:), layer_width(:)
     real(real64) :: origin_pond, step_days, rain, irrigation, runon_rate, snowmelt
     real(real64) :: accepted_total, top_distance, pond_threshold, runoff_resistance
     logical :: snow_active
   contains
     procedure :: evaluate => evaluate_original_receipt
  end type original_receipt_provider_t
contains
  subroutine run_original_task2_with_receipt()
    type(original_receipt_provider_t) :: provider
    type(physical_trial_receipt_t) :: accepted
    type(b110_default_mvg_parameters_t), target :: hydraulic_parameters
    type(b110_default_mvg_provider_t), target :: hydraulic_provider
    real(real64) :: target, published_total

    if (.not. budget_enabled) then
       call run_b110_production_task2()
       return
    end if
    if (.not. nonmacro_receipt_supported(swmacro,swbotb,swsnow)) &
         error stop 'Original typed receipt: unsupported physical receipt owner'
    ! Existing explicit linear-pond stopping policy only; never silently opt in
    ! an unrelated historical/implicit/nonlinear-runoff numerical model.
    if (swkimpl /= 0 .or. rsroexp /= 1.0_real64 .or. rsro < 1.0e-3_real64) &
         error stop 'Original typed receipt: existing fixed-K linear pond policy required'
    if (numnod <= 0) error stop 'Original typed receipt: no active grid'
    provider%origin_water = thetm1(1:numnod)
    provider%layer_width = dz(1:numnod)
    provider%origin_pond = pondm1
    provider%step_days = dt
    provider%rain = nraidt
    provider%irrigation = nird
    provider%runon_rate = runon
    provider%snowmelt = melt
    provider%snow_active = swsnow == 1
    provider%accepted_total = budget_total
    provider%top_distance = disnod(1)
    provider%pond_threshold = pondmx
    provider%runoff_resistance = rsro
    target = min(1.0e-10_real64*(t1900-budget_start+dt),1.0e-12_real64)
    if (continuous_constitutive) then
       if (fl_use_tables .or. sw_use_elas /= 0 .or. any(iHWCKmodel(layer(1:numnod)) /= 1)) &
            error stop 'Continuous original interface requires default analytic MvG without user elasticity'
       call initialize_b110_default_mvg_parameters(hydraulic_parameters,cofgen(:,1:numnod), &
            enable_ksatexm_extension=any(cofgen(10,1:numnod)>cofgen(3,1:numnod)))
       hydraulic_parameters%continuous_saturation_conductivity = .true.
       call bind_b110_default_mvg_provider(hydraulic_provider,hydraulic_parameters,dt)
       call run_b110_production_task2(receipt_provider=provider,receipt_tolerance_cm=target, &
            receipt_polish_iterations=1,require_top_linearization=.true.,accepted_physical_receipt=accepted, &
            constitutive_provider=hydraulic_provider,consistent_conductivity=.true.)
    else
    call run_b110_production_task2(receipt_provider=provider,receipt_tolerance_cm=target, &
         receipt_polish_iterations=1,require_top_linearization=.true.,accepted_physical_receipt=accepted)
    end if
    if (.not. fldecdt) then
       if (.not. accepted%available) error stop 'Original typed receipt: successful step omitted receipt'
       ! The original owner books the now-published successful legacy substep.
       ! This is not a callback write or a canonical complete-day publication.
       budget_step = projected_water_residual()
       published_total = provider%accepted_total + budget_step
       if (.not. ieee_is_finite(published_total)) error stop 'Original typed receipt: nonfinite final publication'
       if (abs(published_total) > target .or. &
           abs(published_total-accepted%integrated_residual_cm) > target) &
            error stop 'Original typed receipt: final physical publication differs'
    end if
  end subroutine run_original_task2_with_receipt

  subroutine evaluate_original_receipt(self,candidate,top,bottom_flux,step_days, &
       source_rate,sink_rate,root_sink_rate,receipt)
    class(original_receipt_provider_t), intent(in) :: self
    type(soil_water_physical_state_t), intent(in) :: candidate
    type(soil_water_top_boundary_result_t), intent(in) :: top
    real(real64), intent(in) :: bottom_flux,step_days
    real(real64), intent(in) :: source_rate(:),sink_rate(:),root_sink_rate(:)
    type(physical_trial_receipt_t), intent(out) :: receipt
    real(real64) :: conductance

    if (candidate%active_nodes /= size(self%origin_water)) return
    if (step_days /= self%step_days) return
    if (top%status /= SW_TOP_BOUNDARY_AVAILABLE .or. .not. top%carries_surface_mass_terms) return
    receipt%integrated_residual_cm = self%accepted_total + candidate_nonmacro_water_residual( &
         candidate%water_content,self%origin_water,self%layer_width,candidate%ponding_depth,self%origin_pond, &
         bottom_flux,top%ponded_water_evaporation,top%bare_soil_evaporation,top%runoff_depth, &
         step_days,self%rain,self%irrigation,self%runon_rate,sum(source_rate),sum(root_sink_rate), &
         sum(sink_rate),self%snowmelt,self%snow_active)
    receipt%available = ieee_is_finite(receipt%integrated_residual_cm)
    if (top%regime == SW_TOP_BOUNDARY_REGIME_HEAD) then
       if (.not. ieee_is_finite(top%surface_face_conductivity)) return
       if (.not. ieee_is_finite(self%top_distance)) return
       if (self%top_distance <= 0.0_real64) return
       conductance = top%surface_face_conductivity/self%top_distance
       receipt%d_top_flux_d_head_fixed_conductivity = conductance
       if (top%runoff_potential) receipt%d_top_flux_d_head_fixed_conductivity = &
            linear_pond_top_jacobian(conductance,step_days,candidate%ponding_depth, &
                 self%pond_threshold,self%runoff_resistance)
       receipt%top_flux_fixed_conductivity_derivative_available = &
            ieee_is_finite(receipt%d_top_flux_d_head_fixed_conductivity)
    end if
  end subroutine evaluate_original_receipt
end module original_trial_receipt
