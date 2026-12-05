module mod_fmr_macropore_core_profile
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_fmr_macropore_configuration,only:fmr_macropore_physical_config_t
  use mod_macropore_single_column_runtime,only:macropore_runtime_policy_t
  implicit none
  private
  character(*),parameter,public::FMR_MACRO_CORE_OPERATOR_NAME='manual-darcy-surface-connection-v1'
  character(*),parameter,public::FMR_MACRO_WET_WALL_OPERATOR_NAME='manual-darcy-wet-wall-v2'
  character(*),parameter,public::FMR_MACRO_CONTINUOUS_OPERATOR_NAME='manual-darcy-continuous-v3'
  character(*),parameter,public::FMR_MACRO_LOCAL_PHASE_OPERATOR_NAME='manual-darcy-local-matrix-phase-v4'
  character(*),parameter,public::FMR_MACRO_HYDRAULIC_WALL_OPERATOR_NAME='hydraulic-potential-wall-v5'
  public::configure_fmr_macropore_core_operator,configure_fmr_macropore_core_iteration
  public::configure_fmr_macropore_core_residual_budget
contains
  subroutine configure_fmr_macropore_core_operator(config,swkimpl,ok,wet_wall_darcy,continuous_saturated_head_difference, &
    consistent_matrix_phase,hydraulic_potential_wall)
    type(fmr_macropore_physical_config_t),intent(inout)::config
    integer,intent(in)::swkimpl
    logical,intent(out)::ok
    logical,intent(in),optional::wet_wall_darcy,continuous_saturated_head_difference,consistent_matrix_phase
    logical,intent(in),optional::hydraulic_potential_wall
    ok=.false.
    if(swkimpl/=0)return
    if(.not.allocated(config%matrix_area_fraction))return
    if(.not.config%valid_for_nodes(size(config%matrix_area_fraction)))return
    if(.not.ieee_is_finite(config%rate_template%unsaturated%entry_transition_width_cm))return
    if(config%rate_template%unsaturated%entry_transition_width_cm/=0.0_real64)return
    if(present(hydraulic_potential_wall))then
      if(hydraulic_potential_wall)then
        if(present(consistent_matrix_phase))then
          if(.not.consistent_matrix_phase)return
        endif
        if(present(wet_wall_darcy))then
          if(.not.wet_wall_darcy)return
        endif
        if(present(continuous_saturated_head_difference))then
          if(.not.continuous_saturated_head_difference)return
        endif
      endif
    endif
    if(present(consistent_matrix_phase))then
      if(consistent_matrix_phase)then
        if(present(wet_wall_darcy))then
          if(.not.wet_wall_darcy)return
        endif
        if(present(continuous_saturated_head_difference))then
          if(.not.continuous_saturated_head_difference)return
        endif
      endif
    endif
    ! Selection precedes material binding. Named operators retain their own
    ! qualification authority; selection alone does not establish admission.
    config%rate_template%matrix_origin_conductivity=.true.
    config%rate_template%unsaturated%entry_head_gate=.false.
    config%rate_template%perched_surface_connection=.true.
    if(present(wet_wall_darcy))config%rate_template%unsaturated%wet_wall_darcy=wet_wall_darcy
    if(present(continuous_saturated_head_difference))then
      config%rate_template%matrix_sat%continuous_head_difference=continuous_saturated_head_difference
      config%rate_template%interflow_sat%continuous_head_difference=continuous_saturated_head_difference
    endif
    if(present(consistent_matrix_phase))then
      config%rate_template%consistent_matrix_phase=consistent_matrix_phase
      if(consistent_matrix_phase)then
        config%rate_template%unsaturated%wet_wall_darcy=.true.
        config%rate_template%matrix_sat%continuous_head_difference=.true.
        config%rate_template%interflow_sat%continuous_head_difference=.true.
      endif
    endif
    if(present(hydraulic_potential_wall))then
      config%rate_template%hydraulic_potential_wall=hydraulic_potential_wall
      if(hydraulic_potential_wall)then
        config%rate_template%consistent_matrix_phase=.true.
        config%rate_template%unsaturated%wet_wall_darcy=.true.
        config%rate_template%matrix_sat%continuous_head_difference=.true.
        config%rate_template%interflow_sat%continuous_head_difference=.true.
      endif
    endif
    ok=.true.
  end subroutine
  pure subroutine configure_fmr_macropore_core_residual_budget(compartment,total,ok)
    real(real64),intent(inout)::compartment,total
    logical,intent(out)::ok
    ok=.false.
    if(.not.all(ieee_is_finite([compartment,total])))return
    if(min(compartment,total)<=0d0)return
    ! Explicit numerical refinement, separate from physical operator selection.
    ! Backend retains its existing atomic depth roundoff floor. No depth or
    ! iteration budget is increased and stricter caller values are preserved.
    compartment=min(compartment,1d-12)
    total=min(total,1d-12)
    ok=.true.
  end subroutine
  subroutine configure_fmr_macropore_core_iteration(policy,ok)
    type(macropore_runtime_policy_t),intent(inout)::policy
    logical,intent(out)::ok
    ok=.false.
    if(policy%source_reduction_retry_enabled)return
    policy%enabled=.true.
    policy%inner_richards_exchange_enabled=.true.
    policy%perched_jacobian_enabled=.true.
    policy%emit_stage_diagnostics=.false.
    ok=.true.
  end subroutine
end module mod_fmr_macropore_core_profile
