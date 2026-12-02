module science03_saturated_fixture
  use,intrinsic::iso_fortran_env,only:real64
  use mod_soil_water_solver_contract,only:constitutive_hydraulics_provider_t
  implicit none
  type,extends(constitutive_hydraulics_provider_t)::linear_hydraulics_t
  contains
    procedure::evaluate=>hydraulics
  end type
contains
  subroutine hydraulics(self,pressure_head,water_content,conductivity,capacity,dconductivity_dhead)
    class(linear_hydraulics_t),intent(in)::self
    real(real64),intent(in)::pressure_head(:)
    real(real64),intent(out)::water_content(:),conductivity(:),capacity(:),dconductivity_dhead(:)
    water_content=.405d0
    conductivity=1;capacity=0;dconductivity_dhead=0
  end subroutine
end module

program saturated_material_probe
  use,intrinsic::iso_fortran_env,only:int64,real64
  use science03_saturated_fixture
  use mod_soil_water_solver_contract
  use mod_reference_richards_legacy_binding,only:reference_richards_legacy_solver_t,reference_richards_legacy_workspace_t
  use mod_reference_richards_state_binding,only:FSI_TOP_MODE_EXPLICIT_FLUX
  use mod_fixed_flux_top_boundary_provider,only:fixed_flux_top_boundary_provider_t
  use mod_b110_source_sink_provider,only:b110_source_sink_provider_t,bind_b110_source_sink_provider
  use mod_macropore_continuation_state
  use mod_ppa_wu05a5_multi_domain_process,only:macropore_geometry_result_t
  use mod_macropore_history_reference
  use mod_macropore_signed_saturated_exchange
  use mod_macropore_absorption_epoch
  use mod_macropore_material_codec
  use mod_macropore_pooled_material_provider
  use mod_macropore_standard_storage,only:macropore_standard_storage_view_t,derive_actual_macropore_contact_view
  implicit none
  integer,parameter::n=2
  type(soil_water_parameter_set_t),target::parameters
  type(linear_hydraulics_t),target::hyd
  type(fixed_flux_top_boundary_provider_t),target::top
  type(b110_source_sink_provider_t),target::base_source
  type(reference_richards_legacy_solver_t)::solver
  type(reference_richards_legacy_workspace_t)::workspace,fresh
  type(soil_water_solve_request_t)::request,before,small,big
  type(macropore_continuation_state_t)::accepted,snapshot
  type(macropore_geometry_result_t)::geometry
  type(macropore_history_reference_config_t)::config
  type(macropore_history_reference_result_t)::reference
  type(signed_saturated_config_t)::sat
  type(absorption_epoch_report_t)::closed
  type(macropore_continuation_state_t)::active,decoded
  integer(int64),allocatable::words(:)
  integer::mode
  real(real64)::oldhead(n)
  type(pooled_material_step_t)::direct,rejected,retry,large,continued
  type(macropore_standard_storage_view_t)::view
  real(real64),allocatable::heads(:,:)
  real(real64),allocatable::xn(:),wn(:)
  real(real64)::k(n),capacity(n),dk(n),dm,dw
  real(real64),target::qdra(1,n),qssdi(n),qrot(n)
  integer::i,node,nq,cap,view_work
  logical::ok
  character(2048)::path,folder,file
  call get_command_argument(1,path);call get_command_argument(2,folder)
  open(10,file=trim(path),status='old',action='read');read(10,*)nq
  allocate(config%source_nodes(nq),config%source_weights(nq))
  do i=1,nq
    read(10,*)config%source_nodes(i),config%source_weights(i)
  enddo
  read(10,*)i;allocate(xn(i),wn(i))
  do node=1,i
    read(10,*)xn(node),wn(node)
  enddo
  read(10,*)mode,oldhead
  close(10)
  parameters%active_nodes=n;parameters%parameter_set_id=5050303_int64+mode
  parameters%z=[-.5d0,-1.5d0];parameters%dz=[1d0,1d0];parameters%node_distance=[.5d0,1d0]
  request%parameters=>parameters;request%base_state%active_nodes=n
  request%base_state%pressure_head=oldhead;allocate(request%base_state%water_content(n))
  call hyd%evaluate(request%base_state%pressure_head,request%base_state%water_content,k,capacity,dk)
  request%base_state%groundwater_level=-200
  request%boundary%top_mode=FSI_TOP_MODE_EXPLICIT_FLUX;request%boundary%bottom_mode=2
  request%physical%matrix_area_fraction=[.95d0,.95d0]
  request%numerical%max_iterations=64;request%numerical%max_backtracking=24
  request%numerical%conductivity_implicit_mode=0;request%numerical%conductivity_mean_method=1
  request%numerical%min_step_duration=1d-12
  request%numerical%compartment_balance_tolerance=1d-10;request%numerical%total_balance_tolerance=1d-10
  request%numerical%head_abs_tolerance=1d-10;request%numerical%head_rel_tolerance=1d-10
  request%numerical%ponding_tolerance=1d-12
  request%evaluation%constitutive=>hyd;request%evaluation%top_boundary=>top
  qdra=0;qssdi=0;qrot=0;call bind_b110_source_sink_provider(base_source,qdra,qssdi,qrot)
  request%evaluation%source_sink=>base_source;request%step_duration=2d0**(-12);before=request
  call accepted%initialize(1,n,ok)
  if(.not.ok)error stop 'pooled accepted allocation'
  accepted%volume_domain_cp=reshape([.05d0,.05d0],[1,n]);accepted%water_domain_cp=reshape([.04d0,.05d0],[1,n])
  accepted%icp_bottom_domain=n;accepted%dynamic_volume_cp=0
  allocate(accepted%material_history)
  associate(h=>accepted%material_history)
    h%num_domains=1;h%num_nodes=n;h%physics_identity=1001;h%source_rule_identity=1002+nq
    h%lineage_id=1004;h%revision=1;h%accepted_day=1
    h%activation_epoch=[1_int64,1_int64];h%activation_begin_day=[0d0,0d0]
    h%matrix_reference_volume_cm=[.95d0,.95d0];h%common_reference=[0d0,0d0]
    allocate(h%frames(n),h%patches(0),h%closed_epochs(0))
    do node=1,n
      associate(f=>h%frames(node))
        f%node=node;f%frame_id=node;f%activation_epoch=1;f%begin_day=0;f%end_day=1
        f%theta_begin=.404d0;f%theta_end=.405d0
        f%capacity_begin_cm=[.05d0];f%capacity_end_cm=[.05d0]
        f%wet_lower_begin_cm=[0d0];f%wet_lower_end_cm=[0d0]
        f%wet_upper_begin_cm=[accepted%water_domain_cp(1,node)/.05d0]
        f%wet_upper_end_cm=f%wet_upper_begin_cm
      end associate
    enddo
    config%physics_identity=h%physics_identity;config%source_rule_identity=h%source_rule_identity
    config%height_cm=[1d0,1d0];config%diameter_cm=[10d0,10d0]
    config%theta_s=[.405d0,.405d0];config%theta_r=[.055d0,.055d0]
    config%sorptivity_max=[2.129973435840454d0,2.129973435840454d0]
    config%sorptivity_alpha=[.7873493975544719d0,.7873493975544719d0]
    config%nominal_wall_fraction=reshape([1d0,1d0],[1,n])
    do node=1,n
      call evaluate_history_reference(h,config,node,1d0,2d-15,reference)
      if(.not.reference%valid)error stop 'initial declared history reference'
      h%common_reference(node)=reference%reference
    enddo
  end associate
  if(.not.accepted%ready())error stop 'declared active material owner'
  active=accepted
  call close_macropore_absorption_epochs(active,config,oldhead,request%base_state%water_content, &
    [.true.,.true.],accepted,closed)
  if(.not.closed%valid)error stop "SAT fixture closure"
  snapshot=accepted
  sat%swsep=mode;sat%horizontal_conductivity=[1d0,1d0];sat%wet_wall_conductance=[.12d0,.12d0]
  geometry%valid=.true.;geometry%num_domains=1;geometry%num_nodes=n;geometry%top_node=1
  geometry%volume_domain_cp=accepted%volume_domain_cp;geometry%total_volume_cp=[.05d0,.05d0]
  geometry%dynamic_volume_cp=[0d0,0d0];geometry%bottom_domain=[n]
  call advance(request,workspace,direct)
  if(.not.direct%valid)then
    write(*,*)'SAT_REFUSED',direct%status,direct%work_used,direct%rate_calls,direct%jacobian_calls, &
      direct%source_evaluations,direct%matrix%status,direct%failure_stage, &
      direct%matrix_residual_cm,direct%macro_residual_cm,direct%maximum_compartment_residual_cm
    error stop 'real native saturated proposal'
  endif
  if(any(direct%matrix%candidate_state%pressure_head<0))error stop 'outside SAT root'
  if(all(direct%matrix%candidate_state%pressure_head==oldhead))error stop 'end root was not solved'
  if(any(direct%macro%material_history%activation_epoch/=0))error stop 'phantom active absorption'
  if(any(direct%macro%material_history%common_reference/=0))error stop 'phantom reference'
  if(any(direct%macro%material_history%closed_epochs%reference/=snapshot%material_history%closed_epochs%reference)) &
    error stop 'closed T changed'
  if(any(direct%macro%material_history%closed_epochs%source_rule_identity/= &
    snapshot%material_history%closed_epochs%source_rule_identity))error stop 'closed rule changed'
  if(.not.accepted%same_values(snapshot))error stop 'SAT accepted owner changed'
  write(*,'(A,5I8,6ES27.17)')'SATURATED_NATIVE_PASS ',mode,direct%work_used,direct%rate_calls,direct%jacobian_calls, &
    direct%source_evaluations,direct%matrix%candidate_state%pressure_head,direct%macro%water_domain_cp, &
    direct%exchange_rate_node
  write(*,'(A,4ES27.17)')'SATURATED_BALANCES ',direct%matrix_residual_cm,direct%macro_residual_cm, &
    direct%inventory_residual_cm,direct%maximum_compartment_residual_cm
  cap=direct%work_used-1
  call advance(request,workspace,rejected,cap)
  if(rejected%valid.or.rejected%work_used/=cap+1.or.rejected%macro%ready())error stop 'SAT late work refusal'
  if(rejected%matrix%status/=SW_SOLVE_RETRY_ADVISED)error stop 'SAT typed refusal'
  small=request;small%step_duration=request%step_duration/2
  call advance(small,workspace,retry);call advance(small,fresh,rejected)
  if(.not.retry%valid.or..not.rejected%valid)error stop 'SAT direct smaller retry'
  if(.not.retry%macro%same_values(rejected%macro))error stop 'SAT retry macro mismatch'
  if(any(transfer(retry%matrix%candidate_state%pressure_head,[0_int64],n)/= &
    transfer(rejected%matrix%candidate_state%pressure_head,[0_int64],n)))error stop 'SAT retry heads mismatch'
  ! Capacity rejection is a real attempted proposal, not an injected solver failure.
  big=request;big%step_duration=.1d0
  call advance(big,workspace,large)
  if(large%valid.or.large%macro%ready())error stop 'SAT physical capacity refusal missing'
  call advance(request,workspace,rejected)
  if(.not.rejected%valid.or..not.rejected%macro%same_values(direct%macro))error stop 'SAT capacity rollback'
  if(.not.accepted%same_values(snapshot))error stop 'SAT owner changed after rejection'
  sat%wet_wall_conductance=0
  call advance(request,workspace,rejected)
  if(rejected%valid.or.rejected%macro%ready().or.trim(rejected%failure_stage)/='signed-saturated-source') &
    error stop 'unset saturated coefficient not refused'
  sat%wet_wall_conductance=.12d0
  config%nominal_wall_fraction=.5d0
  call advance(request,workspace,rejected)
  if(rejected%valid.or.rejected%macro%ready())error stop 'undefined population mapping accepted'
  config%nominal_wall_fraction=1
  if(mode==1)then
    sat%horizontal_conductivity(2)=2
    call advance(request,workspace,rejected)
    if(rejected%valid.or.rejected%macro%ready().or.rejected%source_evaluations/=0) &
      error stop 'unqualified heterogeneous Ernst zone accepted'
    sat%horizontal_conductivity=1
    config%diameter_cm(2)=11
    call advance(request,workspace,rejected)
    if(rejected%valid.or.rejected%macro%ready().or.rejected%source_evaluations/=0) &
      error stop 'unqualified varying-diameter Ernst zone accepted'
    config%diameter_cm=10
  endif
  small=request;small%base_state%pressure_head(1)=-.1d0
  call advance(small,workspace,rejected)
  if(rejected%valid.or.rejected%macro%ready())error stop 'invalid SAT starting branch accepted'
  call evaluate_signed_saturated_exchange(0d0,1d0,1d0,1d0,10d0,1.5d0,1d0,.12d0,mode,dm,ok)
  if(.not.ok.or.abs(dm-.06d0)>epsilon(1d0))error stop 'full wet signed Darcy limit'
  call evaluate_signed_saturated_exchange(1d0,0d0,1d0,0d0,10d0,1.5d0,1d0,.12d0,mode,dm,ok)
  if(.not.ok.or.dm>=0)error stop 'dry matrix exfiltration sign'
  call evaluate_signed_saturated_exchange(0d0,0d0,1d0,0d0,10d0,1.5d0,1d0,.12d0,mode,dm,ok)
  if(.not.ok.or.dm/=0)error stop 'zero pressure dry limit'
  if(.not.accepted%same_values(snapshot))error stop 'SAT controls changed owner'
  call advance(request,workspace,rejected)
  if(.not.rejected%valid.or..not.rejected%macro%same_values(direct%macro))error stop 'configuration refusal rollback'
  ! Exact serialized material restoration before the next same native solve.
  call encode_macropore_material_words(direct%macro,words,ok)
  if(.not.ok)error stop 'SAT encode'
  decoded=direct%macro
  call decode_macropore_material_words(words,decoded,ok)
  if(.not.ok.or..not.decoded%same_values(direct%macro))error stop 'SAT decode'
  accepted=direct%macro;request%base_state=direct%matrix%candidate_state
  call advance(request,workspace,continued)
  accepted=decoded
  call advance(request,fresh,rejected)
  if(.not.continued%valid.or..not.rejected%valid)error stop 'SAT own follow-up'
  if(.not.continued%macro%same_values(rejected%macro))error stop 'SAT decoded follow-up macro'
  if(any(transfer(continued%matrix%candidate_state%pressure_head,[0_int64],n)/= &
    transfer(rejected%matrix%candidate_state%pressure_head,[0_int64],n)))error stop 'SAT decoded follow-up heads'
  write(*,'(A,5I8,6ES27.17)')'SATURATED_FOLLOW_PASS ',mode,continued%work_used,continued%rate_calls,continued%jacobian_calls, &
    continued%source_evaluations,continued%matrix%candidate_state%pressure_head,continued%macro%water_domain_cp, &
    continued%exchange_rate_node
  write(*,'(A,3I8,1X,A)')'SATURATED_CONTROLS ',cap,large%status,large%work_used,trim(large%failure_stage)
contains
  subroutine advance(r,ws,out,limit)
    type(soil_water_solve_request_t),intent(in)::r
    type(reference_richards_legacy_workspace_t),intent(inout)::ws
    type(pooled_material_step_t),intent(out)::out
    integer,intent(in),optional::limit
    call execute_pooled_material_step(solver,ws,r,accepted,geometry,config,1d0,[1.5d0,1.5d0],[.33d0,.33d0], &
      xn,wn,out,limit,sat)
  end subroutine
end program
