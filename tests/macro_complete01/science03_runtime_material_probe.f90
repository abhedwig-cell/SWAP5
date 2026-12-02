module science03_runtime_material_fixture
  use,intrinsic::iso_fortran_env,only:real64
  use mod_soil_water_solver_contract
  use mod_reference_richards_legacy_binding,only:reference_richards_legacy_solver_t
  implicit none
  type,extends(constitutive_hydraulics_provider_t)::linear_hydraulics_t
    real(real64)::elastic_storage=0
  contains
    procedure::evaluate=>hydraulics
    procedure::evaluate_water_content_increment=>storage_increment
  end type
  type,extends(soil_water_solver_t)::missing_compartment_solver_t
  contains
    procedure::solve=>solve_without_compartment
  end type
contains
  subroutine storage_increment(self,pressure_head,previous_pressure_head,water_content,previous_water_content,increment)
    class(linear_hydraulics_t),intent(in)::self
    real(real64),intent(in)::pressure_head(:),previous_pressure_head(:),water_content(:),previous_water_content(:)
    real(real64),intent(out)::increment(:)
    increment=water_content-previous_water_content+self%elastic_storage*(pressure_head-previous_pressure_head)
  end subroutine
  subroutine solve_without_compartment(self,request,workspace,result)
    class(missing_compartment_solver_t),intent(inout)::self
    type(soil_water_solve_request_t),intent(in)::request
    class(soil_water_solver_workspace_base_t),intent(inout)::workspace
    type(soil_water_solve_result_t),intent(out)::result
    type(reference_richards_legacy_solver_t)::native
    call native%solve(request,workspace,result)
    if(allocated(result%integrated_compartment_residual_cm))deallocate(result%integrated_compartment_residual_cm)
  end subroutine
  subroutine hydraulics(self,pressure_head,water_content,conductivity,capacity,dconductivity_dhead)
    class(linear_hydraulics_t),intent(in)::self
    real(real64),intent(in)::pressure_head(:)
    real(real64),intent(out)::water_content(:),conductivity(:),capacity(:),dconductivity_dhead(:)
    water_content=.404d0+.001d0*(pressure_head+100d0)
    conductivity=1;capacity=.001d0+self%elastic_storage;dconductivity_dhead=0
  end subroutine
end module

