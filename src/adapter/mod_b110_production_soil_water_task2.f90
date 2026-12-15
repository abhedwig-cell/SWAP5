module mod_b110_production_soil_water_task2
  use, intrinsic :: ieee_arithmetic, only: ieee_is_finite, ieee_quiet_nan, ieee_value
  use, intrinsic :: iso_fortran_env, only: int64, real64
  use mod_a23bu_worker_execution_context, only: a23bu_worker_context_t, a23bu_reset_soil_water_trial_result, &
       a23bu_discard_unaccepted_trajectory_step, a23bu_reset_attempt_control
  use mod_soil_water_solver_contract, only: soil_water_parameter_set_t, soil_water_solve_request_t, &
       soil_water_solve_result_t, soil_water_top_boundary_result_t, soil_water_solver_t, &
       soil_water_solver_workspace_base_t, SW_SOLVE_CONVERGED, SW_SOLVE_RETRY_ADVISED, SW_SOLVE_FAILED, &
       SW_TOP_BOUNDARY_AVAILABLE, SW_TOP_BOUNDARY_REGIME_FLUX, SW_TOP_BOUNDARY_REGIME_HEAD, &
       physical_trial_receipt_provider_t, physical_trial_receipt_policy_valid, physical_trial_receipt_t, soil_water_constitutive_provider_t
  use mod_reference_richards_workspace, only: reference_richards_workspace_t
  use mod_soil_water_accepted_step_direction_contract, only: &
       soil_water_accepted_step_direction_request_t, soil_water_accepted_step_direction_result_t, &
       SW_STEP_DIRECTION_UNAVAILABLE
  use mod_accepted_trajectory_directional_sensitivity, only: trajectory_step_token_t, &
       build_trajectory_step_request, stage_trajectory_step_result
  use mod_reference_richards_accepted_step_directional_service, only: solve_with_accepted_step_direction
  use mod_reference_richards_state_binding, only: FSI_TOP_MODE_DYNAMIC_PROVIDER
  use mod_reference_richards_legacy_binding, only: reference_richards_legacy_solver_t, &
       reference_richards_legacy_workspace_t, headcalc
  use mod_b110_default_mvg_provider, only: b110_default_mvg_parameters_t, b110_default_mvg_provider_t, &
       initialize_b110_default_mvg_parameters, bind_b110_default_mvg_provider, &
       evaluate_b110_default_mvg_conductivity
  use mod_b110_source_sink_provider, only: b110_source_sink_provider_t, bind_b110_source_sink_provider
  use mod_b110_root_sink_provider, only: b110_root_sink_provider_t, bind_b110_root_sink_provider
  use mod_b110_dynamic_top_boundary_solver_adapter, only: b110_dynamic_top_boundary_solver_provider_t, &
       bind_b110_dynamic_top_boundary_solver_provider
  use mod_fmr_legacy_bottom_boundary_application_binding, only: fmr_legacy_bottom_boundary_binding_t, &
       fmr_resolve_legacy_bottom_boundary, FMR_LEGACY_BOTTOM_BINDING_OK
  use MOD_swap_base, only: swmacro, swdra, swpondmx, swfrost, swrunon, swsolve
  use MOD_grid, only: numnod, z, dz, disnod
  use MOD_MvG, only: cofgen, swsophy
  use MOD_meteo, only: nraidt, epond, peva, empreva
  use MOD_irrigation, only: nird, qssdi
  use MOD_snow, only: melt
  use MOD_frost, only: rfcp
  use MOD_drain, only: qdra, nrlevs
  use MOD_top, only: q0, flrunoff, ftoph, hsurf
  use variables, only: h, theta, pond, pondm1, gwl, qtop, qbot, hbot, runon, epd, reva, runots, qrot, &
       dt, swbotb, swkimpl, swkmean, dtmin, maxit, maxbacktr, CritDevBalCp, CritDevBalTot, &
       critdevh2cp, critdevh1cp, critdevponddt, fldtmin, fldecdt, pondmx, rsro, rsroexp, swredu, &
       k, kmean, numbit, itnumb
  implicit none
  private

  ! F-SI35 keeps legacy B1.10 behavior available without leaving a second
  ! production entry point in MOD_SoilWater. The compatibility implementation
  ! is deliberately behind the same abstract soil_water_solver_t boundary.
  ! It is not promoted to the qualified explicit Full Richards production
  ! profile merely by existing; the F-SI33 profile remains authoritative.
  type, extends(soil_water_solver_workspace_base_t) :: b110_legacy_compat_workspace_t
    type(a23bu_worker_context_t), pointer :: worker => null()
    type(reference_richards_workspace_t) :: receipt_workspace
  end type b110_legacy_compat_workspace_t

  type, extends(soil_water_solver_t) :: b110_legacy_compat_solver_t
    integer :: reserved = 0
  contains
    procedure :: solve => b110_legacy_compat_solve
  end type b110_legacy_compat_solver_t

  type(a23bu_worker_context_t), target, save :: standalone_worker

  public :: try_b110_production_task2
  public :: run_b110_production_task2
  public :: m1_b111_legacy_application_profile_active

