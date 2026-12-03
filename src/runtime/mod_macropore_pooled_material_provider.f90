module mod_macropore_pooled_material_provider
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_soil_water_solver_contract
  use mod_fixed_flux_top_boundary_provider,only:fixed_flux_top_boundary_provider_t
  use mod_reference_richards_state_binding,only:FSI_TOP_MODE_EXPLICIT_FLUX
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_ppa_wu05a5_multi_domain_process,only:macropore_geometry_result_t
  use mod_macropore_standard_storage,only:macropore_standard_storage_view_t,derive_actual_macropore_contact_view
  use mod_macropore_material_candidate
  use mod_macropore_history_reference,only:macropore_history_reference_config_t,history_prefix_report_t
  use mod_macropore_history_prefix_cache,only:build_history_prefix_age_cache
  use mod_macropore_material_age_cache,only:material_age_cache_t,material_age_cache_build_t
  use mod_macropore_growing_history_exchange
  use mod_macropore_signed_saturated_exchange,only:signed_saturated_config_t,evaluate_signed_saturated_exchange
  use mod_macropore_absorption_epoch,only:open_macropore_absorption_epochs,absorption_epoch_report_t
  use mod_macropore_past_begin_cache,only:past_begin_cache_t,past_begin_report_t,prepare_past_begin_cache
  use mod_macropore_current_reference_receipt,only:current_reference_receipt_t,current_reference_receipt_report_t, &
    advance_current_reference_receipt
  implicit none
  private
  type,public::pooled_material_workspace_t
    integer::limit=20000,work_used=0,rate_calls=0,jacobian_calls=0,source_evaluations=0,status=0,cut_fallbacks=0
    integer::zero_new_material_calls=0
    logical::failed=.false.,has_candidate=.false.
    real(real64)::last_external_matrix_rate=0
    real(real64)::trial_matrix_storage_change=0,last_matrix_storage_change=0
    character(48)::failure_stage='not-configured'
    type(macropore_continuation_state_t)::candidate
    real(real64),allocatable::last_head(:),last_theta(:),last_flux(:),last_error(:)
    type(material_age_cache_t),allocatable::prefix(:)
    type(past_begin_cache_t),allocatable::past_begin(:)
    type(growing_clock_prefix_t),allocatable::clock_prefix(:)
  end type
  type,extends(fallible_macropore_storage_provider_t),public::pooled_material_provider_t
    private
    logical::configured=.false.
    logical::inactive_saturated=.false.
    logical::bounded_source_enclosures=.false.
    logical,allocatable::saturated_nodes(:)
    type(signed_saturated_config_t)::saturated
    type(pooled_material_workspace_t),pointer::work=>null()
    type(macropore_continuation_state_t)::accepted
    type(macropore_geometry_result_t)::geometry
    type(macropore_history_reference_config_t)::config
    type(soil_water_solve_request_t)::request
    real(real64),allocatable::shape(:),parallel(:),flux_nodes(:),flux_weights(:)
    real(real64)::end_day=0,inflow=0
  contains
    procedure::configure=>configure_pooled
    procedure::evaluate_rate=>pooled_rate
    procedure::evaluate_derivative=>pooled_derivative
    procedure::evaluate_storage_coupling=>pooled_coupling
    procedure::evaluation_failed=>pooled_failed
    procedure::permits_source_freezing=>pooled_freezing
  end type
  type,public::pooled_material_step_t
    logical::valid=.false.
    logical::release_activated=.false.
    logical::mass_gate_evaluated=.false.
    integer::work_used=0,rate_calls=0,jacobian_calls=0,source_evaluations=0,status=0,cut_fallbacks=0
    integer::zero_new_material_calls=0
    type(soil_water_solve_result_t)::matrix
    type(macropore_continuation_state_t)::macro
    real(real64),allocatable::exchange_rate_node(:)
    real(real64)::matrix_residual_cm=0,macro_residual_cm=0,inventory_residual_cm=0,rate_error=0
    real(real64)::maximum_compartment_residual_cm=huge(1d0)
    character(48)::failure_stage='not-configured'
  end type
  public::execute_pooled_material_step
