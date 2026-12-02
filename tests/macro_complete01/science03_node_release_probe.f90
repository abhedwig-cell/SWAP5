program node_release_probe
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_b110_default_mvg_provider,only:b110_default_mvg_parameters_t,b110_default_mvg_provider_t, &
    initialize_b110_default_mvg_parameters,bind_b110_default_mvg_provider
  use mod_soil_water_solver_contract
  use mod_reference_richards_legacy_binding,only:reference_richards_legacy_solver_t,reference_richards_legacy_workspace_t
  use mod_reference_richards_state_binding,only:FSI_TOP_MODE_EXPLICIT_FLUX
  use mod_fixed_flux_top_boundary_provider,only:fixed_flux_top_boundary_provider_t
  use mod_b110_source_sink_provider,only:b110_source_sink_provider_t,bind_b110_source_sink_provider
  use mod_macropore_continuation_state
  use mod_ppa_wu05a5_multi_domain_process,only:macropore_geometry_result_t
  use mod_macropore_history_reference
  use mod_macropore_material_candidate
  use mod_macropore_growing_history_exchange
  use mod_macropore_signed_saturated_exchange
  use mod_macropore_absorption_epoch
  use mod_macropore_history_prefix_cache,only:build_history_prefix_age_cache
  use mod_macropore_material_age_cache,only:material_age_cache_t,material_age_cache_build_t
  use mod_macropore_material_codec
  use mod_macropore_pooled_material_provider
  use mod_macropore_standard_storage,only:macropore_standard_storage_view_t,derive_actual_macropore_contact_view
  implicit none
  integer,parameter::n=2
  type(soil_water_parameter_set_t),target::parameters
  type(b110_default_mvg_provider_t),target::hyd
  type(b110_default_mvg_parameters_t),target::hydpar
  real(real64)::coeff(42)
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
  type(material_candidate_report_t)::candidate_report
  type(pooled_material_provider_t),target::ordinary_provider
  type(pooled_material_workspace_t),target::ordinary_work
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
  open(10,file=trim(path),status='old',action='read');read(10,*)coeff
  read(10,*)nq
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
  call initialize_b110_default_mvg_parameters(hydpar,spread(coeff,2,n))
  call bind_b110_default_mvg_provider(hyd,hydpar,2d0**(-20))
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
  request%evaluation%source_sink=>base_source;request%step_duration=2d0**(-20);before=request
  call accepted%initialize(1,n,ok)
  if(.not.ok)error stop 'pooled accepted allocation'
  accepted%volume_domain_cp=reshape([.05d0,.05d0],[1,n]);accepted%water_domain_cp=reshape([.04d0,.05d0],[1,n])
  if(mode==2)accepted%water_domain_cp=reshape([0d0,.04d0],[1,n])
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
        f%theta_begin=request%base_state%water_content(node);f%theta_end=f%theta_begin
        if(node>0)f%theta_begin=.404d0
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
  sat%swsep=0;sat%horizontal_conductivity=[1d0,1d0];sat%wet_wall_conductance=[.12d0,.12d0]
  geometry%valid=.true.;geometry%num_domains=1;geometry%num_nodes=n;geometry%top_node=1
  geometry%volume_domain_cp=accepted%volume_domain_cp;geometry%total_volume_cp=[.05d0,.05d0]
  geometry%dynamic_volume_cp=[0d0,0d0];geometry%bottom_domain=[n]

  request%boundary%top_flux=.0384d0+1d-4;request%boundary%bottom_flux=-.036d0
  if(mode==2)then
    request%boundary%top_flux=0;request%boundary%bottom_flux=.0336d0
  endif
  before=request
  call ordinary_provider%configure(accepted,geometry,config,request,1d0,[1.5d0,1.5d0],[.33d0,.33d0], &
    xn,wn,ordinary_work,ok,saturated=sat)
  if(.not.ok)error stop 'ordinary SAT setup'
  big=request;big%physical%macropore_active=.true.;big%evaluation%macropore=>ordinary_provider
  call solver%solve(big,workspace,large%matrix)
  if(.not.ordinary_work%failed.or.trim(ordinary_work%failure_stage)/='saturated-phase-boundary') &
    error stop 'ordinary real SAT boundary refusal missing'
  write(*,*)'NODE_RELEASE_ORDINARY_REFUSAL ',ordinary_work%work_used,ordinary_work%failure_stage
  if(.not.accepted%same_values(snapshot))error stop 'ordinary refusal changed owner'
  call advance(request,workspace,direct)
  if(.not.direct%release_activated)error stop 'selected upper release not reported' 
  write(*,*)'NODE_RELEASE_STATUS ',direct%valid,direct%work_used,direct%failure_stage
  if(.not.direct%valid)error stop 'native mixed first step'
  if(.not.accepted%same_values(snapshot))error stop 'mixed mutated parent'
  call check_phase(direct)
  call export_stage(1,direct)
  call open_macropore_absorption_epochs(accepted,config,request%base_state%pressure_head, &
    request%base_state%water_content,[.true.,.false.],active,closed)
  if(.not.closed%valid.or.closed%opened_nodes/=1)error stop 'single opening control'
  call execute_pooled_material_step(solver,fresh,request,active,geometry,config,1d0,[1.5d0,1.5d0], &
    [.33d0,.33d0],xn,wn,large,saturated=sat)
  if(.not.large%valid.or..not.large%macro%same_values(direct%macro))error stop 'explicit opened branch replay'
  if(any(transfer(large%matrix%candidate_state%pressure_head,[0_int64],n)/= &
    transfer(direct%matrix%candidate_state%pressure_head,[0_int64],n)))error stop 'opened replay matrix'
  if(direct%work_used/=ordinary_work%work_used+closed%work_used+large%work_used)error stop 'shared release work accounting'
  write(*,'(A,4I8)')'NODE_RELEASE_SHARED_WORK ',ordinary_work%work_used,closed%work_used,large%work_used,direct%work_used
  cap=direct%work_used-1
  call advance(request,workspace,rejected,cap)
  if(rejected%valid.or.rejected%macro%ready().or.rejected%work_used/=cap+1)error stop 'mixed late budget refusal'
  if(.not.accepted%same_values(snapshot))error stop 'mixed budget rollback'
  small=request;small%step_duration=request%step_duration/2
  call advance(small,workspace,retry);call advance(small,fresh,rejected)
  if(.not.retry%valid.or..not.rejected%valid)error stop 'mixed smaller retry'
  if(.not.retry%macro%same_values(rejected%macro))error stop 'mixed smaller macro'
  if(any(transfer(retry%matrix%candidate_state%pressure_head,[0_int64],n)/= &
    transfer(rejected%matrix%candidate_state%pressure_head,[0_int64],n)))error stop 'mixed smaller heads'
  write(*,'(A,2I8)')'NODE_RELEASE_RETRY_PASS ',cap,retry%work_used
  call execute_pooled_material_step(solver,workspace,request,accepted,geometry,config,1d0, &
    [1.5d0,1.5d0],[.33d0,.33d0],xn,wn,rejected)
  if(rejected%valid.or.rejected%macro%ready().or.rejected%source_evaluations/=0)error stop 'missing mixed SAT config'
  small=request;small%base_state%pressure_head(1)=1d-3
  call advance(small,workspace,rejected)
  if(rejected%valid.or.rejected%macro%ready().or.rejected%release_activated)error stop 'positive head opened as known h0'
  if(trim(rejected%failure_stage)/='saturated-phase-boundary')error stop 'positive-head actual SAT refusal'
  print '(A)','NODE_RELEASE_POSITIVE_HEAD_NOT_OPENED'
  sat%swsep=1
  call advance(request,workspace,rejected)
  if(rejected%valid.or.rejected%macro%ready())error stop 'undefined mixed Ernst zone'
  sat%swsep=0
  small=request;small%base_state%pressure_head(2)=-.1d0
  call advance(small,workspace,rejected)
  if(rejected%valid.or.rejected%macro%ready())error stop 'wrong mixed SAT head'
  small=request;small%base_state%water_content(2)=.404d0
  call advance(small,workspace,rejected)
  if(rejected%valid.or.rejected%macro%ready())error stop 'wrong mixed SAT theta'
  ! A separately reconstructed valid prescribed perched owner must refuse
  ! at topology configuration, not merely fail ready()/tuple validation.
  small=request;small%base_state%pressure_head=[.5d0,-16000d0]
  call hyd%evaluate(small%base_state%pressure_head,small%base_state%water_content,k,capacity,dk)
  if((.405d0-small%base_state%water_content(2))*parameters%dz(2)<=.1d0) &
    error stop 'perched fixture lacks original critical undersaturation'
  active=accepted
  associate(h=>active%material_history)
    h%schema=1;h%activation_epoch=1;h%activation_begin_day=1d0-2d0**(-20);h%common_reference=0
    deallocate(h%closed_epochs);allocate(h%closed_epochs(0))
    do i=1,n
      h%frames(i)%activation_epoch=1;h%frames(i)%begin_day=h%activation_begin_day(i)
      h%frames(i)%theta_begin=small%base_state%water_content(i)
      h%frames(i)%theta_end=small%base_state%water_content(i)
      if(i==1)h%frames(i)%theta_begin=.404d0
    enddo
    do i=1,n
      call evaluate_history_reference(h,config,i,1d0,2d-15,reference)
      if(.not.reference%valid)error stop 'perched fixture reference'
      h%common_reference(i)=reference%reference
    enddo
  end associate
  if(.not.active%ready())error stop 'perched active fixture ready'
  call close_macropore_absorption_epochs(active,config,small%base_state%pressure_head,small%base_state%water_content, &
    [.true.,.false.],decoded,closed)
  if(.not.closed%valid.or..not.decoded%ready())error stop 'perched fixture closure'
  call execute_pooled_material_step(solver,workspace,small,decoded,geometry,config,1d0,[1.5d0,1.5d0], &
    [.33d0,.33d0],xn,wn,rejected,saturated=sat)
  if(rejected%valid.or.rejected%macro%ready().or.rejected%source_evaluations/=0)error stop 'perched mapping guessed'
  print '(A)','NODE_RELEASE_VALID_PERCHED_OWNER_REFUSED'
  big=request;big%step_duration=.1d0
  call advance(big,workspace,rejected)
  write(*,*)'NODE_RELEASE_LARGE_REFUSAL ',rejected%work_used,rejected%failure_stage
  if(rejected%valid.or.rejected%macro%ready())error stop 'missing real mixed capacity rejection'
  call advance(request,workspace,rejected)
  if(.not.rejected%valid.or..not.rejected%macro%same_values(direct%macro))error stop 'mixed configuration rollback'
  if(.not.accepted%same_values(snapshot))error stop 'mixed controls mutated owner'
  print '(A)','NODE_RELEASE_REFUSAL_CONTROLS_PASS'
  call encode_macropore_material_words(direct%macro,words,ok)
  if(.not.ok)error stop 'mixed codec encode'
  call decode_macropore_material_words(words,decoded,ok)
  if(.not.ok.or..not.decoded%same_values(direct%macro))error stop 'mixed codec decode'
  accepted=direct%macro;request%base_state=direct%matrix%candidate_state;snapshot=accepted
  call advance(request,workspace,continued)
  accepted=decoded
  call advance(request,fresh,rejected)
  if(.not.continued%valid.or..not.rejected%valid)error stop 'mixed own continuation'
  if(.not.continued%macro%same_values(rejected%macro))error stop 'mixed decoded continuation'
  if(any(transfer(continued%matrix%candidate_state%pressure_head,[0_int64],n)/= &
    transfer(rejected%matrix%candidate_state%pressure_head,[0_int64],n)))error stop 'mixed continuation heads'
  call check_phase(continued)
  call export_stage(2,continued)
