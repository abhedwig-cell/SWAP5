! Experimental B2 enclosing water/energy trial at supplied thermal endpoint.
! No committed owners are modified; caller must transact canopy/Boesten/water
! and eventual heat state together, never publish an unqualified candidate.
module mod_fmr_b2_coupled_water_trial
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_fmr_b2_shared_surface_trial
 use mod_fmr_b2_water_trial_binding
 use mod_rutter_interception_process,only:rutter_interval_input_t
 use mod_rutter_source_window_processor,only:rutter_source_state_t
 use mod_interception_source_window_runtime,only:interception_source_window_t
 use mod_restricted_surface_evaporation,only:boesten_evaporation_parameters_t,boesten_evaporation_state_t
 use mod_root_water_uptake_process,only:root_water_uptake_parameters_t,root_water_uptake_request_t
 use mod_soil_water_solver_contract
 use mod_surface_evaporation_capacity_contract,only:surface_evaporation_capacity_provider_t
 use mod_b110_default_mvg_provider,only:b110_default_mvg_parameters_t
 use mod_b110_root_sink_provider,only:b110_root_sink_provider_t
 use mod_b110_dynamic_top_boundary_solver_adapter,only:b110_dynamic_top_boundary_solver_provider_t
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_DYNAMIC_PROVIDER
 implicit none
 private
 integer,parameter,public::B2_COUPLED_OK=0,B2_COUPLED_INVALID=1,B2_COUPLED_SURFACE=2,B2_COUPLED_WATER=3,B2_COUPLED_RETRY=4
 type,public::b2_coupled_water_result_t
   integer::status=B2_COUPLED_INVALID,outer_iterations=0,water_status=0,surface_status=0,unsupported_mask=0
   real(real64)::flux_discrepancy=0,soil_water_residual_cm=0
   type(soil_water_solve_result_t)::water
   type(b2_surface_result_t)::surface
 end type
 public::solve_b2_coupled_water_trial
