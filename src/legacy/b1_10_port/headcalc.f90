! TO DO
! module MOD_solve_Richards met public subroutine headcalc
!
! aangeven per variabelel: lokaal, input, output
! sommige globale variabelen mogelijk alleen voor headcalc?
!

! ----------------------------------------------------------------------
subroutine headcalc(worker, fsi_workspace, history, state_binding, evaluation_context, boundary_conditions, &
                    numerical_config, physical_config, explicit_step_duration, parameter_set, accepted_top_result)
! ----------------------------------------------------------------------
!     date               : April 2005 / Sept 2005
!     purpose            : calculate pressure heads, water contents,
!                          and conductivities for next time step
! ----------------------------------------------------------------------
   ! input
   use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
   use MOD_swap_base,      only: legacy_swmacro => swmacro, i_instance
   use mod_a23bu_worker_execution_context, only: a23bu_worker_context_t, a23bu_solver_history_t, a23bu_initialize_worker
   use mod_reference_richards_workspace, only: reference_richards_workspace_t, prepare_reference_workspace_for_solve
   use mod_reference_linear_solver, only: reference_tridag, reference_band_solve, reference_tridag_low_rank
   use mod_b110_default_mvg_provider, only: b110_default_mvg_provider_t
   use mod_reference_richards_state_binding, only: reference_richards_state_binding_t, validate_reference_state_binding, &
        FSI_TOP_MODE_EXPLICIT_FLUX, FSI_TOP_MODE_DYNAMIC_PROVIDER
   use mod_soil_water_solver_contract, only: hydraulic_evaluation_context_t, soil_water_boundary_conditions_t, &
        soil_water_numerical_config_t, soil_water_physical_config_t, soil_water_parameter_set_t, &
        soil_water_top_boundary_result_t, SW_TOP_BOUNDARY_AVAILABLE, &
        SW_TOP_BOUNDARY_REGIME_FLUX, SW_TOP_BOUNDARY_REGIME_HEAD, &
        CONSTITUTIVE_DEMAND_WATER_CONTENT, CONSTITUTIVE_DEMAND_CAPACITY, evaluate_resistive_bottom_boundary, &
        macropore_storage_coupling_provider_t, soil_water_physical_state_t, physical_trial_receipt_t, &
        physical_trial_receipt_policy_valid, SW_TOP_BOUNDARY_UNAVAILABLE
   use MOD_arrays,         only: mabbc
   use MOD_params,         only: nihil
   use MOD_grid,           only: legacy_numnod => numnod, legacy_z => z, legacy_dz => dz, legacy_disnod => disnod
   use MOD_MvG,            only: watcon, hconduc, moiscap, dhconduc, cofgen
   use MOD_top,            only: q0, flrunoff, ftoph
   use MOD_meteo,          only: nraidt
   use MOD_macropore,      only: macropore
   use MOD_rootextraction, only: RootExtraction
   use MOD_snow,           only: melt
   use MOD_frost,          only: rfcp
   use MOD_top,            only: boundtop, pondrunoff, hsurf
   use MOD_drain,          only: qdra, nrlevs
   use MOD_irrigation,     only: qssdi, nird
   use variables,          only: fldaystart, legacy_swbotb => swbotb, runon, epd, reva, pondm1, legacy_dt => dt, runots, t1900, thetm1, qrot,      &
                                 legacy_swkimpl => swkimpl, legacy_swkmean => swkmean, hplate, swbotb3impl, swbotb3resvert, deepgw, rimlay,              &
                                 sw4, qbotab, fldtmin, legacy_maxit => maxit, legacy_maxbacktr => maxbacktr, legacy_critdevh2cp => critdevh2cp, legacy_critdevh1cp => critdevh1cp, legacy_critdevponddt => critdevponddt,    &
                                 legacy_dtmin => dtmin, nodgwl, gwlm1, hm1, legacy_CritDevBalCp => CritDevBalCp, legacy_CritDevBalTot => CritDevBalTot
   ! inout
   use variables,          only: h, theta, kmean, gwlinp, pond, dtold, qtop, qbot, hbot, itnumb
   ! output
   use variables,          only: fllowgwl, k, dimoca, numbit, fldecdt, gwl     ! note: K not always up-to-date at t+Dt

   ! macropore
   use MOD_swap_mp,        only: legacy_armpss => armpss, legacy_frarmtrx => frarmtrx, qexcmpmtx, dfdhmp, ictopmp ! all input
   use MOD_swap_mp,        only: qmplatss, idecmprat                                                 ! input + output
   use MOD_swap_mp,        only: fldecmprat, fldecMPmbf                                              ! output
   implicit none

   type(a23bu_worker_context_t), target, intent(inout), optional :: worker

   type(reference_richards_workspace_t), target, intent(inout), optional :: fsi_workspace
   type(reference_richards_workspace_t), target :: local_fsi_workspace
   type(reference_richards_workspace_t), pointer :: fsi_ws
   type(a23bu_solver_history_t), target, intent(inout), optional :: history
   type(a23bu_solver_history_t), target :: local_history
   type(a23bu_solver_history_t), pointer :: hist
   type(reference_richards_state_binding_t), target, intent(inout), optional :: state_binding
   type(reference_richards_state_binding_t), target :: local_state_binding
   type(reference_richards_state_binding_t) :: corner_entry_state
   type(reference_richards_state_binding_t) :: warm_probe_state
   logical :: warm_probe_pending, cold_probe_pending
   real(8) :: warm_probe_norm
   type(reference_richards_state_binding_t), pointer :: state
   type(hydraulic_evaluation_context_t), intent(in), optional :: evaluation_context
   type(soil_water_top_boundary_result_t) :: provider_dynamic_top_result
   type(hydraulic_evaluation_context_t) :: receipt_context
   type(soil_water_numerical_config_t) :: receipt_numerical
   type(soil_water_physical_state_t) :: receipt_candidate
   type(physical_trial_receipt_t) :: candidate_receipt
   real(8), allocatable :: receipt_root_rate(:)
   logical :: receipt_active, receipt_refused
   ! The compatibility callbacks temporarily publish their candidate into the
   ! original modules. A selected physical receipt may reject after that call.
   ! Keep the existing binding's entry image separate from that candidate.
   type(reference_richards_state_binding_t) :: legacy_receipt_origin
   type(a23bu_solver_history_t) :: legacy_receipt_history
   real(8) :: legacy_receipt_surface_rates(3)
   logical :: legacy_receipt_origin_ready
   integer :: receipt_polish_remaining
   ! Optional diagnostic of the final converged HeadCalc evaluation only.
   ! This is not yet an admitted transaction receipt.
   type(soil_water_top_boundary_result_t), intent(out), optional :: accepted_top_result
   type(soil_water_boundary_conditions_t), intent(in), optional :: boundary_conditions
   type(soil_water_boundary_conditions_t) :: evaluated_boundary_conditions
   type(soil_water_numerical_config_t), intent(in), optional :: numerical_config
   type(soil_water_physical_config_t), intent(in), optional :: physical_config
   real(8), intent(in), optional :: explicit_step_duration
   type(soil_water_parameter_set_t), target, intent(in), optional :: parameter_set
   logical :: legacy_state_binding, state_ok, provider_top_active, provider_dynamic_top_active, provider_runoff_resolved
   logical :: explicit_geometry
   logical :: scale_matrix_area
   logical :: typed_bottom_invalid, typed_bottom_ok
   logical :: consistent_provider_conductivity
   logical :: corner_retry_available, corner_retry_active
   logical :: picard_corner_available, picard_corner_active
   type(reference_richards_state_binding_t) :: picard_corner_entry
   logical :: saturated_flux_available, saturated_flux_active, saturated_flux_seed, saturated_flux_seed_ok
   logical :: saturation_contact_available, saturation_contact_trial, saturation_contact_ok, saturation_contact_tried
   type(reference_richards_state_binding_t) :: saturation_contact_entry
   type(reference_richards_state_binding_t) :: saturated_flux_entry
   real(8) :: saturated_flux_target
   real(8) :: bottom_dkdh
   real(8) :: typed_bottom_conductance
   logical :: provider_constitutive_active, provider_source_sink_active, provider_root_sink_active
   logical :: provider_macropore_active, provider_macropore_rate_active, provider_macropore_derivative_available
   logical :: provider_macropore_partition_evaluated
   real(8) :: provider_macropore_surface_area_fraction
   logical :: provider_tuple_valid, provider_tuple_from_candidate
   logical :: provider_point_conductivity_supported, provider_point_conductivity_available
   logical :: picard_conductivity_iteration
!  local
   type(a23bu_worker_context_t), target :: local_worker
   type(a23bu_worker_context_t), pointer :: ctx
   logical :: canonical_trial
   integer                          :: numnod
   integer                          :: swmacro, swbotb, swkimpl, swkmean, maxit, maxbacktr
   real(8)                          :: dt, dtmin, critdevh2cp, critdevh1cp, critdevponddt
   real(8)                          :: CritDevBalCp, CritDevBalTot, lysimeter_plate_head
   integer                          :: i, j, itry,  MaxIt1, NN, iBackTr, ierror, solver_numbit
   real(8)                          :: factor, Fmax
   real(8), allocatable             :: provider_macropore_exchange(:), provider_macropore_dqdh(:)
   real(8),allocatable :: groundwater_saturated_theta(:),groundwater_saturated_k(:)
   real(8),allocatable :: storage_left(:,:),storage_right(:,:),storage_diagonal_restore(:)
   integer::storage_rank,storage_additional_solves
   logical::storage_coupling_available
   real(8)                          :: factmax, factmax1, sump, sum1, sumold, deviat, q1
   logical                          :: flnonconv, flnonconv3
   logical                          :: flboth, flok
   character(len=200)               :: message
   character(len=19)                :: datetime
   character(len=10)                :: cval

!  macropore related
   real(8)                          :: QMpLatSsSav

!  functions
   real(8)                          :: hcomean

!  criteria
   real(8), parameter               :: Critdz = 1.0d-5

