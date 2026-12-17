! Experimental B2 joint hydrothermal candidate and atomic publication seam.
! Uses actual native water solve, heat solve, Rutter and Boesten state owners.
! No production/default policy change; ponding/frost and side terms deferred.
module mod_fmr_b2_hydrothermal_trial
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_fmr_b2_shared_surface_trial
 use mod_fmr_b2_coupled_water_trial
 use mod_rutter_interception_process,only:rutter_interval_input_t
 use mod_rutter_source_window_processor
 use mod_interception_source_window_runtime,only:interception_source_window_t
 use mod_restricted_surface_evaporation,only:boesten_evaporation_parameters_t,boesten_evaporation_state_t
 use mod_root_water_uptake_process,only:root_water_uptake_parameters_t,root_water_uptake_request_t
 use mod_soil_water_solver_contract
 use mod_surface_evaporation_capacity_contract,only:surface_evaporation_capacity_provider_t
 use mod_b110_default_mvg_provider,only:b110_default_mvg_parameters_t
 use mod_process_hydraulic_view
 use mod_restricted_soil_temperature
 implicit none
 private
 integer,parameter,public::B2_HYDROTHERMAL_OK=0,B2_HYDROTHERMAL_INVALID=1,B2_HYDROTHERMAL_WATER=2, &
   B2_HYDROTHERMAL_HEAT=3,B2_HYDROTHERMAL_RETRY=4,B2_HYDROTHERMAL_UNSUPPORTED=5
 type,public::b2_hydrothermal_candidate_t
   private
   logical::ready=.false.,canopy_heat_active=.false.
   real(real64)::old_canopy_sensible=0,new_canopy_sensible=0
   integer(int64)::column=0,revision=-1
   type(soil_water_physical_state_t)::old_water,new_water
   type(soil_temperature_state_t)::old_heat,new_heat
   type(rutter_source_state_t)::old_canopy,new_canopy
   type(boesten_evaporation_state_t)::old_boesten,new_boesten
 end type
 type,public::b2_hydrothermal_diagnostics_t
   integer::status=B2_HYDROTHERMAL_INVALID,outer_iterations=0,total_water_iterations=0,water_status=0,heat_status=0,surface_status=-1,unsupported_mask=0
   real(real64)::heat_flux_mismatch_w_m2=0,profile_mismatch_c=0,combined_sensible_residual_j_cm2=0
   real(real64)::soil_water_ledger_cm=0,canopy_water_ledger_cm=0,canopy_sensible_change_j_cm2=0
   type(b2_coupled_water_result_t)::water
   type(b2_advective_heat_result_t)::heat
 end type
 public::prepare_b2_hydrothermal_trial,commit_b2_hydrothermal_trial