contains
 subroutine solve_b2_coupled_water_trial(f,window,canopy,endpoint,ct,bp,bs,capacity,rp,rq,geometry,hydraulics, &
      base_request,solver,workspace,ponding_max,runoff_resistance,runoff_exponent,flux_tol,water_tol,max_outer,result)
   type(b2_surface_forcing_t),intent(in)::f
   type(interception_source_window_t),intent(in)::window
   type(rutter_source_state_t),intent(in)::canopy
   real(real64),intent(in)::endpoint
   type(rutter_interval_input_t),intent(in)::ct
   type(boesten_evaporation_parameters_t),intent(in)::bp
   type(boesten_evaporation_state_t),intent(in)::bs
   class(surface_evaporation_capacity_provider_t),intent(in)::capacity
   type(root_water_uptake_parameters_t),intent(in)::rp
   type(root_water_uptake_request_t),intent(in)::rq
   type(soil_water_parameter_set_t),target,intent(in)::geometry
   type(b110_default_mvg_parameters_t),target,intent(in)::hydraulics
   type(soil_water_solve_request_t),intent(in)::base_request
   class(soil_water_solver_t),intent(inout)::solver
   class(soil_water_solver_workspace_base_t),intent(inout)::workspace
   real(real64),intent(in)::ponding_max,runoff_resistance,runoff_exponent,flux_tol,water_tol
   integer,intent(in)::max_outer
   type(b2_coupled_water_result_t),intent(out)::result
   type(b2_surface_result_t),target::surface
   type(b2_surface_result_t)::check
   type(soil_water_solve_request_t)::request
   type(soil_water_solve_result_t)::water
   type(soil_water_physical_state_t)::guess
   type(soil_water_top_boundary_result_t)::top_result
   type(b110_dynamic_top_boundary_solver_provider_t),target::top
   type(b110_root_sink_provider_t),target::root
   real(real64)::dt,flux_error,ledger
   real(real64),allocatable::side_source(:),side_sink(:)
   integer::j,n
   logical::ok
   result=b2_coupled_water_result_t()
   if(.not.all(ieee_is_finite([flux_tol,water_tol,endpoint])))return
   if(flux_tol<=0.or.water_tol<=0.or.max_outer<=0)return
   if(.not.associated(base_request%parameters,geometry))return
   if(base_request%physical%macropore_active.or.base_request%boundary%matrix_source_area_partition.or. &
      base_request%boundary%top_mode/=FSI_TOP_MODE_DYNAMIC_PROVIDER)return
   if(base_request%boundary%bottom_mode/=2.and.base_request%boundary%bottom_mode/=7)return
   if(.not.associated(base_request%evaluation%source_sink).or..not.associated(base_request%evaluation%constitutive))return
   n=geometry%active_nodes
   if(n<=0.or..not.allocated(geometry%dz))return
   if(size(geometry%dz)/=n)return
   dt=base_request%step_duration
   if(.not.ieee_is_finite(dt).or.dt<=0.or.abs(dt-(endpoint-canopy%accepted_until()))>1d-12)return
   request=base_request
   request%evaluation%root_sink=>root;request%evaluation%dynamic_top_boundary=>top
   guess=request%base_state
   if(.not.allocated(guess%pressure_head).or..not.allocated(guess%water_content))return
   if(size(guess%pressure_head)/=n.or.size(guess%water_content)/=n)return
   allocate(side_source(n),side_sink(n))
   ! Gate restricted to no side water sources/sinks; no omitted ledger term.
   call request%evaluation%source_sink%evaluate(guess%pressure_head,guess%water_content,side_source,side_sink)
   if(any(side_source/=0).or.any(side_sink/=0))return
   do j=1,max_outer
     result%outer_iterations=j
     call solve_b2_surface_trial(f,window,canopy,endpoint,ct,bp,bs,guess,capacity,rp,rq,surface)
     result%surface_status=surface%status;result%unsupported_mask=surface%unsupported_mask
     if(surface%status/=B2_SHARED_OK)then
       result%status=B2_COUPLED_SURFACE;return
     end if
     call bind_b2_water_trial(surface,geometry,hydraulics,request%numerical%conductivity_mean_method, &
        request%base_state,dt,ponding_max,runoff_resistance,runoff_exponent,top,root,ok)
     if(.not.ok)return
     call solver%solve(request,workspace,water)
     result%water_status=water%status
     if(water%status/=SW_SOLVE_CONVERGED)then
       result%status=B2_COUPLED_WATER;return
     end if
     call check_b2_water_trial(surface,top,root,water%candidate_state,request%boundary,flux_tol,ok,top_result)
     call solve_b2_surface_trial(f,window,canopy,endpoint,ct,bp,bs,water%candidate_state,capacity,rp,rq,check)
     result%surface_status=check%status;result%unsupported_mask=check%unsupported_mask
     if(check%status/=B2_SHARED_OK)then
       result%status=B2_COUPLED_SURFACE;return
     end if
     flux_error=max(abs(surface%soil_actual-check%soil_actual),abs(surface%interception_actual-check%interception_actual), &
      abs(surface%canopy%net_rain_cm_per_day-check%canopy%net_rain_cm_per_day), &
      maxval(abs(surface%root%root_extraction_sink-check%root%root_extraction_sink)))
     result%flux_discrepancy=flux_error
     if(ok.and.flux_error<flux_tol)then
       call request%evaluation%source_sink%evaluate(water%candidate_state%pressure_head, &
         water%candidate_state%water_content,side_source,side_sink)
       if(any(side_source/=0).or.any(side_sink/=0))return
       ledger=sum((water%candidate_state%water_content-base_request%base_state%water_content)*geometry%dz)- &
         dt*(water%bottom_flux-water%top_flux-surface%transpiration_actual)
       result%soil_water_residual_cm=ledger
       if(abs(ledger)>water_tol.or.abs(water%top_flux-top_result%actual_top_flux)>flux_tol)then
         result%status=B2_COUPLED_RETRY;return
       end if
       ! Rutter checks the gross-source water ledger internally; the caller
       ! retains the original trial and candidate for eventual common commit.
       result%surface=surface;result%water=water;result%status=B2_COUPLED_OK
       return
     end if
     guess=water%candidate_state
   end do
   result%status=B2_COUPLED_RETRY
 end subroutine
end module
