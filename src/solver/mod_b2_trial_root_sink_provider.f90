! EXPERIMENTAL_NOT_QUALIFIED. Opt-in trial-head Feddes provider.
! Rates are cm/day per compartment (not volumetric sinks or interval amounts).
! No committed state, pointers to caller data, or last-trial diagnostics are kept.
module mod_b2_trial_root_sink_provider
  use iso_fortran_env, only: real64
  use ieee_arithmetic, only: ieee_is_finite
  use mod_soil_water_solver_contract, only: root_sink_provider_t
  use mod_process_hydraulic_view, only: process_hydraulic_view_t
  use mod_root_water_uptake_process
  implicit none
  private
  type, extends(root_sink_provider_t), public :: b2_trial_root_sink_provider_t
    private
    type(root_water_uptake_parameters_t) :: parameters
    type(root_water_uptake_request_t) :: request
    logical :: bound=.false.
  contains
    procedure :: evaluate => evaluate_b2_roots
    procedure :: trial => trial_b2_roots
  end type
  public :: bind_b2_trial_root_sink_provider
contains
  subroutine bind_b2_trial_root_sink_provider(provider,parameters,request,status)
    type(b2_trial_root_sink_provider_t), intent(out) :: provider
    type(root_water_uptake_parameters_t), intent(in) :: parameters
    type(root_water_uptake_request_t), intent(in) :: request
    integer, intent(out) :: status
    type(root_water_uptake_request_t) :: probe
    type(process_hydraulic_view_t) :: view
    type(root_water_uptake_flux_result_t) :: flux
    type(root_water_uptake_diagnostics_t) :: diagnostic
    provider=b2_trial_root_sink_provider_t()
    ! Let the process owner validate parameters and request header first.
    call evaluate_macro_feddes_drought_uptake(parameters,view,request,flux,diagnostic)
    status=diagnostic%status
    if(status/=ROOT_UPTAKE_OK.and.status/=ROOT_UPTAKE_INVALID_HYDRAULIC_VIEW)return
    ! Validate a rooted CDF even for a currently zero-demand request.
    probe=request
    probe%potential_transpiration=max(1d-6,request%potential_transpiration)
    view%active_nodes=parameters%active_nodes
    view%pressure_head=spread(-100d0,1,parameters%active_nodes)
    call evaluate_macro_feddes_drought_uptake(parameters,view,probe,flux,diagnostic)
    status=diagnostic%status
    if(status/=ROOT_UPTAKE_OK)return
    provider%parameters=parameters
    provider%request=request
    provider%bound=.true.
  end subroutine

  subroutine trial_b2_roots(self,pressure_head,water_content,flux,diagnostic)
    class(b2_trial_root_sink_provider_t), intent(in) :: self
    real(real64), intent(in) :: pressure_head(:),water_content(:)
    type(root_water_uptake_flux_result_t), intent(out) :: flux
    type(root_water_uptake_diagnostics_t), intent(out) :: diagnostic
    type(process_hydraulic_view_t) :: view
    integer :: n
    flux=root_water_uptake_flux_result_t()
    diagnostic=root_water_uptake_diagnostics_t()
    diagnostic%status=ROOT_UPTAKE_INVALID_REQUEST
    if(.not.self%bound)return
    diagnostic%status=ROOT_UPTAKE_INVALID_HYDRAULIC_VIEW
    n=self%parameters%active_nodes
    if(size(pressure_head)/=n.or.size(water_content)/=n)return
    if(any(.not.ieee_is_finite(pressure_head)).or.any(.not.ieee_is_finite(water_content)))return
    view%active_nodes=n
    view%pressure_head=pressure_head
    view%water_content=water_content
    call evaluate_macro_feddes_drought_uptake(self%parameters,view,self%request,flux,diagnostic)
  end subroutine

  subroutine evaluate_b2_roots(self,pressure_head,water_content,root_sink)
    class(b2_trial_root_sink_provider_t), intent(in) :: self
    real(real64), intent(in) :: pressure_head(:),water_content(:)
    real(real64), intent(out) :: root_sink(:)
    type(root_water_uptake_flux_result_t) :: flux
    type(root_water_uptake_diagnostics_t) :: diagnostic
    call self%trial(pressure_head,water_content,flux,diagnostic)
    ! Frozen solver ABI has no status result. Match existing providers' fail-fast
    ! contract; callers wanting recoverable input checks use trial before solve.
    if(diagnostic%status/=ROOT_UPTAKE_OK)error stop 'B2 trial root provider: invalid trial'
    if(size(root_sink)/=size(flux%root_extraction_sink))error stop 'B2 root sink shape'
    root_sink=flux%root_extraction_sink
  end subroutine
end module