contains

  subroutine run_b110_production_task2(worker, receipt_provider, receipt_tolerance_cm, receipt_polish_iterations, require_top_linearization, accepted_physical_receipt, constitutive_provider, consistent_conductivity)
    type(a23bu_worker_context_t), target, intent(inout), optional :: worker
    class(physical_trial_receipt_provider_t), target, intent(in), optional :: receipt_provider
    real(real64), intent(in), optional :: receipt_tolerance_cm
    integer, intent(in), optional :: receipt_polish_iterations
    logical, intent(in), optional :: require_top_linearization
    type(physical_trial_receipt_t), intent(out), optional :: accepted_physical_receipt
    class(soil_water_constitutive_provider_t), target, intent(in), optional :: constitutive_provider
    logical, intent(in), optional :: consistent_conductivity

    if (present(worker)) then
      call execute_b110_production_task2(worker, receipt_provider, receipt_tolerance_cm, receipt_polish_iterations, require_top_linearization, accepted_physical_receipt, constitutive_provider, consistent_conductivity)
    else
      call execute_b110_production_task2(standalone_worker, receipt_provider, receipt_tolerance_cm, receipt_polish_iterations, require_top_linearization, accepted_physical_receipt, constitutive_provider, consistent_conductivity)
    end if
  end subroutine run_b110_production_task2

  subroutine execute_b110_production_task2(worker, receipt_provider, receipt_tolerance_cm, receipt_polish_iterations, require_top_linearization, accepted_physical_receipt, constitutive_provider, consistent_conductivity)
    type(a23bu_worker_context_t), target, intent(inout) :: worker
    class(physical_trial_receipt_provider_t), target, intent(in), optional :: receipt_provider
    real(real64), intent(in), optional :: receipt_tolerance_cm
    integer, intent(in), optional :: receipt_polish_iterations
    logical, intent(in), optional :: require_top_linearization
    type(physical_trial_receipt_t), intent(out), optional :: accepted_physical_receipt
    class(soil_water_constitutive_provider_t), target, intent(in), optional :: constitutive_provider
    logical, intent(in), optional :: consistent_conductivity
    logical :: handled

    ! A second task-2 invocation without an intervening SoilWater(3) can only
    ! be a retry of the previous physical substep. Drop that unaccepted
    ! directional candidate before solving the replacement step.
    call a23bu_discard_unaccepted_trajectory_step(worker)
    ! A refusal is an output of the previous attempt, not an input veto for
    ! this independent retry. Keep the separately owned minimum-step policy.
    call a23bu_reset_attempt_control(worker)
    fldecdt = .false.
    if (present(consistent_conductivity)) then
      if (.not. present(constitutive_provider)) error stop 'Task2 consistent conductivity omitted its physical provider'
    end if
    handled = .false.
    if (.not. present(constitutive_provider)) &
         call try_b110_production_task2(worker, handled, receipt_provider, receipt_tolerance_cm, receipt_polish_iterations, require_top_linearization, accepted_physical_receipt)
    if (.not. handled) call run_b110_legacy_compatibility_task2(worker, receipt_provider, receipt_tolerance_cm, receipt_polish_iterations, require_top_linearization, accepted_physical_receipt, constitutive_provider, consistent_conductivity)
  end subroutine execute_b110_production_task2

  subroutine try_b110_production_task2(worker, handled, receipt_provider, receipt_tolerance_cm, receipt_polish_iterations, require_top_linearization, accepted_physical_receipt)
    type(a23bu_worker_context_t), intent(inout) :: worker
    logical, intent(out) :: handled
    class(physical_trial_receipt_provider_t), target, intent(in), optional :: receipt_provider
    real(real64), intent(in), optional :: receipt_tolerance_cm
    integer, intent(in), optional :: receipt_polish_iterations
    logical, intent(in), optional :: require_top_linearization
    type(physical_trial_receipt_t), intent(out), optional :: accepted_physical_receipt
    type(soil_water_parameter_set_t), target :: parameters
    type(b110_default_mvg_parameters_t), target :: hydraulic_parameters
    type(b110_default_mvg_provider_t), target :: constitutive
    type(b110_source_sink_provider_t), target :: source_sink
    type(b110_root_sink_provider_t), target :: root_sink
    type(b110_dynamic_top_boundary_solver_provider_t), target :: dynamic_top
    type(reference_richards_legacy_solver_t) :: solver
    type(reference_richards_legacy_workspace_t) :: workspace
    type(soil_water_solve_request_t) :: request
    type(soil_water_solve_result_t) :: result
    type(soil_water_top_boundary_result_t) :: initial_surface, accepted_surface
    type(soil_water_accepted_step_direction_request_t) :: direction_request
    type(soil_water_accepted_step_direction_result_t) :: direction_result
    type(trajectory_step_token_t) :: direction_token
    real(real64), allocatable, target :: drainage_copy(:,:), subsurface_copy(:), root_copy(:), source_sink_root_zero(:)
    type(fmr_legacy_bottom_boundary_binding_t) :: legacy_bottom
    real(real64) :: potential_bare_evaporation, direction_t0, direction_t1, typed_bottom_flux
    logical :: sensitivity_route_admitted, trajectory_requested, trajectory_step_built, trajectory_stage_ok
    logical :: m1_profile, root_provider_active, initial_top_conductivity_valid
    real(real64) :: initial_top_conductivity
    integer :: n, stat_index, typed_bottom_mode, bottom_status

    handled = .false.
    call a23bu_reset_soil_water_trial_result(worker)
    if (.not. production_route_admitted()) return
    m1_profile = m1_b111_legacy_application_profile_active()

    ! From this point the explicit production route is the sole hydraulic
    ! authority for this trial. A started solve never falls through to the
    ! compatibility solver.
    handled = .true.
    worker%soil_water_trial%typed_attempted = .true.
    worker%soil_water_trial%route = 'typed-task2-started'

    n = numnod
    parameters%parameter_set_id = int(worker%worker_id, int64)
    parameters%active_nodes = n
    allocate(parameters%z(n), parameters%dz(n), parameters%node_distance(n))
    parameters%z = z(1:n)
    parameters%dz = dz(1:n)
    parameters%node_distance = disnod(1:n)

    call initialize_b110_default_mvg_parameters(hydraulic_parameters, cofgen(:,1:n), &
         enable_ksatexm_extension=m1_profile)
    call bind_b110_default_mvg_provider(constitutive, hydraulic_parameters, dt)

    allocate(drainage_copy(nrlevs,n), subsurface_copy(n), root_copy(n), source_sink_root_zero(n))
    drainage_copy = qdra(1:nrlevs,1:n)
    subsurface_copy = qssdi(1:n)
    root_copy = qrot(1:n)
    source_sink_root_zero = 0.0_real64
    root_provider_active = m1_profile .and. any(abs(root_copy) > 0.0_real64)
    if (root_provider_active) then
      call bind_b110_source_sink_provider(source_sink, drainage_copy, subsurface_copy, source_sink_root_zero)
      call bind_b110_root_sink_provider(root_sink, root_copy)
    else
      call bind_b110_source_sink_provider(source_sink, drainage_copy, subsurface_copy, root_copy)
    end if

    if (swredu == 0) then
      potential_bare_evaporation = peva
    else
      potential_bare_evaporation = empreva
    end if
    if (m1_profile) then
      call bind_b110_dynamic_top_boundary_solver_provider(dynamic_top, parameters, hydraulic_parameters, &
           swkmean, pondm1, dt, nraidt, nird, melt, runon, potential_bare_evaporation, epond, &
           pondmx, rsro, rsroexp, fixed_top_node_conductivity=k(1))
    else
      ! SWKIMPL=0 holds the trial-start constitutive conductivity fixed. Resolve
      ! it from the actual initial head, rather than stale legacy k metadata.
      call evaluate_b110_default_mvg_conductivity(hydraulic_parameters, 1, h(1), &
           initial_top_conductivity, initial_top_conductivity_valid)
      if (.not. initial_top_conductivity_valid) return
      call bind_b110_dynamic_top_boundary_solver_provider(dynamic_top, parameters, hydraulic_parameters, &
           swkmean, pondm1, dt, nraidt, nird, melt, 0.0_real64, potential_bare_evaporation, epond, &
           pondmx, rsro, rsroexp, fixed_top_node_conductivity=initial_top_conductivity)
    end if

    if (present(accepted_physical_receipt)) accepted_physical_receipt = physical_trial_receipt_t()
    request = soil_water_solve_request_t()
    request%parameters => parameters
    request%base_state%active_nodes = n
    allocate(request%base_state%pressure_head(n), request%base_state%water_content(n))
    request%base_state%pressure_head = h(1:n)
    request%base_state%water_content = theta(1:n)
    request%base_state%ponding_depth = pond
    request%base_state%groundwater_level = gwl
    request%step_duration = dt
    request%boundary%top_mode = FSI_TOP_MODE_DYNAMIC_PROVIDER
    typed_bottom_mode = swbotb
    typed_bottom_flux = qbot
    if (m1_profile .and. swbotb == 6) then
      call fmr_resolve_legacy_bottom_boundary(swbotb, legacy_bottom, bottom_status)
      if (bottom_status /= FMR_LEGACY_BOTTOM_BINDING_OK .or. .not. legacy_bottom%available) &
           error stop 'M1-C3: admitted SWBOTB=6 binding unavailable'
      typed_bottom_mode = legacy_bottom%typed_bottom_mode
      typed_bottom_flux = legacy_bottom%typed_bottom_flux
    end if
    request%boundary%bottom_mode = typed_bottom_mode
    request%boundary%top_flux = qtop
    request%boundary%bottom_flux = typed_bottom_flux
    request%boundary%bottom_head = hbot
    request%physical%macropore_active = .false.
    request%numerical%max_iterations = maxit
    request%numerical%max_backtracking = maxbacktr
    request%numerical%conductivity_implicit_mode = swkimpl
    request%numerical%conductivity_mean_method = swkmean
    request%numerical%min_step_duration = dtmin
    request%numerical%compartment_balance_tolerance = CritDevBalCp
    request%numerical%total_balance_tolerance = CritDevBalTot
    request%numerical%head_abs_tolerance = critdevh2cp
    request%numerical%head_rel_tolerance = critdevh1cp
    request%numerical%ponding_tolerance = critdevponddt
    call bind_optional_physical_receipt(request, receipt_provider, receipt_tolerance_cm, receipt_polish_iterations, require_top_linearization)
    request%evaluation%constitutive => constitutive
    request%evaluation%source_sink => source_sink
    if (root_provider_active) request%evaluation%root_sink => root_sink
    request%evaluation%dynamic_top_boundary => dynamic_top

    ! F-SI28/F-SI30 qualify the local qbot tangent only on the smooth dynamic
    ! surface-flux route. Do not infer tangent validity for atmospheric-head,
    ! ponded-head or runoff regimes merely because SWBOTB=2 is active.
    call dynamic_top%evaluate(h(1), theta(1), pond, request%boundary, initial_surface)
    if (initial_surface%status /= SW_TOP_BOUNDARY_AVAILABLE) &
         error stop 'F-KT15: initial dynamic surface route unavailable'
    sensitivity_route_admitted = typed_bottom_mode == 2 .and. &
         initial_surface%regime == SW_TOP_BOUNDARY_REGIME_FLUX .and. &
         trim(initial_surface%route) == 'surface-flux'

    ! F-KT21 whole-trajectory composition and the older local-terminal tangent
    ! are distinct semantics. Never request both from the same accepted solve.
    trajectory_requested = worker%trajectory_direction%requested
    request%request_interface_sensitivity = sensitivity_route_admitted .and. .not. trajectory_requested
    direction_request = soil_water_accepted_step_direction_request_t()
    direction_result = soil_water_accepted_step_direction_result_t()
    direction_token = trajectory_step_token_t()
    trajectory_step_built = .false.
    if (trajectory_requested) then
      direction_t0 = worker%trajectory_direction%current_t1
      direction_t1 = direction_t0 + request%step_duration
      call build_trajectory_step_request(worker%trajectory_direction, direction_t0, direction_t1, &
           direction_request, direction_token, trajectory_step_built)
    end if

    if (trajectory_step_built) then
      call solve_with_accepted_step_direction(solver, request, workspace, direction_request, result, direction_result)
    else
      call invoke_soil_water_solver(solver, request, workspace, result)
    end if
    call accumulate_solver_diagnostics(worker, result)
    worker%soil_water_trial%route = result%diagnostics%route
    worker%soil_water_trial%interface_sensitivity_backsolves = &
         result%diagnostics%interface_sensitivity_backsolves

    select case (result%status)
    case (SW_SOLVE_CONVERGED)
      if (present(accepted_physical_receipt)) accepted_physical_receipt = result%physical_trial_receipt
      if (trajectory_step_built) then
        call stage_trajectory_step_result(worker%trajectory_direction, direction_token, direction_result, trajectory_stage_ok)
        ! A malformed optional derivative fails closed in trajectory scratch;
        ! it never invalidates the already-converged physical candidate.
      end if

      call dynamic_top%evaluate(result%candidate_state%pressure_head(1), &
           result%candidate_state%water_content(1), result%candidate_state%ponding_depth, &
           request%boundary, accepted_surface)
      if (accepted_surface%status /= SW_TOP_BOUNDARY_AVAILABLE) &
           error stop 'F-KT15: accepted dynamic surface postimage unavailable'

      ! Materialize only accepted hydraulic outputs and the accepted surface-process
      ! result required by the unchanged legacy continuation. No solver scratch leaks.
      h(1:n) = result%candidate_state%pressure_head
      theta(1:n) = result%candidate_state%water_content
      pond = result%candidate_state%ponding_depth
      gwl = result%candidate_state%groundwater_level
      qtop = result%top_flux
      qbot = result%bottom_flux
      reva = accepted_surface%bare_soil_evaporation
      epd = accepted_surface%ponded_water_evaporation
      runots = accepted_surface%runoff_depth
      q0 = accepted_surface%net_potential_surface_flux
      hsurf = accepted_surface%surface_head
      ftoph = (accepted_surface%regime == SW_TOP_BOUNDARY_REGIME_HEAD)
      flrunoff = accepted_surface%runoff_potential .or. abs(accepted_surface%runoff_depth) > 0.0_real64
      if (ftoph) kmean(1) = accepted_surface%surface_face_conductivity
      fldecdt = .false.

      ! Preserve the legacy accepted-iteration statistics owned by HeadCalc.
      numbit = result%diagnostics%nonlinear_iterations
      if (numbit > 0) then
        stat_index = min(100,numbit)
        itnumb(stat_index,1) = itnumb(stat_index,1) + 1
        itnumb(stat_index,2) = itnumb(stat_index,2) + result%diagnostics%backtracking_attempts
        worker%control%last_numbit = numbit
      end if

      worker%soil_water_trial%typed_accepted = .true.
      if (.not. trajectory_requested .and. sensitivity_route_admitted .and. &
          accepted_surface%regime == SW_TOP_BOUNDARY_REGIME_FLUX .and. &
          trim(accepted_surface%route) == 'surface-flux' .and. &
          result%interface_sensitivity%available) then
        worker%soil_water_trial%sensitivity_available = .true.
        worker%soil_water_trial%dh_bottom_dq_bottom = &
             result%interface_sensitivity%dh_bottom_dq_bottom
        worker%soil_water_trial%sensitivity_method = result%interface_sensitivity%method
      end if

    case (SW_SOLVE_RETRY_ADVISED)
      ! Existing SoilWaterStateVar(2) + TimeControl retry path owns restoration.
      ! The next task-2 invocation drops the issued directional token before
      ! solving the reduced replacement step.
      worker%soil_water_trial%retry_advised = .true.
      worker%soil_water_trial%sensitivity_available = .false.
      fldecdt = .true.

    case (SW_SOLVE_FAILED)
      worker%soil_water_trial%sensitivity_available = .false.
      error stop 'F-KT15: admitted typed soil-water solve failed closed'

    case default
      worker%soil_water_trial%sensitivity_available = .false.
      error stop 'F-KT15: invalid typed soil-water solve status'
    end select
  end subroutine try_b110_production_task2

  logical function production_route_admitted() result(admitted)
    real(real64) :: potential_bare_evaporation

    admitted = .false.
    if (numnod <= 0 .or. nrlevs <= 0) return
    if (swmacro /= 0) return
    if (swfrost /= 0) return
    if (swdra == 2) return
    if (swpondmx /= 0) return
    if (swkimpl /= 0) return
    if (fldtmin) return
    if (swkmean < 1 .or. swkmean > 6) return
    if (swbotb /= 7 .and. swbotb /= -2 .and. swbotb /= 5 .and. swbotb /= 2 .and. &
        .not. (swbotb == 6 .and. m1_b111_legacy_application_profile_active())) return
    if (dt <= 0.0_real64 .or. dtmin < 0.0_real64) return
    if (maxit <= 0 .or. maxbacktr <= 0) return
    if (rsro < 0.0_real64 .or. rsroexp /= 1.0_real64 .or. pondmx < 0.0_real64) return
    if (any(rfcp(1:numnod) /= 1.0_real64)) return
    if (any(abs(qrot(1:numnod)) > 0.0_real64) .and. .not. m1_b111_legacy_application_profile_active()) return

    if (swredu == 0) then
      potential_bare_evaporation = peva
    else
      potential_bare_evaporation = empreva
    end if
    if (potential_bare_evaporation < 0.0_real64 .or. epond < 0.0_real64) return

    if (any(.not. ieee_is_finite(h(1:numnod)))) return
    if (any(.not. ieee_is_finite(theta(1:numnod)))) return
    if (.not. ieee_is_finite(pond) .or. .not. ieee_is_finite(gwl)) return
    if (.not. ieee_is_finite(qtop) .or. .not. ieee_is_finite(qbot) .or. .not. ieee_is_finite(hbot)) return
    if (.not. ieee_is_finite(nraidt) .or. .not. ieee_is_finite(nird) .or. .not. ieee_is_finite(melt)) return
    if (.not. ieee_is_finite(potential_bare_evaporation) .or. .not. ieee_is_finite(epond)) return
    if (.not. ieee_is_finite(pondmx) .or. .not. ieee_is_finite(rsro) .or. .not. ieee_is_finite(rsroexp)) return
    if (any(.not. ieee_is_finite(qdra(1:nrlevs,1:numnod)))) return
    if (any(.not. ieee_is_finite(qssdi(1:numnod)))) return
    if (any(.not. ieee_is_finite(qrot(1:numnod)))) return
    if (any(.not. ieee_is_finite(cofgen(:,1:numnod)))) return

    admitted = .true.
  end function production_route_admitted

  logical function m1_b111_legacy_application_profile_active() result(active)
    ! M1-C3 bounded legacy-file adapter profile. This is intentionally narrower
    ! than the generic Task2 route: it admits only the already qualified B1.11
    ! Hupsel process envelope required to prove the legacy-file-to-typed seam.
    ! It does not parse files and it does not alter pre-existing default routes.
    active = swsolve == 1 .and. swmacro == 0 .and. swfrost == 0 .and. swdra == 1 .and. &
         swpondmx == 0 .and. swrunon == 0 .and. swbotb == 6 .and. swkimpl == 0 .and. &
         swsophy == 0 .and. numnod > 0 .and. nrlevs > 0
    if (.not. active) return
    if (size(cofgen,2) < numnod .or. size(cofgen,1) < 12) then
      active = .false.
      return
    end if
    ! F-SI39 is opt-in. The M1 B1.11 profile enables it only where the exact
    ! legacy parameterization actually declares a KSATEXM extension.
    active = any(cofgen(10,1:numnod) > cofgen(3,1:numnod))
  end function m1_b111_legacy_application_profile_active


  subroutine run_b110_legacy_compatibility_task2(worker, receipt_provider, receipt_tolerance_cm, receipt_polish_iterations, require_top_linearization, accepted_physical_receipt, constitutive_provider, consistent_conductivity)
    type(a23bu_worker_context_t), target, intent(inout) :: worker
    class(physical_trial_receipt_provider_t), target, intent(in), optional :: receipt_provider
    real(real64), intent(in), optional :: receipt_tolerance_cm
    integer, intent(in), optional :: receipt_polish_iterations
    logical, intent(in), optional :: require_top_linearization
    type(physical_trial_receipt_t), intent(out), optional :: accepted_physical_receipt
    class(soil_water_constitutive_provider_t), target, intent(in), optional :: constitutive_provider
    logical, intent(in), optional :: consistent_conductivity
    type(soil_water_parameter_set_t), target :: parameters
    type(soil_water_solve_request_t) :: request
    type(soil_water_solve_result_t) :: result
    type(b110_legacy_compat_solver_t) :: solver
    type(b110_legacy_compat_workspace_t) :: workspace
    type(soil_water_accepted_step_direction_request_t) :: direction_request
    type(soil_water_accepted_step_direction_result_t) :: direction_result
    type(trajectory_step_token_t) :: direction_token
    real(real64) :: direction_t0, direction_t1
    logical :: trajectory_step_built, trajectory_stage_ok
    integer :: n

    n = numnod
    if (n <= 0) error stop 'F-SI35: legacy compatibility route requires active nodes'

    parameters%parameter_set_id = int(worker%worker_id, int64)
    parameters%active_nodes = n
    allocate(parameters%z(n), parameters%dz(n), parameters%node_distance(n))
    parameters%z = z(1:n)
    parameters%dz = dz(1:n)
    parameters%node_distance = disnod(1:n)

    if (present(accepted_physical_receipt)) accepted_physical_receipt = physical_trial_receipt_t()
    request = soil_water_solve_request_t()
    request%parameters => parameters
    request%base_state%active_nodes = n
    allocate(request%base_state%pressure_head(n), request%base_state%water_content(n))
    request%base_state%pressure_head = h(1:n)
    request%base_state%water_content = theta(1:n)
    request%base_state%ponding_depth = pond
    request%base_state%groundwater_level = gwl
    request%step_duration = dt
    request%boundary%bottom_mode = swbotb
    request%boundary%top_flux = qtop
    request%boundary%bottom_flux = qbot
    request%boundary%bottom_head = hbot
    request%physical%macropore_active = (swmacro /= 0)
    request%numerical%max_iterations = maxit
    request%numerical%max_backtracking = maxbacktr
    request%numerical%conductivity_implicit_mode = swkimpl
    request%numerical%conductivity_mean_method = swkmean
    request%numerical%min_step_duration = dtmin
    request%numerical%compartment_balance_tolerance = CritDevBalCp
    request%numerical%total_balance_tolerance = CritDevBalTot
    request%numerical%head_abs_tolerance = critdevh2cp
    request%numerical%head_rel_tolerance = critdevh1cp
    request%numerical%ponding_tolerance = critdevponddt
    call bind_optional_physical_receipt(request, receipt_provider, receipt_tolerance_cm, receipt_polish_iterations, require_top_linearization)
    if (present(constitutive_provider)) then
      if (.not. present(receipt_provider)) error stop 'Task2 legacy provider requires a physical trial receipt'
      if (swmacro /= 0 .or. swfrost /= 0) error stop 'Task2 supplied legacy constitutive owner requires nonmacro unfrozen scope'
      request%evaluation%constitutive => constitutive_provider
    end if
    if (present(consistent_conductivity)) request%numerical%consistent_provider_conductivity = consistent_conductivity


    direction_request = soil_water_accepted_step_direction_request_t()
    direction_result = soil_water_accepted_step_direction_result_t()
    direction_token = trajectory_step_token_t()
    trajectory_step_built = .false.
    if (worker%trajectory_direction%requested) then
      direction_t0 = worker%trajectory_direction%current_t1
      direction_t1 = direction_t0 + request%step_duration
      call build_trajectory_step_request(worker%trajectory_direction, direction_t0, direction_t1, &
           direction_request, direction_token, trajectory_step_built)
    end if

    workspace%worker => worker
    worker%soil_water_trial%typed_attempted = .true.
    worker%soil_water_trial%route = 'legacy-compat-started'
    call invoke_soil_water_solver(solver, request, workspace, result)
    worker%soil_water_trial%route = result%diagnostics%route
    worker%soil_water_trial%sensitivity_available = .false.

    select case (result%status)
    case (SW_SOLVE_CONVERGED)
      if (present(accepted_physical_receipt)) accepted_physical_receipt = result%physical_trial_receipt
      if (trajectory_step_built) then
        direction_result = soil_water_accepted_step_direction_result_t()
        direction_result%status = SW_STEP_DIRECTION_UNAVAILABLE
        direction_result%available = .false.
        direction_result%control_coordinate = direction_request%control_coordinate
        direction_result%method = 'unavailable'
        direction_result%route = 'legacy-compat-direction-unavailable'
        call stage_trajectory_step_result(worker%trajectory_direction, direction_token, direction_result, trajectory_stage_ok)
      end if
      h(1:n) = result%candidate_state%pressure_head
      theta(1:n) = result%candidate_state%water_content
      pond = result%candidate_state%ponding_depth
      gwl = result%candidate_state%groundwater_level
      qtop = result%top_flux
      qbot = result%bottom_flux
      worker%soil_water_trial%typed_accepted = .true.
    case (SW_SOLVE_RETRY_ADVISED)
      worker%soil_water_trial%retry_advised = .true.
      fldecdt = .true.
    case (SW_SOLVE_FAILED)
      error stop 'F-SI35: legacy compatibility solver failed closed'
    case default
      error stop 'F-SI35: invalid legacy compatibility solver status'
    end select
  end subroutine run_b110_legacy_compatibility_task2


  subroutine bind_optional_physical_receipt(request, receipt_provider, receipt_tolerance_cm, &
       receipt_polish_iterations, require_top_linearization)
    type(soil_water_solve_request_t), intent(inout) :: request
    class(physical_trial_receipt_provider_t), target, intent(in), optional :: receipt_provider
    real(real64), intent(in), optional :: receipt_tolerance_cm
    integer, intent(in), optional :: receipt_polish_iterations
    logical, intent(in), optional :: require_top_linearization

    if (.not. present(receipt_provider)) then
      if (present(receipt_tolerance_cm) .or. present(receipt_polish_iterations) .or. &
          present(require_top_linearization)) error stop 'Task2 receipt policy omitted its provider'
      return
    end if
    if (.not. present(receipt_tolerance_cm)) error stop 'Task2 receipt provider omitted its numerical target'
    request%evaluation%physical_trial_receipt => receipt_provider
    request%numerical%require_physical_trial_receipt = .true.
    request%numerical%physical_trial_receipt_tolerance_cm = receipt_tolerance_cm
    if (present(receipt_polish_iterations)) &
         request%numerical%physical_trial_receipt_polish_iterations = receipt_polish_iterations
    if (present(require_top_linearization)) &
         request%numerical%require_physical_top_linearization = require_top_linearization
  end subroutine bind_optional_physical_receipt

  subroutine invoke_soil_water_solver(solver, request, workspace, result)
    class(soil_water_solver_t), intent(inout) :: solver
    type(soil_water_solve_request_t), intent(in) :: request
    class(soil_water_solver_workspace_base_t), intent(inout) :: workspace
    type(soil_water_solve_result_t), intent(out) :: result

    call solver%solve(request, workspace, result)
  end subroutine invoke_soil_water_solver

  subroutine b110_legacy_compat_solve(self, request, workspace, result)
    class(b110_legacy_compat_solver_t), intent(inout) :: self
    type(soil_water_solve_request_t), intent(in) :: request
    class(soil_water_solver_workspace_base_t), intent(inout) :: workspace
    type(soil_water_solve_result_t), intent(out) :: result
    integer :: n
    integer :: iter0, jac0, linear0, back0, alt0, retry0

    result = soil_water_solve_result_t()
    result%unrounded_mass_balance_residual = ieee_value(0.0_real64, ieee_quiet_nan)
    result%diagnostics%route = 'legacy-compat-invalid'

    if (self%reserved /= 0) then
      result%status = SW_SOLVE_FAILED
      return
    end if
    if (.not. associated(request%parameters)) then
      result%status = SW_SOLVE_FAILED
      return
    end if
    n = request%parameters%active_nodes
    if (n <= 0 .or. n /= numnod) then
      result%status = SW_SOLVE_FAILED
      return
    end if
    if (request%base_state%active_nodes /= n) then
      result%status = SW_SOLVE_FAILED
      return
    end if
    if (.not. allocated(request%base_state%pressure_head) .or. &
        .not. allocated(request%base_state%water_content)) then
      result%status = SW_SOLVE_FAILED
      return
    end if
    if (size(request%base_state%pressure_head) /= n .or. &
        size(request%base_state%water_content) /= n) then
      result%status = SW_SOLVE_FAILED
      return
    end if

    select type (ws => workspace)
    type is (b110_legacy_compat_workspace_t)
      if (.not. associated(ws%worker)) then
        result%status = SW_SOLVE_FAILED
        return
      end if

      iter0 = ws%worker%diagnostics%nonlinear_iterations
      jac0 = ws%worker%diagnostics%jacobian_builds
      linear0 = ws%worker%diagnostics%linear_solves
      back0 = ws%worker%diagnostics%backtracking_attempts
      alt0 = ws%worker%diagnostics%alternative_solver_calls
      retry0 = ws%worker%diagnostics%internal_retries

      ! This is the only legacy HeadCalc compatibility invocation left outside
      ! the Full Richards binding itself. It is an adapter-boundary call, never
      ! a process/runtime API. Physics and global continuation behavior are
      ! intentionally identical to the pre-F-SI35 fallback.
      if (.not. physical_trial_receipt_policy_valid(request%evaluation, request%numerical)) then
        result%status = SW_SOLVE_FAILED
        return
      end if
      if (associated(request%evaluation%physical_trial_receipt)) then
        call headcalc(ws%worker, fsi_workspace=ws%receipt_workspace, history=ws%worker%history, &
             evaluation_context=request%evaluation, numerical_config=request%numerical)
      else
        call headcalc(ws%worker, history=ws%worker%history)
      end if

      if (associated(request%evaluation%physical_trial_receipt)) then
        if (.not. ws%receipt_workspace%converged_physical_trial_receipt%available) then
          fldecdt = .true.
          ws%worker%control%request_dt_reduction = .true.
        end if
      end if

      result%candidate_state%active_nodes = n
      allocate(result%candidate_state%pressure_head(n), result%candidate_state%water_content(n))
      result%candidate_state%pressure_head = h(1:n)
      result%candidate_state%water_content = theta(1:n)
      result%candidate_state%ponding_depth = pond
      result%candidate_state%groundwater_level = gwl
      result%top_flux = qtop
      result%bottom_flux = qbot
      result%diagnostics%nonlinear_iterations = max(0, ws%worker%diagnostics%nonlinear_iterations - iter0)
      result%diagnostics%jacobian_builds = max(0, ws%worker%diagnostics%jacobian_builds - jac0)
      result%diagnostics%linear_solves = max(0, ws%worker%diagnostics%linear_solves - linear0)
      result%diagnostics%backtracking_attempts = max(0, ws%worker%diagnostics%backtracking_attempts - back0)
      result%diagnostics%alternative_solver_calls = max(0, ws%worker%diagnostics%alternative_solver_calls - alt0)
      result%diagnostics%internal_retries = max(0, ws%worker%diagnostics%internal_retries - retry0)
      result%diagnostics%route = 'legacy-compat-interface'

      if (fldecdt .or. ws%worker%control%request_dt_reduction) then
        result%status = SW_SOLVE_RETRY_ADVISED
        result%retry_advised = .true.
      else
        result%status = SW_SOLVE_CONVERGED
        result%physical_trial_receipt = ws%receipt_workspace%converged_physical_trial_receipt
      end if

    class default
      result%status = SW_SOLVE_FAILED
      result%diagnostics%route = 'legacy-compat-workspace'
    end select
  end subroutine b110_legacy_compat_solve

  subroutine accumulate_solver_diagnostics(worker, result)
    type(a23bu_worker_context_t), intent(inout) :: worker
    type(soil_water_solve_result_t), intent(in) :: result
    worker%diagnostics%headcalc_calls = worker%diagnostics%headcalc_calls + 1
    worker%diagnostics%nonlinear_iterations = worker%diagnostics%nonlinear_iterations + &
         result%diagnostics%nonlinear_iterations
    worker%diagnostics%jacobian_builds = worker%diagnostics%jacobian_builds + &
         result%diagnostics%jacobian_builds
    worker%diagnostics%linear_solves = worker%diagnostics%linear_solves + &
         result%diagnostics%linear_solves
    worker%diagnostics%backtracking_attempts = worker%diagnostics%backtracking_attempts + &
         result%diagnostics%backtracking_attempts
    worker%diagnostics%alternative_solver_calls = worker%diagnostics%alternative_solver_calls + &
         result%diagnostics%alternative_solver_calls
    worker%diagnostics%internal_retries = worker%diagnostics%internal_retries + &
         result%diagnostics%internal_retries
  end subroutine accumulate_solver_diagnostics

end module mod_b110_production_soil_water_task2