program runtime_material_probe
  use,intrinsic::iso_fortran_env,only:int64,real64
  use science03_runtime_material_fixture
  use mod_soil_water_solver_contract
  use mod_reference_richards_legacy_binding,only:reference_richards_legacy_solver_t,reference_richards_legacy_workspace_t
  use mod_reference_richards_state_binding,only:FSI_TOP_MODE_EXPLICIT_FLUX
  use mod_fixed_flux_top_boundary_provider,only:fixed_flux_top_boundary_provider_t
  use mod_b110_source_sink_provider,only:b110_source_sink_provider_t,bind_b110_source_sink_provider
  use mod_macropore_continuation_state
  use mod_ppa_wu05a5_multi_domain_process,only:macropore_geometry_result_t,macropore_geometry_config_t
  use mod_macropore_history_reference
  use mod_macropore_single_column_runtime
  use mod_fmr_macropore_top_input,only:fmr_macropore_top_input_forcing_t
  use mod_ppa_wu05a6_rate_bundle,only:macropore_rate_bundle_request_t
  use mod_ppa_wu05a6_sorptivity_history,only:sorptivity_history_update_request_t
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
  type(pooled_material_step_t)::direct,rejected,retry,large,continued,medium,standalone,saved,unavailable,elastic
  type(missing_compartment_solver_t)::hiding_solver
  type(macropore_standard_storage_view_t)::view
  real(real64),allocatable::heads(:,:)
  real(real64),allocatable::xn(:),wn(:)
  real(real64)::k(n),capacity(n),dk(n),dm,dw,elastic_inventory
  real(real64),target::qdra(1,n),qssdi(n),qrot(n)
  integer::i,node,nq,cap,view_work
  integer::last_zero_calls=0
  type(macropore_single_column_runtime_t)::runtime
  type(macropore_runtime_result_t)::runtime_result,runtime_small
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
  close(10)
  parameters%active_nodes=n;parameters%parameter_set_id=5050303_int64
  parameters%z=[-.5d0,-1.5d0];parameters%dz=[1d0,1d0];parameters%node_distance=[.5d0,1d0]
  request%parameters=>parameters;request%base_state%active_nodes=n
  request%base_state%pressure_head=[-100d0,-100d0];allocate(request%base_state%water_content(n))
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
  request%evaluation%source_sink=>base_source;request%step_duration=1d-6;before=request
  call accepted%initialize(1,n,ok)
  if(.not.ok)error stop 'pooled accepted allocation'
  accepted%volume_domain_cp=reshape([.05d0,.05d0],[1,n]);accepted%water_domain_cp=reshape([.02d0,.05d0],[1,n])
  accepted%icp_bottom_domain=n;accepted%dynamic_volume_cp=0
  accepted%sorptivity=reshape([.002d0,.003d0],[1,n])
  accepted%theta_sorption_ref=reshape([.015d0,.017d0],[1,n])
  accepted%absorption_time=reshape([12.3d0,14.7d0],[1,n])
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
        f%theta_begin=.404d0;f%theta_end=.404d0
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
    config%nominal_wall_fraction=reshape([.05d0,.05d0],[1,n])
    do node=1,n
      call evaluate_history_reference(h,config,node,1d0,2d-15,reference)
      if(.not.reference%valid)error stop 'initial declared history reference'
      h%common_reference(node)=reference%reference
    enddo
  end associate
  if(.not.accepted%ready())error stop 'declared active material owner'
  snapshot=accepted
  geometry%valid=.true.;geometry%num_domains=1;geometry%num_nodes=n;geometry%top_node=1
  geometry%volume_domain_cp=accepted%volume_domain_cp;geometry%total_volume_cp=[.05d0,.05d0]
  geometry%dynamic_volume_cp=[0d0,0d0];geometry%bottom_domain=[n]
  call advance(request,workspace,direct)
  if(.not.direct%valid)then
    write(*,*)'POOLED_REFUSED',direct%status,direct%work_used,direct%rate_calls,direct%jacobian_calls, &
      direct%source_evaluations,direct%matrix%status,direct%matrix%diagnostics%route, &
      direct%matrix_residual_cm,direct%macro_residual_cm
    error stop 'real native pooled material proposal'
  endif
  call execute_pooled_material_step(solver,fresh,request,accepted,geometry,config,1d0,[1.5d0,1.5d0],[.33d0,.33d0], &
    xn,wn,standalone)
  if(.not.standalone%valid.or..not.standalone%macro%same_values(direct%macro))error stop 'runtime versus standalone macro'
  if(any(standalone%matrix%candidate_state%pressure_head/=direct%matrix%candidate_state%pressure_head)) &
    error stop 'runtime versus standalone h'
  call advance(request,fresh,unavailable,hide_diagnostics=.true.)
  if(unavailable%valid.or.unavailable%macro%ready().or. &
     unavailable%failure_stage/='actual-compartment-residual-unavailable')error stop 'missing actual residual treated as zero'
  if(runtime_result%status/=MACRO_RUNTIME_RETRY.or..not.runtime_result%retry_advised)error stop 'missing residual did not retry'
  hyd%elastic_storage=.0002d0;parameters%parameter_set_id=5050304_int64
  call advance(request,fresh,elastic)
  if(.not.elastic%valid)error stop 'native constitutive storage increment control'
  elastic_inventory=sum(.95d0*(elastic%matrix%candidate_state%water_content-before%base_state%water_content+ &
    .0002d0*(elastic%matrix%candidate_state%pressure_head-before%base_state%pressure_head)))+ &
    sum(elastic%macro%water_domain_cp-snapshot%water_domain_cp)-request%step_duration
  if(abs(elastic_inventory)>2d-14)error stop 'independent elastic inventory'
  hyd%elastic_storage=0;parameters%parameter_set_id=5050303_int64
  dm=sum(.95d0*(direct%matrix%candidate_state%water_content-before%base_state%water_content))
  dw=sum(direct%macro%water_domain_cp-snapshot%water_domain_cp)
  if(abs(dm+dw-request%step_duration)>2d-14)error stop 'independent full column inventory'
  if(.not.accepted%same_values(snapshot))error stop 'accepted owner changed during native solve'
  call derive_actual_macropore_contact_view(direct%macro,1,parameters%z,parameters%dz,view,heads,ok,view_work)
  if(.not.ok)error stop 'final actual contact export'
  do node=1,n
    write(file,'(A,I0,A)')trim(folder)//'/node',node,'.txt'
    call write_node(trim(file),node)
  enddo
  cap=direct%work_used-1
  call advance(request,workspace,rejected,cap)
  if(rejected%valid.or.rejected%work_used/=cap+1.or.rejected%macro%ready())error stop 'actual aggregate budget refusal'
  if(runtime_result%status/=MACRO_RUNTIME_RETRY.or..not.runtime_result%retry_advised) &
    error stop 'budget refusal not propagated through runtime owner'
  small=request;small%step_duration=request%step_duration/2
  call advance(small,workspace,retry);runtime_small=runtime_result
  call advance(small,fresh,rejected)
  if(.not.retry%valid.or..not.rejected%valid)error stop 'smaller own material retry'
  if(.not.retry%macro%same_values(rejected%macro))error stop 'native smaller retry macro differs'
  if(any(runtime_small%vertical_flux%vertical_face_rate/=runtime_result%vertical_flux%vertical_face_rate).or. &
    any(runtime_small%exchange_rate_domain_cp/=runtime_result%exchange_rate_domain_cp))error stop 'runtime retry trace differs'
  if(runtime_small%accepted_top_input_cm/=runtime_result%accepted_top_input_cm)error stop 'runtime retry input receipt differs'
  if(any(transfer(retry%matrix%candidate_state%pressure_head,[0_int64],n)/= &
    transfer(rejected%matrix%candidate_state%pressure_head,[0_int64],n)))error stop 'native smaller retry head differs'
  big=request;big%step_duration=1d-3
  call advance(big,workspace,medium)
  if(medium%valid)then
    saved=direct;direct=medium
    call derive_actual_macropore_contact_view(direct%macro,1,parameters%z,parameters%dz,view,heads,ok,view_work)
    if(.not.ok)error stop 'larger same-context contact export'
    do node=1,n
      write(file,'(A,I0,A)')trim(folder)//'/medium-node',node,'.txt'
      call write_node(trim(file),node,big%step_duration)
    enddo
    direct=saved
  endif
  big%step_duration=1d-2
  call advance(big,workspace,large)
  if(large%valid.or.large%macro%ready().or.large%source_evaluations==0)error stop 'active unforced source-branch refusal absent'
  call advance(request,workspace,rejected)
  if(.not.rejected%valid.or..not.rejected%macro%same_values(direct%macro))error stop 'source-branch refusal retry macro differs'
  if(any(transfer(rejected%matrix%candidate_state%pressure_head,[0_int64],n)/= &
    transfer(direct%matrix%candidate_state%pressure_head,[0_int64],n)))error stop 'source-branch refusal retry head differs'
  if(.not.accepted%same_values(snapshot))error stop 'accepted owner changed after refusal/retry'
  write(*,'(A,4I8,5ES27.17)')'POOLED_MATERIAL_PASS ',direct%work_used,direct%rate_calls,direct%jacobian_calls, &
    direct%source_evaluations,direct%matrix_residual_cm,direct%macro_residual_cm,dm+dw-request%step_duration, &
    direct%rate_error,real(large%work_used,real64)
  write(*,'(A,8ES27.17)')'POOLED_STATE ',direct%matrix%candidate_state%pressure_head, &
    direct%matrix%candidate_state%water_content,direct%macro%water_domain_cp,direct%macro%material_history%common_reference
  write(*,'(A,4I8,ES27.17)')'POOLED_CONTROLS ',cap,large%status,large%source_evaluations,large%work_used, &
    maxval(large%matrix%candidate_state%water_content)
  write(*,'(A,1X,A)')'POOLED_REFUSAL_STAGE',trim(large%failure_stage)
  ! Explicit owner commit of the qualified result, then one native follow-up.
  ! This is an in-memory owned continuation, not a production codec/restart.
  accepted=direct%macro;request%base_state=direct%matrix%candidate_state
  call advance(request,workspace,continued)
  if(.not.continued%valid)then
    write(*,*)'CONTINUATION_REFUSED',continued%status,continued%work_used,continued%failure_stage
    error stop 'committed own native follow-up'
  endif
  if(continued%macro%material_history%revision/=direct%macro%material_history%revision+1)error stop 'follow-up revision'
  if(size(continued%macro%material_history%frames)/=size(direct%macro%material_history%frames)+n)error stop 'follow-up raw frames'
  write(*,'(A,5I8,3ES27.17)')'POOLED_CONTINUATION ',continued%work_used,continued%rate_calls,continued%jacobian_calls, &
    continued%cut_fallbacks, &
    continued%source_evaluations,continued%matrix_residual_cm,continued%macro_residual_cm,continued%inventory_residual_cm
  write(*,'(A,8ES27.17)')'POOLED_CONTINUATION_STATE ',continued%matrix%candidate_state%pressure_head, &
    continued%matrix%candidate_state%water_content,continued%macro%water_domain_cp,continued%macro%material_history%common_reference
  write(*,'(A,L2,I8,1X,A,I8,5ES27.17)')'RUNTIME_MEDIUM_STEP ',medium%valid,medium%work_used, &
    trim(medium%failure_stage),last_zero_calls,medium%matrix_residual_cm,medium%macro_residual_cm, &
    medium%matrix%integrated_mass_balance_residual_cm,medium%maximum_compartment_residual_cm,medium%rate_error
  if(medium%valid)write(*,'(A,8ES27.17)')'RUNTIME_MEDIUM_STATE ',medium%matrix%candidate_state%pressure_head, &
    medium%matrix%candidate_state%water_content,medium%macro%water_domain_cp,medium%macro%material_history%common_reference
  write(*,'(A,I8,ES27.17)')'RUNTIME_ELASTIC_STORAGE ',elastic%work_used,elastic_inventory
  before%base_state=request%base_state;snapshot=accepted;direct=continued
  call derive_actual_macropore_contact_view(direct%macro,1,parameters%z,parameters%dz,view,heads,ok,view_work)
  if(.not.ok)error stop 'own final actual contact export'
  do node=1,n
    write(file,'(A,I0,A)')trim(folder)//'/follow-node',node,'.txt'
    call write_node(trim(file),node)
  enddo