!---------------------------------------------------------------------

   legacy_state_binding = .not. present(state_binding)
   legacy_receipt_origin_ready = .false.
   typed_bottom_invalid=.false.
   consistent_provider_conductivity=.false.
   typed_bottom_conductance=0.0d0
   if (legacy_state_binding) then
      lysimeter_plate_head=hplate
   else
      lysimeter_plate_head=0.0d0
   end if
   explicit_geometry = .not. legacy_state_binding
   if (explicit_geometry) then
      if (.not. present(parameter_set)) error stop 'HeadCalc: explicit parameter geometry required'
      numnod = parameter_set%active_nodes
      if (numnod <= 0) error stop 'HeadCalc: explicit active_nodes must be positive'
      if (.not. allocated(parameter_set%z) .or. .not. allocated(parameter_set%dz) .or. &
          .not. allocated(parameter_set%node_distance)) error stop 'HeadCalc: incomplete explicit grid geometry'
      if (size(parameter_set%z) /= numnod .or. size(parameter_set%dz) /= numnod .or. &
          size(parameter_set%node_distance) /= numnod) error stop 'HeadCalc: explicit grid geometry shape mismatch'
   else
      numnod = legacy_numnod
   end if
   picard_conductivity_iteration = .false.
   if (present(numerical_config)) picard_conductivity_iteration = numerical_config%picard_conductivity_iteration
   canonical_trial = present(worker)
   if (canonical_trial) then
      ctx => worker
   else
      ctx => local_worker
   end if
   if (ctx%active_nodes /= numnod) call a23bu_initialize_worker(ctx, numnod)
   if (present(history)) then
      hist => history
   else
      hist => local_history
   end if
   if (present(state_binding)) then
      state => state_binding
      call validate_reference_state_binding(state, state_ok)
      if (.not. state_ok) error stop 'HeadCalc: invalid explicit state binding'
   else
      state => local_state_binding
      call capture_legacy_state(state)
   end if
   swmacro = 0
   if (legacy_state_binding) swmacro = legacy_swmacro
   swbotb = 0
   if (legacy_state_binding) swbotb = legacy_swbotb
   dt = 0.0d0
   if (legacy_state_binding) dt = legacy_dt
   swkimpl = 0
   if (legacy_state_binding) swkimpl = legacy_swkimpl
   swkmean = 0
   if (legacy_state_binding) swkmean = legacy_swkmean
   maxit = 0
   if (legacy_state_binding) maxit = legacy_maxit
   maxbacktr = 0
   if (legacy_state_binding) maxbacktr = legacy_maxbacktr
   dtmin = 0.0d0
   if (legacy_state_binding) dtmin = legacy_dtmin
   critdevh2cp = 0.0d0
   if (legacy_state_binding) critdevh2cp = legacy_critdevh2cp
   critdevh1cp = 0.0d0
   if (legacy_state_binding) critdevh1cp = legacy_critdevh1cp
   critdevponddt = 0.0d0
   if (legacy_state_binding) critdevponddt = legacy_critdevponddt
   CritDevBalCp = 0.0d0
   if (legacy_state_binding) CritDevBalCp = legacy_CritDevBalCp
   CritDevBalTot = 0.0d0
   if (legacy_state_binding) CritDevBalTot = legacy_CritDevBalTot
   if (.not. legacy_state_binding) then
      if (.not. present(physical_config)) error stop 'HeadCalc: explicit physical config required'
      if (physical_config%macropore_active) then
         if (.not. present(evaluation_context)) error stop 'HeadCalc: explicit macropore route requires evaluation context'
         if (.not. associated(evaluation_context%macropore)) &
              error stop 'HeadCalc: explicit macropore route requires macropore provider'
      end if
      if (allocated(physical_config%matrix_area_fraction)) then
         if (size(physical_config%matrix_area_fraction) /= numnod) &
              error stop 'HeadCalc: explicit matrix-area carrier shape mismatch'
         if (any(.not. ieee_is_finite(physical_config%matrix_area_fraction)) .or. &
             any(physical_config%matrix_area_fraction <= 0.0d0) .or. &
             any(physical_config%matrix_area_fraction > 1.0d0)) &
              error stop 'HeadCalc: invalid explicit matrix-area carrier'
      end if
      ! Explicit/provider macropore physics never activates legacy module-global ownership.
      swmacro = 0
      if (.not. present(boundary_conditions)) error stop 'HeadCalc: explicit boundary conditions required'
      swbotb = boundary_conditions%bottom_mode
      if (swbotb == 8) lysimeter_plate_head=boundary_conditions%bottom_head
      if (.not. present(numerical_config)) error stop 'HeadCalc: explicit numerical config required'
      if (.not. present(explicit_step_duration)) error stop 'HeadCalc: explicit step duration required'
      if (explicit_step_duration <= 0.0d0) error stop 'HeadCalc: explicit step duration must be positive'
      dt = explicit_step_duration
      swkimpl = numerical_config%conductivity_implicit_mode
      swkmean = numerical_config%conductivity_mean_method
      maxit = numerical_config%max_iterations
      maxbacktr = numerical_config%max_backtracking
      dtmin = numerical_config%min_step_duration
      CritDevBalCp = numerical_config%compartment_balance_tolerance
      CritDevBalTot = numerical_config%total_balance_tolerance
      consistent_provider_conductivity=numerical_config%consistent_provider_conductivity
      critdevh2cp = numerical_config%head_abs_tolerance
      critdevh1cp = numerical_config%head_rel_tolerance
      critdevponddt = numerical_config%ponding_tolerance
   end if
   provider_top_active = .false.
   provider_dynamic_top_active = .false.
   evaluated_boundary_conditions = soil_water_boundary_conditions_t()
   if (present(boundary_conditions)) evaluated_boundary_conditions = boundary_conditions
   provider_macropore_partition_evaluated = .false.
   provider_dynamic_top_result = soil_water_top_boundary_result_t()
   if (present(accepted_top_result)) accepted_top_result = soil_water_top_boundary_result_t()
   provider_constitutive_active = .false.
   provider_tuple_valid = .false.
   provider_tuple_from_candidate = .false.
   provider_point_conductivity_supported = .false.
   provider_point_conductivity_available = .false.
   provider_source_sink_active = .false.
   provider_root_sink_active = .false.
   provider_macropore_active = .false.
   provider_macropore_rate_active = .false.
   provider_macropore_derivative_available = .false.
   if (.not. legacy_state_binding .and. present(evaluation_context)) then
      provider_constitutive_active = associated(evaluation_context%constitutive)
      provider_source_sink_active = associated(evaluation_context%source_sink)
      provider_root_sink_active = associated(evaluation_context%root_sink)
      provider_macropore_active = physical_config%macropore_active .and. associated(evaluation_context%macropore)
      if (physical_config%macropore_active .and. .not. provider_macropore_active) &
           error stop 'HeadCalc: active explicit macropore route requires provider'
      if (.not. provider_constitutive_active) error stop 'HeadCalc: explicit constitutive provider required'
      provider_point_conductivity_supported = evaluation_context%constitutive%supports_point_conductivity()
      if (.not. provider_source_sink_active) error stop 'HeadCalc: explicit source/sink provider required'
      if (provider_root_sink_active .and. SwKimpl /= 0) &
           error stop 'HeadCalc: root-sink provider requires swkimpl=0 in F-SI11'
   end if
   ! A legacy process shell can supply an explicit constitutive owner without
   ! transferring its root/top/drainage or accepted-state ownership.
   if (legacy_state_binding .and. present(evaluation_context)) then
      provider_constitutive_active = associated(evaluation_context%constitutive)
      if (provider_constitutive_active) &
           provider_point_conductivity_supported = evaluation_context%constitutive%supports_point_conductivity()
      if (present(numerical_config)) consistent_provider_conductivity = numerical_config%consistent_provider_conductivity
      if (consistent_provider_conductivity .and. .not. provider_constitutive_active) &
           error stop 'HeadCalc: consistent legacy conductivity requires its explicit physical provider'
   end if
   if (picard_conductivity_iteration) then
      if (legacy_state_binding .or. .not. provider_constitutive_active .or. SwKimpl /= 0) &
           error stop 'HeadCalc: Picard conductivity requires explicit constitutive provider and swkimpl=0'
   end if
   if (.not. legacy_state_binding .and. present(evaluation_context) .and. present(boundary_conditions)) then
      provider_top_active = associated(evaluation_context%top_boundary) .and. &
                            boundary_conditions%top_mode == FSI_TOP_MODE_EXPLICIT_FLUX
      provider_dynamic_top_active = associated(evaluation_context%dynamic_top_boundary) .and. &
                                    boundary_conditions%top_mode == FSI_TOP_MODE_DYNAMIC_PROVIDER
      if (boundary_conditions%top_mode == FSI_TOP_MODE_EXPLICIT_FLUX .and. .not. provider_top_active) &
           error stop 'HeadCalc: explicit-flux top mode requires fixed top-boundary provider'
      if (boundary_conditions%top_mode == FSI_TOP_MODE_DYNAMIC_PROVIDER .and. .not. provider_dynamic_top_active) &
           error stop 'HeadCalc: dynamic top mode requires dynamic top-boundary provider'
      if (boundary_conditions%matrix_source_area_partition) then
         if (.not. provider_dynamic_top_active .or. .not. provider_macropore_active) &
              error stop 'HeadCalc: matrix source partition requires dynamic top and macropore providers'
      end if
   end if
   ! These choices depend only on this call's immutable configuration/provider.
   ! They are not state caches and are resolved anew for every solve/rollback.
   scale_matrix_area = matrix_area_scaling_active()
   provider_runoff_resolved = .false.
   if (present(fsi_workspace)) then
      fsi_ws => fsi_workspace
   else
      fsi_ws => local_fsi_workspace
   end if
   call prepare_reference_workspace_for_solve(fsi_ws, numnod)
   fsi_ws%converged_physical_trial_receipt = physical_trial_receipt_t()
   receipt_context = hydraulic_evaluation_context_t()
   receipt_numerical = soil_water_numerical_config_t()
   candidate_receipt = physical_trial_receipt_t()
   receipt_refused = .false.
   if (present(evaluation_context)) receipt_context = evaluation_context
   if (present(numerical_config)) receipt_numerical = numerical_config
   if (.not. physical_trial_receipt_policy_valid(receipt_context, receipt_numerical)) then
      call refuse_physical_trial_receipt()
      return
   end if
   receipt_active = associated(receipt_context%physical_trial_receipt)
   if (legacy_state_binding .and. receipt_active) then
      legacy_receipt_origin = state
      legacy_receipt_history = hist
      legacy_receipt_surface_rates = [epd,reva,runon]
      legacy_receipt_origin_ready = .true.
   end if
   receipt_polish_remaining = receipt_numerical%physical_trial_receipt_polish_iterations
   ! Inactive optional physics must not allocate or initialize node arrays.
   ! Active providers retain their original call-local zeroed workspace.
   if (provider_macropore_active) then
      allocate(provider_macropore_exchange(numnod),provider_macropore_dqdh(numnod))
      provider_macropore_exchange=0.0d0
      provider_macropore_dqdh=0.0d0
   end if
   ctx%diagnostics%headcalc_calls = ctx%diagnostics%headcalc_calls + 1

!  reset some variables at the start of a new day
   if (fldaystart) then
      hist%flwarn = .TRUE.
      hist%iwarn  = 0
   end if
 
!  summation of fsi_ws%sink terms (constant for the current time step)
   iBackTr        = 0
   if (provider_source_sink_active) then
      call evaluation_context%source_sink%evaluate(state%h(1:numnod), state%theta(1:numnod), &
           fsi_ws%source(1:numnod), fsi_ws%sink(1:numnod))
   else
      do i = 1, numnod
         fsi_ws%sink(i) = 0.0d0
         do j = 1, nrlevs
            fsi_ws%sink(i) = fsi_ws%sink(i) + qdra(j,i)
         end do
      end do
      fsi_ws%source(1:numnod) = qssdi(1:numnod)
   end if
   if (provider_root_sink_active) then
      call evaluation_context%root_sink%evaluate(state%h(1:numnod), state%theta(1:numnod), &
           fsi_ws%provider_root_sink(1:numnod))
   end if

!  special case: groundwater level specified
   if (swbotb == 1.and.provider_constitutive_active) then
      ! Original mode1 requires theta_s and K_s at the prescribed water table.
      ! Obtain both from the active owner; legacy global COFGEN is unrelated
      ! to an explicit column's hydraulic configuration.
      allocate(groundwater_saturated_theta(numnod),groundwater_saturated_k(numnod))
      call evaluation_context%constitutive%evaluate(spread(0.0d0,1,numnod), &
           groundwater_saturated_theta,groundwater_saturated_k, &
           fsi_ws%provider_capacity,fsi_ws%provider_dkdh)
      ctx%diagnostics%constitutive_evaluations=ctx%diagnostics%constitutive_evaluations+1
   end if
   if (swbotb == 1) then
      state%fllowgwl = .FALSE.
      if (state%gwlinp >= grid_z(1)-1.0d-4) then

         ! This legacy analytical shortcut has no qualified same-candidate
         ! receipt/linearization observation. An explicitly requested receipt
         ! must not silently disappear, nor publish an unobserved candidate.
         ! Absence preserves the existing analytical route unchanged.
         if (receipt_active) then
            call refuse_physical_trial_receipt()
            return
         end if

         state%q0 = (nraidt+nird+melt)*(1.0d0-macropore_surface_fraction()) + runon - reva - epd
         call pondrunoff_state_bridge()
         q1 = - state%q0 + (state%pond - state%pondm1)/dt + state%runots/dt
         state%theta(1) = watcon(1,state%gwlinp)
         state%kmean(1) = hconduc(1,state%gwlinp,state%theta(1),rfcp(1))
!        in case of static macropores FrArMtrx < 1
         if (scale_matrix_area) state%kmean(1) = matrix_fraction(1) * state%kmean(1)

         fsi_ws%vertical_flux(1) = q1
         do i = 1, numnod
            fsi_ws%vertical_flux(i+1) = fsi_ws%vertical_flux(i) + grid_dz(i)*matrix_fraction(i)*(state%theta(i)-state%thetm1(i)) / dt + fsi_ws%sink(i) - fsi_ws%source(i) + root_sink_term(i) 
         end do
         state%qbot = fsi_ws%vertical_flux(numnod+1)
         state%h(1) = state%gwlinp + grid_disnod(1)*(fsi_ws%vertical_flux(1)/state%kmean(1) + 1.0d0)
         do i = 2, numnod
            state%h(i) = state%h(i-1) + grid_disnod(i)*(fsi_ws%vertical_flux(i)/state%kmean(i) + 1.0d0)    ! gaat dit goed: immers state%kmean(i) nog behorend bij oude tijd???, maar state%k(1) werd wel eerst opnieuw berekend
         end do

!        special case: SwKimpl = 1
         if (SwKimpl == 1) then
            do i = 1, numnod
               state%k(i) = hconduc(i,state%h(i),state%theta(i),rfcp(i))
               if (scale_matrix_area) state%k(i) = matrix_fraction(i) * state%k(i)
               if (i > 1) then
                  state%kmean(i)=hcomean(swkmean,state%k(i-1),state%k(i),grid_dz(i-1),grid_dz(i), i, state%h(i-1), state%h(i))
               end if
            end do
            state%kmean(numnod+1) = state%k(numnod)                  
         end if
         !call calcgwl () replaced to call soilwater(3)
!        ready
         if (legacy_state_binding) call publish_legacy_state(state)
         return
      else
         NN = 0
         ! Fortran does not guarantee short-circuit evaluation. Never read
         ! z(numnod+1) when the prescribed table lies below the profile.
         do while (NN < numnod)
            if (grid_z(NN+1) <= state%gwlinp) exit
            NN = NN + 1
         end do
         state%fllowgwl = NN == numnod
         if (.not.state%fllowgwl) then
!           groundwater within soil profile
            if (NN > 0) then
            if ((grid_z(NN)-state%gwlinp) < 1.0d-4) then
!              difference state%gwlinp with node to small to calculate gradient properly
               state%gwlinp = grid_z(NN)
               NN     = NN-1
            end if
            end if
         else
!           groundwater below soil profile
            state%fllowgwl = .TRUE.
            state%hbot     = state%gwlinp - grid_z(numnod) + 0.5d0*grid_dz(numnod)
         end if
      end if

   else
!     for all other swbotb cases
      NN = numnod
      if (swbotb == 9) NN = numnod - 1
   end if

   ! Preserve every successful ordinary solve. Only a failed solve entering
   ! desaturation at a machine-near-zero head gets one bounded damped restart.
   corner_retry_active = .false.
   warm_probe_pending=.false.;cold_probe_pending=.false.
   if(present(numerical_config))then
      if(numerical_config%reuse_trial_head.and.consistent_provider_conductivity.and. &
         provider_dynamic_top_active.and.swmacro==0) &
        warm_probe_pending=any(state%h/=state%hm1)
   end if
   corner_retry_available = consistent_provider_conductivity .and. provider_dynamic_top_active .and. swmacro == 0
   if (corner_retry_available) then
      corner_retry_available = any(state%hm1 >= 0.0d0 .and. state%hm1 <= sqrt(epsilon(1.0d0)))
      if (corner_retry_available) corner_entry_state = state
   end if
   picard_corner_available = picard_corner_restart_admitted()
   picard_corner_active = .false.
   if (picard_corner_available) picard_corner_entry = state
   saturated_flux_available = saturated_flux_restart_admitted()
   saturated_flux_active = .false.
   saturated_flux_seed = .false.
   saturation_contact_trial = .false.
   saturation_contact_tried = .false.
   saturation_contact_available=saturation_contact_admitted()
   if (saturation_contact_available) saturation_contact_entry=state
900 continue

