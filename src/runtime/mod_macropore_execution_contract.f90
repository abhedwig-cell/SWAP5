module mod_macropore_execution_contract
  use,intrinsic::iso_fortran_env,only:real64
  use mod_soil_water_solver_contract,only:soil_water_solver_t,soil_water_solver_workspace_base_t, &
       soil_water_solve_request_t,soil_water_solve_result_t
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_fmr_macropore_configuration,only:fmr_macropore_physical_config_t
  use mod_fmr_macropore_top_input,only:fmr_macropore_top_input_forcing_t
  use mod_macropore_runtime_policy,only:macropore_runtime_policy_t
  use mod_ppa_wu05_perch19_reduction_controller,only:macropore_reduction_continuation_t
  use mod_ppa_wu05a6_vertical_flux_reconstruction,only:vertical_flux_reconstruction_result_t
  implicit none
  private

  integer,parameter,public::MACRO_RUNTIME_NOT_RUN=0
  integer,parameter,public::MACRO_RUNTIME_INACTIVE=1
  integer,parameter,public::MACRO_RUNTIME_CONVERGED=2
  integer,parameter,public::MACRO_RUNTIME_RETRY=3
  integer,parameter,public::MACRO_RUNTIME_FAILED=4

  type, public :: macropore_runtime_result_t
    integer :: status=MACRO_RUNTIME_NOT_RUN
    logical :: retry_advised=.false.
    integer :: predictor_solves=0
    integer :: corrector_solves=0
    integer :: outer_iterations=0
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

  ! Trial executor: accepted state is read-only; the application owns commit.
  ! Concrete implementations are supplied at composition, never selected here.
  type,abstract,public::macropore_executor_t
  contains
    procedure(execute_configured_interface),deferred,public::execute_configured
  end type macropore_executor_t

  abstract interface
  subroutine execute_configured_interface(self,solver,workspace,base_request,accepted_macro,config, &
       policy,result,top_input,reduction_accepted)
    import :: macropore_executor_t, soil_water_solver_t, soil_water_solver_workspace_base_t, &
         soil_water_solve_request_t, macropore_continuation_state_t, fmr_macropore_physical_config_t, &
         macropore_runtime_policy_t, macropore_runtime_result_t, fmr_macropore_top_input_forcing_t, &
         macropore_reduction_continuation_t
    class(macropore_executor_t),intent(inout)::self
    class(soil_water_solver_t),intent(inout)::solver
    class(soil_water_solver_workspace_base_t),intent(inout)::workspace
    type(soil_water_solve_request_t),intent(in)::base_request
    type(macropore_continuation_state_t),intent(in)::accepted_macro
    type(fmr_macropore_physical_config_t),intent(in)::config
    type(macropore_runtime_policy_t),intent(in)::policy
    type(macropore_runtime_result_t),intent(out)::result
    type(fmr_macropore_top_input_forcing_t),intent(in)::top_input
    type(macropore_reduction_continuation_t),intent(in),optional::reduction_accepted
  end subroutine execute_configured_interface
  end interface
end module mod_macropore_execution_contract
