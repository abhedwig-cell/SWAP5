program science03_arrival_cold_probe
  use,intrinsic::iso_fortran_env,only:int64,real64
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
  real(real64),parameter::dt=2d0**(-15)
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
  character(2048)::path,mode,capsule,output
  type(kernel_committed_state_t)::cold_owner
  type(macropore_continuation_state_t)::closed_macro
  type(absorption_epoch_report_t)::epoch_report
  integer(int64)::read_parameter_id
  integer::law
  real(real64)::oldhead(n)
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
        call require(rr%valid,'initial reconstructed T');h%common_reference(i)=rr%reference
      enddo
    end associate
  end associate
  call require(physical%macropore%ready(),'ready owner')
  call close_macropore_absorption_epochs(physical%macropore,ref,physical%pressure_head, &
    physical%water_content,[.false.,.true.],closed_macro,epoch_report)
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
  select case(trim(mode))
  case('write-phase-carrier')
    ! Prescribed saturation-boundary carrier, not a solved hydraulic event.
    physical=initial;physical%pressure_head=0;physical%water_content=.405d0
    do i=1,size(physical%macropore%material_history%frames)
      physical%macropore%material_history%frames(i)%theta_end=.405d0
    enddo
    call close_macropore_absorption_epochs(physical%macropore,p%macropore%owned_material%reference, &
      physical%pressure_head,physical%water_content,[.false.,.true.],closed_macro,epoch_report)
    call require(epoch_report%valid,'phase carrier closure')
    physical%macropore=closed_macro
    call fmr_new_b110_committed_state(cold_owner,5050303_int64,physical,1d0,ok)
    call require(ok,'initialized phase carrier')
    call write_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_OK,'schema2 phase carrier file')
    write(*,*)'COLD_PHASE_CARRIER_WRITE_PASS ',epoch_report%work_used
  case('read-phase-carrier')
    call read_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_OK,'schema2 phase carrier fresh read')
    call get_state(cold_owner,after)
    call require(all(after%macropore%material_history%activation_epoch==0),'inactive phase retained')
    call fmr_capture_checkpoint(cold_owner,checkpoint,ok);call require(ok,'inactive checkpoint')
    call backend%run_trial(column,template,p,cold_owner,forcing,config,1d0,1d0+dt,checkpoint,result,candidate,diagnostics)
    call require(.not.result%completed.and..not.candidate%ready(),'active-only operator refuses inactive phase')
    call get_state(cold_owner,physical);call same(after,physical,'inactive refusal leaves owner exact')
    call write_fmr_macropore_material_restart(trim(output)//'/phase-restored.bin',column,template,p%parameter_set_id, &
      p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_OK,'inactive refusal/restoration output')
    write(*,*)'COLD_PHASE_CARRIER_READ_PASS'
  case('write')

    call fmr_capture_checkpoint(committed,checkpoint,ok);call require(ok,'arrival refusal checkpoint')
    call backend%run_trial(column,template,p,committed,forcing,config,1d0,1d0+dt,checkpoint,result,candidate,diagnostics, &
      trace_accepted_water_flux_substeps=.true.)
    call require(.not.result%completed.and..not.candidate%ready().and.diagnostics%admission_rejections>0, &
      'event route cannot inherit an accepted flux trace')
    call get_state(committed,after);call same(initial,after,'unsupported trace leaves owner exact')
    write(*,*)'ARRIVAL_FMR_UNQUALIFIED_TRACE_REFUSED'
    p%macropore%owned_material%work_limit=15689
    call backend%run_trial(column,template,p,committed,forcing,config,1d0,1d0+dt,checkpoint,result,candidate,diagnostics)
    block
      type(fmr_serialized_physical_observation_t)::failed_obs
      failed_obs=backend%observation()
      write(*,*)'ARRIVAL_FMR_LATE_REFUSAL ',result%completed,candidate%ready(),failed_obs%macropore_material_work_used, &
        failed_obs%macropore_material_failure_stage,failed_obs%solver_status,failed_obs%solver_diagnostics%linear_solves
    end block
    call require(.not.result%completed.and..not.candidate%ready(),'genuine FMR arrival budget refusal')
    call get_state(committed,after);call same(initial,after,'arrival FMR refusal restores owner')
    call backend%run_trial(column,template,p,committed,forcing,config,1d0,1d0+2*dt,checkpoint,result,candidate,diagnostics)
    call require(.not.result%completed.and..not.candidate%ready(),'genuine larger arrival refusal')
    call get_state(committed,after);call same(initial,after,'larger refusal restores owner')
    write(*,*)'ARRIVAL_FMR_LARGER_REFUSAL_AND_SMALLER_RETRY'
    p%macropore%owned_material%work_limit=20000
    call backend%run_trial(column,template,p,committed,forcing,config,1d0,1d0+dt/2,checkpoint,result,candidate,diagnostics)
    call require(.not.result%completed.and..not.candidate%ready(),'shorter full-half split remains unqualified')
    call get_state(committed,after);call same(initial,after,'shorter split refusal restores owner')
    block
      type(fmr_serialized_physical_observation_t)::short_obs
      short_obs=backend%observation()
      write(*,*)'ARRIVAL_FMR_SHORTER_SPLIT_UNQUALIFIED ',short_obs%macropore_material_work_used, &
        short_obs%macropore_material_failure_stage,short_obs%solver_status,short_obs%solver_diagnostics%route
    end block
    call trial_commit(backend,committed,1d0)
    call get_state(committed,after)
    call fmr_new_b110_committed_state(direct_owner,5050303_int64,initial,1d0,ok)
    call require(ok,'fresh direct smaller initial owner')
    call trial_commit(backend,direct_owner,1d0)
    call get_state(direct_owner,continued);call same(after,continued,'FMR direct smaller retry exact')
    write(*,*)'ARRIVAL_FMR_DIRECT_SMALLER_RETRY_EXACT'
    call write_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,committed,status)
    call require(status==MACRO_FILE_OK,'cold file write')
    call trial_commit(backend,committed,1d0+dt)
    call write_fmr_macropore_material_restart(trim(output)//'/direct.bin',column,template,p%parameter_set_id, &
      p%macropore,committed,status)
    call require(status==MACRO_FILE_OK,'direct continuation file')
    write(*,*)'COLD_WRITE_PASS'
  case('read')
    call read_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_OK,'cold file read into fresh owner')
    call trial_commit(backend,cold_owner,1d0+dt)
    call write_fmr_macropore_material_restart(trim(output)//'/restarted.bin',column,template,p%parameter_set_id, &
      p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_OK,'cold continued file')
    write(*,*)'COLD_READ_PASS'
  case('existing-target')
    call read_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,committed,status)
    call require(status==MACRO_FILE_INVALID,'existing owner refused')
    call get_state(committed,physical);call same(initial,physical,'existing owner remains exact')
    write(*,*)'COLD_REFUSAL_PASS ',status
  case('existing-file')
    call write_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,committed,status)
    call require(status==MACRO_FILE_IO,'existing file refused')
    write(*,*)'COLD_REFUSAL_PASS ',status
  case('unsupported-store')
    physical=initial;allocate(physical%micro_drought_factor_carry);physical%micro_drought_factor_carry=.75d0
    call fmr_new_b110_committed_state(cold_owner,5050303_int64,physical,1d0,ok)
    call require(ok,'unsupported physical fixture owner')
    call write_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_INVALID,'unsupported store not silently discarded')
    write(*,*)'COLD_REFUSAL_PASS ',status
  case default
    select case(trim(mode))
    case('wrong-parameter');read_parameter_id=read_parameter_id+1
    case('wrong-physics');p%macropore%owned_material%reference%physics_identity=1005
    case('wrong-rule');p%macropore%owned_material%reference%source_rule_identity=2000
    case('wrong-forcing');column%forcing_handle=column%forcing_handle+1
    case('wrong-template');template%physics_topology_id=template%physics_topology_id+1
    case('reject')
    case default
      error stop 'unknown cold probe mode'
    end select
    call read_fmr_macropore_material_restart(trim(capsule),column,template,read_parameter_id,p%macropore,cold_owner,status)
    call require(status/=MACRO_FILE_OK.and..not.cold_owner%ready(),'invalid capsule publishes no owner')
    write(*,*)'COLD_REFUSAL_PASS ',status
  end select

contains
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
    call get_state(owner,before)
    call fmr_capture_checkpoint(owner,checkpoint,ok);call require(ok,'checkpoint')
    call worker%run_trial(column,template,p,owner,forcing,config,t0,t0+dt,checkpoint,result,candidate,diagnostics)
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
    call require(all(unchanged%macropore%material_history%activation_epoch==0),'arrival closed phases preserved')
    call require(all(unchanged%water_content==.405d0),'arrival SAT stocks preserved')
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