!  reset conductivities (state%k, state%kmean) to time level t
   if (provider_constitutive_active) then
      ctx%diagnostics%constitutive_evaluations = ctx%diagnostics%constitutive_evaluations + 1
      ctx%diagnostics%constitutive_initial_full_evaluations = &
           ctx%diagnostics%constitutive_initial_full_evaluations + 1
      call evaluation_context%constitutive%evaluate(state%h(1:numnod), fsi_ws%provider_theta, fsi_ws%provider_k, &
           fsi_ws%provider_capacity, fsi_ws%provider_dkdh)
      provider_tuple_valid = .true.
      provider_tuple_from_candidate = .false.
      state%k(1:numnod) = fsi_ws%provider_k(1:numnod)
   else
      do i = 1, numnod
         state%k(i) = hconduc(i,state%h(i),state%theta(i),rfcp(i))
      end do
   end if
   do i = 1, numnod
      if (scale_matrix_area) state%k(i) = matrix_fraction(i) * state%k(i)
      if (i > 1)         state%kmean(i) = hcomean(swkmean,state%k(i-1),state%k(i),grid_dz(i-1),grid_dz(i), i, state%h(i-1), state%h(i))
   end do
   state%kmean(numnod+1) = state%k(numnod)

!  lower and upper diagnal elements
   if (SwKimpl == 0) then
      do i = 2, numnod
         fsi_ws%dfdh_upper(i)   = - state%kmean(i)  /grid_disnod(i)
         fsi_ws%dfdh_lower(i-1) = fsi_ws%dfdh_upper(i)
      end do
   end if

!  gradient in state%h
   do i = 2, NN
      fsi_ws%head_gradient(i) = (state%h(i-1)-state%h(i))/grid_disnod(i) + 1.0d0
   end do

   if (saturated_flux_seed) then
      saturated_flux_seed = .false.
      call seed_saturated_flux_guess(saturated_flux_seed_ok)
      if (.not. saturated_flux_seed_ok) then
         state = saturated_flux_entry
         state%fldecdt = .true.
         ctx%control%request_dt_reduction = .true.
         return
      end if
      provider_tuple_valid = .true.
      provider_tuple_from_candidate = .true.
      do i = 2, NN
         fsi_ws%head_gradient(i) = (state%h(i-1)-state%h(i))/grid_disnod(i) + 1d0
      end do
   end if

!  calculate vector fsi_ws%residual (first time)
   call vector_F(1)
   ! Select an origin already at the contact consistently before the
   ! ill-conditioned Newton system can take compiler-dependent paths.
   if (saturation_contact_available .and. .not.saturation_contact_tried .and. &
       minval(state%hm1(1:NN)) >= -sqrt(sqrt(epsilon(1d0)))) then
      saturation_contact_tried=.true.
      saturation_contact_entry=state
      call seed_closed_contact(saturation_contact_ok)
      if (.not.saturation_contact_ok) then
         state=saturation_contact_entry
         call seed_saturation_contact(saturation_contact_ok)
      end if
      if (saturation_contact_ok) then
         saturation_contact_trial=.true.
      else
         state=saturation_contact_entry
      end if
      goto 900
   end if
   if (saturation_contact_trial) then
      if (typed_bottom_invalid .or. .not.all(ieee_is_finite(fsi_ws%residual(1:NN))) .or. &
          maxval(abs(dt*fsi_ws%residual(1:NN))) > CritDevBalCp .or. &
          abs(dt*sum(fsi_ws%residual(1:NN))) > CritDevBalTot) then
         state%fldecdt=.true.
         ctx%control%request_dt_reduction=.true.
         return
      end if
   end if
   if (saturated_flux_available .and. .not. saturated_flux_active) then
      saturated_flux_target = dt*sum(fsi_ws%residual(1:NN))
      saturated_flux_available = .not. state%ftoph .and. saturated_flux_target > 0d0 .and. &
           ieee_is_finite(saturated_flux_target) .and. all(state%theta(1:NN) == state%thetm1(1:NN))
      if (saturated_flux_available) saturated_flux_entry = state
   end if
   if (typed_bottom_invalid) then
      state%fldecdt=.true.
      ctx%control%request_dt_reduction=.true.
      return
   end if

!  initial estimate of fsi_ws%residual inner product
   sumold = 0.5d0 * dot_product(fsi_ws%residual(1:NN), fsi_ws%residual(1:NN))
   ! Evaluate both initial residuals before spending Newton iterations on a
   ! predictor. Only a substantially better guess receives the warm budget.
   ! These are candidate evaluations, never changed physical storage origins.
   if(warm_probe_pending)then
      warm_probe_state=state;warm_probe_norm=sumold
      state%h=state%hm1;state%theta=state%thetm1
      state%pond=state%pondm1;state%gwl=state%gwlm1
      warm_probe_pending=.false.;cold_probe_pending=.true.
      goto 900
   end if
   if(cold_probe_pending)then
      cold_probe_pending=.false.
      if(warm_probe_norm<0.01d0*sumold)then
         state=warm_probe_state
         goto 900
      end if
      state%fldecdt=.true.;ctx%control%request_dt_reduction=.true.
      ctx%diagnostics%internal_retries=ctx%diagnostics%internal_retries+1
      return
   end if

!  start iteration loop, MaxIt specified in the input
   MaxIt1 = MaxIt
   ! The explicit typed route owns its numerical request; an ambient legacy
   ! minimum-step flag must neither select its path nor be mutated on retry.
   if (legacy_state_binding .and. fldtmin) MaxIt1 = 2*MaxIt
   if (legacy_state_binding) then
      if (fldecmprat) MaxIt1 = 2*MaxIt
   else if (swmacro == 1) then
      if (fldecmprat) MaxIt1 = 2*MaxIt
   end if
   sump = 0.d0
   do solver_numbit = 1, MaxIt1
      state%numbit = solver_numbit
      ctx%diagnostics%nonlinear_iterations = ctx%diagnostics%nonlinear_iterations + 1

!     store fsi_ws%old_head and get moiscap
      do i = 1, NN
         fsi_ws%old_head(i) = state%h(i)
      end do
      if (saturation_contact_trial) then
         sum1=sum(fsi_ws%residual(1:NN))
         sump=sumold
         Fmax=maxval(abs(fsi_ws%residual(1:NN)))
         goto 1
      end if
      if (provider_constitutive_active) then
         if (.not. provider_tuple_valid) then
            if (provider_tuple_from_candidate .and. SwKimpl == 0) then
               ctx%diagnostics%constitutive_capacity_only_evaluations = &
                    ctx%diagnostics%constitutive_capacity_only_evaluations + 1
               call evaluation_context%constitutive%evaluate_demand(state%h(1:numnod), CONSTITUTIVE_DEMAND_CAPACITY, &
                    fsi_ws%provider_theta, fsi_ws%provider_k, fsi_ws%provider_capacity, fsi_ws%provider_dkdh)
               provider_tuple_valid = .true.
            else
               ctx%diagnostics%constitutive_evaluations = ctx%diagnostics%constitutive_evaluations + 1
               call evaluation_context%constitutive%evaluate(state%h(1:numnod), fsi_ws%provider_theta, fsi_ws%provider_k, &
                    fsi_ws%provider_capacity, fsi_ws%provider_dkdh)
               provider_tuple_valid = .true.
               provider_tuple_from_candidate = .false.
            end if
         else if (provider_tuple_from_candidate) then
            ctx%diagnostics%constitutive_candidate_capacity_reuses = &
                 ctx%diagnostics%constitutive_candidate_capacity_reuses + 1
         end if
         state%dimoca(1:NN) = fsi_ws%provider_capacity(1:NN)
      else
         do i = 1, NN
            state%dimoca(i) = moiscap(i, state%h(i))
         end do
      end if

!     special case: SwKimpl = 1
      if (SwKimpl == 1.or.consistent_provider_conductivity) then
         do i = 1, NN
            if(consistent_provider_conductivity)then
               fsi_ws%dconductivity_dhead(i)=fsi_ws%provider_dkdh(i)
            else
               fsi_ws%dconductivity_dhead(i)= dhconduc(i,state%h(i),state%theta(i),state%dimoca(i),rfcp(i))
            end if
            if (scale_matrix_area) fsi_ws%dconductivity_dhead(i) = matrix_fraction(i) * fsi_ws%dconductivity_dhead(i)
         end do
         do i = 2, NN
            fsi_ws%dfdh_upper(i)   = - state%kmean(i) / grid_disnod(i)
            fsi_ws%dfdh_lower(i-1) = fsi_ws%dfdh_upper(i)
         end do
      end if

!     incorporate Jacobian information in coefficient matrix elements
      ctx%diagnostics%jacobian_builds = ctx%diagnostics%jacobian_builds + 1
      call jacobian_F()
      if (receipt_refused) return
      if(typed_bottom_invalid)then
         state%fldecdt=.true.
         ctx%control%request_dt_reduction=.true.
         return
      end if

!     solve the tridiagonal matrix
      if(storage_rank>0.and.fsi_ws%tridag_factorization_capture_active)then
         ! A captured tridiagonal factor cannot represent this full Jacobian.
         state%fldecdt=.true.;ctx%control%request_dt_reduction=.true.;return
      end if
      ctx%diagnostics%linear_solves = ctx%diagnostics%linear_solves + 1
      if(storage_rank>0)then
         call reference_tridag_low_rank(NN,fsi_ws%dfdh_upper,fsi_ws%dfdh_main,fsi_ws%dfdh_lower, &
              fsi_ws%residual,storage_left(1:NN,:),storage_right(1:NN,:),fsi_ws%delta_head,fsi_ws%tridag_gamma,ierror,storage_additional_solves)
         ctx%diagnostics%linear_solves=ctx%diagnostics%linear_solves+storage_additional_solves
         if(ierror/=0)then
            ! Never silently fall back to a matrix which drops shared storage.
            state%fldecdt=.true.;ctx%control%request_dt_reduction=.true.;return
         end if
      else
      call reference_tridag(NN, fsi_ws%dfdh_upper, fsi_ws%dfdh_main, fsi_ws%dfdh_lower, &
           fsi_ws%residual, fsi_ws%delta_head, fsi_ws%tridag_gamma, ierror, &
           capture_in_gamma_requested=fsi_ws%tridag_factorization_capture_active)
      end if

!     in the rare case that TRIDAG fails, use alternative solution
      if (ierror /= 0) then
         call dtdpst ('year-month-day', t1900+1.001d0, datetime)
         write(cval,'(I10)') i_instance
         message = cval//' Tri-band matrix in HeadCalc appeared to be singular at '//adjustl(trim(datetime))//' Alternative SOLVER chosen'
         if (.NOT.canonical_trial) call swap_warning ('headcalc', message)
         ctx%diagnostics%alternative_solver_calls = ctx%diagnostics%alternative_solver_calls + 1
         call alternative_solver()
      end if

!     back tracking cycle
      factor = 1.0d0
      do itry = 1, MaxBackTr
         iBackTr = iBackTr + 1
         ctx%diagnostics%backtracking_attempts = ctx%diagnostics%backtracking_attempts + 1
!        factor reduces the change of state%h (fsi_ws%delta_head) calculated as a full Newton Raphson step

!        update state%h
         if (legacy_state_binding .and. fldtmin .AND. state%numbit > MaxIt .and. .not.consistent_provider_conductivity) then
            factmax = 0.0d0
            do i = 1, NN
               if (dabs(fsi_ws%old_head(i) ) < 1.0d0 ) then
                  factmax = max(factmax, dabs(fsi_ws%delta_head(i))) 
               else
                  factmax = max(factmax, dabs(fsi_ws%delta_head(i) / fsi_ws%old_head(i)))
               end if
            end do
            ! A zero Newton correction needs no damping. It can still fail a
            ! separate physical receipt; do not divide by zero at the floor.
            factmax1 = 1.0d0
            if (factmax > 0.0d0) factmax1 = min(1.0d0, 1.0d0 / factmax)
            do i = 1, NN
               state%h(i) = fsi_ws%old_head(i) - fsi_ws%delta_head(i) * factmax1
            end do
         else
            do i = 1, NN
               state%h(i) = fsi_ws%old_head(i) - factor * fsi_ws%delta_head(i)
            end do
         end if

         if (corner_retry_active) then
            ! Enter the unsaturated side without a finite negative overshoot
            ! at the Mualem corner. The one-cm scale is the existing absolute
            ! head normalization. This damps trial iterates only; the original
            ! residual, balance and convergence tests still decide acceptance.
            do i = 1, NN
               if (state%hm1(i) >= 0.0d0 .and. state%hm1(i) <= sqrt(epsilon(1.0d0)) .and. &
                   fsi_ws%old_head(i) >= 0.0d0 .and. state%h(i) < 0.0d0 .and. state%h(i) > -1.0d0) &
                    state%h(i) = -abs(state%h(i))**3
            end do
         end if

!        update state%theta
         if (provider_constitutive_active) then
            provider_tuple_valid = .false.
            ctx%diagnostics%constitutive_evaluations = ctx%diagnostics%constitutive_evaluations + 1
            if (SwKimpl == 0 .and. .not.consistent_provider_conductivity .and. .not.picard_conductivity_iteration .and. swbotb /= 7 .and. swbotb /= -2) then
               ctx%diagnostics%constitutive_candidate_demand_evaluations = &
                    ctx%diagnostics%constitutive_candidate_demand_evaluations + 1
               call evaluation_context%constitutive%evaluate_demand(state%h(1:numnod), &
                    CONSTITUTIVE_DEMAND_WATER_CONTENT, fsi_ws%provider_theta, fsi_ws%provider_k, &
                    fsi_ws%provider_capacity, fsi_ws%provider_dkdh)
            else if (SwKimpl == 0 .and. .not.consistent_provider_conductivity .and. .not.picard_conductivity_iteration .and. (swbotb == 7 .or. swbotb == -2) .and. &
                     provider_point_conductivity_supported) then
               ctx%diagnostics%constitutive_candidate_demand_evaluations = &
                    ctx%diagnostics%constitutive_candidate_demand_evaluations + 1
               call evaluation_context%constitutive%evaluate_demand(state%h(1:numnod), &
                    CONSTITUTIVE_DEMAND_WATER_CONTENT, fsi_ws%provider_theta, fsi_ws%provider_k, &
                    fsi_ws%provider_capacity, fsi_ws%provider_dkdh)
               call evaluation_context%constitutive%evaluate_point_conductivity(NN, state%h(NN), &
                    fsi_ws%provider_theta(NN), fsi_ws%provider_k(NN), provider_point_conductivity_available)
               if (.not. provider_point_conductivity_available) then
                  ctx%diagnostics%constitutive_candidate_full_evaluations = &
                       ctx%diagnostics%constitutive_candidate_full_evaluations + 1
                  call evaluation_context%constitutive%evaluate(state%h(1:numnod), fsi_ws%provider_theta, &
                       fsi_ws%provider_k, fsi_ws%provider_capacity, fsi_ws%provider_dkdh)
                  provider_tuple_valid = .true.
               end if
            else
               ctx%diagnostics%constitutive_candidate_full_evaluations = &
                    ctx%diagnostics%constitutive_candidate_full_evaluations + 1
               call evaluation_context%constitutive%evaluate(state%h(1:numnod), fsi_ws%provider_theta, fsi_ws%provider_k, &
                    fsi_ws%provider_capacity, fsi_ws%provider_dkdh)
               provider_tuple_valid = .true.
            end if
            provider_tuple_from_candidate = .true.
            state%theta(1:NN) = fsi_ws%provider_theta(1:NN)
         else
            do i = 1, NN
               state%theta(i) = watcon(i,state%h(i))
            end do
         end if

