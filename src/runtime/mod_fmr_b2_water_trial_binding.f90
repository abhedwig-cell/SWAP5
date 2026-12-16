! B2 shared-energy candidate -> existing native Richards request providers.
! No committed state, no solver invocation, no provider priority change.
module mod_fmr_b2_water_trial_binding
 use iso_fortran_env, only: real64
 use ieee_arithmetic, only: ieee_is_finite
 use mod_fmr_b2_shared_surface_trial, only: b2_surface_result_t,B2_SHARED_OK
 use mod_soil_water_solver_contract, only: soil_water_parameter_set_t,soil_water_physical_state_t, &
     soil_water_boundary_conditions_t,soil_water_top_boundary_result_t,SW_TOP_BOUNDARY_AVAILABLE
 use mod_b110_default_mvg_provider, only: b110_default_mvg_parameters_t
 use mod_b110_dynamic_top_boundary_solver_adapter, only: b110_dynamic_top_boundary_solver_provider_t, &
     bind_b110_dynamic_top_boundary_solver_provider
 use mod_b110_root_sink_provider, only: b110_root_sink_provider_t,bind_b110_root_sink_provider
 implicit none
 private
 public :: bind_b2_water_trial,check_b2_water_trial
contains
 subroutine bind_b2_water_trial(surface,geometry,hydraulics,mean_method,base,dt,ponding_max,runoff_resistance, &
      runoff_exponent,top,root,ok)
   ! surface, geometry and hydraulics must outlive the trial solver call.
   type(b2_surface_result_t),target,intent(in)::surface
   type(soil_water_parameter_set_t),target,intent(in)::geometry
   type(b110_default_mvg_parameters_t),target,intent(in)::hydraulics
   integer,intent(in)::mean_method
   type(soil_water_physical_state_t),intent(in)::base
   real(real64),intent(in)::dt,ponding_max,runoff_resistance,runoff_exponent
   type(b110_dynamic_top_boundary_solver_provider_t),intent(out)::top
   type(b110_root_sink_provider_t),intent(out)::root
   logical,intent(out)::ok
   ok=.false.
   if(surface%status/=B2_SHARED_OK.or.base%active_nodes/=geometry%active_nodes)return
   if(.not.allocated(surface%root%root_extraction_sink))return
   if(size(surface%root%root_extraction_sink)/=base%active_nodes)return
   if(.not.all(ieee_is_finite([dt,ponding_max,runoff_resistance,runoff_exponent,base%ponding_depth])))return
   if(dt<=0.or.base%ponding_depth>1d-10.or.base%ponding_depth<0)return
   if(mean_method<1.or.mean_method>6.or.ponding_max<0.or.runoff_resistance<0.or.runoff_exponent<=0)return
   call bind_b110_dynamic_top_boundary_solver_provider(top,geometry,hydraulics,mean_method,base%ponding_depth,dt, &
      surface%canopy%net_rain_cm_per_day,0d0,0d0,0d0,surface%soil_actual,0d0,ponding_max, &
      runoff_resistance,runoff_exponent,implicit_conductivity=.true.)
   call bind_b110_root_sink_provider(root,surface%root%root_extraction_sink)
   ok=.true.
 end subroutine
 subroutine check_b2_water_trial(surface,top,root,candidate,boundary,tol,ok,soil_top)
   type(b2_surface_result_t),intent(in)::surface
   type(b110_dynamic_top_boundary_solver_provider_t),intent(in)::top
   type(b110_root_sink_provider_t),intent(in)::root
   type(soil_water_physical_state_t),intent(in)::candidate
   type(soil_water_boundary_conditions_t),intent(in)::boundary
   real(real64),intent(in)::tol
   logical,intent(out)::ok
   type(soil_water_top_boundary_result_t),intent(out)::soil_top
   real(real64),allocatable::sink(:)
   ok=.false.;soil_top=soil_water_top_boundary_result_t()
   if(surface%status/=B2_SHARED_OK.or.tol<=0.or..not.ieee_is_finite(tol))return
   if(candidate%active_nodes<=0.or.candidate%active_nodes/=root%active_nodes)return
   if(.not.allocated(candidate%pressure_head).or..not.allocated(candidate%water_content))return
   if(size(candidate%pressure_head)/=candidate%active_nodes.or.size(candidate%water_content)/=candidate%active_nodes)return
   if(candidate%ponding_depth>1d-10.or.candidate%ponding_depth<0)return
   call top%evaluate(candidate%pressure_head(1),candidate%water_content(1),candidate%ponding_depth,boundary,soil_top)
   if(soil_top%status/=SW_TOP_BOUNDARY_AVAILABLE)return
   if(abs(soil_top%bare_soil_evaporation-surface%soil_actual)>tol.or. &
      abs(soil_top%ponded_water_evaporation)>tol.or.soil_top%candidate_ponding_depth>1d-10.or. &
      abs(soil_top%runoff_depth)>tol*top%step_duration.or. &
      abs(soil_top%actual_top_flux-(surface%soil_actual-surface%canopy%net_rain_cm_per_day))>tol)return
   allocate(sink(candidate%active_nodes))
   call root%evaluate(candidate%pressure_head,candidate%water_content,sink)
   if(abs(sum(sink)-surface%transpiration_actual)>tol)return
   ok=.true.
   ! This is an interface reconciliation at candidate heads, not a proof of
   ! Richards convergence. The caller must reevaluate energy/uptake at the final
   ! hydraulic and thermal state, then enforce flux and ledger convergence.
 end subroutine
end module
