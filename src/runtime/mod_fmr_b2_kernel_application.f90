! Experimental B2 physical-model binding to the existing F-KT transaction runtime.
! No alternate timestep controller or global state publication. No default admission.
module mod_fmr_b2_kernel_application
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_transaction_reference
 use mod_canonical_contracts
 use mod_kernel_transactions
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_b110_source_sink_provider
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_DYNAMIC_PROVIDER
 use mod_reference_richards_legacy_binding
 use mod_b2_darcian_surface_capacity_provider
 use mod_fmr_b2_hydrothermal_trial
 use mod_fmr_b2_shared_surface_trial
 use mod_restricted_soil_temperature
 use mod_restricted_surface_evaporation
 use mod_root_water_uptake_process
 use mod_rutter_interception_process
 use mod_rutter_source_window_processor
 use mod_interception_source_window_runtime
 implicit none
 private
 ! Cumulative receipts belong to the detached physical candidate. Full/half
 ! sibling evaluations cannot contaminate the ultimately accepted receipts.
 type,public::b2_accepted_receipts_t
   real(real64)::rain_cm=0,interception_cm=0,soil_evaporation_cm=0,transpiration_cm=0,potential_transpiration_cm=0
   real(real64)::bottom_out_cm=0,bottom_sensible_j_cm2=0
   real(real64)::rn_j_cm2=0,h_j_cm2=0,le_j_cm2=0,g_j_cm2=0
   real(real64)::reflected_sw_j_cm2=0,combined_residual_j_cm2=0,max_abs_combined_residual_j_cm2=0
 end type
 type,public::b2_terminal_surface_receipt_t
   real(real64)::wet_t=0,dry_t=0,skin_t=0,node_t=0,ra=0
   real(real64)::rn=0,h=0,le=0,g=0,le_interception=0,le_soil=0,le_transpiration=0,albedo=0
   real(real64)::zeta=0,effective_wind=0,convective_speed=0
 end type
 type,extends(canonical_state_t),public::b2_kernel_state_t
   integer(int64)::parameter_set_id=0
   type(soil_water_physical_state_t)::water
   type(soil_temperature_state_t)::heat
   type(rutter_source_state_t)::canopy
   type(boesten_evaporation_state_t)::boesten
   real(real64)::canopy_sensible_j_cm2=0
   type(b2_accepted_receipts_t)::receipts
   type(b2_terminal_surface_receipt_t)::terminal_surface
 contains
   procedure::clone=>clone_b2
 end type
 type,extends(kernel_parameters_t),public::b2_kernel_parameters_t
   logical::experimental_enabled=.false.
   type(soil_water_parameter_set_t)::geometry
   type(b110_default_mvg_parameters_t)::hydraulics
   type(soil_water_numerical_config_t)::water_numerical
   integer::bottom_mode=2
   real(real64)::prescribed_bottom_flux_cm_day=0
   type(soil_temperature_parameters_t)::heat
   type(soil_temperature_numerical_config_t)::heat_numerical
   type(boesten_evaporation_parameters_t)::boesten
   type(root_water_uptake_parameters_t)::roots
   real(real64)::surface_head_cm=0
   ! Explicit native and full/half error scales; caller supplies rather than
   ! learning them from desired regional ET. Kernel tolerance is dimensionless.
   real(real64)::flux_tol=0,water_tol=0,heat_tol=0,temp_tol=0
   real(real64)::theta_scale=0,temperature_scale=0,canopy_scale_cm=0,boesten_scale_cm=0
   real(real64)::canopy_heat_scale_j_cm2=0,et_scale_cm=0
   integer::max_water_outer=30,max_heat_outer=30
 contains
   procedure::capture_identity=>b2_identity
   procedure::matches_physical_identity=>b2_parameter_matches
 end type
 type,extends(canonical_forcing_t),public::b2_kernel_forcing_t
   type(interception_source_window_t)::window
   type(b2_surface_forcing_t)::surface
   type(rutter_interval_input_t)::canopy
   type(root_water_uptake_request_t)::roots
   type(soil_temperature_forcing_t)::heat
 end type
 type,extends(kernel_model_t),public::b2_kernel_model_t
   private
   type(b2_kernel_parameters_t)::parameters
   type(b2_kernel_forcing_t)::forcing
   logical::configured=.false.,forcing_ready=.false.
   integer::last_hydro_status=-1,last_water_status=-1,last_heat_status=-1,last_surface_status=-1,last_unsupported_mask=0
   type(reference_richards_legacy_solver_t)::solver
   type(reference_richards_legacy_workspace_t)::water_workspace
   type(soil_temperature_workspace_t)::heat_workspace
 contains
   procedure::configure_parameters=>b2_configure
   procedure::execution_admitted=>b2_admit
   procedure::matches_committed_parameter_identity=>b2_committed_matches
   procedure::prepare_interval=>b2_prepare
   procedure::advance=>b2_advance
   procedure::storage=>b2_storage
   procedure::storage_accounting_status=>b2_storage_status
   procedure::temporal_error=>b2_temporal_error
   procedure,public::last_trial_status=>b2_last_trial_status
 end type