!        Modified Picard: refresh physical conductivity at each candidate while
!        retaining the SwKimpl=0 matrix (no legacy derivative/root calls).
         if (picard_conductivity_iteration) then
            state%k(1:numnod)=fsi_ws%provider_k(1:numnod)
            do i=1,numnod
               if (scale_matrix_area) state%k(i)=matrix_fraction(i)*state%k(i)
               if (i>1)state%kmean(i)=hcomean(swkmean,state%k(i-1),state%k(i),grid_dz(i-1),grid_dz(i), &
                    i,state%h(i-1),state%h(i))
            end do
            state%kmean(numnod+1)=state%k(numnod)
            do i=2,numnod
               fsi_ws%dfdh_upper(i)=-state%kmean(i)/grid_disnod(i)
               fsi_ws%dfdh_lower(i-1)=fsi_ws%dfdh_upper(i)
            end do
         end if
!        update gradient in state%h
         do i = 2, NN
            fsi_ws%head_gradient(i) = (state%h(i-1)-state%h(i))/grid_disnod(i) + 1.0d0
         end do

!        special case: update state%k and state%kmean if SwKimpl = 1
         if (SwKimpl == 1.or.consistent_provider_conductivity) then
            if(SwKimpl==1)call Rootextraction(2)
            do i = 1, NN
               if(consistent_provider_conductivity)then
                  state%k(i)=fsi_ws%provider_k(i)
               else
                  state%k(i) = hconduc(i,state%h(i),state%theta(i),rfcp(i))
               end if
               if (scale_matrix_area) state%k(i) = matrix_fraction(i) * state%k(i)
               if (i > 1) then
                  state%kmean(i) = hcomean(swkmean, state%k(i-1), state%k(i), grid_dz(i-1), grid_dz(i), i, state%h(i-1), state%h(i))
               end if
            end do
            state%kmean(NN+1) = state%k(NN)
         end if

!        re-calculate fsi_ws%residual-function
         call vector_F(2)
         if (typed_bottom_invalid) then
            state%fldecdt=.true.
            ctx%control%request_dt_reduction=.true.
            return
         end if

!        calculate maximum deviation per compartment and new inner product
         sump = 0.5d0 * dot_product(fsi_ws%residual(1:NN), fsi_ws%residual(1:NN))
         sum1 = sum(fsi_ws%residual(1:NN))
         Fmax = maxval(dabs(fsi_ws%residual(1:NN)))

!        test for iteration progress, if Newton-step is too large: reduce dh by multiplication factor
         if (sump < sumold .OR. Fmax < CritDevBalCp) goto 1
         factor = factor / 3.0d0

      end do
 1    continue

      if (present(numerical_config)) then
         if (numerical_config%abort_failed_line_search .and. consistent_provider_conductivity .and. &
             provider_dynamic_top_active .and. .not. provider_macropore_active .and. swbotb == 7 .and. swkmean == 1) then
            ! No line-search candidate improved the residual or met the
            ! compartment gate. End this phase through the original corner
            ! restart / immutable-origin retry path below, never accept it.
            if (itry > MaxBackTr .and. sump >= sumold .and. Fmax >= CritDevBalCp) exit
         end if
      end if

!     check on convergence of solution

      call check_candidate_convergence()

!     implemented to improve iteration performance in case of macropores
      if (dt < 0.01d0 .AND. macropore_iteration_policy_active() .AND. .NOT.flnonconv3) then
         flok = .TRUE.
         if (dt > 10.d0*dtmin) then
            do i = 1, macropore_iteration_last_node()
               if (state%h(i) > 0.0d0 .AND. fsi_ws%nonconverged_balance(i) .AND. fsi_ws%nonconverged_head(i)) flok = .FALSE.
            end do
         else
            continue
         end if
         if (flok) then
            if (.NOT.fsi_ws%unsaturated_flags(1)) then
               fsi_ws%unsaturated_flags(1) = .TRUE.
            else if (.NOT. fsi_ws%unsaturated_flags(2)) then
               fsi_ws%unsaturated_flags(2) = .TRUE.
            else
               fsi_ws%unsaturated_flags(3) = .TRUE.                 
            end if
         else
            fsi_ws%unsaturated_flags(1:3) = .FALSE.
         end if
      end if

      ! The frozen-source solve is only a provisional candidate. Reevaluate
      ! the complete coupling at exactly these heads before any success return.
      ! The original conductivity policy, criteria and iteration budget remain
      ! unchanged. A failed fresh check resumes Newton with current rates.
      if (swmacro == 1 .or. provider_macropore_active) then
         if (.not.ieee_is_finite(sum1)) flnonconv = .true.
         if (.not.flnonconv .and. dabs(sum1) <= CritDevBalTot) then
            fsi_ws%unsaturated_flags(1:3) = .false.
            call vector_F(1)
            if (typed_bottom_invalid) then
               state%fldecdt=.true.
               ctx%control%request_dt_reduction=.true.
               return
            end if
            sump = 0.5d0*dot_product(fsi_ws%residual(1:NN),fsi_ws%residual(1:NN))
            sum1 = sum(fsi_ws%residual(1:NN))
            Fmax = maxval(abs(fsi_ws%residual(1:NN)))
            call check_candidate_convergence()
            if (any(.not.ieee_is_finite(fsi_ws%residual(1:NN))) .or. typed_bottom_invalid) flnonconv = .true.
         end if
      end if

      if (saturation_contact_trial) then
         if (abs(dt*sum1)>CritDevBalTot) flnonconv=.true.
      else
         if (dabs(sum1) > CritDevBalTot) flnonconv = .TRUE.
      end if

!     save sump voor next iteration
      sumold = sump

      ! This opt-in observation sees the final physical candidate, before any
      ! successful-step macro history/counters or accepted publication changes.
      if (.not. flnonconv .and. receipt_active) then
         call resolve_final_bottom_candidate()
         if (.not. physical_trial_receipt_converged()) then
            if (receipt_refused) return
            flnonconv = .true.
         end if
      end if

      if (.NOT.flnonconv) then      ! convergence has been reached
         if (provider_constitutive_active .and. provider_tuple_from_candidate) then
            ctx%diagnostics%constitutive_candidate_terminal_evaluations = &
                 ctx%diagnostics%constitutive_candidate_terminal_evaluations + 1
         end if
     
!        special case for macropores
         if (swmacro == 1) then
            FlDecMpRat = .FALSE.
            if (IDecMpRat > 0) then
               if (hist%nstep < 10) then
                  hist%nstep = hist%nstep + 1
               end if
               if (dt > state%dtold .OR. hist%nstep >= 10) then
                  state%dtold = dt
                  hist%nstep = 0
                  IDecMpRat = IDecMpRat - 1
               end if
            end if
         end if

!        The opt-in receipt already finalized this same physical candidate.
         if (.not. receipt_active) call resolve_final_bottom_candidate()

!        calculate new groundwater level
         !call calcgwl () replaced to call soilwater(3)

!        recording of number of iteration steps needed
         state%itnumb(min(100,state%numbit),1) = state%itnumb(min(100,state%numbit),1) + 1 
         state%itnumb(min(100,state%numbit),2) = state%itnumb(min(100,state%numbit),2) + iBackTr 

         ctx%control%last_numbit = state%numbit
         if (receipt_active) fsi_ws%converged_physical_trial_receipt = candidate_receipt
         ! Publish a diagnostic only on a genuinely converged HeadCalc path.
         ! Reject an intermediate or inconsistent dynamic boundary evaluation.
         if (present(accepted_top_result) .and. provider_dynamic_top_active) then
            if (provider_dynamic_top_result%status == SW_TOP_BOUNDARY_AVAILABLE .and. &
                provider_dynamic_top_result%runoff_resolved .and. &
                ieee_is_finite(provider_dynamic_top_result%runoff_depth) .and. &
                ieee_is_finite(provider_dynamic_top_result%ponded_water_evaporation) .and. &
                ieee_is_finite(provider_dynamic_top_result%bare_soil_evaporation)) then
               if (abs(provider_dynamic_top_result%candidate_ponding_depth-state%pond) <= &
                   128d0*epsilon(1d0)*max(1d0,abs(state%pond)) .and. &
                   abs(provider_dynamic_top_result%runoff_depth-state%runots) <= &
                   128d0*epsilon(1d0)*max(1d0,abs(state%runots)) .and. &
                   abs(provider_dynamic_top_result%actual_top_flux-state%qtop) <= &
                   128d0*epsilon(1d0)*max(1d0,abs(state%qtop))) then
                  accepted_top_result = provider_dynamic_top_result
               end if
            end if
         end if
         if (legacy_state_binding) call publish_legacy_state(state)
         return
      end if
      if (saturation_contact_trial) exit
   ! end do solver_numbit = 1, MaxIt1
   end do
   ! Preserve the legacy DO-variable value after normal loop exhaustion.
   state%numbit = solver_numbit

!  Convergence could not been reached
   if (saturation_contact_available .and. .not.saturation_contact_trial) then
      state=saturation_contact_entry
      call seed_saturation_contact(saturation_contact_ok)
      if (saturation_contact_ok) then
         saturation_contact_trial=.true.
         iBackTr=0
         ctx%diagnostics%internal_retries=ctx%diagnostics%internal_retries+1
         goto 900
      end if
      state=saturation_contact_entry
   end if
   if (picard_corner_available .and. .not. picard_corner_active) then
      ! Picard already evaluates candidate K(h) in this domain. Near h=0,
      ! omitting its steep slope can prevent convergence even as dt shrinks.
      ! Retry the SAME residual with the existing consistent Jacobian only
      ! after ordinary failure. Never change the physical storage origin.
      state = picard_corner_entry
      picard_corner_active = .true.
      consistent_provider_conductivity = .true.
      iBackTr = 0
      ctx%diagnostics%internal_retries = ctx%diagnostics%internal_retries + 1
      goto 900
   end if
   if (corner_retry_available .and. .not. corner_retry_active) then
      state = corner_entry_state
      corner_retry_active = .true.
      iBackTr = 0
      goto 900
   end if
   if (saturated_flux_available .and. .not. saturated_flux_active) then
      ! A saturated flux/flux column has no physical storage derivative.
      ! Try one mass-guided pressure-offset guess after ordinary failure.
      ! Original frozen K, storage origins and every acceptance gate survive.
      state = saturated_flux_entry
      saturated_flux_active = .true.
      saturated_flux_seed = .true.
      iBackTr = 0
      ctx%diagnostics%internal_retries = ctx%diagnostics%internal_retries + 1
      goto 900
   end if
   if(swbotb==1.and.dt<2d-5)then
      block
         character(8)::setting
         integer::env_status,worst
         call get_environment_variable('SWAP5_DIAG_GROUNDWATER',setting,status=env_status)
         if(env_status==0.and.trim(setting)=='1')then
            worst=maxloc(abs(fsi_ws%residual(:NN)),dim=1)
            write(*,*)'GW_NEWTON_FAILURE',dt,state%gwlinp,NN,state%numbit,worst, &
              maxval(abs(fsi_ws%residual(:NN))),maxval(abs(state%h(:NN)-fsi_ws%old_head(:NN))), &
              state%h(NN),state%hm1(NN),grid_z(NN)-state%gwlinp
         end if
      end block
   end if
   if (legacy_receipt_origin_ready) then
      ! The historical minimum-step escape may continue an unverified legacy
      ! solve. It cannot satisfy a selected physical receipt, even at the floor.
      call refuse_physical_trial_receipt()
      ctx%diagnostics%internal_retries = ctx%diagnostics%internal_retries + 1
      return
   end if
   if (.not.(legacy_state_binding .and. fldtmin)) then

!     reset soil state variables
      do j = 1, numnod
         state%h(j)     = state%hm1(j)
         state%theta(j) = state%thetm1(j)
      end do
      state%kmean(numnod+1) = state%k(numnod)
      state%gwl             = state%gwlm1
      state%pond            = state%pondm1

!     reset and continue iteration with smaller timestep!
      state%fldecdt = .TRUE.
      ctx%control%request_dt_reduction = .TRUE.
      ctx%diagnostics%internal_retries = ctx%diagnostics%internal_retries + 1

      if (legacy_state_binding) call publish_legacy_state(state)

      return
   else if (macropore_exchange_retry_available()) then
!     in case of macropores, retry with reduction of exchange fluxes with matrix
      IDecMpRat  = IDecMpRat + 1
      ctx%diagnostics%internal_retries = ctx%diagnostics%internal_retries + 1
      FlDecMpRat = .TRUE.
      state%dtold      = dt
      if (legacy_state_binding) fldtmin = .FALSE.

      if (legacy_state_binding) call publish_legacy_state(state)

      return
   else
