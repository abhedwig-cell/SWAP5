! Read-only numerical trace of an actual request. Original case/forcing and
! native checkpoint retain full input authority; this is a diagnostic view.
module mod_b2_surface_newton_trace
 use mod_b2_shared_surface_energy
 implicit none
 private
 public::trace_b2_shared_surface_request
contains
 subroutine trace_b2_shared_surface_request(r,unit)
  type(b2_surface_request_t),intent(in)::r
  integer,intent(in)::unit
  type(b2_surface_result_t)::replay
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
 end subroutine
end module
