! Read-only numerical trace of an actual request. Original case/forcing and
! native checkpoint retain full input authority; this is a diagnostic view.
module mod_b2_surface_newton_trace
 use iso_fortran_env,only:real64
 use mod_b2_shared_surface_energy
 use mod_b2_atmospheric_transfer,only:trial_b2_atmospheric_transfer,b2_transfer_result_t
 implicit none
 private
 public::trace_b2_shared_surface_request
contains
 subroutine trace_b2_shared_surface_request(r,unit)
  type(b2_surface_request_t),intent(in)::r
  integer,intent(in)::unit
  type(b2_surface_result_t)::replay
  type(b2_transfer_result_t)::transfer
  real(real64)::bounds(2),seed(5),fraction
  integer::side,j
  write(unit,*)'SURFACE_REQUEST_AIR',r%seconds,r%air_c,r%air_q,r%pressure_pa,r%air_density
  write(unit,*)'SURFACE_REQUEST_RADIATION',r%sw_down,r%lw_down,r%ground_albedo,r%ground_emissivity
  write(unit,*)'SURFACE_REQUEST_CANOPY',r%cover,r%lai,r%storage_mm,r%canopy_capacity_mm,r%rain_mm,r%stomatal
  write(unit,*)'SURFACE_REQUEST_PHASE',r%ground_phase_active,r%ground_ice,r%ground_bare_soil, &
   r%ground_temperature_c,r%ground_vapor_capacity_mm,r%canopy_phase_active,r%canopy_ice, &
   r%canopy_temperature_c,r%canopy_phase_precip_mm
  write(unit,*)'SURFACE_REQUEST_TRANSFER',r%dynamic_transfer,r%transfer_parameters
  write(unit,*)'SURFACE_REQUEST_HEAT',r%heat_conductance,r%heat_intercept_c,r%hydraulic_capacity_mm, &
   r%top_liquid_slope_w_m2_k,r%top_liquid_intercept_w_m2
  call trial_b2_shared_surface(r,replay,diagnostics_unit=unit)
  write(unit,*)'SURFACE_TRACE_RESULT',replay%produced,replay%status,replay%solver_reason,replay%solver_iterations
  if(replay%produced)return
  if(r%air_condensate_export.and.r%ground_phase_active.and.(r%canopy_phase_active.or.r%lai==0))then
   call trace_b2_saturated_air_reduction(r,unit,replay%solver_last_temperature)
   call trace_b2_clear_air_reduction(r,unit,replay%solver_last_temperature)
   return
  endif
  ! Isolate both smooth canopy topologies. A converged continuation is NOT
  ! an accepted result: only a root whose wet-demand sign matches its branch
  ! is also a root of the historical discontinuous physical graph.
  seed=replay%solver_last_x
  do side=1,2
   call trial_b2_shared_surface(r,replay,initial_guess=seed,diagnostics_unit=unit, &
    diagnostic_canopy_topology=side)
   write(unit,*)'SURFACE_TOPOLOGY_RESULT',side,replay%solver_reason,replay%solver_last_x, &
    replay%canopy_potential_vapor_mm,maxval(abs(replay%solver_last_residual))
  enddo
  ! Read-only numerical multistart over actual prescribed donor temperatures.
  ! Each seed must solve the unchanged full native equations and all gates.
  bounds=r%air_c
  if(r%ground_phase_active)then
   bounds(1)=min(bounds(1),r%ground_temperature_c);bounds(2)=max(bounds(2),r%ground_temperature_c)
  endif
  if(r%canopy_phase_active)then
   bounds(1)=min(bounds(1),r%canopy_temperature_c);bounds(2)=max(bounds(2),r%canopy_temperature_c)
  endif
  do side=1,2
   if(bounds(side)==r%air_c)cycle
   do j=1,4
    fraction=real(j,real64)/4
    seed=r%air_c;seed(5)=r%air_q*1000
    seed(2)=r%air_c+fraction*(bounds(side)-r%air_c);seed(4)=seed(2)
    call trial_b2_atmospheric_transfer(r%transfer_parameters,r%air_c,r%air_q,seed(4),seed(5)/1000,transfer)
    write(unit,*)'SURFACE_SEED_TRANSFER',side,j,seed(4),transfer%status,transfer%ra,transfer%rf
    call trial_b2_shared_surface(r,replay,initial_guess=seed)
    write(unit,*)'SURFACE_SEED_RESULT',side,j,replay%produced,replay%status,replay%solver_attempt, &
     replay%solver_reason,replay%temperature,replay%node_q,maxval(abs(replay%residual))
   enddo
  enddo
 end subroutine
end module