!     write warning to screen and log file
      if (hist%flwarn) then
         hist%iwarn = hist%iwarn + 1
         call dtdpst('year-month-day,hour:minute:seconds',t1900,datetime)
         write(cval,'(I10)') i_instance
         message = cval//' No convergence was reached of Richards equation at '//datetime//' no more than 4 warnings per date - SWAP did continue!'
         if (.NOT.canonical_trial) call swap_warning ('headcalc', message)
         if (hist%iwarn > 3) hist%flwarn = .FALSE.  
      end if

!     continue without convergence !!!
      if (legacy_state_binding) call publish_legacy_state(state)
      return
   end if

contains

subroutine resolve_final_bottom_candidate()
!        special case swbotb = 1
         if (swbotb == 1 .AND. (.NOT.state%fllowgwl)) then
!           derive vertical flux profile in order to find state%qbot as a lower boundary condition for the saturated part of the soil system
            fsi_ws%vertical_flux(1) = state%qtop
            do i = NN+1, numnod
               if(provider_constitutive_active)then
                  state%theta(i)=groundwater_saturated_theta(i)
               else
                  state%theta(i) = cofgen(2,i)
               end if
            end do
            do i = 1, numnod
              fsi_ws%vertical_flux(i+1) = fsi_ws%vertical_flux(i) + grid_dz(i)*matrix_fraction(i)*(state%theta(i)-state%thetm1(i)) / dt + fsi_ws%sink(i) - fsi_ws%source(i) + root_sink_term(i)
            end do
            state%qbot = fsi_ws%vertical_flux(numnod+1)
!           state%h in saturated zone
            do i = NN+1, numnod
               state%h(i) = state%h(i-1) + grid_disnod(i)*(fsi_ws%vertical_flux(i)/state%kmean(i) + 1.0d0)
            end do
         end if
   
end subroutine resolve_final_bottom_candidate

subroutine refuse_physical_trial_receipt()
   ! Numerical refusal only: never publish the candidate physical state.
   receipt_refused = .true.
   call restore_rejected_legacy_receipt_origin()
   state%fldecdt = .true.
   ctx%control%request_dt_reduction = .true.
   if (legacy_state_binding) fldecdt = .true.
end subroutine refuse_physical_trial_receipt

subroutine restore_rejected_legacy_receipt_origin()
   ! Default historical execution is unchanged. For the selected receipt path,
   ! restore all fields of the existing legacy binding, its surface-rate outputs
   ! and accepted solver history before returning the numerical retry signal.
   ! Worker scratch/diagnostics remain trial-local. This does not claim rollback
   ! of additional root/macro processes outside the qualified fixed-K profile.
   if (.not. legacy_receipt_origin_ready) return
   state = legacy_receipt_origin
   call publish_legacy_state(state)
   epd = legacy_receipt_surface_rates(1)
   reva = legacy_receipt_surface_rates(2)
   runon = legacy_receipt_surface_rates(3)
   hist = legacy_receipt_history
   state%fldecdt = .true.
   fldecdt = .true.
end subroutine restore_rejected_legacy_receipt_origin

subroutine evaluate_physical_trial_observation()
   type(soil_water_top_boundary_result_t) :: observed_top
   logical :: top_matches
   integer :: node

   candidate_receipt = physical_trial_receipt_t()
   if (.not. allocated(receipt_candidate%pressure_head)) then
      allocate(receipt_candidate%pressure_head(numnod), receipt_candidate%water_content(numnod))
      allocate(receipt_root_rate(numnod))
   end if
   receipt_candidate%active_nodes = numnod
   receipt_candidate%pressure_head = state%h(1:numnod)
   receipt_candidate%water_content = state%theta(1:numnod)
   receipt_candidate%ponding_depth = state%pond
   ! As in the existing solve-result contract, groundwater_level is backend
   ! continuation metadata, not a separately recomputed head-derived diagnostic.
   receipt_candidate%groundwater_level = state%gwl
   observed_top = soil_water_top_boundary_result_t()
   observed_top%status = SW_TOP_BOUNDARY_AVAILABLE
   observed_top%actual_top_flux = state%qtop
   observed_top%surface_head = state%hsurf
   observed_top%candidate_ponding_depth = state%pond
   observed_top%runoff_depth = state%runots
   observed_top%surface_face_conductivity = state%kmean(1)
   observed_top%runoff_potential = state%flrunoff
   observed_top%regime = SW_TOP_BOUNDARY_REGIME_FLUX
   if (state%ftoph) observed_top%regime = SW_TOP_BOUNDARY_REGIME_HEAD
   if (provider_dynamic_top_active) then
      observed_top = provider_dynamic_top_result
      top_matches = .false.
      if (ieee_is_finite(observed_top%candidate_ponding_depth) .and. &
          ieee_is_finite(observed_top%actual_top_flux) .and. ieee_is_finite(observed_top%runoff_depth)) then
         top_matches = abs(observed_top%candidate_ponding_depth-state%pond) <= &
              128d0*epsilon(1d0)*max(1d0,abs(state%pond)) .and. &
              abs(observed_top%actual_top_flux-state%qtop) <= &
              128d0*epsilon(1d0)*max(1d0,abs(state%qtop)) .and. &
              abs(observed_top%runoff_depth-state%runots) <= &
              128d0*epsilon(1d0)*max(1d0,abs(state%runots))
      end if
      if (.not. top_matches) then
         observed_top%status = SW_TOP_BOUNDARY_UNAVAILABLE
         observed_top%carries_surface_mass_terms = .false.
      end if
   else if (legacy_state_binding) then
      observed_top%bare_soil_evaporation = reva
      observed_top%ponded_water_evaporation = epd
      observed_top%carries_surface_mass_terms = .true.
      observed_top%runoff_resolved = .true.
   end if
   do node = 1, numnod
      receipt_root_rate(node) = root_sink_term(node)
   end do
   call receipt_context%physical_trial_receipt%evaluate(receipt_candidate, observed_top, state%qbot, dt, &
        fsi_ws%source(1:numnod),fsi_ws%sink(1:numnod),receipt_root_rate,candidate_receipt)
end subroutine evaluate_physical_trial_observation

logical function physical_trial_receipt_converged() result(converged)
   converged = .false.
   call evaluate_physical_trial_observation()
   if (.not. candidate_receipt%available) then
      call refuse_physical_trial_receipt()
      return
   end if
   if (.not. ieee_is_finite(candidate_receipt%integrated_residual_cm)) then
      call refuse_physical_trial_receipt()
      return
   end if
   if (abs(candidate_receipt%integrated_residual_cm) > receipt_numerical%physical_trial_receipt_tolerance_cm) return
   if (receipt_polish_remaining > 0) then
      receipt_polish_remaining = receipt_polish_remaining - 1
      return
   end if
   converged = .true.
end function physical_trial_receipt_converged


subroutine check_candidate_convergence()
!     initialize flags
!     main flag for testing the convergence
      flnonconv = .FALSE.

!     flags introduced for debugging/macropore iteration policy
      if (macropore_iteration_policy_active()) then
         fsi_ws%nonconverged_balance(1:numnod) = .FALSE.
         fsi_ws%nonconverged_head(1:numnod) = .FALSE.
      end if
      flnonconv3 = .FALSE.

!     apply performance criteria per compartment
      do i = 1, NN

!        test for water balance deviation of soil compartments
         if (abs(fsi_ws%residual(i))*merge(dt,1d0,saturation_contact_trial) > CritDevBalCp) then
            if (macropore_iteration_policy_active()) fsi_ws%nonconverged_balance(i) = .TRUE.
            flnonconv     = .TRUE.
         end if

!        test for change of pressure head
         if (dabs(fsi_ws%old_head(i)) < 1.0d0) then
            if (abs(state%h(i)-fsi_ws%old_head(i) ) > CritDevh2Cp) then
               if (macropore_iteration_policy_active()) fsi_ws%nonconverged_head(i) = .TRUE.
               flnonconv     = .TRUE.
            end if
         else
            if (abs(state%h(i)-fsi_ws%old_head(i) )/abs(fsi_ws%old_head(i)) > CritDevh1Cp) then
               if (macropore_iteration_policy_active()) fsi_ws%nonconverged_head(i) = .TRUE.
               flnonconv     = .TRUE.
            end if
         end if

      end do

!     test for waterbalance of ponding layer
      if (provider_dynamic_top_active) then
         if (state%ftoph) state%qtop = -state%kmean(1)*((state%hsurf - state%h(1))/grid_disnod(1) + 1.0d0)
         if (.NOT.flnonconv .AND. pond_balance_option_allows()) then
            deviat = state%pond - state%pondm1 - provider_dynamic_top_result%net_potential_surface_flux*dt + &
                     state%runots - state%qtop * dt
            if (abs(deviat) > CritDevPondDt) then
               flnonconv3 = .TRUE.
               flnonconv  = .TRUE.
            end if
         end if
      else if (state%ftoph) then
         state%qtop = -state%kmean(1)*((state%hsurf - state%h(1))/grid_disnod(1) + 1.0d0)
         if (.NOT.flnonconv .AND. pond_balance_option_allows()) then
            deviat = state%pond - state%pondm1 + epd*dt + reva*dt - (nraidt+nird+Melt)*dt - runon*dt + state%runots - state%qtop * dt
            if (abs(deviat) > CritDevPondDt) then
               flnonconv3 = .TRUE.
               flnonconv  = .TRUE.
            end if
         end if
      end if

!     in case of macropores
      if (swmacro == 1) then
         if (IcTopMp == 1) then
            deviat = state%pond - state%pondm1 + epd*dt + reva*dt - (nraidt+nird+Melt)*dt - runon*dt + state%runots - state%qtop * dt + macropore_surface_fraction() * (nraidt+nird+Melt)*dt + QMpLatSs
            if (abs(deviat) > CritDevPondDt) then
               flnonconv3 = .TRUE.
               flnonconv  = .TRUE.
            end if
         end if
         if (fldecMPmbf) flnonconv = .TRUE.
      end if


end subroutine check_candidate_convergence

! A prescribed flux pair has a pressure gauge at complete saturation.
! Consider the zero-head contact only after ordinary Newton failure.
logical function saturation_contact_admitted() result(ok)
   ok=.false.
   if (legacy_state_binding .or. .not.provider_constitutive_active .or. .not.provider_top_active) return
   if (provider_dynamic_top_active .or. provider_macropore_active .or. scale_matrix_area) return
   if (swmacro/=0 .or. swbotb/=2 .or. swkimpl/=0 .or. swkmean/=1 .or. NN/=numnod) return
   if (fsi_ws%tridag_factorization_capture_active) return
   if (state%ftoph .or. state%pondm1/=0d0) return
   select type (provider=>evaluation_context%constitutive)
   type is (b110_default_mvg_provider_t)
      if (.not.associated(provider%parameters)) return
      ok=.not.provider%parameters%elastic_storage_active .and. &
         .not.provider%parameters%ksatexm_extension_enabled .and. &
         .not.provider%parameters%conductivity_power_tail_enabled
   end select
end function

! A closed, nearly saturated column can change Darcy gradients without
! changing storage. Preserve the accepted contact head and avoid solving
! for a pressure gauge from cancellation in the small pore deficit.
subroutine seed_closed_contact(ok)
   logical,intent(out)::ok
   real(8)::change(numnod),head
   integer::contact
   ok=.false.
   if (count(state%hm1(1:NN)<0d0)>1) return
   contact=minloc(state%hm1(1:NN),dim=1)
   head=state%hm1(contact)
   state%h(1:NN)=state%hm1(1:NN)
   call contact_stock_change(change)
   if (.not.all(ieee_is_finite(change))) return
   if (abs(contact_imbalance(change))>CritDevBalTot) return
   call contact_pressure_profile(change,contact,head,ok)
   if (ok) ok=all(state%h(1:contact-1)>=0d0).and.all(state%h(contact+1:NN)>=0d0)
end subroutine

subroutine seed_saturation_contact(ok)
   logical,intent(out)::ok
   real(8)::stock_change(numnod),deficit,left,right,middle,imbalance
   integer::node,iteration
   ok=.false.
   state%h(1:NN)=0d0
   call contact_stock_change(stock_change)
   if (.not.all(ieee_is_finite(stock_change))) return
   deficit= contact_imbalance(stock_change)
   if (abs(deficit)<=CritDevBalTot) then
      call contact_pressure_profile(stock_change,1,0d0,ok)
      if (ok) state%h(1:NN)=state%h(1:NN)-minval(state%h(1:NN))
      return
   end if
   ! Within the near-saturation domain, conserve the remaining pore deficit.
   ! The weakest contact from the saturated Darcy profile is the single
   ! unsaturated node. The same residual gates verify this candidate below.
   if (deficit<0d0.or.deficit>sqrt(epsilon(1d0))*maxval(parameter_set%dz(1:NN))) return
   call contact_pressure_profile(stock_change,1,0d0,ok)
   if (.not.ok) return
   ok=.false.
   node=minloc(state%h(1:NN),dim=1)
   state%h(1:NN)=0d0
   left=-1d0
   right=0d0
   state%h(node)=left
   call contact_stock_change(stock_change)
   imbalance=contact_imbalance(stock_change)
   if (.not.ieee_is_finite(imbalance).or.imbalance>=0d0) return
   do iteration=1,56
      middle=(left+right)/2d0
      state%h(node)=middle
      call contact_stock_change(stock_change)
      imbalance=contact_imbalance(stock_change)
      if (.not.ieee_is_finite(imbalance)) return
      if (imbalance>0d0) then
         right=middle
      else
         left=middle
      end if
   end do
   if (abs(imbalance)>CritDevBalTot) return
   call contact_pressure_profile(stock_change,node,middle,ok)
   if (ok) ok=all(state%h(1:node-1)>=0d0).and.all(state%h(node+1:NN)>=0d0)
end subroutine

