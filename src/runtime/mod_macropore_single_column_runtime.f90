module mod_macropore_single_column_runtime
  use, intrinsic :: iso_fortran_env, only: real64
  use mod_soil_water_solver_contract, only: soil_water_solver_t, soil_water_solver_workspace_base_t, &
       soil_water_solve_request_t, soil_water_solve_result_t, soil_water_physical_state_t, &
       source_sink_provider_t, SW_SOLVE_CONVERGED, SW_SOLVE_RETRY_ADVISED
  use mod_macropore_continuation_state, only: macropore_continuation_state_t, &
       copy_macropore_continuation_state
  use mod_macropore_exchange_overlay_provider, only: macropore_exchange_overlay_provider_t
  use mod_ppa_wu05a5_multi_domain_process, only: macropore_geometry_config_t, macropore_geometry_result_t, &
       evaluate_macropore_geometry, evaluate_macropore_geometry_return
  use mod_macropore_standard_storage, only: macropore_standard_storage_view_t, &
       macropore_standard_candidate_receipt_t, derive_macropore_standard_storage_view, &
       build_macropore_standard_candidate, apply_internal_covered_top_transfer
  use mod_macropore_standard_rate_adapter, only: matrix_saturated_zone_view_t, &
       prepare_standard_macropore_rate_request, prepare_standard_sorptivity_history_request
  use mod_fmr_macropore_top_input, only: fmr_macropore_top_input_forcing_t, prepare_fmr_macropore_top_input
  use mod_macropore_covering_layer_input, only: covering_layer_input_request_t, evaluate_covering_layer_input
  use mod_ppa_wu05a6_rate_bundle, only: macropore_rate_bundle_request_t, &
       macropore_rate_bundle_result_t, evaluate_macropore_rate_bundle
  use mod_ppa_wu05a6_sorptivity_history, only: sorptivity_history_update_request_t, &
       apply_sorptivity_history_update
  use mod_ppa_wu05a6_vertical_flux_reconstruction, only: vertical_flux_reconstruction_request_t, &
       vertical_flux_reconstruction_result_t, reconstruct_vertical_flux
  use mod_ppa_wu05a16_inner_macropore_provider, only: ppa_wu05a16_inner_macropore_provider_t
  use mod_macropore_dynamic_shrinkage, only: dynamic_shrinkage_config_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_pooled_material_provider,only:pooled_material_step_t,execute_pooled_material_step
  use mod_macropore_signed_saturated_exchange,only:signed_saturated_config_t
  use mod_macropore_arrival_source,only:ARRIVAL_SOURCE_ORIGINAL,ARRIVAL_SOURCE_TWO_SIDED
  use mod_macropore_arrival_interval,only:arrival_interval_t,arrival_interval_report_t,execute_arrival_material_interval
  use mod_ppa_wu05_perch19_reduction_controller, only: macropore_reduction_continuation_t, &
       reduction_after_retry, reduction_after_accept
  implicit none
  private

  integer,parameter,public::MACRO_RUNTIME_NOT_RUN=0
  integer,parameter,public::MACRO_RUNTIME_INACTIVE=1
  integer,parameter,public::MACRO_RUNTIME_CONVERGED=2
  integer,parameter,public::MACRO_RUNTIME_RETRY=3
  integer,parameter,public::MACRO_RUNTIME_FAILED=4

  type,public::macropore_owned_material_config_t
    type(macropore_history_reference_config_t)::reference
    real(real64),allocatable::flux_nodes(:),flux_weights(:)
    integer::work_limit=20000
    integer::arrival_source_policy=ARRIVAL_SOURCE_ORIGINAL
  contains
    procedure::valid_for_template=>owned_material_config_valid
  end type

  type, public :: macropore_runtime_policy_t
    ! Text-only stage observations. No accepted flux trace or state is disabled.
    logical :: emit_stage_diagnostics=.true.
    logical :: perched_jacobian_enabled=.false.
    logical :: anchored_cauchy_step_ceiling=.false.
    logical :: enabled=.false.
    logical :: inner_richards_exchange_enabled=.false.
    logical :: owned_material_exchange_enabled=.false.
    logical :: source_reduction_retry_enabled=.false.
    integer :: max_correctors=40
    real(real64) :: exchange_relative_tolerance=1.0e-8_real64
    real(real64) :: exchange_floor=1.0e-12_real64
    real(real64) :: damping_previous_weight=0.5_real64
    real(real64) :: solver_mass_tolerance_cm=1.0e-10_real64
    real(real64) :: internal_exchange_tolerance_cm=1.0e-10_real64
    ! Explicit numerical event-composition policy; no source/clock law change.
    logical :: owned_material_arrival_enabled=.false.
  contains
    procedure,public::valid=>runtime_policy_valid
  end type macropore_runtime_policy_t

  type, public :: macropore_runtime_result_t
    integer :: status=MACRO_RUNTIME_NOT_RUN
    logical :: retry_advised=.false.
    integer :: predictor_solves=0
    integer :: corrector_solves=0
    integer :: outer_iterations=0
    logical::owned_material_exchange_used=.false.
    logical::material_arrival_used=.false.
    type(arrival_interval_t)::material_arrival_receipt
    type(soil_water_physical_state_t)::material_arrival_matrix
    type(arrival_interval_report_t)::material_arrival_report
    integer::additional_material_pressure_solves=0
    logical::material_source_evaluations_available=.true.
    integer::material_work_used=0,material_rate_calls=0,material_jacobian_calls=0,material_source_evaluations=0
    integer::material_cut_fallbacks=0,material_zero_new_calls=0
    real(real64)::material_rate_error_cm_per_day=0
    real(real64)::material_inventory_residual_cm=0
    real(real64)::material_maximum_compartment_residual_cm=huge(1d0)
    logical::material_mass_gate_evaluated=.false.
    character(48)::material_failure_stage='not-selected'
    real(real64) :: final_relative_exchange_change=huge(1.0_real64)
    real(real64) :: requested_top_input_cm=0.0_real64
    real(real64) :: accepted_top_input_cm=0.0_real64
    real(real64) :: returned_surface_cm=0.0_real64
    real(real64) :: pond_requested_top_input_cm=0.0_real64
    real(real64) :: pond_accepted_top_input_cm=0.0_real64
    real(real64) :: pond_returned_surface_cm=0.0_real64
    real(real64) :: rapid_external_outflow_cm=0.0_real64
    real(real64) :: covered_internal_transfer_cm=0.0_real64
    integer :: covered_donor_node=0
    real(real64),allocatable :: covered_top_input_domain_cm(:)
    logical :: inner_richards_exchange_used=.false.
    logical :: matrix_source_area_partition_used=.false.
    real(real64) :: inner_initial_exchange_rate_cm_per_day=0.0_real64
    real(real64) :: inner_final_exchange_rate_cm_per_day=0.0_real64
    integer :: source_reduction_attempts=0
    real(real64) :: accepted_source_reduction_factor=1.0_real64
    type(macropore_reduction_continuation_t) :: reduction_candidate
    real(real64) :: internal_exchange_residual_cm=huge(1.0_real64)
    real(real64) :: macro_balance_residual_cm=huge(1.0_real64)
    type(soil_water_solve_result_t) :: matrix_result
    type(macropore_continuation_state_t) :: macropore_candidate
    type(vertical_flux_reconstruction_result_t) :: vertical_flux
    ! Read-only converged external sink used by accepted-water trace consumers.
    real(real64),allocatable :: external_outflow_rate_domain_cp(:,:)
    real(real64),allocatable :: exchange_rate_domain_cp(:,:)
    real(real64),allocatable :: exchange_rate_node(:)
  end type macropore_runtime_result_t

  type, public :: macropore_single_column_runtime_t
  contains
    procedure,public::execute=>runtime_execute
  end type macropore_single_column_runtime_t