contains
  subroutine write_node(filename,node,step_dt)
    character(*),intent(in)::filename
    integer,intent(in)::node
    real(real64),intent(in),optional::step_dt
    integer::i,j
    real(real64)::duration
    duration=request%step_duration
    if(present(step_dt))duration=step_dt
    open(30,file=filename,status='replace',action='write')
    associate(h=>direct%macro%material_history)
      write(30,*)1,count(h%frames%node==node),nq,1
      write(30,'(*(ES26.17,1X))')h%accepted_day,h%activation_begin_day(node),h%common_reference(node), &
        config%height_cm(node),config%diameter_cm(node),h%matrix_reference_volume_cm(node),config%theta_s(node), &
        config%theta_r(node),config%sorptivity_max(node),config%sorptivity_alpha(node),2d-15
      write(30,'(*(ES26.17,1X))')config%nominal_wall_fraction(:,node)
      do j=1,nq
        write(30,'(*(ES26.17,1X))')config%source_nodes(j),config%source_weights(j)
      enddo
      do i=node,size(h%frames),n
        associate(f=>h%frames(i))
          write(30,'(*(ES26.17,1X))')f%begin_day,f%end_day,f%theta_begin,f%theta_end
          write(30,'(*(ES26.17,1X))')f%capacity_begin_cm,f%capacity_end_cm,f%wet_upper_begin_cm,f%wet_upper_end_cm
        end associate
      enddo
      write(30,'(ES26.17)')h%accepted_day
      ! Only the hydraulic rate inputs and actual stocks are consumed by the
      ! independent flux audit. Local macro-cell balances are not inferred:
      ! this domain redistributes pooled water vertically.
      write(30,'(*(ES26.17,1X))')direct%matrix%candidate_state%pressure_head(node),heads(1,node),1d0,1.5d0,.33d0, &
        direct%macro%water_domain_cp(1,node),.95d0*direct%matrix%candidate_state%water_content(node), &
        .95d0*before%base_state%water_content(node),snapshot%water_domain_cp(1,node),0d0,0d0,duration
      write(30,*)size(xn)
      do j=1,size(xn)
        write(30,'(*(ES26.17,1X))')xn(j),wn(j)
      enddo
    end associate
    close(30)
  end subroutine
  subroutine advance(r,ws,out,limit,hide_diagnostics)
    type(soil_water_solve_request_t),intent(in)::r
    type(reference_richards_legacy_workspace_t),intent(inout)::ws
    type(pooled_material_step_t),intent(out)::out
    integer,intent(in),optional::limit
    logical,intent(in),optional::hide_diagnostics
    type(macropore_runtime_policy_t)::policy
    type(macropore_owned_material_config_t)::owned
    type(macropore_geometry_config_t)::gc
    type(macropore_rate_bundle_request_t)::rates
    type(sorptivity_history_update_request_t)::history
    type(fmr_macropore_top_input_forcing_t)::forcing
    type(macropore_continuation_state_t)::legacy
    policy%enabled=.true.;policy%owned_material_exchange_enabled=.true.;policy%emit_stage_diagnostics=.false.
    owned%reference=config;owned%flux_nodes=xn;owned%flux_weights=wn
    if(present(limit))owned%work_limit=limit
    gc%num_domains=1;gc%num_nodes=n;gc%top_node=1
    gc%static_volume_cp=[.05d0,.05d0];gc%domain_fraction=reshape([1d0,1d0],[1,n]);gc%potential_bottom_domain=[n]
    gc%dz=parameters%dz;gc%characteristic_diameter=[10d0,10d0]
    rates%unsaturated%shape_factor=1.5d0;rates%unsaturated%sorp_fac_parallel=[.33d0,.33d0]
    associate(s=>rates%unsaturated%sorptivity)
      s%num_domains=1;s%num_nodes=n;s%theta_s=config%theta_s;s%theta_r=config%theta_r
      s%sorptivity_max=config%sorptivity_max;s%sorptivity_alpha=config%sorptivity_alpha
      s%domain_fraction=config%nominal_wall_fraction
    end associate
    forcing%supplied=.true.;forcing%lateral_overland_rate_cm_per_day=1
    ! Guard checks cannot consume or publish new-law state through the old
    ! scalar path, nor silently manufacture history for a legacy state.
    policy%owned_material_exchange_enabled=.false.
    call runtime%execute(solver,ws,r,accepted,gc,rates,history,policy,runtime_result,top_input=forcing,owned_material=owned)
    if(runtime_result%status/=MACRO_RUNTIME_FAILED.or.runtime_result%macropore_candidate%ready()) &
      error stop 'new history entered legacy runtime'
    policy%owned_material_exchange_enabled=.true.
    call runtime%execute(solver,ws,r,accepted,gc,rates,history,policy,runtime_result,top_input=forcing)
    if(runtime_result%status/=MACRO_RUNTIME_FAILED)error stop 'missing material contract accepted'
    legacy=accepted;deallocate(legacy%material_history)
    call runtime%execute(solver,ws,r,legacy,gc,rates,history,policy,runtime_result,top_input=forcing,owned_material=owned)
    if(runtime_result%status/=MACRO_RUNTIME_FAILED)error stop 'legacy scalars silently converted to material history'
    if(present(hide_diagnostics))then
      call runtime%execute(hiding_solver,ws,r,accepted,gc,rates,history,policy,runtime_result,top_input=forcing,owned_material=owned)
    else
      call runtime%execute(solver,ws,r,accepted,gc,rates,history,policy,runtime_result,top_input=forcing,owned_material=owned)
    endif
    out=pooled_material_step_t();out%valid=runtime_result%status==MACRO_RUNTIME_CONVERGED
    out%work_used=runtime_result%material_work_used;out%rate_calls=runtime_result%material_rate_calls
    out%jacobian_calls=runtime_result%material_jacobian_calls;out%source_evaluations=runtime_result%material_source_evaluations
    out%cut_fallbacks=runtime_result%material_cut_fallbacks;out%zero_new_material_calls=runtime_result%material_zero_new_calls
    out%failure_stage=runtime_result%material_failure_stage;out%status=merge(1,3,out%valid)
    out%mass_gate_evaluated=runtime_result%material_mass_gate_evaluated
    out%maximum_compartment_residual_cm=runtime_result%material_maximum_compartment_residual_cm
    out%matrix=runtime_result%matrix_result;out%macro=runtime_result%macropore_candidate
    out%matrix_residual_cm=runtime_result%internal_exchange_residual_cm
    out%inventory_residual_cm=runtime_result%material_inventory_residual_cm
    out%macro_residual_cm=runtime_result%macro_balance_residual_cm;out%rate_error=runtime_result%material_rate_error_cm_per_day
    if(out%valid)then
      if(.not.runtime_result%owned_material_exchange_used.or..not.runtime_result%vertical_flux%valid) &
        error stop 'runtime owner route or vertical trace absent'
      if(abs(runtime_result%accepted_top_input_cm-r%step_duration)>2d-15)error stop 'runtime external input receipt'
      if(any(runtime_result%external_outflow_rate_domain_cp/=0))error stop 'runtime unexpected external macro sink'
      if(any(runtime_result%exchange_rate_node/=runtime_result%exchange_rate_domain_cp(1,:))) &
        error stop 'runtime source trace detached'
      if(abs(runtime_result%vertical_flux%vertical_face_rate(1,n+1))*r%step_duration>2d-15) &
        error stop 'runtime unaccounted pooled bottom flux'
      if(out%zero_new_material_calls<1)error stop 'zero new material branch not exercised'
      if(any(out%macro%sorptivity/=accepted%sorptivity).or.any(out%macro%theta_sorption_ref/=accepted%theta_sorption_ref).or. &
        any(out%macro%absorption_time/=accepted%absorption_time))error stop 'legacy scalar diagnostics mutated'
      last_zero_calls=out%zero_new_material_calls
    endif
  end subroutine
end program