contains
 subroutine prepare_b2_hydrothermal_trial(f,window,canopy,endpoint,ct,bp,bs,capacity,rp,rq,geometry,hydraulics, &
    base_request,solver,workspace,ponding_max,runoff_resistance,runoff_exponent,flux_tol,water_tol,max_water_outer, &
    heat_parameters,heat_numerical,heat_forcing,heat_state,heat_workspace,heat_tol,temp_tol,max_heat_outer, &
    column,revision,candidate,diagnostics,canopy_sensible_j_cm2)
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
   integer,intent(in)::max_water_outer
   type(soil_temperature_parameters_t),intent(in)::heat_parameters
   type(soil_temperature_numerical_config_t),intent(in)::heat_numerical
   type(soil_temperature_forcing_t),intent(in)::heat_forcing
   type(soil_temperature_state_t),intent(in)::heat_state
   type(soil_temperature_workspace_t),intent(inout)::heat_workspace
   real(real64),intent(in)::heat_tol,temp_tol
   integer,intent(in)::max_heat_outer
   integer(int64),intent(in)::column,revision
   type(b2_hydrothermal_candidate_t),intent(out)::candidate
   type(b2_hydrothermal_diagnostics_t),intent(out)::diagnostics
   real(real64),optional,intent(in)::canopy_sensible_j_cm2
   type(b2_surface_forcing_t)::fs
   type(soil_temperature_forcing_t)::hf
   type(soil_temperature_state_t)::next_heat,perturbed
   type(b2_advective_heat_result_t)::heat,h2
   type(b2_coupled_water_result_t)::water
   type(process_hydraulic_view_t)::start_view,end_view
   type(rutter_source_state_t)::next_canopy
   real(real64),allocatable::tbase(:),tend(:),faces(:)
   real(real64)::t0,dt,gactual,geffect,teffect,root_heat,soil_water_heat,combined,canopy_change,rain_heat,wet_heat,gas_correction
   integer::i,j,n,status
   logical::ok
   candidate=b2_hydrothermal_candidate_t();diagnostics=b2_hydrothermal_diagnostics_t()
   if(column<=0.or.revision<0.or.revision==huge(revision))return
   if(.not.all(ieee_is_finite([heat_tol,temp_tol,endpoint])).or.heat_tol<=0.or.temp_tol<=0.or.max_heat_outer<=0)return
   if(.not.window%valid())return
   ! Wet process is opt-in through an explicit committed canopy heat stock.
   ! No rain-temperature inference, ponding, side flux or phase change.
   if(.not.present(canopy_sensible_j_cm2))then
     if(window%aggregate_value()/=0.or.canopy%canopy_storage()/=0)then
       diagnostics%status=B2_HYDROTHERMAL_UNSUPPORTED;return
     end if
   end if
   if(ct%surface_irrigation_cm_per_day/=0.or. &
     base_request%boundary%bottom_flux>0.or.heat_forcing%snow_water_storage_cm/=0.or.f%vegetation_storage_flux/=0)then
     diagnostics%status=B2_HYDROTHERMAL_UNSUPPORTED;return
   end if
   n=geometry%active_nodes
   if(.not.heat_parameters%ready().or.n/=heat_parameters%active_nodes.or..not.allocated(geometry%dz).or. &
      .not.allocated(geometry%node_distance))return
   if(size(geometry%dz)/=n.or.size(geometry%node_distance)/=n)return
   if(any(heat_parameters%dz_cm/=geometry%dz).or.any(heat_parameters%distance_above_cm/=geometry%node_distance))return
   call build_process_hydraulic_view(base_request%base_state,start_view,ok)
   if(.not.ok)return
   call copy_soil_temperature_profile(heat_state,tbase,status)
   if(status/=SOIL_TEMP_OK)return
   if(size(tbase)/=n.or.any(tbase<=0))return
   t0=canopy%accepted_until();dt=endpoint-t0
   if(dt<=0.or.abs(dt-base_request%step_duration)>1d-12)return
   if(t0<window%start_time().or.endpoint>window%end_time())return
   fs=f;fs%soil_t=tbase(1);fs%soil_water_temperature_c=tbase(1);fs%root_water_temperature_c=tbase
   fs%water_heat_capacity_j_cm3_k=B2_NET_WATER_HEAT_CAPACITY_J_CM3_K
   fs%canopy_heat_active=present(canopy_sensible_j_cm2)
   fs%canopy_sensible_start_j_cm2=0
   if(present(canopy_sensible_j_cm2))then
     fs%canopy_sensible_start_j_cm2=canopy_sensible_j_cm2
     if(.not.ieee_is_finite(canopy_sensible_j_cm2))return
     if(window%aggregate_value()>0.and..not.f%rain_temperature_available)then
       diagnostics%status=B2_HYDROTHERMAL_UNSUPPORTED;return
     end if
   end if
   call b2_top_thermal_conductance(heat_parameters,start_view%water_content,start_view%water_content,fs%soil_conductance,status)
   if(status/=SOIL_TEMP_OK)return
   hf=heat_forcing;hf%top_boundary_mode=SOIL_TEMP_TOP_PRESCRIBED_TEMPERATURE
   allocate(faces(n+1))
   do j=1,max_heat_outer
     diagnostics%outer_iterations=j
     call solve_b2_coupled_water_trial(fs,window,canopy,endpoint,ct,bp,bs,capacity,rp,rq,geometry,hydraulics, &
       base_request,solver,workspace,ponding_max,runoff_resistance,runoff_exponent,flux_tol,water_tol,max_water_outer,water)
     diagnostics%surface_status=water%surface_status;diagnostics%unsupported_mask=water%unsupported_mask
     diagnostics%water_status=water%status;diagnostics%total_water_iterations=diagnostics%total_water_iterations+water%outer_iterations
     if(water%status/=B2_COUPLED_OK)then
       diagnostics%status=B2_HYDROTHERMAL_WATER;return
     end if
     call build_process_hydraulic_view(water%water%candidate_state,end_view,ok)
     if(.not.ok)return
     ! Recover conservative face fluxes from the native finite-volume water
     ! ledger. Positive upward, no side terms in admitted water gate.
     faces(1)=water%water%top_flux
     do i=1,n
       faces(i+1)=faces(i)+water%surface%root%root_extraction_sink(i)+ &
          geometry%dz(i)*(end_view%water_content(i)-start_view%water_content(i))/dt
     end do
     if(abs(faces(n+1)-water%water%bottom_flux)*dt>water_tol)return
     faces(n+1)=water%water%bottom_flux
     ! Only outward bottom water; upward flow requires a supplied donor temperature.
     if(faces(n+1)>0)return
     if(abs(faces(1)-(water%surface%soil_actual-water%surface%canopy%net_rain_cm_per_day))>flux_tol)return
     hf%prescribed_surface_temperature_c=water%surface%soil_t
     call trial_b2_advective_soil_temperature(heat_parameters,heat_numerical,hf,start_view,end_view,heat_state, &
       t0,endpoint,faces,water%surface%root%root_extraction_sink,water%surface%net_rain_temperature_c,0d0,water_tol, &
       heat_workspace,next_heat,heat,water%surface%canopy%net_rain_cm_per_day,water%surface%soil_actual)
     diagnostics%heat_status=heat%status
     if(heat%status/=SOIL_TEMP_OK)then
       diagnostics%status=B2_HYDROTHERMAL_HEAT;return
     end if
     call copy_soil_temperature_profile(next_heat,tend,status)
     if(status/=SOIL_TEMP_OK)return
     gactual=heat%top_conductive/8.64d0
     diagnostics%heat_flux_mismatch_w_m2=abs(gactual-water%surface%ground_heat)
     diagnostics%profile_mismatch_c=maxval(abs(tend-fs%root_water_temperature_c))
     if(diagnostics%heat_flux_mismatch_w_m2<heat_tol.and.diagnostics%profile_mismatch_c<temp_tol)then
       ! Independent interface reconciliation: enthalpy carried at true
       ! evaporating temperatures, not twice counted as latent heat.
       root_heat=B2_NET_WATER_HEAT_CAPACITY_J_CM3_K*water%surface%transpiration_actual*water%surface%dry_t
       soil_water_heat=B2_NET_WATER_HEAT_CAPACITY_J_CM3_K*water%surface%soil_actual*water%surface%soil_t
       canopy_change=water%surface%canopy_sensible_end_j_cm2-fs%canopy_sensible_start_j_cm2
       rain_heat=B2_CANOPY_WATER_HEAT_CAPACITY*water%surface%gross_rain_cm_day*fs%rain_temperature_c
       wet_heat=B2_CANOPY_WATER_HEAT_CAPACITY*water%surface%interception_actual*water%surface%wet_t
       ! Outside the wet-heat branch canopy is dry and these terms vanish.
       ! Account explicitly for the effective displaced-gas correction where
       ! free liquid (full cp) enters the soil (water-minus-air cp).
       gas_correction=(B2_CANOPY_WATER_HEAT_CAPACITY-B2_NET_WATER_HEAT_CAPACITY_J_CM3_K)* &
          water%surface%canopy%net_rain_cm_per_day*water%surface%net_rain_temperature_c
       combined=heat%storage_change+canopy_change-dt*(8.64d0*(water%surface%rn-water%surface%h_up-water%surface%le_up) &
           +heat%bottom_conductive_into+heat%bottom_advective_into-root_heat-soil_water_heat+rain_heat-wet_heat-gas_correction)
       diagnostics%canopy_sensible_change_j_cm2=canopy_change
       diagnostics%combined_sensible_residual_j_cm2=combined
       if(abs(combined)>heat_numerical%energy_abs_tolerance_j_cm2+ &
          dt*8.64d0*(heat_tol+abs(water%surface%energy_residual))+ &
          dt*B2_NET_WATER_HEAT_CAPACITY_J_CM3_K*temp_tol* &
          (water%surface%soil_actual+water%surface%transpiration_actual)+ &
          dt*B2_NET_WATER_HEAT_CAPACITY_J_CM3_K*flux_tol*abs(tend(1)))then
         diagnostics%status=B2_HYDROTHERMAL_RETRY;return
       end if
       call accept_rutter_source_trial(window,canopy,water%surface%canopy_trial,next_canopy,status)
       if(status/=RUTTER_WINDOW_OK)return
       diagnostics%soil_water_ledger_cm=water%soil_water_residual_cm
       diagnostics%canopy_water_ledger_cm=canopy%canopy_storage()-next_canopy%canopy_storage()- &
          dt*(water%surface%interception_actual+water%surface%canopy%net_rain_cm_per_day-water%surface%gross_rain_cm_day)
       if(abs(diagnostics%canopy_water_ledger_cm)>water_tol)return
       candidate%old_water=base_request%base_state;candidate%new_water=water%water%candidate_state
       candidate%old_heat=heat_state;candidate%new_heat=next_heat
       candidate%old_canopy=canopy;candidate%new_canopy=next_canopy
       candidate%old_boesten=bs;candidate%new_boesten=water%surface%boesten%candidate_state
       candidate%canopy_heat_active=fs%canopy_heat_active
       candidate%old_canopy_sensible=fs%canopy_sensible_start_j_cm2
       candidate%new_canopy_sensible=water%surface%canopy_sensible_end_j_cm2
       candidate%column=column;candidate%revision=revision;candidate%ready=.true.
       diagnostics%water=water;diagnostics%heat=heat;diagnostics%status=B2_HYDROTHERMAL_OK
       return
     end if
     ! Exact affine Dirichlet-to-conductive-flux response for fixed hydraulic
     ! candidate: one more native thermal solve gives the Schur conductance.
     ! Avoid slow, unstable iteration on a very thin first node.
     hf%prescribed_surface_temperature_c=hf%prescribed_surface_temperature_c+1d0
     call trial_b2_advective_soil_temperature(heat_parameters,heat_numerical,hf,start_view,end_view,heat_state, &
       t0,endpoint,faces,water%surface%root%root_extraction_sink,water%surface%net_rain_temperature_c,0d0,water_tol, &
       heat_workspace,perturbed,h2,water%surface%canopy%net_rain_cm_per_day,water%surface%soil_actual)
     if(h2%status/=SOIL_TEMP_OK)then
       diagnostics%status=B2_HYDROTHERMAL_HEAT;return
     end if
     geffect=(h2%top_conductive-heat%top_conductive)/8.64d0
     if(.not.ieee_is_finite(geffect).or.geffect<=0)return
     teffect=water%surface%soil_t-gactual/geffect
     fs%soil_t=teffect;fs%soil_conductance=geffect
     fs%soil_water_temperature_c=tend(1);fs%root_water_temperature_c=tend
   end do
   diagnostics%status=B2_HYDROTHERMAL_RETRY
 end subroutine

 subroutine commit_b2_hydrothermal_trial(candidate,column,revision,water,heat,canopy,boesten,ok,canopy_sensible_j_cm2)
   type(b2_hydrothermal_candidate_t),intent(inout)::candidate
   integer(int64),intent(in)::column
   integer(int64),intent(inout)::revision
   type(soil_water_physical_state_t),intent(inout)::water
   type(soil_temperature_state_t),intent(inout)::heat
   type(rutter_source_state_t),intent(inout)::canopy
   type(boesten_evaporation_state_t),intent(inout)::boesten
   logical,intent(out)::ok
   real(real64),optional,intent(inout)::canopy_sensible_j_cm2
   real(real64),allocatable::t1(:),t2(:)
   integer::s
   ok=.false.
   if(.not.candidate%ready.or.column/=candidate%column.or.revision/=candidate%revision)return
   if(water%active_nodes/=candidate%old_water%active_nodes.or..not.allocated(water%pressure_head).or. &
      .not.allocated(water%water_content))return
   if(size(water%pressure_head)/=water%active_nodes.or.size(water%water_content)/=water%active_nodes)return
   if(any(water%pressure_head/=candidate%old_water%pressure_head).or.any(water%water_content/=candidate%old_water%water_content).or. &
      water%ponding_depth/=candidate%old_water%ponding_depth.or.water%groundwater_level/=candidate%old_water%groundwater_level)return
   if(.not.canopy%same_source_candidate(candidate%old_canopy))return
   if(boesten%spev/=candidate%old_boesten%spev.or.boesten%saev/=candidate%old_boesten%saev)return
   call copy_soil_temperature_profile(heat,t1,s)
   if(s/=SOIL_TEMP_OK)return
   call copy_soil_temperature_profile(candidate%old_heat,t2,s)
   if(s/=SOIL_TEMP_OK)return
   if(size(t1)/=size(t2))return
   if(any(t1/=t2))return
   if(candidate%canopy_heat_active.neqv.present(canopy_sensible_j_cm2))return
   if(present(canopy_sensible_j_cm2))then
     if(canopy_sensible_j_cm2/=candidate%old_canopy_sensible)return
   end if
   ! All checks before any accepted state assignment; value-type publication.
   water=candidate%new_water;heat=candidate%new_heat
   canopy=candidate%new_canopy;boesten=candidate%new_boesten
   if(present(canopy_sensible_j_cm2))canopy_sensible_j_cm2=candidate%new_canopy_sensible
   revision=revision+1;candidate%ready=.false.;ok=.true.
 end subroutine
end module
