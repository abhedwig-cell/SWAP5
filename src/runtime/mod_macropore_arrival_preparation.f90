! Trial-only terminal-left/closed-right preparation. This is not a kernel
! candidate or an ordinary interval soil_water_solve_result_t.
module mod_macropore_arrival_preparation
  use,intrinsic::iso_fortran_env,only:int64,real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_soil_water_solver_contract
  use mod_reference_richards_state_binding,only:FSI_TOP_MODE_EXPLICIT_FLUX
  use mod_macropore_continuation_state
  use mod_ppa_wu05a5_multi_domain_process,only:macropore_geometry_result_t
  use mod_macropore_history_reference
  use mod_macropore_arrival_source
  use mod_macropore_absorption_epoch
  use mod_macropore_standard_storage,only:macropore_standard_storage_view_t,derive_actual_macropore_contact_view
  use mod_macropore_signed_saturated_exchange
  implicit none
  private
  type,public::arrival_preparation_t
    private
    logical::valid=.false.
    integer(int64)::origin_parameter_id=0
    type(macropore_continuation_state_t)::origin_macro
    type(soil_water_physical_state_t)::origin_matrix
    type(macropore_continuation_state_t)::left_macro,right_macro
    type(soil_water_physical_state_t)::left_matrix,right_matrix
    real(real64)::left_rate(2)=0,left_rows(2)=0,right_rows(2)=0,inventory=0,macro_row=0
  contains
    procedure::ready=>arrival_preparation_ready
    procedure::snapshot=>arrival_preparation_snapshot
    procedure::matches_origin=>arrival_preparation_matches_origin
  end type
  type,public::arrival_preparation_report_t
    logical::valid=.false.
    integer::status=3,work_used=0,right_work=0,left_pressure_solves=0
    character(48)::stage='input-contract'
    real(real64)::left_source_error_cm=0
    type(soil_water_solver_diagnostics_t)::right_diagnostics
  end type
  public::prepare_static_prefix_arrival
  type,public::arrival_source_evaluation_t
    private
    logical::valid=.false.,bounded_policy=.false.
    integer::node=0,mint_end_work=0,source_policy=ARRIVAL_SOURCE_ORIGINAL
    type(arrival_preparation_t)::origin_binding
    type(grown_arrival_context_t)::context
    real(real64)::day=0,wet=0,kh=0,shape=0
    real(real64),allocatable::x(:),w(:)
    type(arrival_source_result_t)::source
  contains
    procedure::ready=>arrival_source_evaluation_ready
  end type
  public::mint_arrival_source_evaluation,consume_arrival_source_evaluation
