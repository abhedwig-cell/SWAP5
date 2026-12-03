program science03_current_reference_receipt20
  use mod_macropore_current_reference_receipt
  use mod_macropore_past_begin_cache
  use mod_macropore_history_prefix_cache
  use mod_macropore_material_age_cache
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
  use mod_macropore_continuation_state,only:macropore_continuation_state_t,macropore_material_history_t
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
  type(macropore_continuation_state_t)::point_origin,point_candidate,point_mid
  type(macropore_geometry_result_t)::point_geometry
  type(macropore_standard_storage_view_t)::point_view
  type(material_candidate_report_t)::point_built
  type(material_node_frame_index_t),allocatable::point_indices(:)
  type(material_age_cache_t)::point_prefix
  type(material_age_cache_build_t)::point_cache_build
  type(past_begin_cache_t)::point_memo
  type(past_begin_report_t)::point_memo_build
  type(macropore_growing_exchange_result_t)::point_full,point_cold,point_warm
  real(real64),allocatable::point_heads(:,:)
  real(real64)::point_data(16),point_water(1,2),point_fields(13),other_fields(13)
  integer,allocatable::point_old_indices(:)
  integer::point_work=0,point_case,point_count,point_unit
  character(2048)::point_input
  type(current_reference_receipt_t)::new_receipt,trial_receipt,empty_receipt
  type(current_reference_receipt_report_t)::new_report,advance_report
  type(current_reference_indices_t)::new_groups(2),two_groups(2)
  type(macropore_material_history_t)::new_history,bad_history,two_history,unchanged_history
  type(macropore_history_reference_config_t)::bad_config
  type(macropore_history_reference_result_t)::source_clock,received_clock
  integer::new_prefix,new_mint_work,new_bind_work,new_case,negative_count=0,new_node,bad_prefix,bad_node
  integer,allocatable::bad_indices(:)
  real(real64)::bad_day,bad_tolerance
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
  point_geometry%valid=.true.;point_geometry%num_domains=1;point_geometry%num_nodes=n;point_geometry%top_node=1
  point_geometry%volume_domain_cp=proof_origin%volume_domain_cp;point_geometry%total_volume_cp=[.05d0,.05d0]
  point_geometry%dynamic_volume_cp=[0d0,0d0];point_geometry%bottom_domain=[n]
  call get_command_argument(5,point_input)
  open(newunit=point_unit,file=trim(point_input),status='old',action='read')
  do point_case=1,3
    read(point_unit,*)point_data
    if(point_case<=2)then
      point_origin=proof_origin
    else
      point_origin=point_mid
    endif
    call require(point_origin%material_history%accepted_day==point_data(1),'actual logged source begin')
    call require(all(point_origin%water_domain_cp==reshape(point_data(11:12),[1,2])),'actual logged source stocks')
    point_count=0
    do i=1,size(point_origin%material_history%frames)
      if(point_origin%material_history%frames(i)%node==1.and. &
        point_origin%material_history%frames(i)%activation_epoch==point_origin%material_history%activation_epoch(1)) &
        point_count=point_count+1
    enddo
    if(allocated(point_old_indices))deallocate(point_old_indices)
    allocate(point_old_indices(point_count));j=0
    do i=1,size(point_origin%material_history%frames)
      if(point_origin%material_history%frames(i)%node/=1.or. &
        point_origin%material_history%frames(i)%activation_epoch/=point_origin%material_history%activation_epoch(1))cycle
      j=j+1;point_old_indices(j)=i
    enddo
    call build_history_prefix_age_cache(point_origin,ref,1,point_data(2),.5d0,2d-15,point_prefix,point_cache_build, &
      20000-point_work,point_old_indices,point_data(5))
    point_work=point_work+point_cache_build%work_used
    call require(point_cache_build%valid,'actual original prefix age rule')
    call prepare_past_begin_cache(point_origin,ref,1,point_data(2),point_old_indices,point_memo,point_memo_build, &
      20000-point_work)
    point_work=point_work+point_memo_build%work_used
    call require(point_memo_build%valid.and.point_memo%ready(),'actual original memo context')
    point_water=reshape(point_data(13:14),[1,2])
    call build_macropore_active_continuation_candidate(point_origin,point_data(5:6),point_data(9:10),point_geometry, &
      point_water,z,dz,point_data(2),ref,point_candidate,point_view,point_heads,point_built,20000-point_work,point_indices, &
      allow_inactive_saturated=.true.)
    point_work=point_work+point_built%work_used
    call require(point_built%valid,'original builder at actual ordinary coupled endpoint')
    do new_node=1,2
      new_groups(new_node)%frames=point_indices(new_node)%candidate
    enddo
    new_history=point_candidate%material_history
    call evaluate_history_reference(new_history,ref,1,point_data(2),2d-15,source_clock, &
      20000-point_work,new_groups(1)%frames)
    point_work=point_work+source_clock%work_used
    call require(source_clock%valid,'original current source query')
    call build_current_reference_receipt(new_history,ref,new_groups,point_work,new_receipt,new_report,20000-point_work)
    point_work=point_work+new_report%work_used;new_mint_work=new_report%work_used
    call require(new_report%valid.and.new_receipt%ready(),'fresh source receipt minted')
    call require(transfer(new_report%maximum_reference_error,0_int64)==transfer(source_clock%error_allowance,0_int64), &
      'builder maximum reference uncertainty retained exactly')
    call require(new_history%same_values(point_candidate%material_history),'fresh batch publishes exact original reference')
    new_prefix=point_work
    if(point_case==1)then
      do new_case=1,32
        bad_history=new_history;bad_config=ref;bad_indices=new_groups(1)%frames
        bad_day=point_data(2);bad_tolerance=2d-15;bad_node=1;bad_prefix=new_prefix
        select case(new_case)
        case(1);bad_history%physics_identity=bad_history%physics_identity+1
        case(2);bad_history%source_rule_identity=bad_history%source_rule_identity+1
        case(3);bad_history%lineage_id=bad_history%lineage_id+1
        case(4);bad_history%revision=bad_history%revision+1
        case(5);bad_history%accepted_day=bad_history%accepted_day+dt
        case(6);bad_history%activation_epoch(1)=bad_history%activation_epoch(1)+1
        case(7);bad_history%activation_begin_day(1)=1d-8
        case(8);bad_history%matrix_reference_volume_cm(1)=.94d0
        case(9);bad_history%common_reference(1)=bad_history%common_reference(1)+1d-10
        case(10);bad_history%frames(1)%theta_begin=bad_history%frames(1)%theta_begin-1d-8
        case(11);bad_history%frames(1)%wet_upper_begin_cm(1)=.79d0
        case(12);bad_history%frames(1)%capacity_begin_cm(1)=.049d0
        case(13);bad_config%physics_identity=bad_config%physics_identity+1
        case(14);bad_config%source_rule_identity=bad_config%source_rule_identity+1
        case(15);bad_config%theta_s(1)=.406d0
        case(16);bad_config%theta_r(1)=.056d0
        case(17);bad_config%sorptivity_max(1)=2d0
        case(18);bad_config%sorptivity_alpha(1)=.78d0
        case(19);bad_config%height_cm(1)=1.01d0
        case(20);bad_config%diameter_cm(1)=10.1d0
        case(21);bad_config%nominal_wall_fraction(1,1)=.99d0
        case(22);bad_config%source_nodes(1)=bad_config%source_nodes(1)+1d-8
        case(23);bad_config%source_weights(1)=bad_config%source_weights(1)+1d-8
        case(24);deallocate(bad_config%theta_s)
        case(25);bad_node=0
        case(26);bad_node=2
        case(27);bad_indices(1)=2
        case(28);bad_day=bad_day+dt
        case(29);bad_tolerance=1d-15
        case(30);bad_prefix=bad_prefix+1
        case(31);bad_history%schema=1
        case(32);bad_history%closed_epochs(1)%reference=bad_history%closed_epochs(1)%reference+1d-10
        end select
        trial_receipt=new_receipt
        call consume_current_reference_receipt(trial_receipt,bad_history,bad_config,bad_node,bad_indices,bad_day, &
          bad_tolerance,bad_prefix,received_clock,20000-point_work)
        point_work=point_work+received_clock%work_used
        call require(.not.received_clock%valid.and..not.trial_receipt%ready(),'wrong current receipt binding refused')
        negative_count=negative_count+1
      enddo
    endif
    trial_receipt=new_receipt
    call consume_current_reference_receipt(trial_receipt,new_history,ref,1,new_groups(1)%frames,point_data(2), &
      2d-15,new_prefix,received_clock,20000-point_work)
    point_work=point_work+received_clock%work_used;new_bind_work=received_clock%work_used
    call require(received_clock%valid,'exact current receipt consumed')
    call require(transfer(received_clock%reference,0_int64)==transfer(source_clock%reference,0_int64).and. &
      transfer(received_clock%error_allowance,0_int64)==transfer(source_clock%error_allowance,0_int64), &
      'fresh reference and error integerwords exact')
    call consume_current_reference_receipt(trial_receipt,new_history,ref,1,new_groups(1)%frames,point_data(2), &
      2d-15,new_prefix+new_bind_work,received_clock,20000-point_work)
    point_work=point_work+received_clock%work_used
    call require(.not.received_clock%valid.and..not.trial_receipt%ready(),'consumed receipt cannot replay')
    trial_receipt=new_receipt
    call consume_current_reference_receipt(trial_receipt,new_history,ref,1,new_groups(1)%frames,point_data(2), &
      2d-15,new_prefix,received_clock,new_bind_work-1)
    point_work=point_work+received_clock%work_used
    call require(.not.received_clock%valid.and.received_clock%status==2,'true receipt binding budget refusal')
    bad_history=point_candidate%material_history;bad_history%common_reference=0;unchanged_history=bad_history
    call build_current_reference_receipt(bad_history,ref,new_groups,point_work,trial_receipt,new_report,new_mint_work-1)
    point_work=point_work+new_report%work_used
    call require(.not.new_report%valid.and.new_report%status==2.and..not.trial_receipt%ready(), &
      'true receipt constructor budget refusal')
    call require(bad_history%same_values(unchanged_history),'failed batch publishes no partial common reference')
    write(*,*)'CURRENT_RECEIPT_CASE ',point_case,new_mint_work,new_bind_work, &
      transfer(source_clock%reference,0_int64),transfer(source_clock%error_allowance,0_int64)

    call bind_b110_default_mvg_provider(hyd,hp,point_data(2)-point_data(1))
    call hyd%evaluate(point_data(7:8),theta,k,cap,dk);point_work=point_work+2
    call require(all(theta==point_data(9:10)),'actual native endpoint constitutive tuple')
    call evaluate_growing_history_exchange(point_candidate,ref,1,1,point_data(7),point_heads(1,1),k(1),1.5d0,.33d0, &
      xn,wn,point_full,20000-point_work,point_prefix,point_indices(1)%candidate)
    point_work=point_work+point_full%work_used
    call require(point_full%valid,'original complete fresh same-state exchange')
    call require(point_full%rate_cm_per_day==point_data(15),'actual model logged point flux exact')
    call evaluate_growing_history_exchange(point_candidate,ref,1,1,point_data(7),point_heads(1,1),k(1),1.5d0,.33d0, &
      xn,wn,point_cold,20000-point_work,point_prefix,point_indices(1)%candidate,point_memo)
    point_work=point_work+point_cold%work_used
    call evaluate_growing_history_exchange(point_candidate,ref,1,1,point_data(7),point_heads(1,1),k(1),1.5d0,.33d0, &
      xn,wn,point_warm,20000-point_work,point_prefix,point_indices(1)%candidate,point_memo)
    point_work=point_work+point_warm%work_used
    call require(point_cold%valid.and.point_warm%valid,'complete cold and warm same-state exchange')
    point_fields=physical_fields(point_full);other_fields=physical_fields(point_cold)
    call require(all(transfer(point_fields,[0_int64],13)==transfer(other_fields,[0_int64],13)), &
      'cold memo preserves every physical source and uncertainty word')
    other_fields=physical_fields(point_warm)
    call require(all(transfer(point_fields,[0_int64],13)==transfer(other_fields,[0_int64],13)), &
      'warm memo preserves every physical source and uncertainty word')
    call require(point_full%birth_queries==point_cold%birth_queries.and.point_full%birth_queries==point_warm%birth_queries, &
      'physical support query count preserved')
    call require(point_cold%work_used>point_full%work_used.and.point_warm%work_used<point_full%work_used, &
      'cold original queries paid and warm historical-only reuse active')
    write(*,'(A,I4,13ES27.17)')'PAST_POINT_PHYSICS ',point_case,point_fields
    write(*,'(A,5I8)')'PAST_POINT_WORK ',point_case,point_full%work_used,point_cold%work_used,point_warm%work_used,point_work
    if(point_case==2)point_mid=point_candidate
    call require(after%macropore%same_values(proof_origin),'original source authority unchanged by exchange')
  enddo
  ! Two active cells: the first result remains valid after a second actual source query.
  two_history=proof_origin%material_history
  two_history%frames=two_history%frames(:2);two_history%accepted_day=1;two_history%activation_epoch=1
  two_history%common_reference=0
  deallocate(two_history%closed_epochs);allocate(two_history%closed_epochs(0))
  two_groups(1)%frames=[1];two_groups(2)%frames=[2]
  call require(two_history%ready(),'original raw two-active initial history')
  call build_current_reference_receipt(two_history,ref,two_groups,point_work,new_receipt,new_report,20000-point_work)
  point_work=point_work+new_report%work_used;new_prefix=point_work
  call require(new_report%valid,'two active source queries minted atomically')
  trial_receipt=new_receipt
  call advance_current_reference_receipt(trial_receipt,new_prefix-1,advance_report,20000-point_work)
  point_work=point_work+advance_report%work_used
  call require(.not.advance_report%valid.and..not.trial_receipt%ready(),'advance cannot roll paid prefix backward')
  trial_receipt=new_receipt
  call advance_current_reference_receipt(trial_receipt,new_prefix,advance_report,0)
  point_work=point_work+advance_report%work_used
  call require(.not.advance_report%valid.and.advance_report%status==2.and..not.trial_receipt%ready(), &
    'zero remaining advance genuinely work refuses')
  call consume_current_reference_receipt(empty_receipt,two_history,ref,1,two_groups(1)%frames,1d0,2d-15, &
    new_prefix,received_clock,20000-point_work)
  point_work=point_work+received_clock%work_used
  call require(.not.received_clock%valid.and.received_clock%status==3,'empty receipt supplies no value')
  trial_receipt=new_receipt
  call consume_current_reference_receipt(trial_receipt,two_history,ref,1,two_groups(1)%frames,1d0,2d-15, &
    new_prefix,received_clock,0)
  point_work=point_work+received_clock%work_used
  call require(.not.received_clock%valid.and.received_clock%status==2.and..not.trial_receipt%ready(), &
    'zero remaining consumer genuinely work refuses')
  bad_history=two_history;bad_history%common_reference=0;unchanged_history=bad_history
  bad_config=ref;bad_config%theta_s(2)=.1d0
  call build_current_reference_receipt(bad_history,bad_config,two_groups,point_work,trial_receipt,new_report, &
    20000-point_work)
  point_work=point_work+new_report%work_used
  call require(.not.new_report%valid.and.new_report%source_work>0.and..not.trial_receipt%ready(), &
    'later source failure after earlier actual source query refuses complete batch')
  call require(bad_history%same_values(unchanged_history),'second source failure leaves earlier common reference exact')
  call build_current_reference_receipt(bad_history,ref,two_groups,point_work,trial_receipt,new_report,0)
  point_work=point_work+new_report%work_used
  call require(.not.new_report%valid.and.new_report%status==2.and..not.trial_receipt%ready(), &
    'zero remaining constructor genuinely work refuses')
  call require(bad_history%same_values(unchanged_history),'zero budget constructor owner exact')
  trial_receipt=new_receipt;bad_config=ref
  deallocate(bad_config%nominal_wall_fraction);allocate(bad_config%nominal_wall_fraction(2,2))
  bad_config%nominal_wall_fraction=1
  call consume_current_reference_receipt(trial_receipt,two_history,bad_config,1,two_groups(1)%frames,1d0,2d-15, &
    new_prefix,received_clock,20000-point_work)
  point_work=point_work+received_clock%work_used
  call require(.not.received_clock%valid.and..not.trial_receipt%ready(),'wrong config rank2 shape refuses safely')
  write(*,*)'CURRENT_RECEIPT_EXTRA_GUARDS_PASS'

  do new_node=1,2
    call evaluate_history_reference(two_history,ref,new_node,1d0,2d-15,source_clock, &
      20000-point_work,two_groups(new_node)%frames)
    point_work=point_work+source_clock%work_used
    call consume_current_reference_receipt(new_receipt,two_history,ref,new_node,two_groups(new_node)%frames, &
      1d0,2d-15,new_prefix,received_clock,20000-point_work)
    point_work=point_work+received_clock%work_used;new_prefix=new_prefix+received_clock%work_used
    call require(received_clock%valid.and.source_clock%valid,'each active node gets its own fresh result once')
    call require(transfer(source_clock%reference,0_int64)==transfer(received_clock%reference,0_int64).and. &
      transfer(source_clock%error_allowance,0_int64)==transfer(received_clock%error_allowance,0_int64), &
      'two-active result and error integerwords exact')
    if(new_node==1)then
      ! Three explicitly charged diagnostic bookkeeping stages between consumers.
      point_work=point_work+3;new_prefix=new_prefix+3
      call advance_current_reference_receipt(new_receipt,new_prefix,advance_report,20000-point_work)
      point_work=point_work+advance_report%work_used;new_prefix=new_prefix+advance_report%work_used
      call require(advance_report%valid,'paid between-node advance')
    endif
  enddo
  call require(negative_count==32,'all wrongbinding controls exercised')
  write(*,*)'CURRENT_RECEIPT_UNIT_PASS ',point_work,negative_count
  close(point_unit)
  write(*,*)'PAST_POINT_SOURCE_EQUIVALENCE_PASS ',point_work

contains
  function physical_fields(r) result(fields)
    type(macropore_growing_exchange_result_t),intent(in)::r
    real(real64)::fields(13)
    fields=[r%reference,r%rate_cm_per_day,r%rate_cache_error_cm_per_day,r%darcy_rate_cm_per_day, &
      r%young_excess_cm_per_day,r%initial_excess_cm_per_day,r%past_excess_cm_per_day,r%clock_derivative_upper, &
      r%old_darcy_margin,r%cut_derivative_margin,r%cut_root_age,r%old_support_min_age_days,r%old_cut_derivative_margin]
  end function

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