contains
  subroutine check_phase(out)
    type(pooled_material_step_t),intent(in)::out
    if(out%matrix%candidate_state%pressure_head(1)>=0.or.out%matrix%candidate_state%pressure_head(2)<0) &
      error stop 'mixed candidate phase'
    if(any(out%macro%material_history%activation_epoch/=[2_int64,0_int64]))error stop 'mixed epoch changed'
    if(out%macro%material_history%common_reference(2)/=0.or. &
       out%macro%material_history%activation_begin_day(2)/=0)error stop 'phantom mixed SAT clock'
    if(any(out%macro%material_history%closed_epochs%reference/=snapshot%material_history%closed_epochs%reference)) &
      error stop 'mixed closed history changed'
  end subroutine
  subroutine export_stage(stage,out)
    integer,intent(in)::stage
    type(pooled_material_step_t),intent(in)::out
    integer::ic,j,nf,u,ix
    real(real64)::face,external
    call derive_actual_macropore_contact_view(out%macro,1,parameters%z,parameters%dz,view,heads,ok,view_work)
    if(.not.ok)error stop 'own stage contact'
    write(*,'(A,2I8,10ES27.17)')'RELEASE_STAGE ',stage,out%work_used,out%matrix%candidate_state%pressure_head, &
      out%matrix%candidate_state%water_content,out%macro%water_domain_cp,out%exchange_rate_node, &
      out%macro%material_history%common_reference
    face=.95d0*(out%matrix%candidate_state%pressure_head(1)-out%matrix%candidate_state%pressure_head(2)+1)
    do ic=1,n
      write(file,'(A,I0,A,I0,A)')trim(path)//'.stage',stage,'-node',ic,'.txt'
      open(newunit=u,file=trim(file),status='replace',action='write')
      associate(h=>out%macro%material_history)
        nf=count(h%frames%node==ic.and.h%frames%activation_epoch==h%activation_epoch(ic))
        write(u,*)1,nf,nq,0
        write(u,'(*(ES26.17,1X))')h%accepted_day,h%activation_begin_day(ic),h%common_reference(ic),1d0,10d0,.95d0, &
          .405d0,.055d0,2.129973435840454d0,.7873493975544719d0,2d-15
        write(u,*)1d0
        do j=1,nq
          write(u,'(*(ES26.17,1X))')config%source_nodes(j),config%source_weights(j)
        enddo
        do ix=1,size(h%frames)
          associate(f=>h%frames(ix))
            if(f%node/=ic.or.f%activation_epoch/=h%activation_epoch(ic))cycle
            write(u,'(*(ES26.17,1X))')f%begin_day,f%end_day,f%theta_begin,f%theta_end
            write(u,'(*(ES26.17,1X))')f%capacity_begin_cm,f%capacity_end_cm,f%wet_upper_begin_cm,f%wet_upper_end_cm
          end associate
        enddo
      end associate
      external=request%step_duration*(-request%boundary%top_flux-face)
      if(ic==2)external=request%step_duration*(request%boundary%bottom_flux+face)
      write(u,'(*(ES26.17,1X))')out%matrix%candidate_state%pressure_head(ic),heads(1,ic),1d0,1.5d0,.33d0, &
        out%macro%water_domain_cp(1,ic),.95d0*out%matrix%candidate_state%water_content(ic), &
        .95d0*request%base_state%water_content(ic),accepted%water_domain_cp(1,ic),external,0d0,request%step_duration
      write(u,*)size(xn)
      do j=1,size(xn)
        write(u,'(*(ES26.17,1X))')xn(j),wn(j)
      enddo
      close(u)
    enddo
    write(file,'(A,I0,A)')trim(path)//'.stage',stage,'.macro.bin'
    call encode_macropore_material_words(out%macro,words,ok)
    if(.not.ok)error stop 'own stage actual capsule'
    open(newunit=u,file=trim(file),access='stream',form='unformatted',status='replace',action='write')
    write(u)words;close(u)
  end subroutine

  subroutine advance(r,ws,out,limit)
    type(soil_water_solve_request_t),intent(in)::r
    type(reference_richards_legacy_workspace_t),intent(inout)::ws
    type(pooled_material_step_t),intent(out)::out
    integer,intent(in),optional::limit
    call bind_b110_default_mvg_provider(hyd,hydpar,r%step_duration)
    call execute_pooled_material_step(solver,ws,r,accepted,geometry,config,1d0,[1.5d0,1.5d0],[.33d0,.33d0], &
      xn,wn,out,limit,sat)
  end subroutine
end program
