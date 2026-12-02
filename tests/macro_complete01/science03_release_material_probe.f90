program release_material_probe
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
  call activation_controls()
  request%boundary%top_flux=.0384d0-.95d0+1d-4
  request%boundary%bottom_flux=-.95d0-.156d0-1d-4
  before=request
  call advance(request,workspace,direct)
  write(*,*)'RELEASE_STATUS ',direct%valid,direct%release_activated,direct%work_used,direct%status, &
    direct%rate_calls,direct%jacobian_calls,direct%source_evaluations,direct%failure_stage
  if(.not.direct%valid.or..not.direct%release_activated)error stop 'native first release'
  if(any(direct%matrix%candidate_state%pressure_head>=0).or.any(direct%matrix%candidate_state%water_content>=.405d0)) &
    error stop 'invalid published release phase'
  if(.not.accepted%same_values(snapshot))error stop 'release accepted owner changed'
  if(any(direct%macro%material_history%closed_epochs%reference/=snapshot%material_history%closed_epochs%reference)) &
    error stop 'release closed T changed'
  if(any(direct%macro%material_history%activation_epoch/=2))error stop 'release activation ID'
  if(size(direct%macro%material_history%frames)/=size(snapshot%material_history%frames)+n)error stop 'fake release frames'
  call encode_macropore_material_words(direct%macro,words,ok)
  if(.not.ok)error stop 'first actual release capsule'
  open(newunit=i,file=trim(path)//'.macro.bin',access='stream',form='unformatted',status='replace',action='write')
  write(i)words;close(i)
  call decode_macropore_material_words(words,decoded,ok)
  if(.not.ok.or..not.decoded%same_values(direct%macro))error stop 'first release component roundtrip'
  open(newunit=i,file=trim(path)//'.matrix.bin',access='stream',form='unformatted',status='replace',action='write')
  write(i)'S3REL001',parameters%parameter_set_id,request%step_duration,request%boundary%top_flux, &
    request%boundary%bottom_flux,direct%matrix%candidate_state%pressure_head,direct%matrix%candidate_state%water_content, &
    direct%matrix%candidate_state%ponding_depth,direct%matrix%candidate_state%groundwater_level
  close(i)
  call encode_macropore_material_words(snapshot,words,ok)
  if(.not.ok)error stop 'initial inactive capsule'
  open(newunit=i,file=trim(path)//'.initial-macro.bin',access='stream',form='unformatted',status='replace',action='write')
  write(i)words;close(i)
  write(*,'(A,10ES27.17)')'RELEASE_STATE ',direct%matrix%candidate_state%pressure_head, &
    direct%matrix%candidate_state%water_content,direct%macro%water_domain_cp,direct%exchange_rate_node, &
    direct%macro%material_history%common_reference
  write(*,'(A,5ES27.17)')'RELEASE_BALANCES ',direct%matrix_residual_cm,direct%macro_residual_cm, &
    direct%inventory_residual_cm,direct%maximum_compartment_residual_cm,request%step_duration
  call derive_actual_macropore_contact_view(direct%macro,1,parameters%z,parameters%dz,view,heads,ok,view_work)
  if(.not.ok)error stop 'release contact export'
  write(*,'(A,2ES27.17)')'RELEASE_MACRO_HEAD ',heads
  call export_stage(1,direct)
  cap=direct%work_used-1
  call advance(request,workspace,rejected,cap)
  if(rejected%valid.or.rejected%macro%ready().or.rejected%work_used/=cap+1)error stop 'release actual late budget refusal'
  if(.not.accepted%same_values(snapshot))error stop 'release rejection mutated owner'
  small=request;small%step_duration=request%step_duration/2
  call advance(small,workspace,retry);call advance(small,fresh,rejected)
  if(.not.retry%valid.or..not.rejected%valid)error stop 'native smaller release retry'
  if(.not.retry%macro%same_values(rejected%macro))error stop 'release smaller retry state'
  if(any(transfer(retry%matrix%candidate_state%pressure_head,[0_int64],n)/= &
    transfer(rejected%matrix%candidate_state%pressure_head,[0_int64],n)))error stop 'release smaller retry head'
  write(*,'(A,2I8)')'RELEASE_RETRY_PASS ',cap,retry%work_used
  ! One own accepted continuation is attempted and reported, never faked.
  accepted=direct%macro;request%base_state=direct%matrix%candidate_state
  call advance(request,workspace,continued)
  write(*,*)'RELEASE_FOLLOW ',continued%valid,continued%work_used,continued%failure_stage
  call diagnose_follow()
  if(.not.continued%valid)error stop 'own next release step'
  call export_stage(2,continued)
  snapshot=accepted;cap=continued%work_used-1
  call advance(request,workspace,rejected,cap)
  if(rejected%valid.or.rejected%macro%ready().or.rejected%work_used/=cap+1)error stop 'old-Phi late budget refusal'
  if(.not.accepted%same_values(snapshot))error stop 'old-Phi rollback owner'
  small=request;small%step_duration=request%step_duration/2
  call advance(small,workspace,retry);call advance(small,fresh,rejected)
  if(.not.retry%valid.or..not.rejected%valid)error stop 'old-Phi smaller retry'
  if(.not.retry%macro%same_values(rejected%macro))error stop 'old-Phi direct smaller macro'
  if(any(transfer(retry%matrix%candidate_state%pressure_head,[0_int64],n)/= &
    transfer(rejected%matrix%candidate_state%pressure_head,[0_int64],n)))error stop 'old-Phi direct smaller heads'
  write(*,'(A,2I8)')'PAST_MAX_RETRY_PASS ',cap,retry%work_used
  do node=3,4
    accepted=continued%macro;request%base_state=continued%matrix%candidate_state
    snapshot=accepted
    call advance(request,workspace,continued)
    write(*,*)'RELEASE_OWN_STEP ',node,continued%valid,continued%work_used,continued%failure_stage
    if(.not.accepted%same_values(snapshot))error stop 'own continuation changed parent'
    if(.not.continued%valid)exit
    call export_stage(node,continued)
  enddo
contains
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

  subroutine diagnose_follow()
    type(macropore_continuation_state_t)::trial
    type(material_candidate_report_t)::built
    type(material_node_frame_index_t),allocatable::indices(:)
    type(macropore_growing_exchange_result_t)::exchange
    real(real64)::stocks(1,n)
    integer::j
    stocks=accepted%water_domain_cp
    stocks(1,1)=stocks(1,1)+request%step_duration*(1+request%boundary%bottom_flux-request%boundary%top_flux)
    call build_macropore_active_continuation_candidate(accepted,request%base_state%water_content, &
      request%base_state%water_content,geometry,stocks,parameters%z,parameters%dz, &
      accepted%material_history%accepted_day+request%step_duration,config,trial,view,heads,built,node_indices=indices)
    if(.not.built%valid)error stop 'follow source diagnostic candidate'
    call evaluate_growing_history_exchange(trial,config,1,1,request%base_state%pressure_head(1),heads(1,1), &
      1d0,1.5d0,.33d0,xn,wn,exchange,frame_indices=indices(1)%candidate)
    write(*,'(A,L2,I8,3ES27.17,1X,A)')'RELEASE_FOLLOW_DIAG ',exchange%valid,exchange%work_used, &
      exchange%old_darcy_margin,exchange%cut_derivative_margin,trial%material_history%common_reference(1), &
      trim(exchange%failure_stage)
    do j=1,size(trial%material_history%frames)
      associate(f=>trial%material_history%frames(j))
        write(*,'(A,3I8,6ES27.17)')'RELEASE_DIAG_FRAME ',j,f%node,int(f%activation_epoch), &
          f%begin_day,f%end_day,f%theta_begin,f%theta_end,f%wet_upper_begin_cm,f%wet_upper_end_cm
      end associate
    enddo
  end subroutine

  subroutine activation_controls()
    type(absorption_epoch_report_t)::opening,bad
    type(material_age_cache_t)::cache
    type(material_age_cache_build_t)::cache_report
    type(reference_richards_legacy_workspace_t)::equilibrium_workspace
    type(soil_water_solve_request_t)::equilibrium
    type(pooled_material_step_t)::equilibrium_result
    integer::limit
    real(real64)::wet,inflow
    call open_macropore_absorption_epochs(accepted,config,oldhead,request%base_state%water_content, &
      [.true.,.true.],active,opening)
    if(.not.opening%valid.or.opening%opened_nodes/=2)error stop 'native activation preparation'
    if(size(active%material_history%frames)/=size(accepted%material_history%frames))error stop 'activation added fake frame'
    if(any(active%water_domain_cp/=accepted%water_domain_cp))error stop 'activation changed water'
    limit=opening%work_used-1
    call open_macropore_absorption_epochs(accepted,config,oldhead,request%base_state%water_content, &
      [.true.,.true.],decoded,bad,limit)
    if(bad%valid.or.decoded%ready().or.bad%work_used/=limit+1)error stop 'activation budget atomicity'
    call open_macropore_absorption_epochs(accepted,config,oldhead+1d-6,request%base_state%water_content, &
      [.true.,.true.],decoded,bad)
    if(bad%valid.or.decoded%ready())error stop 'activation away from pressure boundary'
    call open_macropore_absorption_epochs(accepted,config,oldhead,request%base_state%water_content-1d-6, &
      [.true.,.true.],decoded,bad)
    if(bad%valid.or.decoded%ready())error stop 'activation away from moisture boundary'
    call build_history_prefix_age_cache(active,config,1,1d0+request%step_duration,.5d0,2d-15,cache,cache_report)
    if(cache_report%valid)error stop 'missing outer activation seed guessed'
    call build_history_prefix_age_cache(active,config,1,1d0+request%step_duration,.5d0,2d-15,cache,cache_report, &
      initial_matrix_theta=.404d0)
    if(cache_report%valid)error stop 'nonzero initial seed discarded'
    call build_history_prefix_age_cache(active,config,1,1d0+request%step_duration,.5d0,2d-15,cache,cache_report, &
      initial_matrix_theta=request%base_state%water_content(1))
    if(.not.cache_report%valid)error stop 'actual zero seed cache rejected'
    if(.not.accepted%same_values(snapshot))error stop 'activation controls mutated owner'
    write(*,'(A,2I8)')'ACTIVATION_CONTROLS_PASS ',opening%work_used,cache_report%work_used
    equilibrium=request;wet=accepted%water_domain_cp(1,1)/accepted%volume_domain_cp(1,1)
    equilibrium%boundary%top_flux=.12d0*wet**2/2-.95d0
    equilibrium%boundary%bottom_flux=-.95d0-.12d0*(1+wet-.5d0)
    inflow=equilibrium%boundary%top_flux-equilibrium%boundary%bottom_flux
    call execute_pooled_material_step(solver,equilibrium_workspace,equilibrium,accepted,geometry,config,inflow, &
      [1.5d0,1.5d0],[.33d0,.33d0],xn,wn,equilibrium_result,saturated=sat)
    write(*,*)'SAT_BOUNDARY_EQUILIBRIUM ',equilibrium_result%valid,equilibrium_result%release_activated, &
      equilibrium_result%work_used,equilibrium_result%failure_stage
    if(.not.equilibrium_result%valid.or.equilibrium_result%release_activated)error stop 'SAT boundary equilibrium lost'
    call execute_pooled_material_step(solver,equilibrium_workspace,equilibrium,active,geometry,config,inflow, &
      [1.5d0,1.5d0],[.33d0,.33d0],xn,wn,equilibrium_result)
    if(equilibrium_result%valid.or.equilibrium_result%macro%ready())error stop 'provisional SAT activation published'
    print '(A)','ACTIVATION_BOUNDARY_PUBLICATION_REFUSAL_PASS'
    if(.not.accepted%same_values(snapshot))error stop 'equilibrium control mutated owner'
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