subroutine contact_stock_change(change)
   real(8),intent(out)::change(:)
   integer::node
   ctx%diagnostics%constitutive_evaluations=ctx%diagnostics%constitutive_evaluations+1
   call evaluation_context%constitutive%evaluate(state%h(1:numnod),fsi_ws%provider_theta, &
        fsi_ws%provider_k,fsi_ws%provider_capacity,fsi_ws%provider_dkdh)
   state%theta(1:NN)=fsi_ws%provider_theta(1:NN)
   call evaluation_context%constitutive%evaluate_water_content_increment(state%h(1:numnod),state%hm1(1:numnod), &
        state%theta(1:numnod),state%thetm1(1:numnod),fsi_ws%provider_water_content_increment(1:numnod))
   do node=1,NN
      change(node)=grid_dz(node)*fsi_ws%provider_water_content_increment(node) + &
           dt*(fsi_ws%sink(node)-fsi_ws%source(node)+root_sink_term(node))
   end do
end subroutine

real(8) function contact_imbalance(change)
   real(8),intent(in)::change(:)
   contact_imbalance=sum(change)+dt*(state%qtop-state%qbot)
end function

subroutine contact_pressure_profile(change,anchor,anchor_head,ok)
   real(8),intent(in)::change(:),anchor_head
   integer,intent(in)::anchor
   logical,intent(out)::ok
   real(8)::flux,face_k
   integer::node
   ok=.false.
   if (.not.all(ieee_is_finite(fsi_ws%provider_k(1:NN))).or.any(fsi_ws%provider_k(1:NN)<=0d0)) return
   flux=state%qtop
   state%h(1)=0d0
   do node=2,NN
      flux=flux+change(node-1)/dt
      face_k=hcomean(swkmean,fsi_ws%provider_k(node-1),fsi_ws%provider_k(node), &
           grid_dz(node-1),grid_dz(node),node,0d0,0d0)
      if (.not.ieee_is_finite(face_k).or.face_k<=0d0) return
      state%h(node)=state%h(node-1)+grid_disnod(node)*(1d0+flux/face_k)
   end do
   state%h(1:NN)=state%h(1:NN)+(anchor_head-state%h(anchor))
   state%h(anchor)=anchor_head
   ok=all(ieee_is_finite(state%h(1:NN)))
end subroutine

logical function picard_corner_restart_admitted() result(ok)
   ok = .false.
   if (legacy_state_binding .or. .not. provider_constitutive_active .or. &
       .not. provider_dynamic_top_active .or. .not. picard_conductivity_iteration) return
   if (consistent_provider_conductivity .or. scale_matrix_area) return
   if (swmacro /= 0 .or. swbotb /= 2 .or. swkimpl /= 0 .or. swkmean /= 1) return
   if (.not. any(abs(state%hm1(1:NN)) <= sqrt(epsilon(1d0)))) return
   select type (provider => evaluation_context%constitutive)
   type is (b110_default_mvg_provider_t)
      if (.not. associated(provider%parameters)) return
      ok = provider%parameters%continuous_saturation_conductivity .and. &
           .not. provider%parameters%elastic_storage_active .and. &
           .not. provider%parameters%ksatexm_extension_enabled .and. &
           .not. provider%parameters%conductivity_power_tail_enabled
   end select
end function picard_corner_restart_admitted

logical function saturated_flux_restart_admitted() result(ok)
   ok = .false.
   if (.not. provider_constitutive_active .or. .not. provider_dynamic_top_active) return
   if (swmacro /= 0 .or. swbotb /= 2 .or. swkimpl /= 0 .or. swkmean /= 1) return
   if (consistent_provider_conductivity .or. scale_matrix_area) return
   if (.not. all(state%hm1(1:NN) >= 0d0)) return
   select type (provider => evaluation_context%constitutive)
   type is (b110_default_mvg_provider_t)
      if (.not. associated(provider%parameters)) return
      ! HIST-INTEGRATION01: the same failed saturated flux/flux system also
      ! occurs with continuous MvG and modified Picard conductivity. Only this
      ! matched pair extends the original frozen/plain domain. The mass-guided
      ! offset remains a trial guess; Picard refreshes K in the ordinary loop.
      if (picard_conductivity_iteration .neqv. provider%parameters%continuous_saturation_conductivity) return
      ok = .not. provider%parameters%elastic_storage_active .and. &
           .not. provider%parameters%ksatexm_extension_enabled .and. &
           .not. provider%parameters%conductivity_power_tail_enabled
   end select
end function saturated_flux_restart_admitted

subroutine seed_saturated_flux_guess(ok)
   logical, intent(out) :: ok
   real(8) :: left, right, middle, storage_loss
   integer :: iteration
   ok = .false.
   left = minval(state%hm1(1:NN))
   right = left + 1d0
   do iteration = 1, 20
      call evaluate_saturated_flux_shift(right, storage_loss)
      if (.not. ieee_is_finite(storage_loss)) return
      if (storage_loss >= saturated_flux_target) exit
      right = left + 2d0*(right-left)
   end do
   if (storage_loss < saturated_flux_target) return
   do iteration = 1, 40
      middle = 0.5d0*(left+right)
      call evaluate_saturated_flux_shift(middle, storage_loss)
      if (.not. ieee_is_finite(storage_loss)) return
      if (storage_loss < saturated_flux_target) then
         left = middle
      else
         right = middle
      end if
   end do
   ok = .true.
end subroutine seed_saturated_flux_guess

subroutine evaluate_saturated_flux_shift(shift, storage_loss)
   real(8), intent(in) :: shift
   real(8), intent(out) :: storage_loss
   integer :: node
   ! Translate only the trial guess. K/Kmean stay frozen at the origin.
   state%h(1:NN) = state%hm1(1:NN)-shift
   ctx%diagnostics%constitutive_evaluations = ctx%diagnostics%constitutive_evaluations + 1
   ctx%diagnostics%constitutive_candidate_full_evaluations = &
        ctx%diagnostics%constitutive_candidate_full_evaluations + 1
   call evaluation_context%constitutive%evaluate(state%h(1:numnod), fsi_ws%provider_theta, &
        fsi_ws%provider_k, fsi_ws%provider_capacity, fsi_ws%provider_dkdh)
   state%theta(1:NN) = fsi_ws%provider_theta(1:NN)
   call evaluation_context%constitutive%evaluate_water_content_increment(state%h(1:numnod), state%hm1(1:numnod), &
        state%theta(1:numnod), state%thetm1(1:numnod), fsi_ws%provider_water_content_increment(1:numnod))
   storage_loss = 0d0
   do node = 1, NN
      storage_loss = storage_loss-fsi_ws%provider_water_content_increment(node)*grid_dz(node)
   end do
end subroutine evaluate_saturated_flux_shift

logical function pond_balance_option_allows()
   if (swmacro == 0) then
      pond_balance_option_allows = .true.
   else
      pond_balance_option_allows = IcTopMp > 1
   end if
end function pond_balance_option_allows

logical function macropore_exchange_retry_available()
   if (swmacro /= 1) then
      macropore_exchange_retry_available = .false.
   else
      macropore_exchange_retry_available = IDecMpRat < 3
   end if
end function macropore_exchange_retry_available

integer function macropore_iteration_last_node() result(last_node)
   ! Explicit request arrays own their extent. The separately initialized
   ! legacy groundwater index can exceed a reused typed worker's node count.
   if (legacy_state_binding) then
      last_node = nodgwl
   else
      last_node = numnod
   end if
end function macropore_iteration_last_node

logical function macropore_iteration_policy_active()
   macropore_iteration_policy_active = .false.
   if (swmacro == 1) then
      macropore_iteration_policy_active = .true.
      return
   end if
   ! Fortran does not require short-circuit evaluation of logical operands.
   ! Legacy callers omit these optional typed-provider arguments entirely.
   if (.not. provider_macropore_active) return
   if (.not. present(physical_config)) return
   if (.not. allocated(physical_config%matrix_area_fraction)) return
   if (.not. present(evaluation_context)) return
   if (.not. associated(evaluation_context%macropore)) return
   macropore_iteration_policy_active = evaluation_context%macropore%permits_source_freezing()
end function macropore_iteration_policy_active

logical function matrix_area_scaling_active()
   if (legacy_state_binding) then
      matrix_area_scaling_active = swmacro == 1
   else
      matrix_area_scaling_active = .false.
      if (present(physical_config)) then
         matrix_area_scaling_active = allocated(physical_config%matrix_area_fraction)
      end if
   end if
end function matrix_area_scaling_active

real(8) function matrix_fraction(node)
   integer, intent(in) :: node
   if (legacy_state_binding .or. swmacro == 1) then
      matrix_fraction = legacy_frarmtrx(node)
   else
      matrix_fraction = 1.0d0
      if (present(physical_config)) then
         if (allocated(physical_config%matrix_area_fraction)) matrix_fraction = physical_config%matrix_area_fraction(node)
      end if
   end if
end function matrix_fraction

real(8) function macropore_surface_fraction()
   if (legacy_state_binding .or. swmacro == 1) then
      macropore_surface_fraction = legacy_armpss
   else
      macropore_surface_fraction = 0.0d0
   end if
end function macropore_surface_fraction

real(8) function grid_z(node)
   integer, intent(in) :: node
   if (explicit_geometry) then
      grid_z = parameter_set%z(node)
   else
      grid_z = legacy_z(node)
   end if
end function grid_z

real(8) function grid_dz(node)
   integer, intent(in) :: node
   if (explicit_geometry) then
      grid_dz = parameter_set%dz(node)
   else
      grid_dz = legacy_dz(node)
   end if
end function grid_dz

real(8) function grid_disnod(node)
   integer, intent(in) :: node
   if (explicit_geometry) then
      if (node == numnod+1) then
         ! Exact B1.10 swap_base geometry: lower face is half the last compartment thickness.
         grid_disnod = 0.5d0*parameter_set%dz(numnod)
      else
         grid_disnod = parameter_set%node_distance(node)
      end if
   else
      grid_disnod = legacy_disnod(node)
   end if
end function grid_disnod


real(8) function root_sink_term(node)
   integer, intent(in) :: node
   if (provider_source_sink_active) then
      if (provider_root_sink_active) then
         root_sink_term = fsi_ws%provider_root_sink(node)
      else
         root_sink_term = 0.0d0
      end if
   else
      root_sink_term = qrot(node)
   end if
end function root_sink_term

subroutine capture_legacy_state(s)
   type(reference_richards_state_binding_t), intent(inout) :: s
   s%active_nodes = numnod
   s%h = h(1:numnod)
   s%theta = theta(1:numnod)
   s%hm1 = hm1(1:numnod)
   s%thetm1 = thetm1(1:numnod)
   s%k = k(1:numnod)
   s%kmean = kmean(1:numnod+1)
   s%dimoca = dimoca(1:numnod)
   s%pond = pond
   s%pondm1 = pondm1
   s%gwl = gwl
   s%gwlm1 = gwlm1
   s%gwlinp = gwlinp
   s%dtold = dtold
   s%qtop = qtop
   s%qbot = qbot
   s%hbot = hbot
   s%itnumb = itnumb
   s%numbit = numbit
   s%fllowgwl = fllowgwl
   s%fldecdt = fldecdt
   s%q0 = q0
   s%hsurf = hsurf
   s%runots = runots
   s%flrunoff = flrunoff
   s%ftoph = ftoph
end subroutine capture_legacy_state

subroutine publish_legacy_state(s)
   type(reference_richards_state_binding_t), intent(in) :: s
   h(1:numnod) = s%h
   theta(1:numnod) = s%theta
   hm1(1:numnod) = s%hm1
   thetm1(1:numnod) = s%thetm1
   k(1:numnod) = s%k
   kmean(1:numnod+1) = s%kmean
   dimoca(1:numnod) = s%dimoca
   pond = s%pond
   pondm1 = s%pondm1
   gwl = s%gwl
   gwlm1 = s%gwlm1
   gwlinp = s%gwlinp
   dtold = s%dtold
   qtop = s%qtop
   qbot = s%qbot
   hbot = s%hbot
   itnumb = s%itnumb
   numbit = s%numbit
   fllowgwl = s%fllowgwl
   fldecdt = s%fldecdt
   q0 = s%q0
   hsurf = s%hsurf
   runots = s%runots
   flrunoff = s%flrunoff
   ftoph = s%ftoph
end subroutine publish_legacy_state