contains
  pure logical function arrival_source_evaluation_ready(self) result(ok)
    class(arrival_source_evaluation_t),intent(in)::self
    ok=self%valid
  end function
  subroutine mint_arrival_source_evaluation(request,accepted,config,context,node,day,wet,kh,shape,x,w, &
      prior_work,limit,source,receipt,enclose_past_excess,past_excess_policy)
    type(soil_water_solve_request_t),intent(in)::request
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_history_reference_config_t),intent(in)::config
    type(grown_arrival_context_t),intent(in)::context
    integer,intent(in)::node,prior_work,limit
    real(real64),intent(in)::day,wet,kh,shape,x(:),w(:)
    type(arrival_source_result_t),intent(out)::source
    type(arrival_source_evaluation_t),intent(out)::receipt
    type(arrival_source_evaluation_t)::local
    logical,intent(in),optional::enclose_past_excess
    integer,intent(in),optional::past_excess_policy
    logical::ok,bounded_policy
    integer::policy_kind
    source=arrival_source_result_t()
    call resolve_arrival_source_policy(enclose_past_excess,past_excess_policy,policy_kind,ok)
    if(.not.ok)return
    bounded_policy=policy_kind/=ARRIVAL_SOURCE_ORIGINAL
    if(limit<1.or.limit>20000.or.prior_work<0.or.prior_work>limit)return
    source%work_used=1
    if(limit-prior_work<2)then
      source%status=2;source%stage='work-limit';source%work_used=limit-prior_work+1;return
    endif
    if(.not.associated(request%parameters))return
    call validate_soil_water_request(request,ok)
    if(.not.ok)return
    if(request%base_state%active_nodes/=2.or.node/=1)return
    call evaluate_grown_arrival_front_source(accepted,config,node,day,wet,kh,shape,x,w,source,limit-prior_work-1,context,bounded_policy,policy_kind)
    source%work_used=source%work_used+1
    if(.not.source%valid)return
    local%origin_binding%valid=.true.;local%origin_binding%origin_macro=accepted
    local%origin_binding%origin_parameter_id=request%parameters%parameter_set_id
    local%origin_binding%origin_matrix=request%base_state
    local%context=context;local%node=node;local%day=day;local%wet=wet;local%kh=kh;local%shape=shape
    local%x=x;local%w=w;local%source=source;local%mint_end_work=prior_work+source%work_used
    local%source_policy=policy_kind;local%bounded_policy=bounded_policy;local%valid=.true.;receipt=local
  end subroutine
  subroutine consume_arrival_source_evaluation(receipt,request,accepted,config,context,node,day,wet,kh,shape,x,w, &
      prior_work,limit,source,binding_work,enclose_past_excess,past_excess_policy)
    type(arrival_source_evaluation_t),intent(inout)::receipt
    type(soil_water_solve_request_t),intent(in)::request
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_history_reference_config_t),intent(in)::config
    type(grown_arrival_context_t),intent(in)::context
    integer,intent(in)::node,prior_work,limit
    real(real64),intent(in)::day,wet,kh,shape,x(:),w(:)
    type(arrival_source_result_t),intent(out)::source
    integer,intent(out)::binding_work
    logical,intent(in),optional::enclose_past_excess
    integer,intent(in),optional::past_excess_policy
    logical::available,bounded_policy,policy_ok
    integer::policy_kind
    source=arrival_source_result_t();binding_work=0;bounded_policy=.false.
    call resolve_arrival_source_policy(enclose_past_excess,past_excess_policy,policy_kind,policy_ok)
    bounded_policy=policy_kind/=ARRIVAL_SOURCE_ORIGINAL
    available=receipt%valid;receipt%valid=.false.
    if(.not.policy_ok)return
    if(limit<1.or.limit>20000)return
    if(.not.charge())return
    if(.not.available)return
    if(bounded_policy.neqv.receipt%bounded_policy)return
    if(policy_kind/=receipt%source_policy)return
    if(.not.charge())return
    if(prior_work/=receipt%mint_end_work.or.prior_work<0.or.prior_work>20000)return
    if(.not.charge())return
    if(.not.receipt%origin_binding%matches_origin(accepted,request))return
    if(.not.charge())return
    if(node/=receipt%node)return
    if(.not.same_words([day,wet,kh,shape],[receipt%day,receipt%wet,receipt%kh,receipt%shape]))return
    if(.not.same_words(x,receipt%x).or..not.same_words(w,receipt%w))return
    if(.not.charge())return
    if(.not.same_grown_arrival_context_binding(context,receipt%context,accepted,config,node,day))return
    source=receipt%source
    ! Kernel work is already in the incoming prior_work; only binding_work
    ! is newly charged. This receipt never becomes accepted/restart state.
  contains
    logical function charge() result(ok)
      binding_work=binding_work+1
      ok=binding_work<=limit.and.prior_work>=0.and.prior_work<=20000-binding_work
      if(.not.ok)then
        source%status=2;source%stage='work-limit'
      endif
    end function
  end subroutine
  pure logical function same_words(a,b) result(ok)
    real(real64),intent(in)::a(:),b(:)
    ok=.false.
    if(size(a)/=size(b))return
    ok=all(transfer(a,[0_int64],size(a))==transfer(b,[0_int64],size(b)))
  end function
  pure logical function arrival_preparation_ready(self) result(ok)
    class(arrival_preparation_t),intent(in)::self
    ok=self%valid
  end function
  logical function arrival_preparation_matches_origin(self,accepted,request) result(ok)
    class(arrival_preparation_t),intent(in)::self
    type(macropore_continuation_state_t),intent(in)::accepted
    type(soil_water_solve_request_t),intent(in)::request
    ok=.false.
    if(.not.self%valid.or..not.associated(request%parameters))return
    if(self%origin_parameter_id/=request%parameters%parameter_set_id)return
    if(.not.self%origin_macro%same_values(accepted))return
    if(self%origin_matrix%active_nodes/=request%base_state%active_nodes)return
    if(.not.allocated(request%base_state%pressure_head).or..not.allocated(request%base_state%water_content))return
    if(size(request%base_state%pressure_head)/=size(self%origin_matrix%pressure_head).or. &
       size(request%base_state%water_content)/=size(self%origin_matrix%water_content))return
    if(any(transfer(self%origin_matrix%pressure_head,[0_int64],size(self%origin_matrix%pressure_head))/= &
           transfer(request%base_state%pressure_head,[0_int64],size(request%base_state%pressure_head))))return
    if(any(transfer(self%origin_matrix%water_content,[0_int64],size(self%origin_matrix%water_content))/= &
           transfer(request%base_state%water_content,[0_int64],size(request%base_state%water_content))))return
    if(transfer(self%origin_matrix%ponding_depth,0_int64)/=transfer(request%base_state%ponding_depth,0_int64).or. &
       transfer(self%origin_matrix%groundwater_level,0_int64)/=transfer(request%base_state%groundwater_level,0_int64))return
    ok=.true.
  end function
  subroutine arrival_preparation_snapshot(self,left_macro,right_macro,left_matrix,right_matrix,rates,rows,right_rows, &
      macro_row,inventory,ok)
    class(arrival_preparation_t),intent(in)::self
    type(macropore_continuation_state_t),intent(out)::left_macro,right_macro
    type(soil_water_physical_state_t),intent(out)::left_matrix,right_matrix
    real(real64),intent(out)::rates(2),rows(2),right_rows(2),macro_row,inventory
    logical,intent(out)::ok
    ok=self%valid;rates=0;rows=0;right_rows=0;macro_row=0;inventory=0
    left_matrix=soil_water_physical_state_t();right_matrix=soil_water_physical_state_t()
    if(.not.ok)return
    left_macro=self%left_macro;right_macro=self%right_macro
    left_matrix=self%left_matrix;right_matrix=self%right_matrix
    rates=self%left_rate;rows=self%left_rows;right_rows=self%right_rows
    macro_row=self%macro_row;inventory=self%inventory
  end subroutine
  subroutine prepare_static_prefix_arrival(request,accepted,geometry,config,inflow,shape,parallel,x,w, &
      saturated,prior_work,prepared,report,work_limit,grown_context,source_evaluation,enclose_past_excess,past_excess_policy)
    type(soil_water_solve_request_t),intent(in)::request
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_geometry_result_t),intent(in)::geometry
    type(macropore_history_reference_config_t),intent(in)::config
    real(real64),intent(in)::inflow,shape(:),parallel(:),x(:),w(:)
    type(signed_saturated_config_t),intent(in)::saturated
    integer,intent(in)::prior_work
    type(arrival_preparation_t),intent(out)::prepared
    type(arrival_preparation_report_t),intent(out)::report
    integer,intent(in),optional::work_limit
    type(grown_arrival_context_t),intent(in),optional::grown_context
    type(arrival_source_evaluation_t),intent(inout),optional::source_evaluation
    logical,intent(in),optional::enclose_past_excess
    integer,intent(in),optional::past_excess_policy
    type(arrival_source_evaluation_t)::local_evaluation
    type(arrival_preparation_t)::local
    type(arrival_source_result_t)::source
    type(macropore_history_reference_result_t)::reference
    type(absorption_epoch_report_t)::closed
    type(macropore_material_frame_t),allocatable::frames(:)
    type(macropore_standard_storage_view_t)::view
    real(real64),allocatable::heads(:,:)
    real(real64)::dt,day,theta(2),k(2),cap(2),dk(2),inc(2),src(2),sink(2),h(2),wet(2),oldwet(2)
    real(real64)::mass(2),delta,conductance,drop,intercept,at_one,slope,face,lower,reference_error
    real(real64)::a(2),b(2),diag(2),rhs(2),det,right_h(2),right_flux(2),base_k(2)
    integer::limit,node,nf,remaining,view_work,binding_work
    logical::ok
    prepared=arrival_preparation_t();report=arrival_preparation_report_t();limit=20000
    if(present(source_evaluation))then
      local_evaluation=source_evaluation;source_evaluation%valid=.false.
    endif
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or.prior_work<0)return
    report%work_used=prior_work
    if(prior_work>=limit)then
      report%work_used=limit+1;report%status=2;report%stage='work-limit';return
    endif
    if(.not.accepted%ready().or..not.geometry%valid)return
    if(accepted%num_nodes/=2.or.accepted%num_domains/=1.or.geometry%top_node/=1)return
    if(geometry%num_nodes/=2.or.geometry%num_domains/=1)return
    if(.not.allocated(geometry%bottom_domain))return
    if(any(geometry%bottom_domain/=accepted%icp_bottom_domain))return
    if(.not.allocated(accepted%material_history))return
    if(accepted%material_history%revision==huge(accepted%material_history%revision))return
    if(accepted%material_history%activation_epoch(1)<=0.or.accepted%material_history%activation_epoch(2)/=0)return
    call validate_soil_water_request(request,ok)
    if(.not.ok.or..not.associated(request%evaluation%constitutive))return
    if(request%base_state%active_nodes/=2.or.request%parameters%active_nodes/=2)return
    if(.not.allocated(request%physical%matrix_area_fraction))return
    if(.not.allocated(config%theta_s).or..not.allocated(config%height_cm).or..not.allocated(config%diameter_cm))return
    if(size(shape)/=2.or.size(parallel)/=2.or.size(config%theta_s)/=2)return
    if(any(.not.ieee_is_finite(parallel)).or.any(parallel<0).or.any(parallel>1))return
    if(size(config%height_cm)/=2.or.size(config%diameter_cm)/=2)return
    if(any(config%height_cm<=0).or.any(config%diameter_cm<=0).or.any(accepted%volume_domain_cp<=0))return
    if(.not.allocated(geometry%volume_domain_cp).or..not.allocated(geometry%dynamic_volume_cp))return
    if(size(geometry%volume_domain_cp,1)/=1.or.size(geometry%volume_domain_cp,2)/=2)return
    if(request%boundary%top_mode/=FSI_TOP_MODE_EXPLICIT_FLUX.or.request%boundary%bottom_mode/=2)return
    if(request%boundary%top_flux/=0.or.request%boundary%bottom_flux/=0)return
    if(request%boundary%matrix_source_area_partition.or.request%request_interface_sensitivity)return
    if(associated(request%evaluation%dynamic_top_boundary).or.associated(request%evaluation%root_sink))return
    if(saturated%swsep/=0)return
    if(.not.allocated(saturated%horizontal_conductivity).or..not.allocated(saturated%wet_wall_conductance))return
    if(size(saturated%horizontal_conductivity)/=2.or.size(saturated%wet_wall_conductance)/=2)return
    if(any(request%physical%matrix_area_fraction/=request%physical%matrix_area_fraction(1)))return
    if(any(request%physical%matrix_area_fraction*request%parameters%dz/= &
      accepted%material_history%matrix_reference_volume_cm))return
    if(any(config%height_cm/=request%parameters%dz).or.any(geometry%volume_domain_cp/=accepted%volume_domain_cp))return
    if(any(geometry%dynamic_volume_cp/=accepted%dynamic_volume_cp).or.any(accepted%dynamic_volume_cp/=0))return
    if(any(shape<=0).or.any(.not.ieee_is_finite(shape)).or..not.ieee_is_finite(inflow).or.inflow<0)return
    if(request%base_state%pressure_head(1)>=0.or.request%base_state%pressure_head(2)<0)return
    if(request%base_state%water_content(1)>=config%theta_s(1).or. &
       request%base_state%water_content(2)/=config%theta_s(2))return
    if(accepted%water_domain_cp(1,2)/=accepted%volume_domain_cp(1,2))return
    dt=request%step_duration;day=accepted%material_history%accepted_day+dt
    if(.not.ieee_is_finite(day).or.dt<=0.or.day-accepted%material_history%accepted_day/=dt)return
    if(request%numerical%conductivity_implicit_mode/=0.or.request%numerical%conductivity_mean_method/=1)return
    if(.not.charge(2))return
    call request%evaluation%constitutive%evaluate(request%base_state%pressure_head,theta,k,cap,dk)
    if(any(theta/=request%base_state%water_content).or.any(k/=k(1)).or.any(k<=0))return
    conductance=request%physical%matrix_area_fraction(1)*k(1)/request%parameters%node_distance(2)
    base_k=k
    drop=request%parameters%z(1)-request%parameters%z(2)
    if(drop/=request%parameters%node_distance(2).or.conductance<=0)return
    h=[0d0,request%base_state%pressure_head(2)]
    if(.not.charge(2))return
    call request%evaluation%constitutive%evaluate(h,theta,k,cap,dk)
    ! Native MoisCap retains a numerical diagonal floor even at saturation.
    ! The actual callback increment/returned theta owns physical storage.
    if(any(theta/=config%theta_s))return
    if(.not.charge(2))return
    call request%evaluation%constitutive%evaluate_water_content_increment(h,request%base_state%pressure_head,theta, &
      request%base_state%water_content,inc)
    if(any(.not.ieee_is_finite(inc)))return
    mass=accepted%material_history%matrix_reference_volume_cm*inc
    delta=dt*inflow-sum(mass)
    if(delta<0.or.delta>=accepted%volume_domain_cp(1,1)-accepted%water_domain_cp(1,1))return
    local%left_macro=accepted
    local%left_macro%water_domain_cp(1,1)=accepted%water_domain_cp(1,1)+delta
    remaining=limit-report%work_used
    if(remaining<=0)then
      ok=charge(1);return
    endif
    call derive_actual_macropore_contact_view(local%left_macro,1,request%parameters%z,request%parameters%dz,view, &
      heads,ok,view_work,remaining)
    report%work_used=report%work_used+view_work
    if(.not.ok)then
      if(report%work_used>limit)call budget_failure()
      return
    endif
    wet=view%wet_fraction(1,:)*config%height_cm
    oldwet=accepted%water_domain_cp(1,:)/accepted%volume_domain_cp(1,:)*config%height_cm
    report%stage='left-lower-constraint'
    if(.not.charge(2))return
    call evaluate_signed_saturated_exchange(0d0,heads(1,2),config%height_cm(2),wet(2),config%diameter_cm(2), &
      shape(2),saturated%horizontal_conductivity(2),saturated%wet_wall_conductance(2),0,intercept,ok)
    if(.not.ok)return
    call evaluate_signed_saturated_exchange(1d0,heads(1,2),config%height_cm(2),wet(2),config%diameter_cm(2), &
      shape(2),saturated%horizontal_conductivity(2),saturated%wet_wall_conductance(2),0,at_one,ok)
    if(.not.ok)return
    slope=intercept-at_one
    if(.not.charge(1))return
    h(2)=(conductance*drop+intercept)/(conductance+slope)
    report%left_pressure_solves=1
    if(any(h<0).or.any(.not.ieee_is_finite(h)))return
    if(.not.charge(2))return
    call request%evaluation%constitutive%evaluate(h,theta,k,cap,dk)
    if(any(theta/=config%theta_s).or.any(k/=k(1)))return
    if(conductance/=request%physical%matrix_area_fraction(1)*k(1)/request%parameters%node_distance(2))return
    if(associated(request%evaluation%source_sink))then
      if(.not.charge(2))return
      call request%evaluation%source_sink%evaluate(h,theta,src,sink)
      if(any(src/=0).or.any(sink/=0))return
    endif
    report%stage='left-source';remaining=limit-report%work_used
    if(remaining<=0)then
      ok=charge(1);return
    endif
    if(present(source_evaluation))then
      if(.not.present(grown_context))return
      call consume_arrival_source_evaluation(local_evaluation,request,accepted,config,grown_context,1,day,wet(1), &
        saturated%horizontal_conductivity(1),shape(1),x,w,prior_work,remaining,source,binding_work,enclose_past_excess,past_excess_policy)
      report%work_used=report%work_used+binding_work
    else if(present(grown_context))then
      call evaluate_grown_arrival_front_source(accepted,config,1,day,wet(1),saturated%horizontal_conductivity(1),shape(1), &
        x,w,source,remaining,grown_context,enclose_past_excess,past_excess_policy)
      report%work_used=report%work_used+source%work_used
    else
      call evaluate_arrival_front_source(accepted,config,1,day,wet(1),saturated%horizontal_conductivity(1),shape(1), &
        x,w,source,remaining)
      report%work_used=report%work_used+source%work_used
    endif
    if(.not.source%valid)then
      if(source%status==2)call budget_failure()
      return
    endif
    if(.not.charge(1))return
    call evaluate_signed_saturated_exchange(h(2),heads(1,2),config%height_cm(2),wet(2),config%diameter_cm(2), &
      shape(2),saturated%horizontal_conductivity(2),saturated%wet_wall_conductance(2),0,lower,ok)
    if(.not.ok)return
    local%left_rate=[source%rate,lower];face=conductance*(h(2)-h(1)-drop)
    local%left_rows=mass-dt*[face+source%rate,-face+lower]
    local%macro_row=sum(local%left_macro%water_domain_cp-accepted%water_domain_cp)-dt*(inflow-sum(local%left_rate))
    local%inventory=sum(mass)+sum(local%left_macro%water_domain_cp-accepted%water_domain_cp)-dt*inflow
    report%stage='left-mass-gate'
    if(maxval(abs(local%left_rows))>2d-15.or.abs(local%macro_row)>2d-15.or.abs(local%inventory)>2d-14)return
    report%left_source_error_cm=dt*source%rate_error
    if(maxval(abs(local%left_rows))+report%left_source_error_cm>2d-15.or. &
       abs(local%macro_row)+report%left_source_error_cm>2d-15)return
    local%left_matrix=request%base_state;local%left_matrix%pressure_head=h;local%left_matrix%water_content=theta
    nf=size(accepted%material_history%frames)
    allocate(frames(nf+2));frames(:nf)=accepted%material_history%frames
    do node=1,2
      if(.not.charge(1))return
      associate(f=>frames(nf+node))
        f%node=node;f%frame_id=nf+node;f%activation_epoch=accepted%material_history%activation_epoch(node)
        f%begin_day=accepted%material_history%accepted_day;f%end_day=day
        f%theta_begin=request%base_state%water_content(node);f%theta_end=theta(node)
        f%capacity_begin_cm=accepted%volume_domain_cp(:,node);f%capacity_end_cm=accepted%volume_domain_cp(:,node)
        f%wet_lower_begin_cm=[0d0];f%wet_lower_end_cm=[0d0]
        f%wet_upper_begin_cm=[oldwet(node)];f%wet_upper_end_cm=[wet(node)]
      end associate
    enddo
    call move_alloc(frames,local%left_macro%material_history%frames)
    local%left_macro%material_history%accepted_day=day
    local%left_macro%material_history%revision=accepted%material_history%revision+1
    report%stage='raw-left-reference';remaining=limit-report%work_used
    if(remaining<=0)then
      ok=charge(1);return
    endif
    call evaluate_history_reference(local%left_macro%material_history,config,1,day,2d-15,reference,remaining)
    report%work_used=report%work_used+reference%work_used
    if(.not.reference%valid)then
      if(reference%status==2)call budget_failure()
      return
    endif
    reference_error=128*epsilon(1d0)*abs(reference%reference)
    if(abs(reference%reference-source%reference)>reference_error)return
    local%left_macro%material_history%common_reference(1)=reference%reference
    report%stage='closure';remaining=limit-report%work_used
    if(remaining<=0)then
      ok=charge(1);return
    endif
    call close_macropore_absorption_epochs(local%left_macro,config,h,theta,[.true.,.false.],local%right_macro,closed,remaining)
    report%work_used=report%work_used+closed%work_used
    if(.not.closed%valid)then
      if(closed%status==2)call budget_failure()
      return
    endif
    ! Derive the affine wall tuples from the actual signed native operator.
    ! The selected homogeneous-K native stencil is exact for every mean of
    ! equal conductivity. A single2x2 solve is charged BEFORE it is performed.
    ! No auxiliary physical clock, frame or manufactured HeadCalc result.
    report%stage='right-native-coefficients';remaining=report%work_used
    do node=1,2
      if(.not.charge(1))return
      call evaluate_signed_saturated_exchange(0d0,heads(1,node),config%height_cm(node),wet(node), &
        config%diameter_cm(node),shape(node),saturated%horizontal_conductivity(node), &
        saturated%wet_wall_conductance(node),0,a(node),ok)
      if(.not.ok)return
      if(.not.charge(1))return
      call evaluate_signed_saturated_exchange(1d0,heads(1,node),config%height_cm(node),wet(node), &
        config%diameter_cm(node),shape(node),saturated%horizontal_conductivity(node), &
        saturated%wet_wall_conductance(node),0,at_one,ok)
      if(.not.ok)return
      b(node)=a(node)-at_one
    enddo
    if(any(b<=0).or.any(.not.ieee_is_finite(b)))return
    diag=conductance+b;rhs=[a(1)-conductance*drop,a(2)+conductance*drop]
    det=diag(1)*diag(2)-conductance**2
    if(.not.ieee_is_finite(det).or.det<=0)return
    report%stage='right-linear-solve'
    if(.not.charge(1))return
    right_h=[(rhs(1)*diag(2)+conductance*rhs(2))/det,(diag(1)*rhs(2)+conductance*rhs(1))/det]
    report%right_diagnostics%linear_solves=1
    if(any(.not.ieee_is_finite(right_h)).or.any(right_h<0))return
    report%stage='right-fresh-callbacks'
    if(.not.charge(2))return
    call request%evaluation%constitutive%evaluate(right_h,theta,k,cap,dk)
    if(any(theta/=config%theta_s).or.any(k/=base_k))return
    if(.not.charge(2))return
    call request%evaluation%constitutive%evaluate_water_content_increment(right_h,h,theta,config%theta_s,inc)
    if(any(inc/=0))return
    if(associated(request%evaluation%source_sink))then
      if(.not.charge(2))return
      call request%evaluation%source_sink%evaluate(right_h,theta,src,sink)
      if(any(src/=0).or.any(sink/=0))return
    endif
    do node=1,2
      if(.not.charge(1))return
      call evaluate_signed_saturated_exchange(right_h(node),heads(1,node),config%height_cm(node),wet(node), &
        config%diameter_cm(node),shape(node),saturated%horizontal_conductivity(node), &
        saturated%wet_wall_conductance(node),0,right_flux(node),ok)
      if(.not.ok)return
    enddo
    face=conductance*(right_h(2)-right_h(1)-drop)
    local%right_rows=[face+right_flux(1),-face+right_flux(2)]
    if(any(.not.ieee_is_finite(local%right_rows)).or.maxval(abs(local%right_rows))>2d-15)return
    report%right_work=report%work_used-remaining
    local%right_matrix=local%left_matrix;local%right_matrix%pressure_head=right_h
    if(local%right_macro%material_history%accepted_day/=day.or.any(local%right_macro%material_history%activation_epoch/=0))return
    local%origin_macro=accepted;local%origin_matrix=request%base_state
    local%origin_parameter_id=request%parameters%parameter_set_id
    local%valid=.true.;prepared=local;report%valid=.true.;report%status=1;report%stage='prepared-not-published'
  contains
    logical function charge(amount) result(alive)
      integer,intent(in)::amount
      alive=amount<=limit-report%work_used
      if(alive)then
        report%work_used=report%work_used+amount
      else
        report%work_used=limit+1;call budget_failure()
      endif
    end function
    subroutine budget_failure()
      report%status=2;report%stage='work-limit'
    end subroutine
  end subroutine
end module