contains
 subroutine clone_b2(self,copy)
   class(b2_kernel_state_t),intent(in)::self
   class(transaction_state_t),allocatable,intent(out)::copy
   allocate(b2_kernel_state_t::copy)
   select type(copy)
   type is(b2_kernel_state_t)
     copy=self
   end select
 end subroutine
 logical function parameters_ok(p) result(ok)
   type(b2_kernel_parameters_t),intent(in)::p
   integer::n
   ok=.false.;n=p%geometry%active_nodes
   if(.not.p%experimental_enabled.or.n<=0.or.p%geometry%parameter_set_id<=0)return
   if(.not.allocated(p%geometry%z).or..not.allocated(p%geometry%dz).or..not.allocated(p%geometry%node_distance))return
   if(size(p%geometry%z)/=n.or.size(p%geometry%dz)/=n.or.size(p%geometry%node_distance)/=n)return
   if(.not.all(ieee_is_finite(p%geometry%z)).or..not.all(ieee_is_finite(p%geometry%dz)).or. &
      .not.all(ieee_is_finite(p%geometry%node_distance)).or.any(p%geometry%dz<=0).or.any(p%geometry%node_distance<=0))return
   if(p%hydraulics%active_nodes/=n.or.p%roots%active_nodes/=n.or..not.p%heat%ready())return
   if(p%heat%active_nodes/=n.or.p%heat%solution_mode/=SOIL_TEMP_SOLUTION_NUMERIC)return
   if(any(p%heat%dz_cm/=p%geometry%dz).or.any(p%heat%distance_above_cm/=p%geometry%node_distance))return
   if(.not.all(ieee_is_finite([p%surface_head_cm,p%flux_tol,p%water_tol,p%heat_tol,p%temp_tol,p%theta_scale,p%temperature_scale, &
     p%canopy_scale_cm,p%boesten_scale_cm,p%canopy_heat_scale_j_cm2,p%et_scale_cm])))return
   if(p%surface_head_cm>=0.or.min(p%flux_tol,p%water_tol,p%heat_tol,p%temp_tol,p%theta_scale,p%temperature_scale, &
     p%canopy_scale_cm,p%boesten_scale_cm,p%canopy_heat_scale_j_cm2,p%et_scale_cm)<=0)return
   if(p%max_water_outer<=0.or.p%max_heat_outer<=0)return
   if(p%bottom_mode/=2.and.p%bottom_mode/=7)return
   if(.not.ieee_is_finite(p%prescribed_bottom_flux_cm_day).or.p%prescribed_bottom_flux_cm_day>0)return
   if(p%bottom_mode==7.and.p%prescribed_bottom_flux_cm_day/=0)return
   ok=.true.
 end function
 subroutine b2_identity(self,identity,available)
   class(b2_kernel_parameters_t),intent(in)::self
   type(kernel_parameter_identity_t),intent(out)::identity
   logical,intent(out)::available
   identity=kernel_parameter_identity_t();available=parameters_ok(self)
   if(.not.available)return
   identity%valid=.true.;identity%heat_enabled=.true.;identity%parameter_set_id=self%geometry%parameter_set_id
   identity%active_nodes=self%geometry%active_nodes;identity%z=self%geometry%z;identity%dz=self%geometry%dz
 end subroutine
 logical function b2_parameter_matches(self,state) result(ok)
   class(b2_kernel_parameters_t),intent(in)::self
   class(transaction_state_t),intent(in)::state
   integer::n
   ok=.false.
   if(.not.parameters_ok(self))return
   n=self%geometry%active_nodes
   select type(state)
   type is(b2_kernel_state_t)
     if(state%parameter_set_id/=self%geometry%parameter_set_id.or.state%water%active_nodes/=n)return
     if(.not.allocated(state%water%pressure_head).or..not.allocated(state%water%water_content))return
     if(size(state%water%pressure_head)/=n.or.size(state%water%water_content)/=n)return
     if(.not.all(ieee_is_finite(state%water%pressure_head)).or..not.all(ieee_is_finite(state%water%water_content)))return
     if(.not.state%heat%ready().or.state%heat%node_count()/=n.or..not.state%canopy%source_window_initialized())return
     if(.not.ieee_is_finite(state%canopy_sensible_j_cm2).or.state%canopy_sensible_j_cm2<0)return
     if(state%canopy%canopy_storage()==0.and.state%canopy_sensible_j_cm2/=0)return
     ok=.true.
   end select
 end function
 subroutine b2_configure(self,parameters)
   class(b2_kernel_model_t),intent(inout)::self
   class(kernel_parameters_t),intent(in)::parameters
   self%configured=.false.;self%forcing_ready=.false.
   select type(parameters)
   type is(b2_kernel_parameters_t)
     if(.not.parameters_ok(parameters))return
     self%parameters=parameters;self%configured=.true.
   end select
 end subroutine
 logical function b2_admit(self,parameters,numerical_config) result(ok)
   class(b2_kernel_model_t),intent(in)::self
   class(kernel_parameters_t),intent(in)::parameters
   type(canonical_numerical_config_t),intent(in)::numerical_config
   ok=.false.
   select type(parameters)
   type is(b2_kernel_parameters_t)
     ok=parameters_ok(parameters).and.numerical_config%transaction%temporal_mode==TX_TEMPORAL_EXTERNAL_FULL_HALF &
       .and..not.numerical_config%accepted_trajectory_direction%requested
   end select
 end function
 logical function b2_committed_matches(self,identity,state) result(ok)
   class(b2_kernel_model_t),intent(in)::self
   type(kernel_parameter_identity_t),intent(in)::identity
   class(transaction_state_t),intent(in)::state
   type(kernel_parameter_identity_t)::own
   logical::available
   ok=.false.
   if(.not.self%configured)return
   call self%parameters%capture_identity(own,available)
   if(.not.available)return
   ok=own%matches(identity).and.self%parameters%matches_physical_identity(state)
 end function
 subroutine b2_prepare(self,forcing,interval,config)
   class(b2_kernel_model_t),intent(inout)::self
   class(canonical_forcing_t),intent(in)::forcing
   type(canonical_interval_t),intent(in)::interval
   type(canonical_numerical_config_t),intent(in)::config
   self%forcing_ready=.false.
   if(.not.self%configured)return
   select type(forcing)
   type is(b2_kernel_forcing_t)
     if(.not.forcing%window%valid())return
     if(interval%t0<forcing%window%start_time().or.interval%t1>forcing%window%end_time())return
     if(forcing%window%aggregate_value()>0.and..not.forcing%surface%rain_temperature_available)return
     self%forcing=forcing;self%forcing_ready=.true.
   end select
 end subroutine
 subroutine b2_advance(self,state,t0,t1,outcome)
   class(b2_kernel_model_t),intent(inout)::self
   class(transaction_state_t),intent(inout)::state
   real(real64),intent(in)::t0,t1
   type(trial_outcome_t),intent(out)::outcome
   type(soil_water_solve_request_t)::request
   type(soil_water_parameter_set_t),target::geometry
   type(b110_default_mvg_parameters_t),target::hydraulics
   type(b110_default_mvg_provider_t),target::constitutive
   type(b110_source_sink_provider_t),target::source
   type(b2_darcian_surface_capacity_provider_t)::capacity
   type(b2_hydrothermal_candidate_t)::candidate
   type(b2_hydrothermal_diagnostics_t)::diag
   type(b2_surface_result_t)::s
   real(real64),allocatable,target::drain(:,:),zero(:)
   real(real64)::dt
   integer::n
   integer(int64)::local_revision
   logical::ok
   outcome=trial_outcome_t()
   self%last_hydro_status=-1;self%last_water_status=-1;self%last_heat_status=-1;self%last_surface_status=-1;self%last_unsupported_mask=0
   if(.not.self%configured.or..not.self%forcing_ready)return
   if(.not.self%parameters%matches_physical_identity(state))return
   select type(state)
   type is(b2_kernel_state_t)
     if(state%canopy%accepted_until()/=t0)return
     dt=t1-t0
     if(dt<=0)return
     n=self%parameters%geometry%active_nodes
     allocate(drain(1,n),zero(n));drain=0;zero=0
     associate(p=>self%parameters,f=>self%forcing)
       geometry=p%geometry;hydraulics=p%hydraulics
       call bind_b110_default_mvg_provider(constitutive,hydraulics,dt)
       call bind_b110_source_sink_provider(source,drain,zero,zero)
       call bind_b2_darcian_surface_capacity_provider(capacity,geometry,hydraulics,p%surface_head_cm,.false.,.false.,ok)
       if(.not.ok)return
       request%parameters=>geometry;request%base_state=state%water;request%step_duration=dt
       request%boundary%top_mode=FSI_TOP_MODE_DYNAMIC_PROVIDER;request%boundary%bottom_mode=p%bottom_mode
       request%boundary%bottom_flux=p%prescribed_bottom_flux_cm_day
       request%numerical=p%water_numerical
       request%evaluation%constitutive=>constitutive;request%evaluation%source_sink=>source
       ! Local revision is only for the detached process-level candidate.
       ! F-KT, not this adapter, owns column lineage and committed revision.
       local_revision=0
       call prepare_b2_hydrothermal_trial(f%surface,f%window,state%canopy,t1,f%canopy,p%boesten,state%boesten,capacity, &
         p%roots,f%roots,geometry,hydraulics,request,self%solver,self%water_workspace,1d0,1d0,1d0, &
         p%flux_tol,p%water_tol,p%max_water_outer,p%heat,p%heat_numerical,f%heat,state%heat,self%heat_workspace, &
         p%heat_tol,p%temp_tol,p%max_heat_outer,1_int64,local_revision,candidate,diag,state%canopy_sensible_j_cm2)
       self%last_surface_status=diag%surface_status;self%last_unsupported_mask=diag%unsupported_mask
       self%last_hydro_status=diag%status;self%last_water_status=diag%water_status;self%last_heat_status=diag%heat_status
       if(diag%status/=B2_HYDROTHERMAL_OK)return
       call commit_b2_hydrothermal_trial(candidate,1_int64,local_revision,state%water,state%heat,state%canopy,state%boesten, &
         ok,state%canopy_sensible_j_cm2)
       if(.not.ok)return
     end associate
     s=diag%water%surface
     state%terminal_surface=b2_terminal_surface_receipt_t(s%wet_t,s%dry_t,s%soil_t,s%node_t,s%ra, &
        s%rn,s%h_up,s%le_up,s%ground_heat,s%le_wet,s%le_soil,s%le_dry,s%effective_shortwave_albedo,s%zeta,s%effective_wind,s%convective_speed)
     outcome%mass_in=dt*s%gross_rain_cm_day
     outcome%mass_out=dt*(s%interception_actual+s%soil_actual+s%transpiration_actual-diag%water%water%bottom_flux)
     outcome%mass_accounting_complete=.true.;outcome%missing_mass_contribution_mask=TX_MASS_MISSING_NONE
     outcome%actual_transpiration_available=.true.;outcome%actual_transpiration_amount=dt*s%transpiration_actual
     outcome%bottom_interface_exchange_available=.true.
     outcome%bottom_outward_exchange_native=-dt*diag%water%water%bottom_flux
     outcome%terminal_bottom_outward_flux_native=-diag%water%water%bottom_flux
     ! Do not represent final-call solver counters as total nested work.
     associate(r=>state%receipts)
       r%bottom_out_cm=r%bottom_out_cm+outcome%bottom_outward_exchange_native
       r%bottom_sensible_j_cm2=r%bottom_sensible_j_cm2+dt*(diag%heat%bottom_conductive_into+diag%heat%bottom_advective_into)
       r%rain_cm=r%rain_cm+outcome%mass_in;r%interception_cm=r%interception_cm+dt*s%interception_actual
       r%soil_evaporation_cm=r%soil_evaporation_cm+dt*s%soil_actual;r%transpiration_cm=r%transpiration_cm+dt*s%transpiration_actual
       r%potential_transpiration_cm=r%potential_transpiration_cm+dt*s%transpiration_potential
       r%rn_j_cm2=r%rn_j_cm2+dt*8.64d0*s%rn;r%h_j_cm2=r%h_j_cm2+dt*8.64d0*s%h_up
       r%le_j_cm2=r%le_j_cm2+dt*8.64d0*s%le_up;r%g_j_cm2=r%g_j_cm2+dt*8.64d0*s%ground_heat
       r%reflected_sw_j_cm2=r%reflected_sw_j_cm2+dt*8.64d0*s%reflected_shortwave_w_m2
       r%combined_residual_j_cm2=r%combined_residual_j_cm2+diag%combined_sensible_residual_j_cm2
       r%max_abs_combined_residual_j_cm2=max(r%max_abs_combined_residual_j_cm2,abs(diag%combined_sensible_residual_j_cm2))
     end associate
     outcome%solver_ok=.true.
   end select
 end subroutine
 subroutine b2_last_trial_status(self,hydro,water,heat,surface,unsupported_mask)
   class(b2_kernel_model_t),intent(in)::self
   integer,intent(out)::hydro,water,heat
   integer,intent(out),optional::surface,unsupported_mask
   if(present(unsupported_mask))unsupported_mask=self%last_unsupported_mask
   if(present(surface))surface=self%last_surface_status
   hydro=self%last_hydro_status;water=self%last_water_status;heat=self%last_heat_status
 end subroutine
 real(real64) function b2_storage(self,state) result(value)
   class(b2_kernel_model_t),intent(in)::self
   class(transaction_state_t),intent(in)::state
   value=0
   if(.not.self%configured)return
   if(.not.self%parameters%matches_physical_identity(state))return
   select type(state)
   type is(b2_kernel_state_t)
     value=sum(state%water%water_content*self%parameters%geometry%dz)+state%water%ponding_depth+state%canopy%canopy_storage()
   end select
 end function
 subroutine b2_storage_status(self,state,complete,missing_mask)
   class(b2_kernel_model_t),intent(in)::self
   class(transaction_state_t),intent(in)::state
   logical,intent(out)::complete
   integer(int64),intent(out)::missing_mask
   complete=self%configured.and.self%parameters%matches_physical_identity(state)
   missing_mask=TX_MASS_MISSING_UNSPECIFIED
   if(complete)missing_mask=TX_MASS_MISSING_NONE
 end subroutine
 real(real64) function b2_temporal_error(self,full_state,half_state) result(value)
   class(b2_kernel_model_t),intent(in)::self
   class(transaction_state_t),intent(in)::full_state,half_state
   real(real64),allocatable::tf(:),th(:)
   integer::status
   value=huge(1d0)
   if(.not.self%configured)return
   if(.not.self%parameters%matches_physical_identity(full_state).or..not.self%parameters%matches_physical_identity(half_state))return
   select type(a=>full_state)
   type is(b2_kernel_state_t)
     select type(b=>half_state)
     type is(b2_kernel_state_t)
       call copy_soil_temperature_profile(a%heat,tf,status)
       if(status/=SOIL_TEMP_OK)return
       call copy_soil_temperature_profile(b%heat,th,status)
       if(status/=SOIL_TEMP_OK)return
       associate(p=>self%parameters,x=>a%receipts,y=>b%receipts)
         value=max(maxval(abs(a%water%water_content-b%water%water_content))/p%theta_scale, &
           maxval(abs(tf-th))/p%temperature_scale,abs(a%canopy%canopy_storage()-b%canopy%canopy_storage())/p%canopy_scale_cm, &
           abs(a%canopy_sensible_j_cm2-b%canopy_sensible_j_cm2)/p%canopy_heat_scale_j_cm2, &
           abs(a%boesten%spev-b%boesten%spev)/p%boesten_scale_cm,abs(a%boesten%saev-b%boesten%saev)/p%boesten_scale_cm, &
           abs(x%interception_cm-y%interception_cm)/p%et_scale_cm,abs(x%soil_evaporation_cm-y%soil_evaporation_cm)/p%et_scale_cm, &
           abs(x%transpiration_cm-y%transpiration_cm)/p%et_scale_cm,abs(x%potential_transpiration_cm-y%potential_transpiration_cm)/p%et_scale_cm, &
           abs(x%bottom_out_cm-y%bottom_out_cm)/p%et_scale_cm)
       end associate
     end select
   end select
 end function
end module