subroutine boundtop_state_bridge(task)
   integer, intent(in) :: task
   type(reference_richards_state_binding_t) :: saved
   real(8) :: provider_runoff_flux,candidate_pond_derivative
   provider_runoff_resolved = .false.
   if (provider_dynamic_top_active) then
      if (evaluated_boundary_conditions%matrix_source_area_partition .or. &
          associated(evaluation_context%macropore)) then
         call evaluation_context%macropore%evaluate_rate(state%h(1:numnod),state%theta(1:numnod), &
              provider_macropore_exchange,provider_macropore_rate_active,provider_macropore_surface_area_fraction)
         if (.not.ieee_is_finite(provider_macropore_surface_area_fraction) .or. &
             provider_macropore_surface_area_fraction<0.0d0 .or. provider_macropore_surface_area_fraction>1.0d0) &
              error stop 'HeadCalc: candidate macropore surface-area fraction unavailable'
         evaluated_boundary_conditions%macropore_surface_area_fraction=provider_macropore_surface_area_fraction
         provider_macropore_partition_evaluated=.true.
      end if
      call evaluation_context%dynamic_top_boundary%evaluate(state%h(1), state%theta(1), state%pond, &
           evaluated_boundary_conditions, provider_dynamic_top_result)
      if (provider_dynamic_top_result%status /= SW_TOP_BOUNDARY_AVAILABLE) &
           error stop 'HeadCalc: dynamic top-boundary provider unavailable'
      if (associated(evaluation_context%macropore)) then
         candidate_pond_derivative=0d0
         if(provider_dynamic_top_result%regime==SW_TOP_BOUNDARY_REGIME_HEAD)then
            candidate_pond_derivative=provider_dynamic_top_result%surface_head_dpressure_head_top
            if(SwKimpl==0.and.provider_dynamic_top_result%top_flux_derivative_available.and. &
               provider_dynamic_top_result%surface_face_conductivity>0d0) &
              candidate_pond_derivative=1d0-provider_dynamic_top_result%top_flux_dpressure_head_top* &
                grid_disnod(1)/provider_dynamic_top_result%surface_face_conductivity
         endif
         call evaluation_context%macropore%set_candidate_pond_state( &
              provider_dynamic_top_result%candidate_ponding_depth,candidate_pond_derivative)
         call evaluation_context%macropore%set_candidate_pond_lateral( &
              provider_dynamic_top_result%macropore_pond_requested_lateral_cm)
         call evaluation_context%macropore%evaluate_rate(state%h(1:numnod),state%theta(1:numnod), &
              provider_macropore_exchange,provider_macropore_rate_active,provider_macropore_surface_area_fraction)
      end if
      if (.not. provider_dynamic_top_result%carries_surface_mass_terms) &
           error stop 'HeadCalc: dynamic top-boundary provider omitted surface mass terms'
      if (.not. provider_dynamic_top_result%runoff_resolved) &
           error stop 'HeadCalc: dynamic top-boundary provider left runoff unresolved'
      state%qtop = provider_dynamic_top_result%actual_top_flux
      state%hsurf = provider_dynamic_top_result%surface_head
      state%pond = provider_dynamic_top_result%candidate_ponding_depth
      state%runots = provider_dynamic_top_result%runoff_depth
      state%flrunoff = provider_dynamic_top_result%runoff_potential .or. &
                       abs(provider_dynamic_top_result%runoff_depth) > 0.0d0
      select case (provider_dynamic_top_result%regime)
      case (SW_TOP_BOUNDARY_REGIME_FLUX)
         state%ftoph = .false.
      case (SW_TOP_BOUNDARY_REGIME_HEAD)
         if (provider_dynamic_top_result%surface_face_conductivity <= 0.0d0) &
              error stop 'HeadCalc: dynamic head regime requires positive surface-face conductivity'
         state%ftoph = .true.
         state%kmean(1) = provider_dynamic_top_result%surface_face_conductivity
      case default
         error stop 'HeadCalc: dynamic top-boundary provider returned invalid regime'
      end select
      provider_runoff_resolved = .true.
      return
   end if
   if (provider_top_active) then
      call evaluation_context%top_boundary%evaluate(state%h(1), state%theta(1), boundary_conditions, &
           state%qtop, state%hsurf, provider_runoff_flux)
      state%ftoph = .false.
      state%runots = provider_runoff_flux * dt
      state%flrunoff = abs(provider_runoff_flux) > 0.0d0
      provider_runoff_resolved = .true.
      return
   end if
   if (legacy_state_binding) then
      call publish_legacy_state(state)
      call boundtop(task)
      call capture_legacy_state(state)
   else
      call capture_legacy_state(saved)
      call publish_legacy_state(state)
      call boundtop(task)
      call capture_legacy_state(state)
      call publish_legacy_state(saved)
   end if
end subroutine boundtop_state_bridge

subroutine pondrunoff_state_bridge()
   type(reference_richards_state_binding_t) :: saved
   if (legacy_state_binding) then
      call publish_legacy_state(state)
      call pondrunoff()
      call capture_legacy_state(state)
   else
      call capture_legacy_state(saved)
      call publish_legacy_state(state)
      call pondrunoff()
      call capture_legacy_state(state)
      call publish_legacy_state(saved)
   end if
end subroutine pondrunoff_state_bridge

!----------------------------------------------------------------------------------
! Alternative solution procedure in the rare case that TRIDAG failed.
!
! From Numerical Recipes, section 2.4:
! There is no pivoting in TRIDAG. It is for this reason that TRIDAG can fail
! (pause) even when the underlying matrix is nonsingular. In that case, 
! you can instead use the more general method for band diagonal systems,
! by using routines bandec and banbks, as is implemented here.
!----------------------------------------------------------------------------------
   subroutine alternative_solver()
   ! local
   integer                    :: i

   do i = 1, NN
      fsi_ws%band_matrix(i,1) = fsi_ws%dfdh_upper(i)
      fsi_ws%band_matrix(i,2) = fsi_ws%dfdh_main(i)
      fsi_ws%band_matrix(i,3) = fsi_ws%dfdh_lower(i)
   end do
   fsi_ws%band_rhs(1:NN) = fsi_ws%residual(1:NN)
   call reference_band_solve(fsi_ws%band_matrix, fsi_ws%band_aux, fsi_ws%band_pivots(1:NN), &
        fsi_ws%band_rhs(1:NN))
   fsi_ws%delta_head(1:NN) = fsi_ws%band_rhs(1:NN)
   return
   end subroutine alternative_solver

!----------------------------------------------------------------------------------
! Function fsi_ws%residual: calculate right-hand-side vector fsi_ws%residual
!----------------------------------------------------------------------------------
subroutine vector_F(iTask)
!  global
   integer, intent(in)        :: iTask

!  local
   logical :: single_typed_flux_volume67
!  functions
   real(8)                    :: afgen

   ! One finite volume has both external ports and no interior face. Restrict
   ! this assembly correction to the explicit fixed-conductivity flux route.
   single_typed_flux_volume67 = .not. legacy_state_binding .and. NN == 1 .and. &
        provider_constitutive_active .and. provider_top_active .and. &
        swmacro == 0 .and. swbotb == 2 .and. SwKimpl == 0 .and. &
        .not. consistent_provider_conductivity .and. .not. picard_conductivity_iteration

   ! The constitutive provider owns the storage increment for every explicit
   ! geometry. Its stable difference avoids cancellation at short trial steps;
   ! providers without an override retain the exact theta-difference fallback.
   if (provider_constitutive_active) then
      call evaluation_context%constitutive%evaluate_water_content_increment(state%h(1:numnod), state%hm1(1:numnod), &
           state%theta(1:numnod), state%thetm1(1:numnod), fsi_ws%provider_water_content_increment(1:numnod))
   else
      fsi_ws%provider_water_content_increment(1:numnod) = state%theta(1:numnod)-state%thetm1(1:numnod)
   end if

!  top layer
   if (single_typed_flux_volume67) then
      fsi_ws%residual(1) = fsi_ws%provider_water_content_increment(1) * matrix_fraction(1) * grid_dz(1) / dt + &
           fsi_ws%sink(1) - fsi_ws%source(1) + root_sink_term(1)
   else
   fsi_ws%residual(1) = fsi_ws%provider_water_content_increment(1) * matrix_fraction(1) * grid_dz(1) / dt + &
        fsi_ws%sink(1) - fsi_ws%source(1) + root_sink_term(1) + state%kmean(2) * fsi_ws%head_gradient(2)
   end if

!  depending on iTask
   if (iTask == 2 .AND. swmacro == 1) QMpLatSsSav = QMpLatSs

!  take care of top BC
   provider_macropore_partition_evaluated = .false.
   call boundtop_state_bridge(2)

!  depending on iTask
   if (swmacro == 1) then
      if (iTask == 1 .OR. .NOT. fsi_ws%unsaturated_flags(3)) then 
         call MACROPORE(2)
      else
         QMpLatSs = QMpLatSsSav
      end if
   end if
   if (provider_macropore_active) then
      if (.not. provider_macropore_partition_evaluated .and. .not. fsi_ws%unsaturated_flags(3)) then
         call evaluation_context%macropore%evaluate_rate(state%h(1:numnod),state%theta(1:numnod), &
              provider_macropore_exchange,provider_macropore_rate_active)
      end if
   else
      provider_macropore_rate_active=.false.
   end if

!  take care of top BC: ponding, runoff
   if (.NOT. provider_runoff_resolved) then
      if (state%flrunoff .OR. macropore_surface_fraction() > 0.0d0) call pondrunoff_state_bridge()
   end if

!  first layer, continued
   if (state%ftoph) then
      fsi_ws%head_gradient(1) = (state%hsurf-state%h(1))/grid_disnod(1) + 1.d0
      fsi_ws%residual(1)     = fsi_ws%residual(1) - state%kmean(1) * fsi_ws%head_gradient(1)
   else
      fsi_ws%residual(1) = fsi_ws%residual(1) + state%qtop
   end if

!  layers 2 to (NN-1)
   do i = 2, NN-1
      fsi_ws%residual(i) = fsi_ws%provider_water_content_increment(i) * matrix_fraction(i) * grid_dz(i) / dt + fsi_ws%sink(i) - fsi_ws%source(i) + root_sink_term(i) - state%kmean(i) * fsi_ws%head_gradient(i) + state%kmean(i+1) * fsi_ws%head_gradient(i+1)
   end do

!  for bottom BC
   if (swbotb == 1 .AND. (.NOT.state%fllowgwl)) then
      fsi_ws%head_gradient(NN+1) = state%h(NN)/(grid_z(nn)-state%gwlinp) + 1.0d0
   else if (swbotb == 5 .OR. (swbotb == 1 .AND. state%fllowgwl)) then
      fsi_ws%head_gradient(NN+1) = (state%h(NN) - state%hbot) / grid_disnod(NN+1) + 1.0d0
   else if (swbotb == 9) then
      fsi_ws%head_gradient(NN+1) = (state%h(NN) - state%h(NN+1)) / grid_disnod(NN+1) + 1.0d0
   end if

!  for swbotb = 8, depending on iTask
   if (iTask == 1) then
      if (swbotb == 8) then
         if (state%h(NN) > Critdz - grid_disnod(NN+1) + lysimeter_plate_head) then
            fsi_ws%head_gradient(NN+1) = (state%h(NN) - lysimeter_plate_head) / grid_disnod(NN+1) + 1.0d0
            flboth = .TRUE.
         else
            flboth = .FALSE.
         end if
      else
         flboth = .FALSE.
      end if
   else
      if (swbotb == 8 .AND. flboth) then
         fsi_ws%head_gradient(NN+1) = (state%h(NN) - lysimeter_plate_head) / grid_disnod(NN+1) + 1.0d0
      end if
   end if

   ! for bottom BC, continued
   if (swbotb == 1 .AND. (.NOT.state%fllowgwl)) then
      if(provider_constitutive_active)then
         ! The original internal-table node refreshes K at its current head
         ! even in the otherwise fixed-conductivity iteration. Preserve that
         ! ordering through the active provider, not legacy global watcon/K.
         call evaluation_context%constitutive%evaluate(state%h(1:numnod), &
              fsi_ws%provider_theta,fsi_ws%provider_k,fsi_ws%provider_capacity,fsi_ws%provider_dkdh)
         ctx%diagnostics%constitutive_evaluations=ctx%diagnostics%constitutive_evaluations+1
         provider_tuple_valid=.true.;provider_tuple_from_candidate=.true.
         state%theta(NN)=fsi_ws%provider_theta(NN)
         state%k(NN)=fsi_ws%provider_k(NN)
      else
      state%theta(NN) = watcon(NN,state%h(NN))
      state%k(NN)     = hconduc(NN,state%h(NN),state%theta(NN),rfcp(NN))
      end if
      ! in case of static macropores FrArMtrx < 1
      if (scale_matrix_area) state%k(NN) = matrix_fraction(NN) * state%k(NN)
      if(provider_constitutive_active)then
         state%kmean(NN+1)=hcomean(swkmean,state%k(NN),groundwater_saturated_k(NN+1), &
              grid_dz(NN),grid_dz(NN+1),NN,state%h(NN),0.0d0)
      else
      state%kmean(NN+1) = hcomean(swkmean, state%k(NN), cofgen(3,(NN+1)), grid_dz(NN), grid_dz(NN+1), NN, state%h(NN), 0.0d0)
      end if
      fsi_ws%residual(NN)       = fsi_ws%provider_water_content_increment(NN)*matrix_fraction(NN)*grid_dz(NN)/dt - state%kmean(NN) * fsi_ws%head_gradient(NN) + state%kmean(NN+1) * fsi_ws%head_gradient(NN+1) + fsi_ws%sink(NN) - fsi_ws%source(NN) + root_sink_term(NN)
   else
      if (.not. single_typed_flux_volume67) then
      fsi_ws%residual(NN) = fsi_ws%provider_water_content_increment(NN)*matrix_fraction(NN)*grid_dz(NN)/dt - state%kmean(NN) * fsi_ws%head_gradient(NN) + fsi_ws%sink(NN) - fsi_ws%source(NN) + root_sink_term(NN) 
      end if
      if (swbotb == 3 .and. .not. legacy_state_binding) then
         call evaluate_resistive_bottom_boundary(boundary_conditions,state%h(NN),grid_z(NN), &
              grid_disnod(NN+1),state%kmean(NN+1),state%qbot,typed_bottom_conductance,typed_bottom_ok)
         if (.not. typed_bottom_ok) then
            typed_bottom_invalid=.true.
            return
         end if
         fsi_ws%residual(NN)=fsi_ws%residual(NN)-state%qbot
      else if (swbotb == 3 .AND. swbotb3Impl == 1) then
         
         ! Cauchy-relation, implemented as head boundary
         if (SwBotb3ResVert == 0) then
            state%qbot = - (state%h(NN)+grid_z(NN)-deepgw) / (grid_disnod(NN+1)/state%kmean(NN+1)+rimlay)
         else if (SwBotb3ResVert == 1) then
            state%qbot = - (state%h(NN)+grid_z(NN)-deepgw) / rimlay
         end if
         
         ! extra groundwater flux might be added
         if (sw4 == 1) state%qbot = state%qbot + afgen(qbotab,mabbc*2,t1900+dt)
         fsi_ws%residual(NN) = fsi_ws%residual(NN) - state%qbot     
      
      else if (swbotb == 5 .OR. (swbotb == 1 .AND. state%fllowgwl)) then
         
         ! pressure head at lower boundary specified
         fsi_ws%residual(NN) = fsi_ws%residual(NN) + state%kmean(NN+1) * fsi_ws%head_gradient(NN+1)

      else if (swbotb == 9) then
         
         ! pressure head at lower boundary specified
         fsi_ws%residual(NN) = fsi_ws%residual(NN) + state%kmean(NN+1) * fsi_ws%head_gradient(NN+1)
         !!!fsi_ws%residual(NN) = fsi_ws%residual(NN) - state%qbot
      
      else if (swbotb == 7 .OR. swbotb == -2) then 
         
         ! free drainage option
         if (provider_constitutive_active) then
            state%kmean(numnod+1) = fsi_ws%provider_k(numnod)
         else
            state%kmean(numnod+1) = hconduc(numnod,state%h(numnod),state%theta(numnod),rfcp(numnod))
         end if
         if (scale_matrix_area) state%kmean(numnod+1) = matrix_fraction(numnod) * state%kmean(numnod+1)
         state%qbot = -1.0d0 * state%kmean(numnod+1)
         fsi_ws%residual(NN) = fsi_ws%residual(NN) - state%qbot
      
      else if (swbotb == 8) then

         ! lysimeter option; flboth was selected once from solve-entry state
         if (flboth) then
            state%hbot = lysimeter_plate_head
            state%qbot = -state%kmean(NN+1) * fsi_ws%head_gradient(NN+1)
            fsi_ws%residual(NN) = fsi_ws%residual(NN) - state%qbot
         else
            state%qbot = 0.0d0
         end if

      else
         
          ! flux bottom boundary
         fsi_ws%residual(NN) = fsi_ws%residual(NN) - state%qbot
      
      end if

   end if

   if (swmacro == 1) fsi_ws%residual(1:NN) = fsi_ws%residual(1:NN) - QExcMpMtx(1:NN)
   if (provider_macropore_rate_active) &
        fsi_ws%residual(1:NN)=fsi_ws%residual(1:NN)-provider_macropore_exchange(1:NN)

