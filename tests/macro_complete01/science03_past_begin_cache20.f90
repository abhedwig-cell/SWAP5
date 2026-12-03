program science03_past_begin_cache20
  use mod_macropore_past_begin_cache
  use mod_macropore_material_codec,only:encode_macropore_material_words
  use,intrinsic::iso_fortran_env,only:int8,int64,real64
  use mod_transaction_reference,only:transaction_state_t,TX_TEMPORAL_EXTERNAL_FULL_HALF
  use mod_canonical_contracts,only:canonical_numerical_config_t,CANONICAL_STATUS_COMPLETED
  use mod_kernel_transactions,only:kernel_committed_state_t,kernel_checkpoint_t,kernel_result_t, &
    kernel_candidate_state_t,kernel_diagnostics_t
  use mod_fmr_runtime_core,only:fmr_logical_column_t,fmr_template_t,FMR_BACKEND_SERIALIZED_REFERENCE, &
    FMR_NUMERICAL_CONTINUATION_NONE,FMR_OPTIONAL_STATE_LAYOUT_MACROPORE
  use mod_fmr_checkpoint_orchestrator,only:fmr_capture_checkpoint
  use mod_fmr_serialized_reference_backend,only:fmr_b110_physical_parameters_t,fmr_b110_physical_forcing_t, &
    fmr_b110_physical_state_t,fmr_serialized_reference_backend_t,fmr_new_b110_committed_state, &
    fmr_serialized_physical_observation_t
  use mod_fmr_committed_restart,only:fmr_committed_restart_bundle_t,fmr_export_committed_restart, &
    fmr_restore_committed_restart,FMR_RESTART_OK
  use mod_fmr_macropore_configuration,only:initialize_fmr_macropore_standard_config
  use mod_macropore_single_column_runtime,only:macropore_runtime_policy_t
  use mod_fmr_macropore_material_restart_file
  use mod_macropore_absorption_epoch
  use mod_macropore_history_reference
  use mod_macropore_material_candidate
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_macropore_growing_history_exchange
  use mod_macropore_standard_storage,only:macropore_standard_storage_view_t
  use mod_ppa_wu05a5_multi_domain_process,only:macropore_geometry_result_t,evaluate_macropore_geometry
  use mod_b110_default_mvg_provider,only:b110_default_mvg_parameters_t,b110_default_mvg_provider_t, &
    initialize_b110_default_mvg_parameters,bind_b110_default_mvg_provider
  use mod_fixed_flux_top_boundary_provider,only:fixed_flux_top_boundary_provider_t
  implicit none
  integer,parameter::n=2
  real(real64),parameter::dt=2d0**(-20)
  type(fmr_serialized_reference_backend_t)::backend,fresh
  type(fixed_flux_top_boundary_provider_t),target::top
  type(fmr_b110_physical_parameters_t),target::p
  type(fmr_b110_physical_forcing_t)::forcing
  type(fmr_b110_physical_state_t)::physical,initial,after,continued
  type(fmr_logical_column_t)::column
  type(fmr_template_t)::template
  type(canonical_numerical_config_t)::config
  type(kernel_committed_state_t)::committed,restored(1),direct_owner
  type(kernel_checkpoint_t)::checkpoint
  type(kernel_result_t)::result
  type(kernel_candidate_state_t)::candidate
  type(kernel_diagnostics_t)::diagnostics
  type(fmr_committed_restart_bundle_t)::bundle
  type(macropore_runtime_policy_t)::policy
  type(b110_default_mvg_parameters_t),target::hp
  type(b110_default_mvg_provider_t)::hyd
  type(macropore_history_reference_config_t)::ref
  type(macropore_history_reference_result_t)::rr
  class(transaction_state_t),allocatable::snapshot
  real(real64)::coeff(42),theta(n),k(n),cap(n),dk(n),z(n),dz(n),heads(n),time,inventory
  real(real64),allocatable::xn(:),wn(:)
  integer::i,j,nq,status
  logical::ok,did_commit
  character(2048)::path,mode,capsule,output,stepfile
  type(kernel_committed_state_t)::cold_owner
  type(macropore_continuation_state_t)::closed_macro
  type(absorption_epoch_report_t)::epoch_report
  integer(int64)::read_parameter_id
  integer::law
  real(real64)::oldhead(n)
  integer(int64),allocatable::extract_words(:)
  integer(int64)::matrix_tuple(7)
  integer::extract_unit
  type(macropore_geometry_result_t)::proof_geometry
  type(macropore_continuation_state_t)::proof_origin,proof_candidate
  type(macropore_standard_storage_view_t)::proof_view
  type(material_candidate_report_t)::proof_built
  type(material_node_frame_index_t),allocatable::proof_indices(:)
  type(macropore_history_reference_result_t)::origin_refs(8),tail_ref
  real(real64)::proof_days(8),tail_theta(2),tail_water(1,2),fractions(3)
  real(real64),allocatable::proof_heads(:,:)
  integer,allocatable::origin_indices(:)
  integer::proof_work=0,proof_count,proof_case,proof_q,proof_nf
  type(past_begin_cache_t)::past_memo,empty_memo,cold_memo
  type(past_begin_report_t)::memo_build,memo_values,memo_failure,cold_build
  type(macropore_continuation_state_t)::wrong_candidate
  type(macropore_history_reference_config_t)::wrong_config
  integer,allocatable::wrong_indices(:)
  integer::memo_first_work,memo_hit_work,memo_test,memo_node,memo_construct_work
  call get_command_argument(1,path)
  open(10,file=trim(path),status='old',action='read')
  read(10,*)coeff
  read(10,*)nq;allocate(ref%source_nodes(nq),ref%source_weights(nq))
  do i=1,nq
    read(10,*)ref%source_nodes(i),ref%source_weights(i)
  enddo
  read(10,*)i;allocate(xn(i),wn(i))
  do j=1,i
    read(10,*)xn(j),wn(j)
  enddo
  read(10,*)law,oldhead
  close(10)
  z=[-.5d0,-1.5d0];dz=1;heads=oldhead
  p%parameter_set_id=5050303+law;p%active_nodes=n;p%z=z;p%dz=dz;p%node_distance=[.5d0,1d0]
  allocate(p%cofgen(42,n));p%cofgen=spread(coeff,2,n)
  p%bottom_mode=2;p%swkimpl=0;p%swkmean=1;p%swsophy=0
  p%max_iterations=64;p%max_backtracking=24;p%min_step_duration=1d-12
  p%compartment_balance_tolerance=1d-10;p%total_balance_tolerance=1d-10
  p%head_abs_tolerance=1d-10;p%head_rel_tolerance=1d-10;p%ponding_tolerance=1d-12
  call initialize_b110_default_mvg_parameters(hp,p%cofgen)
  call bind_b110_default_mvg_provider(hyd,hp,dt)
  call hyd%evaluate(heads,theta,k,cap,dk)
  call require(theta(1)<.405d0.and.theta(2)==.405d0.and.all(k==1d0),'native mixed soil tuple')
  allocate(p%macropore)
  call initialize_fmr_macropore_standard_config(p%macropore,1,[.05d0,.05d0],reshape([1d0,1d0],[1,n]),[n], &
    z,dz,[10d0,10d0],[.405d0,.405d0],[.055d0,.055d0],[sqrt(.95d0),sqrt(.95d0)], &
    [2.129973435840454d0,2.129973435840454d0],[.7873493975544719d0,.7873493975544719d0], &
    [1d0,1d0],[-10d0,-10d0],[.33d0,.33d0],[1d0,1d0],reshape([.12d0,.12d0],[1,n]), &
    1d0,1.5d0,0,ok,matrix_area_fraction=[.95d0,.95d0])
  call require(ok,'full physical macro template')
  allocate(p%macropore%owned_material)
  ref%physics_identity=1001;ref%source_rule_identity=1002+nq
  ref%height_cm=dz;ref%diameter_cm=[10d0,10d0];ref%theta_s=[.405d0,.405d0];ref%theta_r=[.055d0,.055d0]
  ref%sorptivity_max=[2.129973435840454d0,2.129973435840454d0]
  ref%sorptivity_alpha=[.7873493975544719d0,.7873493975544719d0]
  ref%nominal_wall_fraction=reshape([1d0,1d0],[1,n])
  p%macropore%owned_material%reference=ref
  p%macropore%owned_material%flux_nodes=xn;p%macropore%owned_material%flux_weights=wn
  p%macropore_active=.true.
  call require(p%macropore%valid_for_nodes(n),'owned physical config ready')
  physical%active_nodes=n;physical%pressure_head=heads;physical%water_content=theta
  physical%groundwater_level=-200
  allocate(physical%macropore)
  call physical%macropore%initialize(1,n,ok);call require(ok,'macro allocation')
  associate(m=>physical%macropore)
    m%volume_domain_cp=reshape([.05d0,.05d0],[1,n]);m%water_domain_cp=reshape([.04d0,.05d0],[1,n])
    if(law==2)m%water_domain_cp=reshape([0d0,.04d0],[1,n])
    m%icp_bottom_domain=n;m%dynamic_volume_cp=0
    m%sorptivity=reshape([.002d0,.003d0],[1,n]);m%theta_sorption_ref=reshape([.015d0,.017d0],[1,n])
    m%absorption_time=reshape([12.3d0,14.7d0],[1,n]);allocate(m%material_history)
    associate(h=>m%material_history)
      h%num_domains=1;h%num_nodes=n;h%physics_identity=ref%physics_identity;h%source_rule_identity=ref%source_rule_identity
      h%lineage_id=1004;h%revision=1;h%accepted_day=1
      h%activation_epoch=[1_int64,1_int64];h%activation_begin_day=[0d0,0d0]
      h%matrix_reference_volume_cm=[.95d0,.95d0];h%common_reference=[0d0,0d0]
      allocate(h%frames(n),h%patches(0),h%closed_epochs(0))
      do i=1,n
        associate(f=>h%frames(i))
          f%node=i;f%frame_id=i;f%activation_epoch=1;f%begin_day=0;f%end_day=1
          f%theta_begin=theta(i);f%theta_end=theta(i)
          if(i==2)f%theta_begin=.404d0
          f%capacity_begin_cm=[.05d0];f%capacity_end_cm=[.05d0]
          f%wet_lower_begin_cm=[0d0];f%wet_lower_end_cm=[0d0]
          f%wet_upper_begin_cm=[m%water_domain_cp(1,i)/.05d0];f%wet_upper_end_cm=f%wet_upper_begin_cm
        end associate
      enddo
      do i=1,n
        call evaluate_history_reference(h,ref,i,1d0,2d-15,rr)
        proof_work=proof_work+rr%work_used
        call require(rr%valid,'initial reconstructed T');h%common_reference(i)=rr%reference
      enddo
    end associate
  end associate
  call require(physical%macropore%ready(),'ready owner')
  call close_macropore_absorption_epochs(physical%macropore,ref,physical%pressure_head, &
    physical%water_content,[.false.,.true.],closed_macro,epoch_report)
  proof_work=proof_work+epoch_report%work_used
  call require(epoch_report%valid,'initial saturated history closure')
  physical%macropore=closed_macro
  initial=physical
  call fmr_new_b110_committed_state(committed,5050303_int64,physical,1d0,ok);call require(ok,'committed authority')
  forcing%top_flux=0;forcing%bottom_flux=0;forcing%bottom_head=-.5d0
  if(law==2)then
    forcing%top_flux=0;forcing%bottom_flux=.0336d0
  endif
  allocate(forcing%drainage_flux_by_level(1,n),forcing%subsurface_irrigation_source(n),forcing%root_extraction_sink(n))
  forcing%drainage_flux_by_level=0;forcing%subsurface_irrigation_source=0;forcing%root_extraction_sink=0
  allocate(forcing%macropore_top_input)
  forcing%macropore_top_input%supplied=.true.;forcing%macropore_top_input%lateral_overland_rate_cm_per_day=1
  template%template_id=5050303;template%physics_topology_id=5050304;template%vertical_layout_id=5050305
  template%state_layout_id=5050306;template%solver_interface_id=5050307
  template%optional_state_layout_id=FMR_OPTIONAL_STATE_LAYOUT_MACROPORE
  template%numerical_continuation_layout_id=FMR_NUMERICAL_CONTINUATION_NONE
  template%compatible_backend_id=FMR_BACKEND_SERIALIZED_REFERENCE
  column%column_id=5050303;column%template_id=template%template_id;column%parameter_ref=1
  column%state_handle=1;column%forcing_handle=1;column%backend_id=FMR_BACKEND_SERIALIZED_REFERENCE
  config%transaction%temporal_mode=TX_TEMPORAL_EXTERNAL_FULL_HALF
  config%transaction%temporal_tolerance=1;config%transaction%mass_tolerance=2d-14
  config%transaction%retry_scale=.5d0;config%transaction%max_retries=0
  config%max_committed_substeps=4;config%progress_tolerance=0
  policy%owned_material_arrival_enabled=.true.
  policy%enabled=.true.;policy%owned_material_exchange_enabled=.true.;policy%emit_stage_diagnostics=.false.
  call backend%initialize(top);call backend%configure_macropore_policy(policy,ok);call require(ok,'selected policy')

  call get_command_argument(2,mode);call get_command_argument(3,capsule);call get_command_argument(4,output)
  read_parameter_id=p%parameter_set_id

  call require(trim(mode)=='extract','read-only extraction mode')
  call read_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
  call require(status==MACRO_FILE_OK,'literal globally finer checkpoint read')
  call get_state(cold_owner,after)
  call require(after%macropore%material_history%accepted_day==1d0+4*dt,'literal fourth global fine step')
  call encode_macropore_material_words(after%macropore,extract_words,ok)
  call require(ok,'literal decoded native macro packet')
  matrix_tuple=[int(n,int64),transfer(after%ponding_depth,0_int64),transfer(after%groundwater_level,0_int64), &
    transfer(after%pressure_head,[0_int64],n),transfer(after%water_content,[0_int64],n)]
  open(newunit=extract_unit,file=trim(output)//'/prefix-macro.bin',status='new',access='stream',form='unformatted')
  write(extract_unit)extract_words;close(extract_unit)
  open(newunit=extract_unit,file=trim(output)//'/prefix-matrix.bin',status='new',access='stream',form='unformatted')
  write(extract_unit)matrix_tuple;close(extract_unit)
  call write_fmr_macropore_material_restart(trim(output)//'/owner-roundtrip.bin',column,template,p%parameter_set_id, &
    p%macropore,cold_owner,status)
  call require(status==MACRO_FILE_OK,'literal owner read/write')
  call same_files(trim(capsule),trim(output)//'/owner-roundtrip.bin')
  proof_origin=after%macropore
  proof_count=0;proof_nf=0
  do i=1,size(proof_origin%material_history%frames)
    associate(f=>proof_origin%material_history%frames(i))
      if(f%node/=1.or.f%activation_epoch/=proof_origin%material_history%activation_epoch(1))cycle
      proof_nf=proof_nf+1
      if(any(f%wet_upper_end_cm>f%wet_upper_begin_cm))then
        proof_count=proof_count+1
        call require(proof_count<=8,'past begin count bound')
        proof_days(proof_count)=f%begin_day
      endif
    end associate
  enddo
  call require(proof_count==8.and.proof_nf==9,'literal eight grown source supports')
  allocate(origin_indices(proof_nf));proof_q=0
  do i=1,size(proof_origin%material_history%frames)
    associate(f=>proof_origin%material_history%frames(i))
      if(f%node/=1.or.f%activation_epoch/=proof_origin%material_history%activation_epoch(1))cycle
      proof_q=proof_q+1;origin_indices(proof_q)=i
    end associate
  enddo
  do proof_q=1,proof_count
    call evaluate_history_reference(proof_origin%material_history,ref,1,proof_days(proof_q),2d-15, &
      origin_refs(proof_q),20000-proof_work,origin_indices)
    proof_work=proof_work+origin_refs(proof_q)%work_used
    call require(origin_refs(proof_q)%valid.and.origin_refs(proof_q)%constant_geometry,'valid original prefix reference')
    write(*,'(A,I4,3ES27.17,I6)')'PAST_ORIGIN ',proof_q,proof_days(proof_q),origin_refs(proof_q)%reference, &
      origin_refs(proof_q)%error_allowance,origin_refs(proof_q)%work_used
  enddo
  proof_geometry%valid=.true.;proof_geometry%num_domains=1;proof_geometry%num_nodes=n;proof_geometry%top_node=1
  proof_geometry%volume_domain_cp=proof_origin%volume_domain_cp;proof_geometry%total_volume_cp=[.05d0,.05d0]
  proof_geometry%dynamic_volume_cp=[0d0,0d0];proof_geometry%bottom_domain=[n]
  call prepare_past_begin_cache(proof_origin,ref,1,proof_origin%material_history%accepted_day+dt,origin_indices, &
    past_memo,memo_build,20000-proof_work)
  proof_work=proof_work+memo_build%work_used;memo_construct_work=memo_build%work_used
  call require(memo_build%valid.and.past_memo%ready(),'opaque original node prefix memo context')
  fractions=[0d0,.25d0,.75d0]
  do proof_case=1,3
    tail_theta=after%water_content
    tail_theta(1)=tail_theta(1)+fractions(proof_case)*(ref%theta_s(1)-tail_theta(1))
    tail_water=proof_origin%water_domain_cp;tail_water(1,1)=tail_water(1,1)+dt*real(proof_case,real64)/4
    call build_macropore_active_continuation_candidate(proof_origin,after%water_content,tail_theta,proof_geometry, &
      tail_water,z,dz,proof_origin%material_history%accepted_day+dt,ref,proof_candidate,proof_view,proof_heads, &
      proof_built,20000-proof_work,proof_indices,allow_inactive_saturated=.true.)
    proof_work=proof_work+proof_built%work_used
    call require(proof_built%valid.and.proof_candidate%ready(),'native builder valid controlled unsolved tail')
    do proof_q=1,proof_count
      call evaluate_history_reference(proof_candidate%material_history,ref,1,proof_days(proof_q),2d-15,tail_ref, &
        20000-proof_work,proof_indices(1)%candidate)
      proof_work=proof_work+tail_ref%work_used
      call require(tail_ref%valid.and.tail_ref%constant_geometry,'valid controlled tail prefix reference')
      call require(all(transfer([tail_ref%reference,tail_ref%error_allowance],[0_int64],2)== &
        transfer([origin_refs(proof_q)%reference,origin_refs(proof_q)%error_allowance],[0_int64],2)), &
        'exact accepted versus extended history reference and uncertainty')
      call require(tail_ref%work_used==origin_refs(proof_q)%work_used+1,'one appended validation frame still paid')
      write(*,'(A,2I4,4ES27.17,I6)')'PAST_TAIL ',proof_case,proof_q,tail_theta(1),proof_days(proof_q), &
        tail_ref%reference,tail_ref%error_allowance,tail_ref%work_used
    enddo
    call evaluate_cached_past_begins(past_memo,proof_candidate,ref,1,proof_indices(1)%candidate,memo_values,20000-proof_work)
    proof_work=proof_work+memo_values%work_used
    call require(memo_values%valid,'bound original past begin batch')
    if(proof_case==1)then
      call require(memo_values%misses==8.and.memo_values%hits==0,'first original reference queries remain paid')
      memo_first_work=memo_values%work_used
    else
      call require(memo_values%misses==0.and.memo_values%hits==8,'only original historical values reused')
      memo_hit_work=memo_values%work_used
    endif
    do proof_q=1,8
      call require(all(transfer([memo_values%reference(proof_q+1),memo_values%error(proof_q+1)],[0_int64],2)== &
        transfer([origin_refs(proof_q)%reference,origin_refs(proof_q)%error_allowance],[0_int64],2)), &
        'exact memo reference and original uncertainty')
    enddo
    write(*,*)'PAST_MEMO_CASE ',proof_case,memo_values%work_used,memo_values%hits,memo_values%misses
    call require(after%macropore%same_values(proof_origin),'original source authority unchanged')
  enddo
  do memo_test=1,34
    wrong_candidate=proof_candidate;wrong_config=ref;wrong_indices=proof_indices(1)%candidate;memo_node=1
    associate(h=>wrong_candidate%material_history)
      select case(memo_test)
      case(1);h%lineage_id=h%lineage_id+1
      case(2);h%revision=h%revision+1
      case(3);h%activation_epoch(1)=h%activation_epoch(1)+1
      case(4);h%activation_begin_day(1)=nearest(h%activation_begin_day(1),1d0)
      case(5);h%schema=1
      case(6);h%physics_identity=h%physics_identity+1
      case(7);h%source_rule_identity=h%source_rule_identity+1
      case(8);h%matrix_reference_volume_cm(1)=nearest(h%matrix_reference_volume_cm(1),1d0)
      case(9);h%accepted_day=nearest(h%accepted_day,1d0)
      case(10)
        h%frames(origin_indices(2))%theta_end=nearest(h%frames(origin_indices(2))%theta_end,-1d0)
        h%frames(origin_indices(3))%theta_begin=h%frames(origin_indices(2))%theta_end
      case(11);h%frames(origin_indices(2))%frame_id=h%frames(origin_indices(2))%frame_id+10000
      case(12);wrong_indices(1)=wrong_indices(2)
      case(13);memo_node=2
      case(14);wrong_config%theta_s(1)=nearest(wrong_config%theta_s(1),1d0)
      case(15);wrong_config%theta_r(1)=nearest(wrong_config%theta_r(1),1d0)
      case(16);wrong_config%sorptivity_max(1)=nearest(wrong_config%sorptivity_max(1),1d0)
      case(17);wrong_config%sorptivity_alpha(1)=nearest(wrong_config%sorptivity_alpha(1),1d0)
      case(18);wrong_config%height_cm(1)=nearest(wrong_config%height_cm(1),1d0)
      case(19);wrong_config%diameter_cm(1)=nearest(wrong_config%diameter_cm(1),1d0)
      case(20);wrong_config%nominal_wall_fraction(1,1)=nearest(wrong_config%nominal_wall_fraction(1,1),-1d0)
      case(21);wrong_config%source_nodes(1)=nearest(wrong_config%source_nodes(1),1d0)
      case(22);wrong_config%source_weights(2)=nearest(wrong_config%source_weights(2),1d0)
      case(23);wrong_config%physics_identity=wrong_config%physics_identity+1
      case(24);wrong_config%source_rule_identity=wrong_config%source_rule_identity+1
      case(25);deallocate(wrong_config%sorptivity_alpha)
      case(26);wrong_config%theta_s(2)=nearest(wrong_config%theta_s(2),1d0)
      case(27)
        h%frames(wrong_indices(size(wrong_indices)))%capacity_end_cm(1)= &
          nearest(h%frames(wrong_indices(size(wrong_indices)))%capacity_end_cm(1),1d0)
        wrong_candidate%volume_domain_cp(1,1)=h%frames(wrong_indices(size(wrong_indices)))%capacity_end_cm(1)
      case(28)
        h%frames(wrong_indices(size(wrong_indices)))%theta_begin= &
          nearest(h%frames(wrong_indices(size(wrong_indices)))%theta_begin,1d0)
      case(29)
        h%frames(wrong_indices(size(wrong_indices)))%wet_upper_begin_cm(1)= &
          nearest(h%frames(wrong_indices(size(wrong_indices)))%wet_upper_begin_cm(1),1d0)
      case(30);wrong_candidate%num_nodes=1
      case(31);deallocate(wrong_config%source_weights)
      case(32)
      case(33);deallocate(h%frames)
      case(34);wrong_indices=proof_indices(1)%candidate(:size(proof_indices(1)%candidate)-1)
      end select
    end associate
    if(memo_test==32)then
      call evaluate_cached_past_begins(empty_memo,wrong_candidate,wrong_config,memo_node,wrong_indices,memo_failure, &
        20000-proof_work)
    else
      call evaluate_cached_past_begins(past_memo,wrong_candidate,wrong_config,memo_node,wrong_indices,memo_failure, &
        20000-proof_work)
    endif
    proof_work=proof_work+memo_failure%work_used
    call require(.not.memo_failure%valid.and.memo_failure%hits==0.and.memo_failure%misses==0, &
      'wrong memo binding exposes no historical value')
    write(*,*)'PAST_MEMO_BINDING_REFUSED ',memo_test,memo_failure%work_used,memo_failure%status
  enddo
  wrong_candidate=proof_origin
  do proof_q=1,size(origin_indices)
    wrong_candidate%material_history%frames(origin_indices(proof_q))%capacity_begin_cm=1d0
    wrong_candidate%material_history%frames(origin_indices(proof_q))%capacity_end_cm=1d0
  enddo
  wrong_candidate%volume_domain_cp(1,1)=1d0
  call require(wrong_candidate%ready(),'declared structurally valid height-capacity negative control')
  call prepare_past_begin_cache(wrong_candidate,ref,1,proof_origin%material_history%accepted_day+dt,origin_indices, &
    cold_memo,cold_build,20000-proof_work)
  proof_work=proof_work+cold_build%work_used
  call require(.not.cold_build%valid.and..not.cold_memo%ready(),'height-capacity source context refused')
  wrong_candidate=proof_origin
  wrong_candidate%material_history%frames(origin_indices(2))%capacity_end_cm= &
    nearest(wrong_candidate%material_history%frames(origin_indices(2))%capacity_end_cm,1d0)
  wrong_candidate%material_history%frames(origin_indices(3))%capacity_begin_cm= &
    wrong_candidate%material_history%frames(origin_indices(2))%capacity_end_cm
  call require(wrong_candidate%ready(),'declared structurally valid nonconstant geometry control')
  call prepare_past_begin_cache(wrong_candidate,ref,1,proof_origin%material_history%accepted_day+dt,origin_indices, &
    cold_memo,cold_build,20000-proof_work)
  proof_work=proof_work+cold_build%work_used
  call require(.not.cold_build%valid.and..not.cold_memo%ready(),'nonconstant source context refused')
  write(*,*)'PAST_MEMO_CONTEXT_NEGATIVES_PASS'
  call prepare_past_begin_cache(proof_origin,ref,1,proof_origin%material_history%accepted_day+dt,origin_indices, &
    cold_memo,cold_build,memo_construct_work-1)
  proof_work=proof_work+cold_build%work_used
  call require(.not.cold_build%valid.and.cold_build%status==2.and..not.cold_memo%ready(), &
    'genuine context construction refusal')
  call prepare_past_begin_cache(proof_origin,ref,1,proof_origin%material_history%accepted_day+dt,origin_indices, &
    cold_memo,cold_build,20000-proof_work)
  proof_work=proof_work+cold_build%work_used
  call require(cold_build%valid.and.cold_memo%ready(),'fresh empty memo after refused construction')
  call evaluate_cached_past_begins(cold_memo,proof_candidate,ref,1,proof_indices(1)%candidate,memo_failure,memo_first_work-1)
  proof_work=proof_work+memo_failure%work_used
  call require(.not.memo_failure%valid.and.memo_failure%status==2.and.memo_failure%work_used==memo_first_work, &
    'genuine first miss batch refusal')
  call evaluate_cached_past_begins(cold_memo,proof_candidate,ref,1,proof_indices(1)%candidate,memo_values,20000-proof_work)
  proof_work=proof_work+memo_values%work_used
  call require(memo_values%valid.and.memo_values%misses==8.and.memo_values%hits==0, &
    'refused batch did not publish partial scratch memo values')
  call evaluate_cached_past_begins(past_memo,proof_candidate,ref,1,proof_indices(1)%candidate,memo_failure,memo_hit_work-1)
  proof_work=proof_work+memo_failure%work_used
  call require(.not.memo_failure%valid.and.memo_failure%status==2.and.memo_failure%work_used==memo_hit_work, &
    'genuine paid memo hit batch refusal')
  call evaluate_cached_past_begins(past_memo,proof_candidate,ref,1,proof_indices(1)%candidate,memo_values,20000-proof_work)
  proof_work=proof_work+memo_values%work_used
  call require(memo_values%valid.and.memo_values%hits==8.and.memo_values%misses==0,'valid original memo after negative controls')
  call require(after%macropore%same_values(proof_origin),'all memo probes preserve original accepted authority')
  write(*,*)'PAST_MEMO_PASS ',memo_construct_work,memo_first_work,memo_hit_work,proof_work
  write(*,*)'PAST_BEGIN_PREFIX_CONTRACT_PASS ',proof_work

contains

  subroutine same_files(a,b)
    character(*),intent(in)::a,b
    integer::sa,sb,unit
    integer(int8),allocatable::ba(:),bb(:)
    inquire(file=a,size=sa);inquire(file=b,size=sb)
    call require(sa>0.and.sa==sb,'complete accepted native size unchanged')
    allocate(ba(sa),bb(sb))
    open(newunit=unit,file=a,access='stream',form='unformatted',status='old');read(unit)ba;close(unit)
    open(newunit=unit,file=b,access='stream',form='unformatted',status='old');read(unit)bb;close(unit)
    call require(all(ba==bb),'complete accepted native bytes unchanged by trial')
  end subroutine
  subroutine no_macro_control()
    type(kernel_committed_state_t)::owner
    type(fmr_b110_physical_state_t)::base,end_state,untouched
    type(macropore_runtime_policy_t)::off
    base=initial;deallocate(base%macropore)
    p%macropore_active=.false.;deallocate(p%macropore)
    deallocate(forcing%macropore_top_input);template%optional_state_layout_id=0_int64
    call fmr_new_b110_committed_state(owner,5050303_int64,base,1d0,ok);call require(ok,'macro-free owner')
    call fresh%initialize(top)
    call fmr_capture_checkpoint(owner,checkpoint,ok);call require(ok,'macro-free checkpoint')
    call fresh%run_trial(column,template,p,owner,forcing,config,1d0,1d0+dt,checkpoint,result,candidate,diagnostics)
    call require(result%completed.and.result%mass%complete,'macro-free FMR trial')
    call require(abs(result%mass%residual)<2d-14,'macro-free mass')
    call get_state(owner,untouched)
    call require(all(untouched%pressure_head==base%pressure_head),'macro-free trial isolation')
    call fresh%commit_trial_candidate(owner,candidate,diagnostics,did_commit,status)
    call require(did_commit,'macro-free commit');call get_state(owner,end_state)
    call require(.not.allocated(end_state%macropore),'macro-free state has no material payload')
    call require(all(end_state%pressure_head==base%pressure_head).and. &
      all(end_state%water_content==base%water_content),'macro-free hydrostatic state exact')
    write(*,*)'FMR_MACRO_FREE_CONTROL_PASS ',diagnostics%headcalc_calls
  end subroutine
  subroutine refuse(t1,label,active)
    real(real64),intent(in)::t1
    character(*),intent(in)::label
    logical,intent(in)::active
    type(fmr_serialized_physical_observation_t)::obs
    character(2048)::before_path,after_path
    type(fmr_b110_physical_state_t)::unchanged
    call fmr_capture_checkpoint(committed,checkpoint,ok);call require(ok,'negative checkpoint')
    call backend%run_trial(column,template,p,committed,forcing,config,1d0,t1,checkpoint,result,candidate,diagnostics)
    obs=backend%observation()
    write(*,*)'FMR_REFUSAL ',label,result%status,diagnostics%headcalc_calls, &
      obs%macropore_material_work_used,obs%macropore_material_source_evaluations,obs%macropore_material_failure_stage
    call require(.not.result%completed.and..not.candidate%ready(),label)
    if(active)call require(diagnostics%headcalc_calls>0.and.obs%macropore_material_work_used>0,'active actual refusal')
    call get_state(committed,unchanged);call same(initial,unchanged,'negative leaves accepted state exact')
  end subroutine
  subroutine source_check()
    type(macropore_geometry_result_t)::geometry
    type(macropore_standard_storage_view_t)::view
    type(material_candidate_report_t)::report
    type(macropore_continuation_state_t)::trial
    type(macropore_growing_exchange_result_t)::exchange
    real(real64),allocatable::heads(:,:)
    real(real64)::stocks(1,n)
    integer::node
    call evaluate_macropore_geometry(p%macropore%geometry,physical%macropore%dynamic_volume_cp,geometry)
    stocks=physical%macropore%water_domain_cp;stocks(1,1)=stocks(1,1)+dt
    call build_macropore_active_continuation_candidate(physical%macropore,theta,theta,geometry,stocks,z,dz, &
      1d0+dt,ref,trial,view,heads,report)
    call require(report%valid,'direct source candidate')
    do node=1,n
      call evaluate_growing_history_exchange(trial,ref,node,1,physical%pressure_head(node),heads(1,node),k(node), &
        1.5d0,.33d0,xn,wn,exchange)
      write(*,*)'SOURCE_CHECK ',node,exchange%valid,exchange%status,exchange%work_used, &
        exchange%old_darcy_margin,exchange%cut_derivative_margin,exchange%old_support_min_age_days, &
        trial%material_history%common_reference(node),heads(1,node)
    enddo
  end subroutine
  subroutine require(condition,label)
    logical,intent(in)::condition
    character(*),intent(in)::label
    if(.not.condition)then
      write(*,*)'FMR_MATERIAL_FAIL ',label
      error stop 1
    endif
  end subroutine
  subroutine get_state(owner,value)
    type(kernel_committed_state_t),intent(in)::owner
    type(fmr_b110_physical_state_t),intent(out)::value
    class(transaction_state_t),allocatable::s
    logical::available
    call owner%snapshot(s,available);call require(available,'snapshot available')
    select type(s)
    type is(fmr_b110_physical_state_t)
      value=s
    class default
      error stop 'unexpected physical state'
    end select
  end subroutine
  subroutine same(a,b,label)
    type(fmr_b110_physical_state_t),intent(in)::a,b
    character(*),intent(in)::label
    call require(a%macropore%same_values(b%macropore),label)
    call require(all(transfer(a%pressure_head,[0_int64],n)==transfer(b%pressure_head,[0_int64],n)),label)
    call require(all(transfer(a%water_content,[0_int64],n)==transfer(b%water_content,[0_int64],n)),label)
  end subroutine
  subroutine trial_commit(worker,owner,t0)
    type(fmr_serialized_reference_backend_t),intent(inout)::worker
    type(kernel_committed_state_t),intent(inout)::owner
    real(real64),intent(in)::t0
    type(fmr_b110_physical_state_t)::before,unchanged
    type(fmr_serialized_physical_observation_t)::obs
    character(2048)::before_path,after_path
    call get_state(owner,before)
    call fmr_capture_checkpoint(owner,checkpoint,ok);call require(ok,'checkpoint')
    write(before_path,'(A,"/step",I3.3,"-before.bin")')trim(output),j
    write(after_path,'(A,"/step",I3.3,"-after.bin")')trim(output),j
    call write_fmr_macropore_material_restart(trim(before_path),column,template,p%parameter_set_id, &
      p%macropore,owner,status)
    call require(status==MACRO_FILE_OK,'complete before-trial native owner')
    call worker%run_trial(column,template,p,owner,forcing,config,t0,t0+dt,checkpoint,result,candidate,diagnostics)
    call write_fmr_macropore_material_restart(trim(after_path),column,template,p%parameter_set_id, &
      p%macropore,owner,status)
    call require(status==MACRO_FILE_OK,'complete after-trial native owner')
    call same_files(trim(before_path),trim(after_path))
    write(*,*)'REFINE_ADMISSION ',t0,t0+dt,result%status,result%completed,candidate%ready(),result%mass%complete, &
      diagnostics%max_temporal_indicator,diagnostics%min_accepted_substep_duration,diagnostics%max_accepted_substep_duration
    if(.not.result%completed)then
      call require(.not.candidate%ready(),'refused refinement exposes no candidate')
      call write_fmr_macropore_material_restart(trim(output)//'/refusal-owner.bin',column,template,p%parameter_set_id, &
        p%macropore,owner,status)
      call require(status==MACRO_FILE_OK,'refined refusal exact accepted owner')
    endif

    obs=worker%observation()
    write(*,*)'FMR_SOURCE ',obs%macropore_material_work_used,obs%macropore_material_source_evaluations, &
      obs%macropore_material_failure_stage,obs%solver_status,obs%solver_diagnostics%route
    write(*,*)'FMR_TRIAL ',result%status,result%completed,diagnostics%admission_rejections, &
      diagnostics%attempts,diagnostics%retries,diagnostics%headcalc_calls,result%mass%residual
    call require(result%status==CANONICAL_STATUS_COMPLETED.and.result%completed,'trial completed')
    call require(result%mass%complete.and.abs(result%mass%residual)<2d-14,'mass complete')
    call get_state(owner,unchanged);call same(before,unchanged,'trial leaves accepted authority unchanged')
    call worker%commit_trial_candidate(owner,candidate,diagnostics,did_commit,status)
    call require(did_commit,'commit candidate')
    call get_state(owner,unchanged)
    call require(unchanged%macropore%ready(),'refined accepted macro owner ready')
    call require(unchanged%macropore%material_history%accepted_day==t0+dt,'refined accepted physical clock')
    write(*,'(A,ES27.17,4ES27.17)')'ARRIVAL_FMR_STATE ',t0+dt,unchanged%pressure_head,unchanged%macropore%water_domain_cp
    do i=1,size(unchanged%macropore%material_history%closed_epochs)
      associate(c=>unchanged%macropore%material_history%closed_epochs(i))
        write(*,'(A,2I8,3ES27.17)')'ARRIVAL_FMR_CLOSED ',c%node,int(c%epoch_id),c%begin_day,c%end_day,c%reference
      end associate
    enddo
    do i=1,size(unchanged%macropore%material_history%frames)
      associate(f=>unchanged%macropore%material_history%frames(i))
        write(*,'(A,3I8,8ES27.17)')'ARRIVAL_FMR_FRAME ',i,f%node,int(f%activation_epoch),f%begin_day,f%end_day, &
          f%theta_begin,f%theta_end,f%capacity_begin_cm,f%capacity_end_cm,f%wet_upper_begin_cm,f%wet_upper_end_cm
      end associate
    enddo
  end subroutine
end program
