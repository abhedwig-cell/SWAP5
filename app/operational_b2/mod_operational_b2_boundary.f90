! Experimental operational ET boundary. Original water/heat owners remain native.
! No HeadCalc or soil-temperature trial is called from this module or callback.
module mod_operational_b2_boundary
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_operational_b2_timing,only:observe_operational_ticks
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_operational_b2_canopy_closure
 use mod_operational_b2_ground_closure
 use mod_operational_b2_snow
 implicit none
 private
 public::operational_b2_enabled,operational_result,operational_trial_ready,operational_trials
 public::operational_request,operational_pending,operational_correctors,operational_clock
 public::operational_dt,operational_snow_albedo,operational_surface_hint
 public::root_query_head,root_query_theta,evaluate_operational_boundary
 public::operational_pool,operational_canopy_base,operational_canopy_candidate,operational_precipitation
 public::operational_ground_snapshot,operational_ground_candidate,operational_ground_information,operational_drain
 type(b2_surface_result_t),save::operational_surface_hint
 type(b2_surface_result_t),save::operational_result
 logical,save::operational_trial_ready=.false.
 integer,save::operational_trials=0
 type(b2_surface_request_t),save::operational_request
 logical,save::operational_pending=.false.
 integer,save::operational_correctors=0
 real(real64),save::operational_clock=-1
 real(real64),save::operational_dt=-1
 real(real64),allocatable,save::root_query_head(:),root_query_theta(:)
 type(b2_phase_pool_parameters_t),save::operational_pool
 type(b2_phase_pool_state_t),save::operational_canopy_base
 type(b2_phase_canopy_result_t),save::operational_canopy_candidate
 type(b2_phase_pool_forcing_t),save::operational_precipitation
 type(operational_snow_snapshot_t),save::operational_ground_snapshot
 type(b2_phase_pool_result_t),save::operational_ground_candidate
 type(operational_ground_closure_info_t),save::operational_ground_information
 real(real64),save::operational_snow_albedo=.65d0
 real(real64),save::operational_drain=0
contains
 subroutine evaluate_operational_boundary(r,y,available,previous_surface)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(out)::y
  logical,intent(out)::available
  type(b2_surface_result_t),optional,intent(in)::previous_surface
  integer::status
  integer(int64)::start
  type(b2_surface_request_t)::current
  root_query_head=r%hydraulic%pressure_head;root_query_theta=r%hydraulic%water_content
  call observe_operational_snow(operational_ground_snapshot,status)
  available=.false.
  if(status/=0)return
  current=r
  ! EXPLICIT EXPERIMENTAL equilibrium-selection recipe. The accepted anchor
  ! is frozen for this entire interval, including every FD/line/FULL query and
  ! native-water corrector. Never use a last evaluated or unaccepted root.
  if(operational_surface_hint%produced)then
   if(operational_surface_hint%transfer%produced)then
    if(ieee_is_finite(operational_surface_hint%transfer%inv_obukhov_m))then
     current%transfer_parameters%stability_root_continuation=.true.
     current%transfer_parameters%stability_root_anchor_inv_m=operational_surface_hint%transfer%inv_obukhov_m
    endif
   endif
  endif
  ! Radiation follows the real canonical snow-origin stock, not an old daily
  ! native Snow2 switch or a temperature-based inferred phase.
  if(operational_ground_snapshot%pool%snow_ice>0)current%ground_albedo=operational_snow_albedo
  call system_clock(start)
  if(present(previous_surface))then
   ! Actual-water corrections reuse a DISTINCT successful trial of THIS
   ! immutable physical interval; no candidate stock/source becomes its base.
   call trial_operational_ground_one_newton(operational_pool,operational_ground_snapshot%pool,operational_canopy_base,current,y, &
    operational_ground_candidate,operational_canopy_candidate,operational_drain,available, &
    input_forcing=operational_precipitation,information=operational_ground_information,previous_surface=previous_surface)
  elseif(operational_surface_hint%produced)then
   ! Numerical coordinates from a DISTINCT last ACCEPTED result only. Native
   ! operators, physical bases, sources and every certificate remain CURRENT.
   call trial_operational_ground_one_newton(operational_pool,operational_ground_snapshot%pool,operational_canopy_base,current,y, &
    operational_ground_candidate,operational_canopy_candidate,operational_drain,available, &
    input_forcing=operational_precipitation,information=operational_ground_information,previous_surface=operational_surface_hint)
  else
   call trial_operational_ground_one_newton(operational_pool,operational_ground_snapshot%pool,operational_canopy_base,current,y, &
    operational_ground_candidate,operational_canopy_candidate,operational_drain,available, &
    input_forcing=operational_precipitation,information=operational_ground_information)
  endif
  if(.not.available)write(*,*)'OPERATIONAL_TRANSFER_ROOT_SELECTION_REFUSAL', &
   current%transfer_parameters%stability_root_continuation,current%transfer_parameters%stability_root_anchor_inv_m
  call observe_operational_ticks(start,2,available)
  operational_trials=operational_trials+1
 end subroutine
 logical function operational_b2_enabled()result(enabled)
  character(32)::value
  integer::status
  call get_environment_variable('SWAP_OPERATIONAL_B2',value,status=status)
  enabled=status==0.and.trim(value)=='1'
 end function
end module