end subroutine vector_F

subroutine jacobian_F()

   storage_rank=0
!  first layer
   fsi_ws%dfdh_main(1) = state%dimoca(1)*matrix_fraction(1)*grid_dz(1)/dt - fsi_ws%dfdh_lower(1)
 
!  if the head boundary condition applies, include the dependence of the
!  dynamic surface head on the top-node pressure head. Legacy head boundaries
!  retain their historical constant-surface-head derivative.
   if (state%ftoph) then
      if (provider_dynamic_top_active) then
         if(provider_dynamic_top_result%top_flux_derivative_available)then
            fsi_ws%dfdh_main(1)=fsi_ws%dfdh_main(1)+provider_dynamic_top_result%top_flux_dpressure_head_top
         else
            if (.not. provider_dynamic_top_result%surface_head_derivative_available) &
                 error stop 'HeadCalc: dynamic head regime omitted surface-head derivative'
            fsi_ws%dfdh_main(1) = fsi_ws%dfdh_main(1) + state%kmean(1)/grid_disnod(1) * &
                 (1.0d0-provider_dynamic_top_result%surface_head_dpressure_head_top)
         end if
      else
         if (receipt_numerical%require_physical_top_linearization) then
            call evaluate_physical_trial_observation()
            if (.not. candidate_receipt%available .or. &
                .not. candidate_receipt%top_flux_fixed_conductivity_derivative_available) then
               call refuse_physical_trial_receipt()
               return
            end if
            if (.not. ieee_is_finite(candidate_receipt%integrated_residual_cm) .or. &
                .not. ieee_is_finite(candidate_receipt%d_top_flux_d_head_fixed_conductivity)) then
               call refuse_physical_trial_receipt()
               return
            end if
            fsi_ws%dfdh_main(1) = fsi_ws%dfdh_main(1) + candidate_receipt%d_top_flux_d_head_fixed_conductivity
         else
         fsi_ws%dfdh_main(1) = fsi_ws%dfdh_main(1) + state%kmean(1)/grid_disnod(1)
         end if
      end if
   end if

!  layers 2 to (NN-1)
   do i = 2, NN-1
      fsi_ws%dfdh_main(i) = state%dimoca(i)*matrix_fraction(i)*grid_dz(i)/dt - fsi_ws%dfdh_upper(i) - fsi_ws%dfdh_lower(i) 
   end do

!  last layer: handle bottom BC
   fsi_ws%dfdh_main(NN) = state%dimoca(NN)*matrix_fraction(NN)*grid_dz(NN)/dt - fsi_ws%dfdh_upper(NN) 
   if (swbotb == 1 .AND. (.NOT.state%fllowgwl)) then
      fsi_ws%dfdh_main(NN) = fsi_ws%dfdh_main(NN) + state%kmean(NN+1)/(grid_z(NN)-state%gwlinp) 
      if(provider_constitutive_active.and.SwKimpl==0)then
         ! vector_F refreshes this face even when interior K is frozen. Its
         ! provider derivative and selected weighted mean belong in this J.
         fsi_ws%dfdh_main(NN)=fsi_ws%dfdh_main(NN)+ &
              dkmean(swkmean,state%k(NN),groundwater_saturated_k(NN+1),grid_dz(NN),grid_dz(NN+1))* &
              fsi_ws%provider_dkdh(NN)*fsi_ws%head_gradient(NN+1)
      end if
   else if (swbotb == 3 .and. .not. legacy_state_binding) then
      fsi_ws%dfdh_main(NN)=fsi_ws%dfdh_main(NN)+typed_bottom_conductance
   else if (swbotb == 3 .AND. swbotb3Impl == 1) then ! Cauchy
      if (SwBotb3ResVert == 0) then
         fsi_ws%dfdh_main(NN) = fsi_ws%dfdh_main(NN) + 1.0d0 / (grid_disnod(NN+1)/state%kmean(NN+1) + rimlay)   
      else if (SwBotb3ResVert == 1) then
         fsi_ws%dfdh_main(NN) = fsi_ws%dfdh_main(NN) + 1.0d0 / rimlay
      end if
   else if (swbotb == 5 .OR. (swbotb == 1 .AND. state%fllowgwl) .OR. swbotb == 9) then
      fsi_ws%dfdh_main(NN) = fsi_ws%dfdh_main(NN) + state%kmean(NN+1)/grid_disnod(NN+1)         
   else if (swbotb == 7 .OR. swbotb == -2) then ! implicitly: state%kmean(NN+1)
      if (SwKimpl == 1) fsi_ws%dfdh_main(NN) = fsi_ws%dfdh_main(NN) + fsi_ws%dconductivity_dhead(NN) * 0.5d0
      if(consistent_provider_conductivity.and.SwKimpl==0)then
         ! qbot=-K(h_N) is already evaluated at the Newton candidate in
         ! vector_F, even with frozen interior K. Its derivative belongs in J.
         if(.not.provider_constitutive_active.or..not.provider_point_conductivity_supported)then
            typed_bottom_invalid=.true.;return
         end if
         bottom_dkdh=fsi_ws%provider_dkdh(NN)
         if(.not.ieee_is_finite(bottom_dkdh).or.bottom_dkdh<0d0)then
            typed_bottom_invalid=.true.;return
         end if
         fsi_ws%dfdh_main(NN)=fsi_ws%dfdh_main(NN)+bottom_dkdh
      end if
   else if (swbotb == 8 .AND. flboth) then
      fsi_ws%dfdh_main(NN) = fsi_ws%dfdh_main(NN) + state%kmean(NN+1)/grid_disnod(NN+1)
   end if

!  Implicit interior K terms; the weather top-face derivative is supplied separately.
   if (SwKimpl == 1.or.consistent_provider_conductivity) then
      if (swbotb == 9) call swap_error ('headcalc', 'swbotb = 9 AND swkimpl = 1 not yet implemented')
!     first layer
      fsi_ws%dfdh_main(1) = fsi_ws%dfdh_main(1) + fsi_ws%dconductivity_dhead(1) * fsi_ws%head_gradient(2) * dkmean(swkmean,state%k(1),state%k(2),grid_dz(1),grid_dz(2))
      if (state%ftoph.and.SwKimpl==1) fsi_ws%dfdh_main(1) = fsi_ws%dfdh_main(1) - fsi_ws%dconductivity_dhead(1) * fsi_ws%head_gradient(1) * 0.5d0
      fsi_ws%dfdh_lower(1) = fsi_ws%dfdh_lower(1) + fsi_ws%dconductivity_dhead(2) * fsi_ws%head_gradient(2) * dkmean(swkmean,state%k(2),state%k(1),grid_dz(2),grid_dz(1)) 
!     layers 2 to (NN-1)
      do i = 2, NN-1
         fsi_ws%dfdh_upper(i) = fsi_ws%dfdh_upper(i) - fsi_ws%dconductivity_dhead(i-1) * fsi_ws%head_gradient(i) * dkmean(swkmean,state%k(i-1),state%k(i),grid_dz(i-1),grid_dz(i)) 
         fsi_ws%dfdh_main(i) = fsi_ws%dfdh_main(i) - fsi_ws%dconductivity_dhead(i) * fsi_ws%head_gradient(i) * dkmean(swkmean,state%k(i),state%k(i-1),grid_dz(i),grid_dz(i-1)) + fsi_ws%dconductivity_dhead(i) * fsi_ws%head_gradient(i+1) * dkmean(swkmean,state%k(i),state%k(i+1),grid_dz(i),grid_dz(i+1))
         fsi_ws%dfdh_lower(i) = fsi_ws%dfdh_lower(i) + fsi_ws%dconductivity_dhead(i+1) * fsi_ws%head_gradient(i+1) * dkmean(swkmean,state%k(i+1),state%k(i),grid_dz(i+1),grid_dz(i)) 
      end do
!     last layer
      fsi_ws%dfdh_upper(NN) = fsi_ws%dfdh_upper(NN) - fsi_ws%dconductivity_dhead(NN-1) * fsi_ws%head_gradient(NN) * dkmean(swkmean,state%k(NN-1),state%k(NN),grid_dz(NN-1),grid_dz(NN)) 
      fsi_ws%dfdh_main(NN) = fsi_ws%dfdh_main(NN) - fsi_ws%dconductivity_dhead(NN) * fsi_ws%head_gradient(NN) * dkmean(swkmean,state%k(NN),state%k(NN-1),grid_dz(NN),grid_dz(NN-1))

      if ((swbotb == 1.and..not.(provider_constitutive_active.and.SwKimpl==0.and..not.state%fllowgwl)) .OR. &
           swbotb == 5 .OR. swbotb == 8 .AND. flboth) then
         fsi_ws%dfdh_main(NN) = fsi_ws%dfdh_main(NN) + 0.5d0 * fsi_ws%dconductivity_dhead(NN) * fsi_ws%head_gradient(NN+1)
      end if
   end if

!  special case macropore
   if (swmacro == 1 .AND. .NOT.fsi_ws%unsaturated_flags(3)) then
      call MACROPORE(3)
      fsi_ws%dfdh_main(1:NN) = fsi_ws%dfdh_main(1:NN) - dFdhMp(1:NN)
   end if
   if (provider_macropore_active .and. .not. fsi_ws%unsaturated_flags(3)) then
      select type(storage_provider=>evaluation_context%macropore)
      class is(macropore_storage_coupling_provider_t)
         call storage_provider%evaluate_storage_coupling(state%h(1:numnod),state%theta(1:numnod), &
              state%dimoca(1:numnod),provider_macropore_dqdh,provider_macropore_rate_active, &
              storage_left,storage_right,storage_diagonal_restore,storage_coupling_available)
         provider_macropore_derivative_available=storage_coupling_available
      class default
      call evaluation_context%macropore%evaluate_derivative(state%h(1:numnod),state%theta(1:numnod), &
           state%dimoca(1:numnod),provider_macropore_dqdh,provider_macropore_derivative_available, &
           provider_macropore_rate_active)
      end select
      if (provider_macropore_rate_active .and. .not.provider_macropore_derivative_available) &
           error stop 'HeadCalc: active macropore derivative unavailable'
      if (provider_macropore_rate_active) &
           fsi_ws%dfdh_main(1:NN)=fsi_ws%dfdh_main(1:NN)-provider_macropore_dqdh(1:NN)
      select type(storage_provider=>evaluation_context%macropore)
      class is(macropore_storage_coupling_provider_t)
         if(.not.storage_coupling_available)then
            typed_bottom_invalid=.true.;return
         end if
         if(.not.allocated(storage_left).or..not.allocated(storage_right).or..not.allocated(storage_diagonal_restore))then
            typed_bottom_invalid=.true.;return
         end if
         if(size(storage_left,1)/=numnod.or.size(storage_right,1)/=numnod.or. &
              size(storage_left,2)/=size(storage_right,2).or.size(storage_diagonal_restore)/=numnod)then
            typed_bottom_invalid=.true.;return
         end if
         if(any(.not.ieee_is_finite(storage_left)).or.any(.not.ieee_is_finite(storage_right)).or. &
              any(.not.ieee_is_finite(storage_diagonal_restore)))then
            typed_bottom_invalid=.true.;return
         end if
         storage_rank=size(storage_left,2)
         if(storage_rank>0)fsi_ws%dfdh_main(1:NN)=fsi_ws%dfdh_main(1:NN)-storage_diagonal_restore(1:NN)
      end select
   end if

end subroutine jacobian_F


      function dkmean(swkmean,kmain,ksub,dzmain,dzsub)
!     d(hcomean)/d(kmain); note kmain = kup in hcomean and ksub = klow in hcomean; dzmain = dzup in hcomena, and dzub = dzlow in hcomean
      implicit none
      ! global
      integer, intent(in)  :: swkmean
      real(8), intent(in)  :: kmain, ksub, dzmain, dzsub
      real(8)              :: dkmean
      ! local
      real(8)              :: a

      if (swkmean == 1) then
         dkmean = 0.5d0
      else if (swkmean == 2) then
         dkmean = dzmain/(dzmain+dzsub)
      else if (swkmean == 3) then
         dkmean = 0.5d0 * dsqrt(ksub / kmain)
      else if (swkmean == 4) then
         a = dzmain/(dzmain+dzsub)
         dkmean = a * (ksub / kmain) ** (1.0d0 - a)
      else if (swkmean == 5) then
         dkmean = 0.5d0/(((0.5d0/kmain)+(0.5d0/ksub))**2 * kmain**2)
      else if (swkmean == 6) then
         a = dzmain/(dzmain+dzsub)
         dkmean = a/(((a/kmain)+((1.0d0-a)/ksub))**2 * kmain**2)
      end if
      return
      end function dkmean

end subroutine headcalc