contains
  subroutine configure_pooled(self,accepted,geometry,config,request,inflow,shape,parallel,x,w,workspace,ok,work_limit,saturated,bounded_source_enclosures)
    class(pooled_material_provider_t),intent(inout)::self
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_geometry_result_t),intent(in)::geometry
    type(macropore_history_reference_config_t),intent(in)::config
    type(soil_water_solve_request_t),intent(in)::request
    real(real64),intent(in)::inflow,shape(:),parallel(:),x(:),w(:)
    type(pooled_material_workspace_t),target,intent(out)::workspace
    logical,intent(out)::ok
    integer,intent(in),optional::work_limit
    type(signed_saturated_config_t),intent(in),optional::saturated
    logical,intent(in),optional::bounded_source_enclosures
    type(material_node_frame_index_t),allocatable::indices(:)
    type(material_age_cache_build_t)::built
    type(history_prefix_report_t)::immutable_built,clock_built
    type(past_begin_report_t)::past_built
    logical,allocatable::past_needed(:)
    integer,allocatable::counts(:),position(:)
    integer::n,nf,i,node,remaining
    logical::request_ok,seen_saturated
    self%configured=.false.;self%inactive_saturated=.false.;self%work=>workspace;ok=.false.
    self%bounded_source_enclosures=.false.
    if(present(bounded_source_enclosures))self%bounded_source_enclosures=bounded_source_enclosures
    workspace%limit=20000
    workspace%status=3
    if(present(work_limit))workspace%limit=work_limit
    if(workspace%limit<1.or.workspace%limit>20000)return
    if(.not.accepted%ready().or..not.geometry%valid.or..not.allocated(accepted%material_history))return
    n=accepted%num_nodes
    ! One standard pooled domain: its stock follows the exact sum of the
    ! matrix equations. Multiple domain balances/MB require a separate closure.
    if(accepted%num_domains/=1.or.geometry%num_domains/=1.or.geometry%num_nodes/=n)return
    if(geometry%top_node/=1.or.any(accepted%icp_bottom_domain/=n))return
    if(.not.associated(request%parameters).or..not.associated(request%evaluation%constitutive))return
    call validate_soil_water_request(request,request_ok)
    if(.not.request_ok)return
    if(request%parameters%active_nodes/=n.or.request%base_state%active_nodes/=n)return
    if(.not.allocated(request%physical%matrix_area_fraction))return
    if(size(request%physical%matrix_area_fraction)/=n)return
    if(any(request%physical%matrix_area_fraction*request%parameters%dz/= &
      accepted%material_history%matrix_reference_volume_cm))return
    if(.not.associated(request%evaluation%top_boundary).or.associated(request%evaluation%dynamic_top_boundary))return
    if(request%boundary%top_mode/=FSI_TOP_MODE_EXPLICIT_FLUX)return
    select type(top=>request%evaluation%top_boundary)
    type is(fixed_flux_top_boundary_provider_t)
    class default
      return
    end select
    if(request%boundary%matrix_source_area_partition.or.request%request_interface_sensitivity)return
    if(request%boundary%bottom_mode/=2.and.request%boundary%bottom_mode/=3)return
    if(request%step_duration<=0.or..not.ieee_is_finite(request%step_duration))return
    if(.not.ieee_is_finite(inflow).or.inflow<0)return
    if(size(shape)/=n.or.size(parallel)/=n.or.size(x)/=size(w))return
    if(any(.not.ieee_is_finite(shape)).or.any(.not.ieee_is_finite(parallel)))return
    if(any(shape<=0).or.any(parallel<0).or.any(parallel>1))return
    if(.not.allocated(geometry%volume_domain_cp).or..not.allocated(geometry%bottom_domain).or. &
       .not.allocated(geometry%dynamic_volume_cp))return
    if(size(geometry%volume_domain_cp,1)/=1.or.size(geometry%volume_domain_cp,2)/=n.or.size(geometry%bottom_domain)/=1.or. &
       size(geometry%dynamic_volume_cp)/=n)return
    if(any(geometry%dynamic_volume_cp/=accepted%dynamic_volume_cp))return
    if(any(geometry%volume_domain_cp/=accepted%volume_domain_cp).or. &
       any(geometry%bottom_domain/=accepted%icp_bottom_domain))return
    self%accepted=accepted;self%geometry=geometry;self%config=config;self%request=request
    nullify(self%request%evaluation%macropore)
    self%shape=shape;self%parallel=parallel;self%flux_nodes=x;self%flux_weights=w;self%inflow=inflow
    self%end_day=accepted%material_history%accepted_day+request%step_duration
    self%saturated_nodes=accepted%material_history%activation_epoch==0
    if(any(accepted%material_history%activation_epoch==0))then
      if(.not.present(saturated))return
      if(.not.allocated(saturated%horizontal_conductivity).or..not.allocated(saturated%wet_wall_conductance))return
      if(size(saturated%horizontal_conductivity)/=n.or.size(saturated%wet_wall_conductance)/=n)return
      if(.not.allocated(config%nominal_wall_fraction).or..not.allocated(config%theta_s))return
      if(size(config%nominal_wall_fraction,1)/=1.or.size(config%nominal_wall_fraction,2)/=n.or.size(config%theta_s)/=n)return
      if(any(config%nominal_wall_fraction/=1d0))return
      if(.not.allocated(config%diameter_cm).or..not.allocated(config%height_cm))return
      if(size(config%diameter_cm)/=n.or.size(config%height_cm)/=n)return
      if(saturated%swsep==1)then
        ! Mixed Ernst zones require a separate physical groundwater/interface
        ! map. An unsaturated empty segment cannot contribute to Dseep.
        if(.not.all(self%saturated_nodes))return
        ! The physical Ernst zone below is currently homogeneous. A composite
        ! zone needs its own series/parallel hydraulic contract, not an
        ! unqualified reuse of each layer's local K in a whole-zone formula.
        if(any(saturated%horizontal_conductivity/=saturated%horizontal_conductivity(1)).or. &
           any(config%diameter_cm/=config%diameter_cm(1)))return
      endif
      if(any(self%saturated_nodes.and.(request%base_state%pressure_head<0.or. &
          request%base_state%water_content/=config%theta_s)))return
      self%saturated=saturated;self%inactive_saturated=all(self%saturated_nodes)
      if(self%inactive_saturated)then
        self%configured=.true.;workspace%status=1;workspace%failure_stage='none';ok=.true.;return
      endif
      ! Only a bottom-attached saturated block is currently mapped. A SAT
      ! cell above a later UNSAT cell would require perched-zone ownership.
      seen_saturated=.false.
      do node=1,n
        if(.not.charge(self,1))return
        if(self%saturated_nodes(node))then
          seen_saturated=.true.
        else if(seen_saturated)then
          return
        endif
      enddo
    endif
    nf=size(accepted%material_history%frames)
    allocate(indices(n),counts(n),position(n),workspace%prefix(n),workspace%past_begin(n),past_needed(n))
    if(self%bounded_source_enclosures)allocate(workspace%clock_prefix(n))
    counts=0;position=0;past_needed=.false.
    do i=1,nf
      if(.not.charge(self,1))return
      node=accepted%material_history%frames(i)%node
      if(self%saturated_nodes(node))cycle
      if(accepted%material_history%frames(i)%activation_epoch==accepted%material_history%activation_epoch(node)) &
        counts(node)=counts(node)+1
    enddo
    do node=1,n
      allocate(indices(node)%accepted(counts(node)))
    enddo
    do i=1,nf
      if(.not.charge(self,1))return
      node=accepted%material_history%frames(i)%node
      if(self%saturated_nodes(node))cycle
      if(accepted%material_history%frames(i)%activation_epoch/=accepted%material_history%activation_epoch(node))cycle
      position(node)=position(node)+1;indices(node)%accepted(position(node))=i
      if(accepted%material_history%frames(i)%begin_day>accepted%material_history%activation_begin_day(node))then
        if(any(accepted%material_history%frames(i)%wet_upper_end_cm> &
          accepted%material_history%frames(i)%wet_upper_begin_cm))past_needed(node)=.true.
      endif
    enddo
    do node=1,n
      if(self%saturated_nodes(node))cycle
      remaining=workspace%limit-workspace%work_used
      if(remaining==0)then
        call fail(self,2);workspace%work_used=workspace%limit+1;return
      endif
      call build_history_prefix_age_cache(accepted,config,node,self%end_day,.5d0,2d-15, &
        workspace%prefix(node),built,remaining,indices(node)%accepted,request%base_state%water_content(node))
      workspace%work_used=workspace%work_used+built%work_used
      if(.not.built%valid)then
        call fail(self,built%status);return
      endif
      if(past_needed(node))then
        remaining=workspace%limit-workspace%work_used
        if(remaining<=0)then
          call fail(self,2);workspace%work_used=workspace%limit+1;return
        endif
        call prepare_past_begin_cache(accepted,config,node,self%end_day,indices(node)%accepted, &
          workspace%past_begin(node),past_built,remaining)
        workspace%work_used=workspace%work_used+past_built%work_used
        if(past_built%status==2)then
          call fail(self,2);return
        endif
        if(past_built%valid)then
          remaining=workspace%limit-workspace%work_used
          call workspace%past_begin(node)%prepare_immutable(immutable_built,remaining)
          workspace%work_used=workspace%work_used+immutable_built%work_used
          if(immutable_built%status==2)then
            call fail(self,2,'immutable-prefix-work-limit');return
          endif
        endif
      endif
      if(self%bounded_source_enclosures)then
        remaining=workspace%limit-workspace%work_used
        if(remaining<=0)then
          workspace%work_used=workspace%limit+1;call fail(self,2,'clock-prefix-work-limit');return
        endif
        call prepare_growing_clock_prefix(accepted,config,node,self%end_day,indices(node)%accepted, &
          workspace%clock_prefix(node),clock_built,remaining)
        workspace%work_used=workspace%work_used+clock_built%work_used
        if(clock_built%status==2)then
          call fail(self,2,'clock-prefix-work-limit');return
        endif
      endif
    enddo
    self%configured=.true.;workspace%status=1;workspace%failure_stage='none';ok=.true.
  end subroutine

  logical function charge(self,amount) result(ok)
    class(pooled_material_provider_t),intent(in)::self
    integer,intent(in)::amount
    ok=.false.
    if(self%work%failed)return
    if(amount>self%work%limit-self%work%work_used)then
      self%work%work_used=self%work%limit+1;call fail(self,2,'work-limit');return
    endif
    self%work%work_used=self%work%work_used+amount;ok=.true.
  end function
  subroutine fail(self,status,stage)
    class(pooled_material_provider_t),intent(in)::self
    integer,intent(in)::status
    character(*),intent(in),optional::stage
    self%work%failed=.true.;self%work%status=status;self%work%has_candidate=.false.
    if(present(stage))self%work%failure_stage=stage
    if(status==2)self%work%failure_stage='work-limit'
    call self%work%candidate%clear()
  end subroutine
  logical function pooled_failed(self) result(failed)
    class(pooled_material_provider_t),intent(in)::self
    failed=.true.
    if(associated(self%work))failed=self%work%failed.or..not.self%configured
  end function
  logical function pooled_freezing(self) result(permitted)
    class(pooled_material_provider_t),intent(in)::self
    permitted=.false.
  end function

  subroutine evaluate_candidate(self,h,theta,candidate,flux,error,external_matrix_rate,ok)
    class(pooled_material_provider_t),intent(in)::self
    real(real64),intent(in)::h(:),theta(:)
    type(macropore_continuation_state_t),intent(out)::candidate
    real(real64),intent(out)::flux(:),error(:),external_matrix_rate
    logical,intent(out)::ok
    type(macropore_standard_storage_view_t)::view
    type(material_candidate_report_t)::built
    type(material_node_frame_index_t),allocatable::indices(:)
    type(macropore_growing_exchange_result_t)::exchange
    type(current_reference_receipt_t)::current_receipt
    type(current_reference_receipt_report_t)::receipt_report
    real(real64),allocatable::water(:,:),heads(:,:),actual_theta(:),k(:),capacity(:),dk(:),source(:),sink(:),roots(:),increment(:)
    real(real64)::boundary,conductance,delta,add,dt,seepage_depth
    integer::n,i,remaining
    logical::boundary_ok
    character(48)::failure
    ok=.false.;flux=0;error=0;external_matrix_rate=0
    if(self%evaluation_failed())return
    n=self%accepted%num_nodes
    if(size(h)/=n.or.size(theta)/=n)then
      call fail(self,3,'candidate-shape');return
    endif
    if(.not.charge(self,n))return
    allocate(actual_theta(n),k(n),capacity(n),dk(n),source(n),sink(n),roots(n),increment(n))
    call self%request%evaluation%constitutive%evaluate(h,actual_theta,k,capacity,dk)
    if(any(.not.ieee_is_finite(actual_theta)).or.any(.not.ieee_is_finite(k)).or.any(actual_theta/=theta))then
      call fail(self,3,'constitutive-tuple');return
    endif
    boundary=self%request%boundary%bottom_flux-self%request%boundary%top_flux
    if(self%request%boundary%bottom_mode==3)then
      call evaluate_resistive_bottom_boundary(self%request%boundary,h(n),self%request%parameters%z(n), &
        self%request%parameters%dz(n)/2,k(n)*self%request%physical%matrix_area_fraction(n),boundary,conductance,boundary_ok)
      if(.not.boundary_ok)then
        call fail(self,3);return
      endif
      boundary=boundary-self%request%boundary%top_flux
    endif
    source=0;sink=0;roots=0
    if(associated(self%request%evaluation%source_sink))then
      if(.not.charge(self,n))return
      call self%request%evaluation%source_sink%evaluate(h,theta,source,sink)
    endif
    if(associated(self%request%evaluation%root_sink))then
      if(.not.charge(self,n))return
      call self%request%evaluation%root_sink%evaluate(h,theta,roots)
    endif
    if(any(.not.ieee_is_finite(source)).or.any(.not.ieee_is_finite(sink)).or.any(.not.ieee_is_finite(roots)))then
      call fail(self,3);return
    endif
    dt=self%request%step_duration
    external_matrix_rate=boundary+sum(source-sink-roots)
    if(.not.charge(self,n))return
    call self%request%evaluation%constitutive%evaluate_water_content_increment(h,self%request%base_state%pressure_head, &
      theta,self%request%base_state%water_content,increment)
    if(any(.not.ieee_is_finite(increment)))then
      call fail(self,3,'matrix-storage-increment');return
    endif
    self%work%trial_matrix_storage_change=sum(self%accepted%material_history%matrix_reference_volume_cm*increment)
    delta=dt*(self%inflow+external_matrix_rate)- &
      self%work%trial_matrix_storage_change
    if(.not.ieee_is_finite(delta).or.delta<0)then
      call fail(self,3,'nonpositive-or-receding-pool-increment');return
    endif
    water=self%accepted%water_domain_cp
    ! Apply the signed inventory increment to actual cells; do not re-pack
    ! an old rounded sum and thereby lose tiny surviving accepted stocks.
    do i=n,1,-1
      if(.not.charge(self,1))return
      add=min(delta,self%geometry%volume_domain_cp(1,i)-water(1,i))
      water(1,i)=water(1,i)+add;delta=delta-add
    enddo
    if(delta>0)then
      call fail(self,3,'pooled-capacity');return
    endif
    remaining=self%work%limit-self%work%work_used
    if(remaining==0)then
      self%work%work_used=self%work%limit+1;call fail(self,2);return
    endif
    if(self%inactive_saturated)then
      if(any(h<0).or.any(theta/=self%config%theta_s))then
        call fail(self,3,'saturated-phase-boundary');return
      endif
      call build_macropore_inactive_continuation_candidate(self%accepted,self%request%base_state%water_content,theta, &
        self%geometry,water,self%request%parameters%z,self%request%parameters%dz,self%end_day,self%config,candidate, &
        view,heads,built,remaining)
    else
      if(any(self%saturated_nodes.and.(h<0.or.theta/=self%config%theta_s)))then
        call fail(self,3,'mixed-saturated-phase-boundary');return
      endif
      call build_macropore_active_continuation_candidate(self%accepted,self%request%base_state%water_content,theta, &
      self%geometry,water,self%request%parameters%z,self%request%parameters%dz,self%end_day,self%config,candidate, &
      view,heads,built,remaining,indices,boundary_trial=.true.,allow_inactive_saturated=any(self%saturated_nodes), &
      current_receipt=current_receipt,paid_prefix=self%work%work_used,prefixes=self%work%past_begin)
    endif
    self%work%work_used=self%work%work_used+built%work_used
    if(.not.built%valid)then
      call fail(self,built%status,'active-candidate-builder');return
    endif
    seepage_depth=0
    if(self%inactive_saturated)then
      if(.not.charge(self,n))return
      seepage_depth=sum(self%config%height_cm-view%wet_fraction(1,:)*self%config%height_cm)
    endif
    do i=1,n
      if(self%saturated_nodes(i))then
        if(.not.charge(self,1))return
        ! Youngs is local. For an all-SAT column the already qualified whole
        ! physical zone is retained; mixed Ernst was refused at configuration.
        if(.not.self%inactive_saturated)seepage_depth=self%config%height_cm(i)*(1-view%wet_fraction(1,i))
        call evaluate_signed_saturated_exchange(h(i),heads(1,i),self%config%height_cm(i), &
          view%wet_fraction(1,i)*self%config%height_cm(i),self%config%diameter_cm(i),self%shape(i), &
          self%saturated%horizontal_conductivity(i),self%saturated%wet_wall_conductance(i),self%saturated%swsep, &
          flux(i),boundary_ok,seepage_depth)
        if(.not.boundary_ok)then
          call fail(self,3,'signed-saturated-source');return
        endif
        cycle
      endif
      remaining=self%work%limit-self%work%work_used
      if(remaining==0)then
        self%work%work_used=self%work%limit+1;call fail(self,2);return
      endif
      if(i>1.and.current_receipt%ready())then
        call advance_current_reference_receipt(current_receipt,self%work%work_used,receipt_report,remaining)
        self%work%work_used=self%work%work_used+receipt_report%work_used
        if(receipt_report%status==2)then
          call fail(self,2,'current-reference-work-limit');return
        endif
        remaining=self%work%limit-self%work%work_used
        if(remaining<=0)then
          self%work%work_used=self%work%limit+1;call fail(self,2);return
        endif
      endif
      if(self%bounded_source_enclosures)then
      call evaluate_growing_history_exchange(candidate,self%config,i,1,h(i),heads(1,i),k(i),self%shape(i),self%parallel(i), &
        self%flux_nodes,self%flux_weights,exchange,remaining,self%work%prefix(i),indices(i)%candidate,self%work%past_begin(i), &
        current_receipt,self%work%work_used,bounded_source_enclosures=self%bounded_source_enclosures,clock_prefix=self%work%clock_prefix(i))
      else
      call evaluate_growing_history_exchange(candidate,self%config,i,1,h(i),heads(1,i),k(i),self%shape(i),self%parallel(i), &
        self%flux_nodes,self%flux_weights,exchange,remaining,self%work%prefix(i),indices(i)%candidate,self%work%past_begin(i), &
        current_receipt,self%work%work_used,bounded_source_enclosures=self%bounded_source_enclosures)
      endif
      self%work%work_used=self%work%work_used+exchange%work_used
      self%work%cut_fallbacks=self%work%cut_fallbacks+exchange%cut_fallbacks
      if(exchange%zero_new_material)self%work%zero_new_material_calls=self%work%zero_new_material_calls+1
      if(.not.exchange%valid)then
        call fail(self,exchange%status,'growing-'//trim(exchange%failure_stage))
        if(exchange%cut_refusal>0)then
          write(failure,'(A,I0,A,I0)')'growing-cut-',exchange%cut_refusal,'-iteration-',exchange%cut_iterations
          self%work%failure_stage=failure
        endif
        return
      endif
      flux(i)=exchange%rate_cm_per_day;error(i)=exchange%rate_cache_error_cm_per_day
    enddo
    self%work%source_evaluations=self%work%source_evaluations+1;ok=.true.
  end subroutine

  subroutine pooled_rate(self,pressure_head,water_content,exchange_flux,active,surface_area_fraction)
    class(pooled_material_provider_t),intent(in)::self
    real(real64),intent(in)::pressure_head(:),water_content(:)
    real(real64),intent(out)::exchange_flux(:)
    logical,intent(out)::active
    real(real64),intent(out),optional::surface_area_fraction
    type(macropore_continuation_state_t)::candidate
    real(real64)::errors(size(pressure_head)),external
    logical::ok
    active=.false.;exchange_flux=0
    if(present(surface_area_fraction))surface_area_fraction=0
    if(self%evaluation_failed())return
    self%work%rate_calls=self%work%rate_calls+1
    call evaluate_candidate(self,pressure_head,water_content,candidate,exchange_flux,errors,external,ok)
    if(.not.ok)return
    self%work%last_external_matrix_rate=external
    self%work%last_matrix_storage_change=self%work%trial_matrix_storage_change
    self%work%candidate=candidate;self%work%last_head=pressure_head;self%work%last_theta=water_content
    self%work%last_flux=exchange_flux;self%work%last_error=errors;self%work%has_candidate=.true.;active=.true.
  end subroutine

  subroutine pooled_derivative(self,pressure_head,water_content,capacity,dexchange_dhead,derivative_available,active)
    class(pooled_material_provider_t),intent(in)::self
    real(real64),intent(in)::pressure_head(:),water_content(:),capacity(:)
    real(real64),intent(out)::dexchange_dhead(:)
    logical,intent(out)::derivative_available,active
    ! The full coupled source tangent is published only through the inherited
    ! storage-coupling method; a diagonal surrogate is not advertised.
    dexchange_dhead=0;derivative_available=.false.;active=.not.self%evaluation_failed()
  end subroutine
  subroutine pooled_coupling(self,pressure_head,water_content,capacity,dexchange_dhead,active,left,right,diagonal_restore,available)
    class(pooled_material_provider_t),intent(in)::self
    real(real64),intent(in)::pressure_head(:),water_content(:),capacity(:)
    real(real64),intent(out)::dexchange_dhead(:)
    logical,intent(out)::active,available
    real(real64),allocatable,intent(out)::left(:,:),right(:,:),diagonal_restore(:)
    type(macropore_continuation_state_t)::candidate
    real(real64),allocatable::jac(:,:),h(:),theta(:),k(:),c(:),dk(:),flux(:),errors(:)
    real(real64)::delta,external
    integer::n,j
    logical::ok,reused
    active=.false.;available=.false.;dexchange_dhead=0
    if(self%evaluation_failed())return
    if(.not.self%work%has_candidate)then
      call fail(self,3);return
    endif
    if(any(pressure_head/=self%work%last_head).or.any(water_content/=self%work%last_theta))then
      call fail(self,3);return
    endif
    self%work%jacobian_calls=self%work%jacobian_calls+1;n=size(pressure_head)
    allocate(jac(n,n),h(n),theta(n),k(n),c(n),dk(n),flux(n),errors(n))
    do j=1,n
      h=pressure_head;delta=sqrt(epsilon(1d0))*max(1d0,abs(h(j)));h(j)=h(j)-delta
      if(self%saturated_nodes(j).and.h(j)<0)h(j)=pressure_head(j)+delta
      delta=h(j)-pressure_head(j)
      if(.not.charge(self,n))return
      call self%request%evaluation%constitutive%evaluate(h,theta,k,c,dk)
      call try_lower_sat_fd_reuse(self,j,h,theta,k,flux,errors,external,reused)
      if(self%evaluation_failed())return
      ok=reused
      if(.not.reused)call evaluate_candidate(self,h,theta,candidate,flux,errors,external,ok)
      if(.not.ok)return
      if(.not.charge(self,n))return
      jac(:,j)=(flux-self%work%last_flux)/delta
    enddo
    if(any(.not.ieee_is_finite(jac)))then
      call fail(self,3);return
    endif
    ! A numerical full-column tangent, represented through the existing
    ! low-rank ABI. This is not a claim of an exact analytical Jacobian.
    allocate(left(n,n),right(n,n),diagonal_restore(n));left=-jac;right=0;diagonal_restore=0
    do j=1,n
      right(j,j)=1
      if(self%saturated_nodes(j))then
        ! Put the actual local pressure sensitivity in the tridiagonal base.
        ! An incompressible closed column has a singular source-free base;
        ! relegating all of J to Woodbury would try to invert that singular
        ! base despite a unique coupled pressure root. This is the identical
        ! full tangent: diag(dqdh)-left*transpose(right), with no regularizer.
        dexchange_dhead(j)=jac(j,j);left(j,j)=0
      endif
    enddo
    active=.true.;available=.true.
  end subroutine

  subroutine execute_pooled_material_step(solver,solver_workspace,request,accepted,geometry,config,inflow,shape,parallel,x,w, &
      result,work_limit,saturated,bounded_source_enclosures)
    class(soil_water_solver_t),intent(inout)::solver
    class(soil_water_solver_workspace_base_t),intent(inout)::solver_workspace
    type(soil_water_solve_request_t),intent(in)::request
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_geometry_result_t),intent(in)::geometry
    type(macropore_history_reference_config_t),intent(in)::config
    real(real64),intent(in)::inflow,shape(:),parallel(:),x(:),w(:)
    type(pooled_material_step_t),intent(out)::result
    integer,intent(in),optional::work_limit
    type(signed_saturated_config_t),intent(in),optional::saturated
    logical,intent(in),optional::bounded_source_enclosures
    type(pooled_material_step_t)::first,active_result
    type(macropore_continuation_state_t)::opened
    type(absorption_epoch_report_t)::opening
    logical,allocatable::release_nodes(:)
    integer::limit,used
    limit=20000
    if(present(work_limit))limit=work_limit
    call execute_pooled_material_branch(solver,solver_workspace,request,accepted,geometry,config,inflow,shape,parallel,x,w, &
      result,work_limit,saturated,bounded_source_enclosures)
    if(result%valid)return
    if(trim(result%failure_stage)/='saturated-phase-boundary'.and. &
       trim(result%failure_stage)/='mixed-saturated-phase-boundary')return
    if(.not.present(saturated).or..not.allocated(accepted%material_history))return
    ! Only a known accepted h0/theta_s boundary can open absorption. A trial
    ! crossing is evidence for trying this branch, never an accepted event.
    release_nodes=accepted%material_history%activation_epoch==0.and. &
      request%base_state%pressure_head==0.and.request%base_state%water_content==config%theta_s
    if(.not.any(release_nodes))return
    first=result;used=first%work_used
    if(used>=limit)then
      result%work_used=limit+1;result%status=2;result%failure_stage='release-work-limit';return
    endif
    call open_macropore_absorption_epochs(accepted,config,request%base_state%pressure_head,request%base_state%water_content, &
      release_nodes,opened,opening,limit-used)
    used=used+opening%work_used;result%work_used=used
    if(.not.opening%valid)then
      result%status=opening%status;result%failure_stage='release-activation-refused';return
    endif
    if(used>=limit)then
      result%work_used=limit+1;result%status=2;result%failure_stage='release-work-limit';return
    endif
    call execute_pooled_material_branch(solver,solver_workspace,request,opened,geometry,config,inflow,shape,parallel,x,w, &
      active_result,limit-used,saturated,bounded_source_enclosures)
    result=active_result;result%work_used=used+active_result%work_used
    result%rate_calls=result%rate_calls+first%rate_calls;result%jacobian_calls=result%jacobian_calls+first%jacobian_calls
    result%source_evaluations=result%source_evaluations+first%source_evaluations
    if(result%valid)then
      if(any(release_nodes.and.(result%matrix%candidate_state%pressure_head>=0.or. &
         result%matrix%candidate_state%water_content>=config%theta_s)))then
        result%valid=.false.;result%status=3;result%failure_stage='release-final-phase-refused'
        result%matrix%status=SW_SOLVE_RETRY_ADVISED;result%matrix%retry_advised=.true.;call result%macro%clear();return
      endif
      result%release_activated=.true.
    endif
  end subroutine

  subroutine execute_pooled_material_branch(solver,solver_workspace,request,accepted,geometry,config,inflow,shape,parallel,x,w, &
      result,work_limit,saturated,bounded_source_enclosures)
    class(soil_water_solver_t),intent(inout)::solver
    class(soil_water_solver_workspace_base_t),intent(inout)::solver_workspace
    type(soil_water_solve_request_t),intent(in)::request
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_geometry_result_t),intent(in)::geometry
    type(macropore_history_reference_config_t),intent(in)::config
    real(real64),intent(in)::inflow,shape(:),parallel(:),x(:),w(:)
    type(pooled_material_step_t),intent(out)::result
    integer,intent(in),optional::work_limit
    type(signed_saturated_config_t),intent(in),optional::saturated
    logical,intent(in),optional::bounded_source_enclosures
    type(pooled_material_provider_t),target::provider
    type(pooled_material_workspace_t),target::workspace
    type(soil_water_solve_request_t)::trial
    real(real64),allocatable::flux(:),native_flux(:),compartment_residual(:)
    real(real64)::dt,dm,dw,external
    logical::ok,active
    result=pooled_material_step_t()
    call provider%configure(accepted,geometry,config,request,inflow,shape,parallel,x,w,workspace,ok,work_limit,saturated,bounded_source_enclosures)
    if(ok)then
      trial=request;trial%physical%macropore_active=.true.;trial%evaluation%macropore=>provider
      call solver%solve(trial,solver_workspace,result%matrix)
      if(result%matrix%status==SW_SOLVE_CONVERGED.and..not.workspace%has_candidate) &
        call fail(provider,3,'native-source-candidate-unavailable')
      if(result%matrix%status==SW_SOLVE_CONVERGED.and..not.workspace%failed)then
        allocate(flux(accepted%num_nodes))
        native_flux=workspace%last_flux
        ! A genuinely fresh final same-state source evaluation, charged to
        ! the same proposal, before any candidate macro state is published.
        call provider%evaluate_rate(result%matrix%candidate_state%pressure_head,result%matrix%candidate_state%water_content, &
          flux,active)
        if(active.and..not.workspace%failed)then
          dt=request%step_duration
          dm=workspace%last_matrix_storage_change
          dw=sum(workspace%candidate%water_domain_cp-accepted%water_domain_cp)
          ! Global external matrix flux includes any declared source/root
          ! terms through the exact closure used by evaluate_candidate.
          external=dt*workspace%last_external_matrix_rate
          result%matrix_residual_cm=dm-external-dt*sum(flux)
          result%macro_residual_cm=dw-dt*(inflow-sum(flux))
          result%inventory_residual_cm=dm+dw-dt*inflow-external
          result%rate_error=sum(workspace%last_error)
          result%mass_gate_evaluated=.true.
          if(.not.allocated(result%matrix%integrated_compartment_residual_cm))then
            call fail(provider,3,'actual-compartment-residual-unavailable')
          else if(size(result%matrix%integrated_compartment_residual_cm)/=size(flux))then
            call fail(provider,3,'actual-compartment-residual-shape')
          else if(any(.not.ieee_is_finite(result%matrix%integrated_compartment_residual_cm)))then
            call fail(provider,3,'actual-compartment-residual-nonfinite')
          else
            compartment_residual=result%matrix%integrated_compartment_residual_cm-dt*(flux-native_flux)
            result%maximum_compartment_residual_cm=maxval(abs(compartment_residual))
            if(max(abs(result%matrix_residual_cm),abs(result%macro_residual_cm))+dt*result%rate_error<=2d-15.and. &
               maxval(abs(compartment_residual)+dt*workspace%last_error)<=2d-15.and. &
               abs(result%inventory_residual_cm)<=2d-14.and. &
               abs(result%matrix%integrated_mass_balance_residual_cm)<=2d-15)then
              if(any((accepted%material_history%activation_epoch>0.and. &
                  accepted%material_history%activation_begin_day==accepted%material_history%accepted_day).and. &
                  (result%matrix%candidate_state%pressure_head>=0.or. &
                   result%matrix%candidate_state%water_content>=config%theta_s)))then
                call fail(provider,3,'activation-final-phase-refused')
              else
                result%macro=workspace%candidate;result%exchange_rate_node=flux;result%valid=.true.
              endif
            endif
          endif
        endif
      endif
    endif
    result%work_used=workspace%work_used;result%rate_calls=workspace%rate_calls
    result%jacobian_calls=workspace%jacobian_calls;result%source_evaluations=workspace%source_evaluations
    result%status=workspace%status
    result%cut_fallbacks=workspace%cut_fallbacks
    result%zero_new_material_calls=workspace%zero_new_material_calls
    result%failure_stage=workspace%failure_stage
    if(workspace%failed.or..not.result%valid)then
      if(.not.workspace%failed)then
        result%failure_stage='native-solve-refused'
        if(result%mass_gate_evaluated)result%failure_stage='native-final-mass-or-precision-gate'
      endif
      result%matrix%status=SW_SOLVE_RETRY_ADVISED;result%matrix%retry_advised=.true.
      call result%macro%clear()
    endif
  end subroutine
  subroutine try_lower_sat_fd_reuse(self,j,h,theta,k,flux,errors,external,used)
    use mod_b110_source_sink_provider,only:b110_source_sink_provider_t
    class(pooled_material_provider_t),intent(in)::self
    integer,intent(in)::j
    real(real64),intent(in)::h(:),theta(:),k(:)
    real(real64),intent(out)::flux(:),errors(:),external
    logical,intent(out)::used
    type(macropore_standard_storage_view_t)::view
    real(real64),allocatable::heads(:,:),tb(:),kb(:),cb(:),dkb(:),base_increment(:),perturbed_increment(:),water(:,:)
    real(real64)::source(2),sink(2),roots(2)
    real(real64)::dt,delta,add,seepage_depth,rate
    integer::n,i,remaining,view_work,cost
    logical::ok
    used=.false.;flux=0;errors=0;external=0;n=size(h)
    ! This is one FD column in the current provider, never the final source.
    if(n/=2.or.j/=2.or.self%inactive_saturated)return
    if(.not.charge(self,8+n))return
    if(self%saturated_nodes(1).or..not.self%saturated_nodes(2))return
    if(self%accepted%num_domains/=1.or.self%saturated%swsep==1)return
    if(self%request%boundary%bottom_mode/=2)return
    if(associated(self%request%evaluation%root_sink))return
    if(associated(self%request%evaluation%source_sink))then
      select type(provider=>self%request%evaluation%source_sink)
      type is(b110_source_sink_provider_t)
      class default
        return
      end select
    endif
    if(associated(self%request%evaluation%dynamic_top_boundary))return
    if(self%request%boundary%top_mode/=FSI_TOP_MODE_EXPLICIT_FLUX)return
    select type(top=>self%request%evaluation%top_boundary)
    type is(fixed_flux_top_boundary_provider_t)
    class default
      return
    end select
    if(h(1)/=self%work%last_head(1).or.h(2)<0.or.h(2)==self%work%last_head(2))return
    if(any(theta/=self%work%last_theta).or.theta(2)/=self%config%theta_s(2))return
    allocate(tb(n),kb(n),cb(n),dkb(n),base_increment(n),perturbed_increment(n))
    if(.not.charge(self,n))return
    call self%request%evaluation%constitutive%evaluate(self%work%last_head,tb,kb,cb,dkb)
    if(.not.charge(self,2*n))return
    if(any(.not.ieee_is_finite(tb)).or.any(.not.ieee_is_finite(kb)))return
    if(any(tb/=theta).or.any(kb/=k))return
    if(.not.charge(self,n))return
    call self%request%evaluation%constitutive%evaluate_water_content_increment(self%work%last_head, &
      self%request%base_state%pressure_head,tb,self%request%base_state%water_content,base_increment)
    if(.not.charge(self,n))return
    call self%request%evaluation%constitutive%evaluate_water_content_increment(h, &
      self%request%base_state%pressure_head,theta,self%request%base_state%water_content,perturbed_increment)
    if(.not.charge(self,2*n))return
    if(any(.not.ieee_is_finite(base_increment)).or.any(.not.ieee_is_finite(perturbed_increment)))return
    if(any(base_increment/=perturbed_increment))return
    if(sum(self%accepted%material_history%matrix_reference_volume_cm*base_increment)/= &
       self%work%last_matrix_storage_change)return
    source=0;sink=0;roots=0
    if(associated(self%request%evaluation%source_sink))then
      if(.not.charge(self,n))return
      call self%request%evaluation%source_sink%evaluate(h,theta,source,sink)
    endif
    if(any(.not.ieee_is_finite(source)).or.any(.not.ieee_is_finite(sink)))return
    external=self%request%boundary%bottom_flux-self%request%boundary%top_flux
    external=external+sum(source-sink-roots)
    if(external/=self%work%last_external_matrix_rate)return
    dt=self%request%step_duration
    delta=dt*(self%inflow+external)-self%work%last_matrix_storage_change
    if(.not.ieee_is_finite(delta).or.delta<0)return
    water=self%accepted%water_domain_cp
    do i=n,1,-1
      if(.not.charge(self,1))return
      add=min(delta,self%geometry%volume_domain_cp(1,i)-water(1,i))
      water(1,i)=water(1,i)+add;delta=delta-add
    enddo
    if(delta>0)return
    if(.not.allocated(self%work%candidate%material_history))return
    cost=3+n+size(self%work%candidate%material_history%frames)+ &
      size(self%work%candidate%material_history%patches)+size(self%work%candidate%material_history%closed_epochs)
    if(.not.charge(self,cost))return
    if(.not.self%work%candidate%ready())return
    if(.not.charge(self,4))return
    if(self%end_day/=self%accepted%material_history%accepted_day+self%request%step_duration)return
    if(self%work%candidate%material_history%revision/=self%accepted%material_history%revision+1)return
    if(self%work%candidate%material_history%lineage_id/=self%accepted%material_history%lineage_id)return
    if(self%work%candidate%material_history%physics_identity/=self%config%physics_identity.or. &
       self%work%candidate%material_history%physics_identity/=self%accepted%material_history%physics_identity)return
    if(self%work%candidate%material_history%source_rule_identity/=self%config%source_rule_identity.or. &
       self%work%candidate%material_history%source_rule_identity/=self%accepted%material_history%source_rule_identity)return
    if(self%work%candidate%material_history%accepted_day/=self%end_day)return
    if(any(self%work%candidate%material_history%activation_epoch/= &
       self%accepted%material_history%activation_epoch))return
    if(any(water/=self%work%candidate%water_domain_cp))return
    if(any(self%geometry%volume_domain_cp/=self%work%candidate%volume_domain_cp))return
    if(any(self%geometry%dynamic_volume_cp/=self%work%candidate%dynamic_volume_cp))return
    remaining=self%work%limit-self%work%work_used
    if(remaining<=0)then
      if(.not.charge(self,1))return
    endif
    call derive_actual_macropore_contact_view(self%work%candidate,self%geometry%top_node, &
      self%request%parameters%z,self%request%parameters%dz,view,heads,ok,view_work,remaining)
    self%work%work_used=self%work%work_used+view_work
    if(view_work>remaining)then
      call fail(self,2,'work-limit');return
    endif
    if(.not.ok)return
    if(.not.charge(self,1))return
    seepage_depth=self%config%height_cm(2)*(1-view%wet_fraction(1,2))
    call evaluate_signed_saturated_exchange(h(2),heads(1,2),self%config%height_cm(2), &
      view%wet_fraction(1,2)*self%config%height_cm(2),self%config%diameter_cm(2),self%shape(2), &
      self%saturated%horizontal_conductivity(2),self%saturated%wet_wall_conductance(2),self%saturated%swsep,rate,ok, &
      seepage_depth)
    if(.not.ok)return
    flux=self%work%last_flux;errors=self%work%last_error;flux(2)=rate;errors(2)=0
    used=.true.
  end subroutine

end module mod_macropore_pooled_material_provider