contains

  pure logical function runtime_policy_valid(self) result(ok)
    class(macropore_runtime_policy_t),intent(in)::self
    ok=self%max_correctors>0 .and. self%exchange_relative_tolerance>0.0_real64 .and. &
       self%exchange_floor>0.0_real64 .and. self%damping_previous_weight>=0.0_real64 .and. &
       self%damping_previous_weight<1.0_real64 .and. self%solver_mass_tolerance_cm>0.0_real64 .and. &
       self%internal_exchange_tolerance_cm>0.0_real64
    if(self%owned_material_arrival_enabled.and..not.self%owned_material_exchange_enabled)ok=.false.
  end function runtime_policy_valid

  subroutine runtime_execute(self,solver,workspace,base_request,accepted_macro,geometry_config,rate_template, &
       history_request,policy,result,top_input,reduction_accepted,covering_minimum_polygon_diameter_cm,covering_ksat_cm_per_day, &
       shrinkage_config,matrix_area_fraction,owned_material)
    class(macropore_single_column_runtime_t),intent(inout)::self
    class(soil_water_solver_t),intent(inout)::solver
    class(soil_water_solver_workspace_base_t),intent(inout)::workspace
    type(soil_water_solve_request_t),intent(in)::base_request
    type(macropore_continuation_state_t),intent(in)::accepted_macro
    type(macropore_geometry_config_t),intent(in)::geometry_config
    type(macropore_rate_bundle_request_t),intent(in)::rate_template
    type(sorptivity_history_update_request_t),intent(in)::history_request
    type(macropore_runtime_policy_t),intent(in)::policy
    type(macropore_runtime_result_t),intent(out)::result
    type(fmr_macropore_top_input_forcing_t),intent(in),optional::top_input
    type(macropore_reduction_continuation_t),intent(in),optional::reduction_accepted
    real(real64),intent(in),optional::covering_minimum_polygon_diameter_cm,covering_ksat_cm_per_day
    type(dynamic_shrinkage_config_t),intent(in),optional::shrinkage_config
    real(real64),intent(in),optional::matrix_area_fraction(:)
    type(macropore_owned_material_config_t),intent(in),optional::owned_material

    type(soil_water_solve_request_t)::request
    type(soil_water_solve_result_t)::predictor,corrector
    type(macropore_exchange_overlay_provider_t),target::overlay
    type(ppa_wu05a16_inner_macropore_provider_t),target::inner_provider
    type(macropore_geometry_result_t)::geometry
    type(macropore_rate_bundle_request_t)::rate_request,rate_template_step,rate_template_attempt
    type(macropore_rate_bundle_result_t)::current_rates,raw_rates
    type(macropore_standard_candidate_receipt_t)::receipt
    type(macropore_standard_storage_view_t)::accepted_view,candidate_view
    type(matrix_saturated_zone_view_t)::matrix_view
    type(vertical_flux_reconstruction_request_t)::vertical_request
    type(sorptivity_history_update_request_t)::history_local
    real(real64),allocatable::current_domain(:,:),next_domain(:,:),current_node(:)
    real(real64),allocatable::requested_top_vertical(:),requested_top_lateral(:),covered_domain_cm(:)
    real(real64),allocatable::candidate_top_vertical(:),candidate_top_lateral(:)
    real(real64),allocatable::geometry_return(:,:)
    type(fmr_macropore_top_input_forcing_t)::top_input_local
    type(covering_layer_input_request_t)::covering_request
    real(real64)::numerator,denominator,dt,candidate_pond_lateral_cm
    logical::ok,can_reduce
    integer::iter,nd,n
    type(macropore_reduction_continuation_t)::reduction_attempt,reduction_next

    result=macropore_runtime_result_t()
    if(policy%owned_material_exchange_enabled)then
      result%status=MACRO_RUNTIME_FAILED
      if(.not.present(owned_material).or..not.policy%enabled.or..not.policy%valid())return
      if(.not.allocated(accepted_macro%material_history))return
      if(policy%source_reduction_retry_enabled.or.present(reduction_accepted))return
      if(present(shrinkage_config))then
        if(shrinkage_config%enabled)return
      endif
      if(present(matrix_area_fraction))then
        if(.not.allocated(base_request%physical%matrix_area_fraction))return
        if(size(matrix_area_fraction)/=size(base_request%physical%matrix_area_fraction))return
        if(any(matrix_area_fraction/=base_request%physical%matrix_area_fraction))return
      endif
      call execute_owned_material(solver,workspace,base_request,accepted_macro,geometry_config,rate_template, &
        owned_material,result,top_input,policy%owned_material_arrival_enabled)
      return
    endif
    if(allocated(accepted_macro%material_history))then
      ! New-law state is not a request to apply the legacy scalar operator.
      result%status=MACRO_RUNTIME_FAILED
      return
    endif
    if(.not.policy%valid())then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if
    if(.not.associated(base_request%parameters))then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if

    request=base_request
    request%physical%macropore_active=.false.

    if(.not.policy%enabled)then
      call solver%solve(request,workspace,result%matrix_result)
      if(result%matrix_result%status/=SW_SOLVE_CONVERGED)then
        result%retry_advised=result%matrix_result%retry_advised .or. &
             result%matrix_result%status==SW_SOLVE_RETRY_ADVISED
        result%status=merge(MACRO_RUNTIME_RETRY,MACRO_RUNTIME_FAILED,result%retry_advised)
        return
      end if
      call copy_macropore_continuation_state(accepted_macro,result%macropore_candidate,ok)
      if(.not.ok)then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if
      result%status=MACRO_RUNTIME_INACTIVE
      result%internal_exchange_residual_cm=0.0_real64
      result%macro_balance_residual_cm=0.0_real64
      return
    end if

    if(.not.accepted_macro%ready())then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if
    dt=base_request%step_duration
    if(dt<=0.0_real64)then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if
    if(present(shrinkage_config))then
      if(shrinkage_config%enabled .and. .not.policy%inner_richards_exchange_enabled)then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if
    end if

    call evaluate_macropore_geometry(geometry_config,accepted_macro%dynamic_volume_cp,geometry)
    if(.not.geometry%valid)then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if
    if(policy%emit_stage_diagnostics)write(*,'(*(g0))') 'MIGMAC01_RUNTIME_PRE|GEOM_DIFF=',maxval(abs(geometry%volume_domain_cp-accepted_macro%volume_domain_cp)), &
         '|BOTTOM_MATCH=',all(geometry%bottom_domain==accepted_macro%icp_bottom_domain)
    if(maxval(abs(geometry%volume_domain_cp-accepted_macro%volume_domain_cp))>1.0e-10_real64 .or. &
       any(geometry%bottom_domain/=accepted_macro%icp_bottom_domain))then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if

    top_input_local=fmr_macropore_top_input_forcing_t()
    if(present(top_input))top_input_local=top_input
    if(geometry_config%top_node==1)then
      call prepare_fmr_macropore_top_input(top_input_local,geometry_config,geometry,dt, &
           requested_top_vertical,requested_top_lateral,ok)
    else
      allocate(requested_top_vertical(geometry%num_domains),requested_top_lateral(geometry%num_domains))
      requested_top_vertical=0.0_real64
      requested_top_lateral=0.0_real64
      ok=top_input_local%valid() .and. .not.top_input_local%supplied
    end if
    if(policy%emit_stage_diagnostics)write(*,'(*(g0))') 'MIGMAC01_RUNTIME_PRE|TOP_OK=',ok
    if(.not.ok)then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if
    rate_template_step=rate_template
    rate_template_step%limiter%potential_top_vertical_cm=requested_top_vertical
    rate_template_step%limiter%potential_top_lateral_cm=requested_top_lateral
    result%requested_top_input_cm=sum(requested_top_vertical)+sum(requested_top_lateral)
    if(geometry_config%top_node>1 .and. result%requested_top_input_cm>1.0e-14_real64)then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if

    call derive_macropore_standard_storage_view(accepted_macro,geometry_config%top_node, &
         base_request%parameters%z,base_request%parameters%dz,accepted_view)
    if(.not.accepted_view%valid)then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if
    if(maxval(abs(accepted_view%normalized_water_cm-accepted_macro%water_domain_cp))>1.0e-10_real64)then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if

    nd=accepted_macro%num_domains
    n=accepted_macro%num_nodes

    if(policy%inner_richards_exchange_enabled)then
      if(policy%emit_stage_diagnostics)write(*,'(a)') 'PPA_WU05A18_RUNTIME_STAGE=INNER_ENTER'
      reduction_attempt=macropore_reduction_continuation_t()
      if(present(reduction_accepted))reduction_attempt=reduction_accepted
      if(.not.reduction_attempt%valid())then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if

      ! Record the accepted-state inner rate for attribution only. This is not
      ! injected separately; HeadCalc obtains its own current-iterate rate from
      ! the provider.
      rate_template_attempt=rate_template_step
      if(policy%source_reduction_retry_enabled)then
        rate_template_attempt%unsaturated%sorptivity%flow_reduction=reduction_attempt%factor()
        rate_template_attempt%interflow_sat%flow_reduction=reduction_attempt%factor()
        rate_template_attempt%matrix_sat%flow_reduction=reduction_attempt%factor()
        rate_template_attempt%rapid%flow_reduction=reduction_attempt%factor()
      end if
      call prepare_standard_macropore_rate_request(rate_template_attempt,accepted_macro,geometry,accepted_view, &
           base_request%base_state,base_request%parameters%z,base_request%parameters%dz,dt, &
           rate_request,matrix_view,ok)
      if(.not.ok)then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if
      if(policy%emit_stage_diagnostics)write(*,'(a)') 'PPA_WU05A18_RUNTIME_STAGE=INITIAL_REQUEST_READY'
      call evaluate_macropore_rate_bundle(rate_request,current_rates)
      if(policy%emit_stage_diagnostics)write(*,'(a)') 'PPA_WU05A18_RUNTIME_STAGE=INITIAL_RATE_EVALUATED'
      if(.not.current_rates%valid)then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if
      result%inner_initial_exchange_rate_cm_per_day=sum(current_rates%qexc_to_matrix_rate)

      do
        rate_template_attempt=rate_template_step
        if(policy%source_reduction_retry_enabled)then
          rate_template_attempt%unsaturated%sorptivity%flow_reduction=reduction_attempt%factor()
          rate_template_attempt%interflow_sat%flow_reduction=reduction_attempt%factor()
          rate_template_attempt%matrix_sat%flow_reduction=reduction_attempt%factor()
          rate_template_attempt%rapid%flow_reduction=reduction_attempt%factor()
        end if

        call inner_provider%configure(accepted_macro,geometry,rate_template_attempt,base_request%parameters%z, &
             base_request%parameters%dz,dt,base_request%base_state%ponding_depth, &
             base_request%base_state%groundwater_level,ok,covering_minimum_polygon_diameter_cm,covering_ksat_cm_per_day, &
             geometry_config,shrinkage_config,base_request%base_state%water_content,matrix_area_fraction,top_input_local, &
             base_request%boundary%bottom_mode,policy%perched_jacobian_enabled)
        if(.not.ok)then
          result%status=MACRO_RUNTIME_FAILED
          return
        end if

        request=base_request
        request%physical%macropore_active=.true.
        request%evaluation%macropore=>inner_provider
        ! Keep direct atmospheric input and the macro top receipt on the same
        ! residual candidate geometry. HeadCalc asks this provider for the
        ! candidate area before evaluating the dynamic top boundary.
        if(associated(request%evaluation%dynamic_top_boundary))then
          ! The dynamic top provider itself decides whether the candidate macro
          ! surface fraction changes the atmospheric matrix source. Do not infer
          ! that physical option from geometry existence alone.
          if(top_input_local%supplied)request%boundary%matrix_source_area_partition=.true.
        end if
        result%matrix_source_area_partition_used=request%boundary%matrix_source_area_partition
        call solver%solve(request,workspace,corrector)
        result%matrix_result=corrector
        result%source_reduction_attempts=result%source_reduction_attempts+1
        result%corrector_solves=result%corrector_solves+1
        result%outer_iterations=0
        result%final_relative_exchange_change=0.0_real64
        result%inner_richards_exchange_used=.true.

        if(corrector%status==SW_SOLVE_CONVERGED)exit
        result%retry_advised=corrector%retry_advised .or. corrector%status==SW_SOLVE_RETRY_ADVISED
        if(.not.policy%source_reduction_retry_enabled .or. .not.result%retry_advised)then
          result%status=merge(MACRO_RUNTIME_RETRY,MACRO_RUNTIME_FAILED,result%retry_advised)
          return
        end if
        call reduction_after_retry(reduction_attempt,dt,reduction_next,can_reduce)
        if(.not.can_reduce)then
          result%status=MACRO_RUNTIME_RETRY
          return
        end if
        reduction_attempt=reduction_next
      end do

      if(policy%source_reduction_retry_enabled)then
        call reduction_after_accept(reduction_attempt,dt,result%reduction_candidate)
        result%accepted_source_reduction_factor=reduction_attempt%factor()
      else
        result%reduction_candidate=reduction_attempt
        result%accepted_source_reduction_factor=rate_template_attempt%interflow_sat%flow_reduction
      end if

      result%matrix_result=corrector
      candidate_pond_lateral_cm=0.0_real64
      if(associated(request%evaluation%macropore)) &
           candidate_pond_lateral_cm=request%evaluation%macropore%candidate_pond_lateral()
      result%pond_requested_top_input_cm=candidate_pond_lateral_cm
      if(candidate_pond_lateral_cm>0.0_real64)then
        rate_template_attempt%limiter%potential_top_lateral_cm= &
             rate_template_attempt%limiter%potential_top_lateral_cm+ &
             geometry_config%domain_fraction(:,geometry%top_node)*candidate_pond_lateral_cm
        result%requested_top_input_cm=sum(rate_template_attempt%limiter%potential_top_vertical_cm)+ &
             sum(rate_template_attempt%limiter%potential_top_lateral_cm)
      end if
      if(present(shrinkage_config))then
        if(shrinkage_config%enabled)then
          call inner_provider%evaluate_trial_geometry(corrector%candidate_state%water_content,geometry,ok, &
               corrector%candidate_state%pressure_head)
          if(.not.ok)then
            result%status=MACRO_RUNTIME_FAILED
            return
          end if
          if(top_input_local%supplied)then
            call prepare_fmr_macropore_top_input(top_input_local,geometry_config,geometry,dt, &
                 candidate_top_vertical,candidate_top_lateral,ok)
            if(.not.ok)then
              result%status=MACRO_RUNTIME_FAILED
              return
            end if
            rate_template_attempt%limiter%potential_top_vertical_cm=candidate_top_vertical
            rate_template_attempt%limiter%potential_top_lateral_cm=candidate_top_lateral
            if(candidate_pond_lateral_cm>0.0_real64) &
                 rate_template_attempt%limiter%potential_top_lateral_cm= &
                 rate_template_attempt%limiter%potential_top_lateral_cm+ &
                 geometry_config%domain_fraction(:,geometry%top_node)*candidate_pond_lateral_cm
            result%requested_top_input_cm=sum(rate_template_attempt%limiter%potential_top_vertical_cm)+ &
                 sum(rate_template_attempt%limiter%potential_top_lateral_cm)
          end if
        end if
      end if

      call prepare_standard_macropore_rate_request(rate_template_attempt,accepted_macro,geometry,accepted_view, &
           corrector%candidate_state,base_request%parameters%z,base_request%parameters%dz,dt, &
           rate_request,matrix_view,ok)
      if(.not.ok)then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if
      call evaluate_macropore_rate_bundle(rate_request,raw_rates)
      if(.not.raw_rates%valid)then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if

      if(present(shrinkage_config))then
        if(shrinkage_config%enabled)then
          call evaluate_macropore_geometry_return(accepted_macro,geometry,geometry_return,ok)
          if(.not.ok)then
            result%status=MACRO_RUNTIME_FAILED
            return
          end if
          raw_rates%qexc_to_matrix_rate=raw_rates%qexc_to_matrix_rate+geometry_return/dt
        end if
      end if

      allocate(current_domain(nd,n),current_node(n))
      current_domain=raw_rates%qexc_to_matrix_rate
      current_node=sum(current_domain,dim=1)
      result%inner_final_exchange_rate_cm_per_day=sum(current_domain)

      call build_macropore_standard_candidate(accepted_macro,geometry,raw_rates%top_partition,current_domain, &
           raw_rates%rapid_outflow_cp_cm,dt,geometry_config%top_node,base_request%parameters%z, &
           base_request%parameters%dz,result%macropore_candidate,candidate_view,receipt,ok)
      if(.not.ok .or. .not.receipt%valid)then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if
      if(geometry_config%top_node>1)then
        if(.not.present(covering_minimum_polygon_diameter_cm) .or. .not.present(covering_ksat_cm_per_day))then
          result%status=MACRO_RUNTIME_FAILED
          return
        end if
        covering_request%top_node=geometry_config%top_node
        covering_request%step_duration_day=dt
        covering_request%matrix_head_above_cm=corrector%candidate_state%pressure_head(geometry_config%top_node-1)
        covering_request%dz_above_cm=base_request%parameters%dz(geometry_config%top_node-1)
        covering_request%minimum_polygon_diameter_cm=covering_minimum_polygon_diameter_cm
        covering_request%covering_layer_ksat_cm_per_day=covering_ksat_cm_per_day
        covering_request%total_macropore_volume_top_cm=sum(geometry%volume_domain_cp(:,geometry_config%top_node))
        covering_request%domain_top_volume_cm=geometry%volume_domain_cp(:,geometry_config%top_node)
        call evaluate_covering_layer_input(covering_request,covered_domain_cm,ok)
        if(.not.ok)then
          result%status=MACRO_RUNTIME_FAILED
          return
        end if
        result%covered_internal_transfer_cm=sum(covered_domain_cm)
        result%covered_donor_node=geometry_config%top_node-1
        result%covered_top_input_domain_cm=covered_domain_cm
        call apply_internal_covered_top_transfer(result%macropore_candidate,geometry,geometry_config%top_node, &
             covered_domain_cm,base_request%parameters%z,base_request%parameters%dz,candidate_view,ok)
        if(.not.ok)then
          result%status=MACRO_RUNTIME_FAILED
          return
        end if
        current_node(geometry_config%top_node-1)=current_node(geometry_config%top_node-1)- &
             sum(covered_domain_cm)/dt
        receipt%internal_exchange_to_matrix_cm=receipt%internal_exchange_to_matrix_cm-sum(covered_domain_cm)
        receipt%macro_storage_change_cm=receipt%macro_storage_change_cm+sum(covered_domain_cm)
        receipt%macro_balance_residual_cm=receipt%macro_storage_change_cm - &
             (receipt%accepted_top_cm-receipt%internal_exchange_to_matrix_cm-receipt%rapid_external_outflow_cm)
        receipt%valid=abs(receipt%macro_balance_residual_cm)<=1.0e-10_real64
        if(.not.receipt%valid)then
          result%status=MACRO_RUNTIME_FAILED
          return
        end if
      end if

      call prepare_standard_sorptivity_history_request(history_request,geometry,candidate_view,matrix_view,dt, &
           history_local,ok)
      if(.not.ok)then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if
      call apply_sorptivity_history_update(history_local,accepted_macro,raw_rates%unsaturated, &
           result%macropore_candidate,ok)
      if(.not.ok)then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if

      result%accepted_top_input_cm=raw_rates%top_partition%accepted_total_cm
      result%returned_surface_cm=receipt%returned_surface_cm
      call split_pond_top_receipt(raw_rates%top_partition,geometry_config%domain_fraction(:,geometry%top_node), &
           result%pond_requested_top_input_cm,result%pond_accepted_top_input_cm,result%pond_returned_surface_cm,ok)
      if(.not.ok)then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if
      result%rapid_external_outflow_cm=receipt%rapid_external_outflow_cm
      if(abs(result%accepted_top_input_cm+result%returned_surface_cm-result%requested_top_input_cm)> &
         policy%internal_exchange_tolerance_cm)then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if

      result%internal_exchange_residual_cm=sum(current_node)*dt-receipt%internal_exchange_to_matrix_cm
      result%macro_balance_residual_cm=receipt%macro_balance_residual_cm
      allocate(result%exchange_rate_domain_cp(nd,n),result%exchange_rate_node(n))
      result%exchange_rate_domain_cp=current_domain
      result%exchange_rate_node=current_node

      if(abs(result%internal_exchange_residual_cm)>policy%internal_exchange_tolerance_cm .or. &
         abs(result%macro_balance_residual_cm)>policy%internal_exchange_tolerance_cm)then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if
      if(result%matrix_result%integrated_mass_balance_residual_available)then
        if(abs(result%matrix_result%integrated_mass_balance_residual_cm)>policy%solver_mass_tolerance_cm)then
          result%status=MACRO_RUNTIME_FAILED
          return
        end if
      end if

      call prepare_vertical_request(accepted_macro,result%macropore_candidate,raw_rates,current_domain, &
           dt,vertical_request,ok)
      if(.not.ok)then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if
      ! The covering provider already committed this internal top input to the
      ! macro candidate. Reconstruct its real incoming face, not a bottom leak.
      if(allocated(result%covered_top_input_domain_cm)) &
        vertical_request%top_inflow_rate=vertical_request%top_inflow_rate+result%covered_top_input_domain_cm/dt
      result%external_outflow_rate_domain_cp=vertical_request%external_outflow_rate
      call reconstruct_vertical_flux(vertical_request,result%vertical_flux)
      if(.not.result%vertical_flux%valid)then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if

      result%status=MACRO_RUNTIME_CONVERGED
      return
    end if

    allocate(current_domain(nd,n),next_domain(nd,n),current_node(n),overlay%exchange_rate(n))
    overlay%base=>base_request%evaluation%source_sink
    request%evaluation%source_sink=>overlay
    request%physical%macropore_active=.false.
    overlay%exchange_rate=0.0_real64

    call solver%solve(request,workspace,predictor)
    result%predictor_solves=1
    if(predictor%status/=SW_SOLVE_CONVERGED)then
      result%retry_advised=predictor%retry_advised .or. predictor%status==SW_SOLVE_RETRY_ADVISED
      result%status=merge(MACRO_RUNTIME_RETRY,MACRO_RUNTIME_FAILED,result%retry_advised)
      return
    end if

    call prepare_standard_macropore_rate_request(rate_template_step,accepted_macro,geometry,accepted_view, &
         predictor%candidate_state,base_request%parameters%z,base_request%parameters%dz,dt,rate_request,matrix_view,ok)
    if(.not.ok)then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if
    call evaluate_macropore_rate_bundle(rate_request,current_rates)
    if(.not.current_rates%valid)then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if
    current_domain=current_rates%qexc_to_matrix_rate

    do iter=1,policy%max_correctors
      current_node=sum(current_domain,dim=1)
      overlay%exchange_rate=current_node
      request%base_state=base_request%base_state
      call solver%solve(request,workspace,corrector)
      result%corrector_solves=result%corrector_solves+1
      result%outer_iterations=iter

      if(corrector%status/=SW_SOLVE_CONVERGED)then
        result%retry_advised=corrector%retry_advised .or. corrector%status==SW_SOLVE_RETRY_ADVISED
        result%status=merge(MACRO_RUNTIME_RETRY,MACRO_RUNTIME_FAILED,result%retry_advised)
        return
      end if

      call prepare_standard_macropore_rate_request(rate_template_step,accepted_macro,geometry,accepted_view, &
           corrector%candidate_state,base_request%parameters%z,base_request%parameters%dz,dt,rate_request,matrix_view,ok)
      if(.not.ok)then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if
      call evaluate_macropore_rate_bundle(rate_request,raw_rates)
      if(.not.raw_rates%valid)then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if

      next_domain=policy%damping_previous_weight*current_domain + &
           (1.0_real64-policy%damping_previous_weight)*raw_rates%qexc_to_matrix_rate
      numerator=maxval(abs(next_domain-current_domain))
      denominator=max(maxval(abs(current_domain)),policy%exchange_floor)
      result%final_relative_exchange_change=numerator/denominator
      if(result%final_relative_exchange_change<=policy%exchange_relative_tolerance)exit
      if(iter<policy%max_correctors)current_domain=next_domain
    end do

    if(result%final_relative_exchange_change>policy%exchange_relative_tolerance)then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if

    ! Use the exact exchange vector injected into the converged corrector for mass identity.
    current_node=sum(current_domain,dim=1)
    result%matrix_result=corrector
    if(present(shrinkage_config))then
      if(shrinkage_config%enabled)then
        call inner_provider%evaluate_trial_geometry(corrector%candidate_state%water_content,geometry,ok, &
             corrector%candidate_state%pressure_head)
        if(.not.ok)then
          result%status=MACRO_RUNTIME_FAILED
          return
        end if
      end if
    end if

    call build_macropore_standard_candidate(accepted_macro,geometry,raw_rates%top_partition,current_domain, &
         raw_rates%rapid_outflow_cp_cm,dt,geometry_config%top_node,base_request%parameters%z, &
         base_request%parameters%dz,result%macropore_candidate,candidate_view,receipt,ok)
    if(.not.ok .or. .not.receipt%valid)then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if

    call prepare_standard_sorptivity_history_request(history_request,geometry,candidate_view,matrix_view,dt,history_local,ok)
    if(.not.ok)then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if
    call apply_sorptivity_history_update(history_local,accepted_macro,raw_rates%unsaturated, &
         result%macropore_candidate,ok)
    if(.not.ok)then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if

    result%accepted_top_input_cm=raw_rates%top_partition%accepted_total_cm
    result%returned_surface_cm=receipt%returned_surface_cm
    result%rapid_external_outflow_cm=receipt%rapid_external_outflow_cm
    if(abs(result%accepted_top_input_cm+result%returned_surface_cm-result%requested_top_input_cm)> &
       policy%internal_exchange_tolerance_cm)then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if
    result%internal_exchange_residual_cm=sum(current_node)*dt - receipt%internal_exchange_to_matrix_cm
    result%macro_balance_residual_cm=receipt%macro_balance_residual_cm
    allocate(result%exchange_rate_domain_cp(nd,n),result%exchange_rate_node(n))
    result%exchange_rate_domain_cp=current_domain
    result%exchange_rate_node=current_node

    if(abs(result%internal_exchange_residual_cm)>policy%internal_exchange_tolerance_cm .or. &
       abs(result%macro_balance_residual_cm)>policy%internal_exchange_tolerance_cm)then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if
    if(result%matrix_result%integrated_mass_balance_residual_available)then
      if(abs(result%matrix_result%integrated_mass_balance_residual_cm)>policy%solver_mass_tolerance_cm)then
        result%status=MACRO_RUNTIME_FAILED
        return
      end if
    end if

    call prepare_vertical_request(accepted_macro,result%macropore_candidate,raw_rates,current_domain, &
         dt,vertical_request,ok)
    if(.not.ok)then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if
    result%external_outflow_rate_domain_cp=vertical_request%external_outflow_rate
    call reconstruct_vertical_flux(vertical_request,result%vertical_flux)
    if(.not.result%vertical_flux%valid)then
      result%status=MACRO_RUNTIME_FAILED
      return
    end if

    result%status=MACRO_RUNTIME_CONVERGED
    if(.not.same_type_as(self,self))result%status=MACRO_RUNTIME_FAILED
  end subroutine runtime_execute

  pure logical function owned_material_config_valid(self,geometry_config,rates) result(ok)
    use,intrinsic::ieee_arithmetic,only:ieee_is_finite
    class(macropore_owned_material_config_t),intent(in)::self
    type(macropore_geometry_config_t),intent(in)::geometry_config
    type(macropore_rate_bundle_request_t),intent(in)::rates
    integer::n,nq
    ok=.false.
    if(.not.geometry_config%valid())return
    n=geometry_config%num_nodes
    if(geometry_config%num_domains/=1.or.geometry_config%top_node/=1.or.rates%rapid%enabled)return
    if(rates%perched_detection_enabled.or.rates%unsaturated%sorptivity%swmbf/=1)return
    if(self%work_limit<1.or.self%work_limit>20000)return
    if(self%arrival_source_policy<ARRIVAL_SOURCE_ORIGINAL.or.self%arrival_source_policy>ARRIVAL_SOURCE_TWO_SIDED)return
    if(.not.allocated(self%flux_nodes).or..not.allocated(self%flux_weights))return
    associate(s=>rates%unsaturated%sorptivity,c=>self%reference)
      if(s%num_domains/=1.or.s%num_nodes/=n.or.s%flow_reduction/=1d0)return
      if(.not.allocated(s%theta_s).or..not.allocated(s%theta_r).or..not.allocated(s%sorptivity_max).or. &
         .not.allocated(s%sorptivity_alpha).or..not.allocated(s%domain_fraction))return
      if(.not.allocated(c%theta_s).or..not.allocated(c%theta_r).or..not.allocated(c%sorptivity_max).or. &
         .not.allocated(c%sorptivity_alpha).or..not.allocated(c%nominal_wall_fraction).or. &
         .not.allocated(c%height_cm).or..not.allocated(c%diameter_cm))return
      if(size(s%theta_s)/=n.or.size(s%theta_r)/=n.or.size(s%sorptivity_max)/=n.or.size(s%sorptivity_alpha)/=n)return
      if(size(c%theta_s)/=n.or.size(c%theta_r)/=n.or.size(c%sorptivity_max)/=n.or.size(c%sorptivity_alpha)/=n.or. &
         size(c%height_cm)/=n.or.size(c%diameter_cm)/=n)return
      if(any(shape(s%domain_fraction)/=[1,n]).or.any(shape(c%nominal_wall_fraction)/=[1,n]))return
      if(any(s%theta_s/=c%theta_s).or.any(s%theta_r/=c%theta_r).or.any(s%sorptivity_max/=c%sorptivity_max).or. &
         any(s%sorptivity_alpha/=c%sorptivity_alpha).or.any(s%domain_fraction/=c%nominal_wall_fraction))return
      if(any(c%height_cm/=geometry_config%dz).or.any(c%diameter_cm/=geometry_config%characteristic_diameter))return
    end associate
    if(.not.allocated(rates%unsaturated%sorp_fac_parallel))return
    if(size(rates%unsaturated%sorp_fac_parallel)/=n)return

    associate(c=>self%reference)
      if(c%physics_identity<=0.or.c%source_rule_identity<=0)return
      if(.not.allocated(c%source_nodes).or..not.allocated(c%source_weights))return
      if(any(.not.ieee_is_finite(c%theta_s)).or.any(.not.ieee_is_finite(c%theta_r)).or. &
         any(.not.ieee_is_finite(c%sorptivity_max)).or.any(.not.ieee_is_finite(c%sorptivity_alpha)).or. &
         any(.not.ieee_is_finite(c%nominal_wall_fraction)))return
      if(any(c%theta_s<=c%theta_r).or.any(c%sorptivity_max<0).or.any(c%sorptivity_alpha<=0).or. &
         any(c%sorptivity_alpha>1).or.any(c%nominal_wall_fraction<0))return
      nq=size(c%source_nodes)
      if(nq<1.or.nq>64.or.size(c%source_weights)/=nq)return
      if(any(.not.ieee_is_finite(c%source_nodes)).or.any(.not.ieee_is_finite(c%source_weights)))return
      if(any(abs(c%source_nodes)>=1).or.any(c%source_weights<=0).or.abs(sum(c%source_weights)-2)>32*nq*epsilon(1d0))return
    end associate
    nq=size(self%flux_nodes)
    if(nq<1.or.nq>64.or.size(self%flux_weights)/=nq)return
    if(any(.not.ieee_is_finite(self%flux_nodes)).or.any(.not.ieee_is_finite(self%flux_weights)))return
    if(any(abs(self%flux_nodes)>=1).or.any(self%flux_weights<=0).or.abs(sum(self%flux_weights)-2)>32*nq*epsilon(1d0))return
    if(.not.ieee_is_finite(rates%unsaturated%shape_factor).or.rates%unsaturated%shape_factor<=0)return
    if(any(.not.ieee_is_finite(rates%unsaturated%sorp_fac_parallel)))return
    if(any(rates%unsaturated%sorp_fac_parallel<0).or.any(rates%unsaturated%sorp_fac_parallel>1))return
    ok=.true.
  end function owned_material_config_valid

  subroutine execute_owned_material(solver,workspace,request,accepted,geometry_config,rates,owned,result,top_input,arrival_enabled)
    class(soil_water_solver_t),intent(inout)::solver
    class(soil_water_solver_workspace_base_t),intent(inout)::workspace
    type(soil_water_solve_request_t),intent(in)::request
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_geometry_config_t),intent(in)::geometry_config
    type(macropore_rate_bundle_request_t),intent(in)::rates
    type(macropore_owned_material_config_t),intent(in)::owned
    type(macropore_runtime_result_t),intent(inout)::result
    type(fmr_macropore_top_input_forcing_t),intent(in),optional::top_input
    logical,intent(in)::arrival_enabled
    type(macropore_geometry_result_t)::geometry
    type(fmr_macropore_top_input_forcing_t)::forcing
    type(pooled_material_step_t)::step
    type(arrival_interval_t)::arrival
    type(arrival_interval_report_t)::arrival_report
    type(macropore_continuation_state_t)::arrival_macro
    type(soil_water_physical_state_t)::arrival_matrix
    real(real64)::arrival_rate(2),arrival_rows(2),arrival_macro_row,arrival_inventory,bt,et,at
    type(signed_saturated_config_t)::saturated
    type(vertical_flux_reconstruction_request_t)::vertical
    real(real64),allocatable::qvertical(:),qlateral(:),shape_factor(:)
    real(real64)::dt,inflow
    integer::n,pre_work,post_work,remaining,preflight_work
    logical::ok
    result%status=MACRO_RUNTIME_FAILED;result%owned_material_exchange_used=.true.
    if(.not.accepted%ready().or..not.geometry_config%valid())return
    n=accepted%num_nodes
    if(accepted%num_domains/=1.or.geometry_config%num_domains/=1.or.geometry_config%num_nodes/=n.or. &
       geometry_config%top_node/=1.or.rates%rapid%enabled)return
    if(.not.associated(request%parameters))return
    if(.not.allocated(owned%flux_nodes).or..not.allocated(owned%flux_weights))return
    if(owned%work_limit<1.or.owned%work_limit>20000)return
    ! Bind the new raw source identity/parameters to the existing immutable
    ! physical rate template; legacy scalar histories are never interpreted.
    if(.not.owned%valid_for_template(geometry_config,rates))return
    dt=request%step_duration
    if(dt<=0)return
    pre_work=n;post_work=n
    if(owned%work_limit<=pre_work)then
      result%status=MACRO_RUNTIME_RETRY;result%retry_advised=.true.
      result%material_work_used=min(owned%work_limit+1,pre_work);return
    endif
    ! One fixed-geometry material site is evaluated per cell. The existing
    ! vertical reconstruction is charged before its final publication.
    call evaluate_macropore_geometry(geometry_config,accepted%dynamic_volume_cp,geometry)
    result%material_work_used=pre_work
    if(.not.geometry%valid)return
    forcing=fmr_macropore_top_input_forcing_t()
    if(present(top_input))forcing=top_input
    call prepare_fmr_macropore_top_input(forcing,geometry_config,geometry,dt,qvertical,qlateral,ok)
    if(.not.ok)return
    inflow=sum(qvertical+qlateral)/dt
    shape_factor=spread(rates%unsaturated%shape_factor,1,n)
    remaining=owned%work_limit-pre_work;preflight_work=0
    if(allocated(accepted%material_history))then
      if(any(accepted%material_history%activation_epoch==0))then
        ! Physical saturated coefficients come from the same immutable rate
        ! template as the unsaturated law. Unset cdarcy is refused by the
        ! signed source rather than silently reconstructed or ignored.
        if(.not.allocated(rates%matrix_sat%ksat_horizontal).or..not.allocated(rates%matrix_sat%cdarcy))return
        if(size(rates%matrix_sat%cdarcy,1)/=1.or.size(rates%matrix_sat%cdarcy,2)/=n)return
        if(rates%matrix_sat%flow_reduction/=1d0.or. &
           rates%matrix_sat%shape_factor/=rates%unsaturated%shape_factor)return
        saturated%swsep=rates%matrix_sat%swsep
        saturated%horizontal_conductivity=rates%matrix_sat%ksat_horizontal
        saturated%wet_wall_conductance=rates%matrix_sat%cdarcy(1,:)
        if(arrival_enabled.and.n==2)then
          if(accepted%material_history%activation_epoch(1)>0.and.accepted%material_history%activation_epoch(2)==0)then
            result%material_source_evaluations_available=.false.
            call execute_arrival_material_interval(solver,workspace,request,accepted,geometry,owned%reference,inflow, &
              shape_factor,rates%unsaturated%sorp_fac_parallel,owned%flux_nodes,owned%flux_weights,saturated, &
              arrival,arrival_report,remaining,past_excess_policy=owned%arrival_source_policy)
            preflight_work=arrival_report%work_used
            result%material_work_used=pre_work+preflight_work
            result%material_arrival_report=arrival_report
            result%matrix_result%diagnostics=arrival_report%remainder_diagnostics
            result%matrix_result%diagnostics%linear_solves=arrival_report%linear_solves
            result%matrix_result%diagnostics%nonlinear_iterations= &
              result%matrix_result%diagnostics%nonlinear_iterations+arrival_report%location%iterations
            if(arrival_report%location%iterations>0)result%matrix_result%diagnostics%alternative_solver_calls= &
              result%matrix_result%diagnostics%alternative_solver_calls+1
            result%matrix_result%diagnostics%route='material-arrival-composition'
            if(arrival_report%valid)then
              call arrival%snapshot(arrival_macro,arrival_matrix,arrival_rate,arrival_rows,arrival_macro_row, &
                arrival_inventory,bt,et,at,ok)
              if(.not.ok)return
              if(post_work>owned%work_limit-result%material_work_used)then
                result%material_work_used=owned%work_limit+1
                result%material_failure_stage='arrival-vertical-budget'
                result%status=MACRO_RUNTIME_RETRY;result%retry_advised=.true.;return
              endif
              vertical%num_domains=1;vertical%num_nodes=n;vertical%top_node=1;vertical%step_duration=dt
              vertical%bottom_domain=arrival_macro%icp_bottom_domain;vertical%top_inflow_rate=[inflow]
              vertical%previous_water_cm=accepted%water_domain_cp;vertical%current_water_cm=arrival_macro%water_domain_cp
              vertical%exchange_to_matrix_rate=reshape(arrival_rate,[1,n])
              allocate(vertical%external_outflow_rate(1,n));vertical%external_outflow_rate=0
              call reconstruct_vertical_flux(vertical,result%vertical_flux)
              result%material_work_used=result%material_work_used+post_work
              if(.not.result%vertical_flux%valid.or.abs(result%vertical_flux%vertical_face_rate(1,n+1))*dt>2d-15)then
                result%material_failure_stage='arrival-vertical-reconstruction'
                result%status=MACRO_RUNTIME_RETRY;result%retry_advised=.true.;return
              endif
              result%material_arrival_used=.true.;result%material_arrival_receipt=arrival
              result%material_source_evaluations_available=.false.
              result%material_arrival_matrix=arrival_matrix
              result%macropore_candidate=arrival_macro;result%exchange_rate_node=arrival_rate
              result%exchange_rate_domain_cp=vertical%exchange_to_matrix_rate
              result%external_outflow_rate_domain_cp=vertical%external_outflow_rate
              result%material_rate_error_cm_per_day=arrival_report%whole_source_error_cm/dt
              result%material_inventory_residual_cm=arrival_inventory
              result%material_maximum_compartment_residual_cm=maxval(abs(arrival_rows))
              result%material_mass_gate_evaluated=.true.;result%internal_exchange_residual_cm=sum(arrival_rows)
              result%macro_balance_residual_cm=arrival_macro_row
              result%requested_top_input_cm=sum(qvertical+qlateral);result%accepted_top_input_cm=result%requested_top_input_cm
              result%inner_richards_exchange_used=.true.;result%final_relative_exchange_change=0
              result%material_failure_stage='arrival-composition';result%status=MACRO_RUNTIME_CONVERGED
              return
            endif
            ! Once a root/phase or budget failure has consumed a physical
            ! attempt it is not replaced by a fresh uncharged solver budget.
            if(arrival_report%location%valid.or.arrival_report%status==2.or.preflight_work>=remaining)then
              result%material_failure_stage=arrival_report%stage
              result%status=MACRO_RUNTIME_RETRY;result%retry_advised=.true.;return
            endif
            remaining=remaining-preflight_work
            result%additional_material_pressure_solves=arrival_report%linear_solves
          endif
        endif
        call execute_pooled_material_step(solver,workspace,request,accepted,geometry,owned%reference,inflow,shape_factor, &
          rates%unsaturated%sorp_fac_parallel,owned%flux_nodes,owned%flux_weights,step,remaining,saturated, &
          bounded_source_enclosures=owned%arrival_source_policy==ARRIVAL_SOURCE_TWO_SIDED)
      else
        call execute_pooled_material_step(solver,workspace,request,accepted,geometry,owned%reference,inflow,shape_factor, &
          rates%unsaturated%sorp_fac_parallel,owned%flux_nodes,owned%flux_weights,step,remaining, &
          bounded_source_enclosures=owned%arrival_source_policy==ARRIVAL_SOURCE_TWO_SIDED)
      endif
    else
      return
    endif
    result%material_work_used=pre_work+preflight_work+step%work_used
    result%material_rate_calls=step%rate_calls;result%material_jacobian_calls=step%jacobian_calls
    result%material_source_evaluations=step%source_evaluations;result%material_failure_stage=step%failure_stage
    result%material_cut_fallbacks=step%cut_fallbacks;result%material_zero_new_calls=step%zero_new_material_calls
    result%material_rate_error_cm_per_day=step%rate_error
    result%material_inventory_residual_cm=step%inventory_residual_cm
    result%material_maximum_compartment_residual_cm=step%maximum_compartment_residual_cm
    result%material_mass_gate_evaluated=step%mass_gate_evaluated
    if(step%mass_gate_evaluated)then
      result%internal_exchange_residual_cm=step%matrix_residual_cm
      result%macro_balance_residual_cm=step%macro_residual_cm
    endif
    result%matrix_result=step%matrix;result%corrector_solves=1;result%inner_richards_exchange_used=.true.
    if(.not.step%valid)then
      result%status=MACRO_RUNTIME_RETRY;result%retry_advised=.true.;return
    endif
    if(post_work>owned%work_limit-result%material_work_used)then
      result%material_work_used=owned%work_limit+1
      result%material_failure_stage='vertical-reconstruction-budget'
      result%status=MACRO_RUNTIME_RETRY;result%retry_advised=.true.;return
    endif
    vertical%num_domains=1;vertical%num_nodes=n;vertical%top_node=1;vertical%step_duration=dt
    vertical%bottom_domain=step%macro%icp_bottom_domain;vertical%top_inflow_rate=[inflow]
    vertical%previous_water_cm=accepted%water_domain_cp;vertical%current_water_cm=step%macro%water_domain_cp
    vertical%exchange_to_matrix_rate=reshape(step%exchange_rate_node,[1,n])
    allocate(vertical%external_outflow_rate(1,n));vertical%external_outflow_rate=0
    call reconstruct_vertical_flux(vertical,result%vertical_flux)
    result%material_work_used=result%material_work_used+post_work
    if(.not.result%vertical_flux%valid.or.abs(result%vertical_flux%vertical_face_rate(1,n+1))*dt>2d-15)then
      result%status=MACRO_RUNTIME_RETRY;result%retry_advised=.true.;return
    endif
    result%macropore_candidate=step%macro;result%exchange_rate_domain_cp=vertical%exchange_to_matrix_rate
    result%exchange_rate_node=step%exchange_rate_node;result%external_outflow_rate_domain_cp=vertical%external_outflow_rate
    result%requested_top_input_cm=sum(qvertical+qlateral);result%accepted_top_input_cm=result%requested_top_input_cm
    result%internal_exchange_residual_cm=step%matrix_residual_cm;result%macro_balance_residual_cm=step%macro_residual_cm
    result%final_relative_exchange_change=0;result%status=MACRO_RUNTIME_CONVERGED
  end subroutine execute_owned_material



  subroutine prepare_vertical_request(previous,current,rates,qexc,dt,request,ok)
    type(macropore_continuation_state_t),intent(in)::previous,current
    type(macropore_rate_bundle_result_t),intent(in)::rates
    real(real64),intent(in)::qexc(:,:),dt
    type(vertical_flux_reconstruction_request_t),intent(out)::request
    logical,intent(out)::ok
    integer::nd,n

    ok=.false.
    if(.not.previous%ready() .or. .not.current%ready() .or. .not.rates%valid)return
    nd=current%num_domains
    n=current%num_nodes
    if(.not.all(shape(qexc)==[nd,n]))return

    request%num_domains=nd
    request%num_nodes=n
    request%top_node=rates%top_partition%top_node
    request%step_duration=dt
    allocate(request%bottom_domain(nd),request%top_inflow_rate(nd),request%previous_water_cm(nd,n), &
         request%current_water_cm(nd,n),request%exchange_to_matrix_rate(nd,n), &
         request%external_outflow_rate(nd,n))
    request%bottom_domain=current%icp_bottom_domain
    request%top_inflow_rate=(rates%top_partition%accepted_vertical_cm+rates%top_partition%accepted_lateral_cm)/dt
    request%previous_water_cm=previous%water_domain_cp
    request%current_water_cm=current%water_domain_cp
    request%exchange_to_matrix_rate=qexc
    request%external_outflow_rate=0.0_real64
    request%external_outflow_rate(1,:)=rates%rapid_outflow_cp_cm/dt
    ok=request%valid()
  end subroutine prepare_vertical_request


  subroutine split_pond_top_receipt(top,domain_fraction,pond_requested_cm,pond_accepted_cm,pond_returned_cm,ok)
    use mod_ppa_wu05a5_top_partition, only: macropore_top_partition_result_t
    type(macropore_top_partition_result_t),intent(in)::top
    real(real64),intent(in)::domain_fraction(:),pond_requested_cm
    real(real64),intent(out)::pond_accepted_cm,pond_returned_cm
    logical,intent(out)::ok
    real(real64)::requested_i,accepted_i,pond_i,share
    integer::i

    pond_accepted_cm=0.0_real64
    pond_returned_cm=0.0_real64
    ok=.false.
    if(.not.top%valid .or. pond_requested_cm<0.0_real64)return
    if(size(domain_fraction)/=top%num_domains)return
    if(any(domain_fraction<0.0_real64))return
    if(abs(sum(domain_fraction)-1.0_real64)>1.0e-12_real64)return
    if(pond_requested_cm==0.0_real64)then
      ok=.true.
      return
    end if
    do i=1,top%num_domains
      requested_i=top%requested_vertical_cm(i)+top%requested_lateral_cm(i)
      accepted_i=top%accepted_vertical_cm(i)+top%accepted_lateral_cm(i)
      pond_i=domain_fraction(i)*pond_requested_cm
      if(pond_i<0.0_real64 .or. pond_i>requested_i+1.0e-12_real64)return
      if(requested_i>1.0e-30_real64)then
        share=min(1.0_real64,max(0.0_real64,pond_i/requested_i))
        pond_accepted_cm=pond_accepted_cm+share*accepted_i
      end if
    end do
    pond_accepted_cm=min(pond_requested_cm,max(0.0_real64,pond_accepted_cm))
    pond_returned_cm=max(0.0_real64,pond_requested_cm-pond_accepted_cm)
    if(pond_returned_cm>top%returned_surface_cm+1.0e-10_real64)return
    ok=.true.
  end subroutine split_pond_top_receipt

end module mod_macropore_single_column_runtime
