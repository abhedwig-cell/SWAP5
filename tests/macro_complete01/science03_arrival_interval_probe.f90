program arrival_interval_probe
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
  use mod_macropore_arrival_interval
  use mod_macropore_arrival_phase_path
  use mod_macropore_arrival_location
  use mod_macropore_arrival_preparation
  use mod_macropore_arrival_source
  implicit none
  integer,parameter::n=2

  type arrival_diagnostic_t
    logical::valid=.false.
    integer::work=0,iterations=0,status=3
    real(real64)::day=0,duration=0,wet=0,lower_head=0,matrix_amount=0,residual=0,water_margin=0
    type(arrival_source_result_t)::source
  end type



  type(arrival_interval_t)::interval,interval_refused,interval_retry,interval_fresh,interval_boundary
  type(arrival_interval_report_t)::ireport,ifailure,iretry,ifresh,iboundary
  type(macropore_continuation_state_t)::final_macro,smacro,fmacro,boundary_macro
  type(soil_water_physical_state_t)::final_matrix,smatrix,fmatrix,boundary_matrix
  type(soil_water_physical_state_t)::initial_right_matrix
  type(arrival_phase_path_t)::wrong_path
  type(arrival_phase_path_report_t)::wrong_path_report
  real(real64)::mean_rate(2),whole_rows(2),whole_macro,whole_inventory,ibegin,iend,iarrival

  type(arrival_preparation_t)::located,located_rejected,located_retry,located_fresh
  type(arrival_location_report_t)::location,location_failure,location_retry,location_fresh

  type(arrival_preparation_t)::prepared,failed_preparation,retry_preparation,fresh_preparation
  type(arrival_preparation_report_t)::preport,failed_report,retry_report,fresh_report
  type(macropore_continuation_state_t)::left_macro,right_macro,small_right,fresh_right
  type(soil_water_physical_state_t)::left_matrix,right_matrix,small_matrix,fresh_matrix
  type(macropore_history_reference_config_t)::wrong_config
  real(real64)::rates_out(2),rows_out(2),right_rows_out(2),macro_out,inventory_out
  integer::total_limit

  type(arrival_diagnostic_t)::event,failed_event,retry_event,fresh_event
  type(arrival_source_result_t)::mean_control,zero_control,bad_source
  type(arrival_source_result_t)::whole_control
  type(macropore_material_frame_t),allocatable::event_frames(:)
  real(real64)::root_water(2),root_head(2),matrix_rows(2),inventory,fresh_clock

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
        if(node==2)f%theta_begin=.404d0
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
    [.false.,.true.],accepted,closed)
  if(.not.closed%valid)error stop "SAT fixture closure"
  snapshot=accepted
  sat%swsep=0;sat%horizontal_conductivity=[1d0,1d0];sat%wet_wall_conductance=[.12d0,.12d0]
  geometry%valid=.true.;geometry%num_domains=1;geometry%num_nodes=n;geometry%top_node=1
  geometry%volume_domain_cp=accepted%volume_domain_cp;geometry%total_volume_cp=[.05d0,.05d0]
  geometry%dynamic_volume_cp=[0d0,0d0];geometry%bottom_domain=[n]


  write(*,'(A,3ES27.17)')'ARRIVAL_SOURCE_WET_LAW ',hydpar%cofgen(41,1),hydpar%cofgen(42,1), &
    request%base_state%water_content(1)
  call solve_event(2d0**(-15),20000,event)
  if(.not.event%valid)then
    write(*,*)'ARRIVAL_DIAGNOSTIC_REFUSAL ',event%status,event%work,event%source%stage
    error stop 'selected arrival source/root diagnostic'
  endif
  if(.not.accepted%same_values(snapshot))error stop 'source/root changed accepted input'
  call solve_event(2d0**(-15),event%work-1,failed_event)
  if(failed_event%valid.or.failed_event%status/=2.or.failed_event%work/=event%work.or.failed_event%day/=0) &
    error stop 'actual whole diagnostic budget refusal'
  call solve_event(2d0**(-16),20000,retry_event)
  call solve_event(2d0**(-16),20000,fresh_event)
  if(.not.retry_event%valid.or..not.fresh_event%valid)error stop 'smaller diagnostic horizon'
  if(any(transfer([retry_event%day,retry_event%wet,retry_event%lower_head,retry_event%source%rate], &
     [0_int64],4)/=transfer([fresh_event%day,fresh_event%wet,fresh_event%lower_head,fresh_event%source%rate], &
     [0_int64],4)))error stop 'fresh smaller diagnostic'
  if(event%day/=retry_event%day)error stop 'canonical first representable event endpoint'
  write(*,'(A,3I8)')'ARRIVAL_SOURCE_BUDGET_RETRY_PASS ',event%work,failed_event%work,retry_event%work
  root_water=[.04d0+(event%duration-event%matrix_amount),.05d0]
  root_head=[0d0,event%lower_head]
  matrix_rows=[event%matrix_amount-event%duration*(.95d0*(event%lower_head-1)+event%source%rate), &
    -event%duration*(.95d0*(1-event%lower_head)+.12d0*(1+event%wet-event%lower_head-.5d0))]
  inventory=event%matrix_amount+sum(root_water-accepted%water_domain_cp(1,:))-event%duration
  if(maxval(abs(matrix_rows))>2d-15.or.abs(inventory)>2d-14)error stop 'actual native callback inventory'
  write(*,'(A,2I8,12ES27.17)')'ARRIVAL_SOURCE_ROOT ',event%work,event%iterations,event%day,event%duration, &
    event%wet,event%lower_head,event%matrix_amount,event%source%rate,event%source%reference, &
    event%source%old_excess,event%source%young_excess,event%source%cut,event%water_margin,event%residual
  write(*,'(A,3ES27.17)')'ARRIVAL_SOURCE_BALANCES ',matrix_rows,inventory
  write(*,'(A,6ES27.17)')'ARRIVAL_SOURCE_BOUNDS ',event%source%p1_end,event%source%p2_eta,event%source%p2_end, &
    event%source%mean_lower,event%source%negative_curvature,event%source%cut_margin
  call evaluate_arrival_front_source(accepted,config,1,event%day,event%wet,1d0,1.5d0,xn,wn,mean_control, &
    mean_fraction=2d0**(-40))
  if(.not.mean_control%valid.or.mean_control%mean_at_fraction<=0)error stop 'stable sub-ULP age control'
  call evaluate_arrival_front_source(accepted,config,1,event%day,.04d0/.05d0,1d0,1.5d0,xn,wn,zero_control)
  if(.not.zero_control%valid.or..not.zero_control%no_growth.or.zero_control%young_excess/=0)error stop 'exact no-growth source'
  call evaluate_arrival_front_source(accepted,config,1,event%day,event%wet,1d0,1.5d0,xn,wn,bad_source, &
    mean_control%work_used-1,2d0**(-40))
  if(bad_source%valid.or.bad_source%work_used/=mean_control%work_used)error stop 'actual stable mean budget refusal'
  write(*,'(A,3I8,5ES27.17)')'ARRIVAL_SOURCE_CONTROLS ',mean_control%work_used,zero_control%work_used,bad_source%work_used, &
    mean_control%mean_at_fraction,zero_control%rate,zero_control%reference,zero_control%old_excess,mean_control%rate
  call evaluate_arrival_front_source(accepted,config,1,1d0+2d0**(-20), &
    (.04d0+(2d0**(-20)-event%matrix_amount))/.05d0,1d0,1.5d0,xn,wn,whole_control)
  if(.not.whole_control%valid.or..not.whole_control%whole_young_phi)error stop 'whole-Phi bound control'
  write(*,'(A,I8,7ES27.17)')'ARRIVAL_SOURCE_WHOLE_PHI ',whole_control%work_used,1d0+2d0**(-20), &
    (.04d0+(2d0**(-20)-event%matrix_amount))/.05d0,whole_control%reference,whole_control%rate, &
    whole_control%old_excess,whole_control%young_excess,whole_control%cut
  ! Build only a source diagnostic trial. This is not a HeadCalc candidate.
  active=accepted
  associate(h=>active%material_history)
    allocate(event_frames(size(h%frames)+2));event_frames(:size(h%frames))=h%frames
    do node=1,2
      associate(f=>event_frames(size(h%frames)+node))
        f%node=node;f%frame_id=size(h%frames)+node;f%activation_epoch=h%activation_epoch(node)
        f%begin_day=h%accepted_day;f%end_day=event%day
        f%theta_begin=request%base_state%water_content(node);f%theta_end=.405d0
        f%capacity_begin_cm=[.05d0];f%capacity_end_cm=[.05d0]
        f%wet_lower_begin_cm=[0d0];f%wet_lower_end_cm=[0d0]
        f%wet_upper_begin_cm=[accepted%water_domain_cp(1,node)/.05d0]
        f%wet_upper_end_cm=[root_water(node)/.05d0]
      end associate
    enddo
    call move_alloc(event_frames,h%frames);h%accepted_day=event%day;h%revision=h%revision+1
    active%water_domain_cp=reshape(root_water,[1,2])
    call evaluate_history_reference(h,config,1,event%day,2d-15,reference)
    if(.not.reference%valid)error stop 'fresh raw boundary source reference'
    h%common_reference(1)=reference%reference;fresh_clock=reference%reference
    if(abs(fresh_clock-event%source%reference)>128*epsilon(1d0)*abs(fresh_clock))error stop 'boundary reference consistency'
  end associate
  if(.not.active%ready())error stop 'source-only boundary trial ready'
  call export_source_context(active)
  call evaluate_arrival_front_source(active,config,1,event%day+2d0**(-20),event%wet,1d0,1.5d0,xn,wn,bad_source)
  if(bad_source%valid.or.trim(bad_source%stage)/='static-prefix-contract')error stop 'nonstatic prefix guessed'
  call encode_macropore_material_words(active,words,ok)
  if(.not.ok)error stop 'actual source-only boundary capsule'
  open(newunit=i,file=trim(path)//'.source-left.bin',access='stream',form='unformatted',status='replace',action='write')
  write(i)words;close(i)
  call close_macropore_absorption_epochs(active,config,root_head,[.405d0,.405d0],[.true.,.false.],decoded,closed)
  if(.not.closed%valid.or..not.decoded%ready())error stop 'source-only close transform'
  if(any(decoded%water_domain_cp/=active%water_domain_cp))error stop 'closure changed stocks'
  if(any(decoded%material_history%activation_epoch/=0))error stop 'diagnostic closure missed upper epoch'
  call encode_macropore_material_words(decoded,words,ok)
  if(.not.ok)error stop 'actual source-only closed capsule'
  call decode_macropore_material_words(words,active,ok)
  if(.not.ok.or..not.active%same_values(decoded))error stop 'source-only codec roundtrip'
  open(newunit=i,file=trim(path)//'.source-closed.bin',access='stream',form='unformatted',status='replace',action='write')
  write(i)words;close(i)
  if(.not.accepted%same_values(snapshot))error stop 'diagnostic closure mutated accepted owner'

  request%boundary%top_flux=0;request%boundary%bottom_flux=0;request%step_duration=event%duration
  call prepare(request,config,event%work,20000,prepared,preport)
  write(*,*)'ARRIVAL_PREPARATION_STATUS ',preport%valid,preport%work_used,preport%stage,preport%right_work
  if(.not.prepared%ready().or..not.preport%valid)error stop 'typed arrival preparation'
  if(.not.accepted%same_values(snapshot))error stop 'preparation mutated accepted owner'
  call prepared%snapshot(left_macro,right_macro,left_matrix,right_matrix,rates_out,rows_out,right_rows_out, &
    macro_out,inventory_out,ok)
  if(.not.ok)error stop 'preparation snapshot'
  if(any(left_matrix%pressure_head/=[0d0,event%lower_head]))error stop 'terminal left head identity'
  if(any(right_macro%water_domain_cp/=left_macro%water_domain_cp))error stop 'zero time closure stocks'
  if(right_macro%material_history%accepted_day/=event%day)error stop 'auxiliary scratch clock leaked'
  if(any(right_macro%material_history%activation_epoch/=0))error stop 'closed right epochs'
  if(any(left_macro%material_history%activation_epoch/=[1,0]))error stop 'left epoch preservation'
  write(*,'(A,3I8)')'ARRIVAL_PREPARATION_WORK ',event%work,preport%work_used,preport%right_work
  write(*,'(A,2ES27.17)')'ARRIVAL_PREPARATION_RIGHT ',right_matrix%pressure_head
  write(*,'(A,8ES27.17)')'ARRIVAL_PREPARATION_BALANCES ',rows_out,right_rows_out,rates_out,macro_out,inventory_out
  write(*,'(A,6I8)')'ARRIVAL_PREPARATION_RIGHT_DIAGNOSTICS ',preport%right_diagnostics%headcalc_calls, &
    preport%right_diagnostics%nonlinear_iterations,preport%right_diagnostics%linear_solves, &
    preport%right_diagnostics%jacobian_builds,preport%right_diagnostics%backtracking_attempts, &
    preport%right_diagnostics%alternative_solver_calls
  ! Independent actual native zero-storage solve, outside the prepared
  ! physical proposal. Its scratch time/history is never copied back.
  big=request;big%base_state=left_matrix
  call execute_pooled_material_step(solver,fresh,big,right_macro,geometry,config,0d0,[1.5d0,1.5d0], &
    [.33d0,.33d0],xn,wn,continued,saturated=sat)
  if(.not.continued%valid.or.any(continued%macro%water_domain_cp/=right_macro%water_domain_cp)) &
    error stop 'independent native zero-storage constraint'
  if(maxval(abs(continued%matrix%candidate_state%pressure_head-right_matrix%pressure_head))>2d-15) &
    error stop 'actual native right pressure disagrees'
  write(*,'(A,I8,2ES27.17)')'ARRIVAL_PREPARATION_NATIVE_RIGHT_CHECK ',continued%work_used, &
    continued%matrix%candidate_state%pressure_head
  big%step_duration=2*request%step_duration
  call execute_pooled_material_step(solver,fresh,big,right_macro,geometry,config,0d0,[1.5d0,1.5d0], &
    [.33d0,.33d0],xn,wn,continued,saturated=sat)
  if(.not.continued%valid.or.any(continued%macro%water_domain_cp/=right_macro%water_domain_cp)) &
    error stop 'independent doubled scratch duration'
  if(maxval(abs(continued%matrix%candidate_state%pressure_head-right_matrix%pressure_head))>2d-15) &
    error stop 'auxiliary clock changed right pressure'
  write(*,'(A,I8,2ES27.17)')'ARRIVAL_PREPARATION_NATIVE_DOUBLE_CLOCK_CHECK ',continued%work_used, &
    continued%matrix%candidate_state%pressure_head
  total_limit=preport%work_used-1
  call solve_event(2d0**(-15),total_limit,failed_event)
  if(.not.failed_event%valid)error stop 'root prefix before genuine preparation refusal'
  call prepare(request,config,failed_event%work,total_limit,failed_preparation,failed_report)
  if(failed_report%valid.or.failed_preparation%ready().or.failed_report%status/=2.or. &
    failed_report%work_used/=total_limit+1)error stop 'late preparation budget refusal'
  call failed_preparation%snapshot(active,decoded,small_matrix,fresh_matrix,rates_out,rows_out,right_rows_out, &
    macro_out,inventory_out,ok)
  if(ok.or.active%ready().or.decoded%ready())error stop 'refused preparation leaked snapshot'
  call solve_event(2d0**(-16),20000,retry_event)
  small=request;small%step_duration=retry_event%duration
  call prepare(small,config,retry_event%work,20000,retry_preparation,retry_report)
  call solve_event(2d0**(-16),20000,fresh_event)
  call prepare(small,config,fresh_event%work,20000,fresh_preparation,fresh_report)
  if(.not.retry_preparation%ready().or..not.fresh_preparation%ready())error stop 'smaller preparation retry'
  call retry_preparation%snapshot(active,small_right,left_matrix,small_matrix,rates_out,rows_out,right_rows_out, &
    macro_out,inventory_out,ok)
  call fresh_preparation%snapshot(active,fresh_right,left_matrix,fresh_matrix,rates_out,rows_out,right_rows_out, &
    macro_out,inventory_out,ok)
  if(.not.small_right%same_values(fresh_right).or.any(small_matrix%pressure_head/=fresh_matrix%pressure_head).or. &
     retry_report%work_used/=fresh_report%work_used)error stop 'fresh direct smaller preparation identity'
  write(*,'(A,3I8)')'ARRIVAL_PREPARATION_REFUSAL_RETRY ',total_limit,failed_report%work_used,retry_report%work_used
  wrong_config=config;wrong_config%source_rule_identity=wrong_config%source_rule_identity+1
  call prepare(request,wrong_config,0,20000,failed_preparation,failed_report)
  if(failed_report%valid.or.failed_preparation%ready())error stop 'wrong source identity admitted'
  big=request;big%step_duration=2*event%duration
  call prepare(big,config,0,20000,failed_preparation,failed_report)
  if(failed_report%valid.or.failed_preparation%ready())error stop 'wrong endpoint admitted'
  big=request;big%base_state%water_content(1)=nearest(big%base_state%water_content(1),-1d0)
  call prepare(big,config,0,20000,failed_preparation,failed_report)
  if(failed_report%valid.or.failed_preparation%ready())error stop 'wrong accepted theta admitted'
  big=request;big%base_state%pressure_head(1)=0
  call prepare(big,config,0,20000,failed_preparation,failed_report)
  if(failed_report%valid.or.failed_preparation%ready())error stop 'wrong initial phase admitted'
  qdra(1,1)=1d-8
  call prepare(request,config,0,20000,failed_preparation,failed_report)
  if(failed_report%valid.or.failed_preparation%ready())error stop 'nonzero external source admitted'
  qdra=0
  if(.not.accepted%same_values(snapshot))error stop 'controls changed owner'
  call encode_macropore_material_words(right_macro,words,ok)
  if(.not.ok)error stop 'prepared right codec'
  call decode_macropore_material_words(words,decoded,ok)
  if(.not.ok.or..not.decoded%same_values(right_macro))error stop 'prepared right roundtrip'
  open(newunit=i,file=trim(path)//'.prepared-right.bin',access='stream',form='unformatted',status='replace')
  write(i)words;close(i)

  big=request;big%step_duration=2d0**(-15)
  call locate(big,20000,located,location)
  write(*,*)'ARRIVAL_LOCATION_STATUS ',location%valid,location%stage,location%work_used
  if(.not.location%valid.or..not.located%ready())error stop 'native location preparation'
  if(.not.location%unique_boundary_root.or.location%trajectory_ordering_proven)error stop 'location claim scope'
  if(location%end_day/=event%day.or.location%previous_day/=nearest(event%day,-1d0)) &
    error stop 'diagnostic versus native boundary-root endpoint'
  call located%snapshot(active,decoded,left_matrix,small_matrix,rates_out,rows_out,right_rows_out,macro_out,inventory_out,ok)
  if(.not.ok.or..not.decoded%same_values(right_macro).or.any(small_matrix%pressure_head/=right_matrix%pressure_head)) &
    error stop 'native location versus typed prepared state'
  write(*,'(A,3I8,5ES27.17)')'ARRIVAL_LOCATION_ROOT ',location%root_work,location%work_used,location%iterations, &
    location%previous_day,location%end_day,location%previous_residual,location%residual,location%water_margin
  cap=location%work_used-1
  call locate(big,cap,located_rejected,location_failure)
  if(location_failure%valid.or.located_rejected%ready().or.location_failure%status/=2.or. &
    location_failure%work_used/=cap+1)error stop 'combined native late refusal'
  if(.not.accepted%same_values(snapshot))error stop 'native location rollback'
  small=big;small%step_duration=2d0**(-16)
  call locate(small,20000,located_retry,location_retry)
  call locate(small,20000,located_fresh,location_fresh)
  if(.not.location_retry%valid.or..not.location_fresh%valid)error stop 'native smaller horizon retry'
  call located_retry%snapshot(active,small_right,left_matrix,small_matrix,rates_out,rows_out,right_rows_out, &
    macro_out,inventory_out,ok)
  call located_fresh%snapshot(active,fresh_right,left_matrix,fresh_matrix,rates_out,rows_out,right_rows_out, &
    macro_out,inventory_out,ok)
  if(.not.small_right%same_values(fresh_right).or.any(small_matrix%pressure_head/=fresh_matrix%pressure_head).or. &
    location_retry%work_used/=location_fresh%work_used.or.location_retry%end_day/=location_fresh%end_day) &
    error stop 'native fresh direct retry'
  write(*,'(A,3I8)')'ARRIVAL_LOCATION_REFUSAL_RETRY ',cap,location_failure%work_used,location_retry%work_used
  small=big;small%step_duration=2d0**(-20)
  call locate(small,20000,located_rejected,location_failure)
  if(location_failure%valid.or.located_rejected%ready().or.trim(location_failure%stage)/='boundary-root-not-bracketed') &
    error stop 'invented out-of-horizon arrival'
  if(.not.accepted%same_values(snapshot))error stop 'native location controls changed owner'

  big=request;big%step_duration=2d0**(-15)
  call composed(big,20000,interval,ireport)
  write(*,*)'ARRIVAL_INTERVAL_STATUS ',ireport%valid,ireport%work_used,ireport%stage
  if(.not.ireport%valid.or..not.interval%ready())error stop 'whole native event interval'
  if(.not.ireport%phase_path%declared_history_ordered)error stop 'missing declared history order'
  call interval%snapshot(final_macro,final_matrix,mean_rate,whole_rows,whole_macro,whole_inventory,ibegin,iend,iarrival,ok)
  if(.not.ok.or.iend/=1d0+big%step_duration.or.iarrival/=event%day)error stop 'whole interval time ownership'
  if(.not.accepted%same_values(snapshot))error stop 'whole interval mutated accepted input'
  write(*,'(A,5I8)')'ARRIVAL_INTERVAL_WORK ',ireport%location%root_work,ireport%location%work_used, &
    ireport%phase_path%work_used,ireport%remainder_work,ireport%work_used
  write(*,'(A,3ES27.17)')'ARRIVAL_INTERVAL_PHASE_PATH ',ireport%phase_path%lower_pressure_bound, &
    ireport%phase_path%initial_row,ireport%phase_path%projected_row
  write(*,'(A,6ES27.17)')'ARRIVAL_INTERVAL_FINAL ',final_matrix%pressure_head,final_macro%water_domain_cp,mean_rate
  write(*,'(A,4ES27.17)')'ARRIVAL_INTERVAL_BALANCES ',whole_rows,whole_macro,whole_inventory
  write(*,'(A,5I8)')'ARRIVAL_INTERVAL_DIAGNOSTICS ',ireport%linear_solves,ireport%phase_path%linear_solves, &
    ireport%remainder_diagnostics%headcalc_calls,ireport%remainder_diagnostics%linear_solves, &
    ireport%remainder_diagnostics%nonlinear_iterations
  call interval%event_snapshots(active,decoded,initial_right_matrix,left_matrix,right_matrix, &
    rates_out,rows_out,right_rows_out,macro_out,inventory_out,ok)
  if(.not.ok)error stop 'private event snapshots'
  write(*,'(A,2ES27.17)')'ARRIVAL_INTERVAL_INITIAL_RIGHT ',initial_right_matrix%pressure_head
  active=accepted;active%water_domain_cp(1,1)=nearest(active%water_domain_cp(1,1),1d0)
  call prepare_arrival_phase_path(big,active,config,sat,[1.5d0,1.5d0],located,0,wrong_path,wrong_path_report)
  if(wrong_path%ready().or.wrong_path_report%valid)error stop 'phase path bound to wrong accepted stock'
  small=big;small%base_state%pressure_head(1)=nearest(small%base_state%pressure_head(1),1d0)
  call prepare_arrival_phase_path(small,accepted,config,sat,[1.5d0,1.5d0],located,0,wrong_path,wrong_path_report)
  if(wrong_path%ready().or.wrong_path_report%valid)error stop 'phase path bound to wrong accepted pressure bits'
  qdra(1,1)=1d-8
  call prepare_arrival_phase_path(big,accepted,config,sat,[1.5d0,1.5d0],located,0,wrong_path,wrong_path_report)
  if(wrong_path%ready().or.wrong_path_report%valid)error stop 'state-independent zero source profile'
  qdra=0
  cap=ireport%work_used-1
  call composed(big,cap,interval_refused,ifailure)
  if(ifailure%valid.or.interval_refused%ready().or.ifailure%status/=2.or.ifailure%work_used/=cap+1) &
    error stop 'late whole interval refusal'
  call interval_refused%snapshot(active,small_matrix,mean_rate,whole_rows,whole_macro,whole_inventory, &
    ibegin,iend,iarrival,ok)
  if(ok.or.active%ready())error stop 'whole refused interval leaked state'
  small=big;small%step_duration=2d0**(-16)
  call composed(small,20000,interval_retry,iretry)
  call composed(small,20000,interval_fresh,ifresh)
  if(.not.iretry%valid.or..not.ifresh%valid)error stop 'whole interval smaller retry'
  call interval_retry%snapshot(smacro,smatrix,mean_rate,whole_rows,whole_macro,whole_inventory,ibegin,iend,iarrival,ok)
  call interval_fresh%snapshot(fmacro,fmatrix,mean_rate,whole_rows,whole_macro,whole_inventory,ibegin,iend,iarrival,ok)
  if(.not.smacro%same_values(fmacro).or.any(smatrix%pressure_head/=fmatrix%pressure_head).or. &
    iretry%work_used/=ifresh%work_used)error stop 'whole interval fresh direct smaller identity'
  write(*,'(A,3I8)')'ARRIVAL_INTERVAL_REFUSAL_RETRY ',cap,ifailure%work_used,iretry%work_used
  ! Native full versus two physical halves. The first half contains the same
  ! event; the second half uses the unchanged all-SAT material owner.
  small=big;small%base_state=smatrix;small%step_duration=2d0**(-16)
  call execute_pooled_material_step(solver,fresh,small,smacro,geometry,config,1d0,[1.5d0,1.5d0], &
    [.33d0,.33d0],xn,wn,continued,saturated=sat)
  if(.not.continued%valid)error stop 'native second half after arrival'
  if(maxval(abs(continued%macro%water_domain_cp-final_macro%water_domain_cp))>2d-15.or. &
     maxval(abs(continued%matrix%candidate_state%pressure_head-final_matrix%pressure_head))>2d-15) &
    error stop 'native full versus two half physical endpoints'
  if(any(continued%macro%material_history%closed_epochs%reference/=final_macro%material_history%closed_epochs%reference)) &
    error stop 'full versus two half closed source memory'
  write(*,'(A,I8,4ES27.17)')'ARRIVAL_INTERVAL_TWO_HALVES ',continued%work_used, &
    continued%macro%water_domain_cp-final_macro%water_domain_cp, &
    continued%matrix%candidate_state%pressure_head-final_matrix%pressure_head
  small=big;small%step_duration=event%duration
  call composed(small,20000,interval_boundary,iboundary)
  if(.not.iboundary%valid.or.iboundary%remainder_work/=0)error stop 'exact boundary interval'
  call interval_boundary%snapshot(boundary_macro,boundary_matrix,mean_rate,whole_rows,whole_macro,whole_inventory, &
    ibegin,iend,iarrival,ok)
  if(.not.boundary_macro%same_values(right_macro).or.any(boundary_matrix%pressure_head/=right_matrix%pressure_head)) &
    error stop 'exact boundary versus qualified native preparation'
  write(*,'(A,I8)')'ARRIVAL_INTERVAL_BOUNDARY_ONLY ',iboundary%work_used
  if(.not.accepted%same_values(snapshot))error stop 'whole interval controls changed accepted owner'
  call encode_macropore_material_words(final_macro,words,ok)
  if(.not.ok)error stop 'whole interval final codec'
  call decode_macropore_material_words(words,decoded,ok)
  if(.not.ok.or..not.decoded%same_values(final_macro))error stop 'whole interval final codec roundtrip'
  open(newunit=i,file=trim(path)//'.interval-final.bin',access='stream',form='unformatted',status='replace')
  write(i)words;close(i)
  write(*,'(A)')'ARRIVAL_INTERVAL_NATIVE_COMPOSITION_AND_ROLLBACK_RETRY_PASS_NO_FMR_ADMISSION'



contains



  subroutine composed(req,limit,out,rep)
    type(soil_water_solve_request_t),intent(in)::req
    integer,intent(in)::limit
    type(arrival_interval_t),intent(out)::out
    type(arrival_interval_report_t),intent(out)::rep
    call execute_arrival_material_interval(solver,workspace,req,accepted,geometry,config,1d0,[1.5d0,1.5d0], &
      [.33d0,.33d0],xn,wn,sat,out,rep,limit)
  end subroutine

  subroutine locate(req,limit,out,rep)
    type(soil_water_solve_request_t),intent(in)::req
    integer,intent(in)::limit
    type(arrival_preparation_t),intent(out)::out
    type(arrival_location_report_t),intent(out)::rep
    call locate_static_prefix_arrival(req,accepted,geometry,config,1d0,[1.5d0,1.5d0], &
      [.33d0,.33d0],xn,wn,sat,out,rep,limit)
  end subroutine

  subroutine prepare(req,cfg,prior,limit,out,rep)
    type(soil_water_solve_request_t),intent(in)::req
    type(macropore_history_reference_config_t),intent(in)::cfg
    integer,intent(in)::prior,limit
    type(arrival_preparation_t),intent(out)::out
    type(arrival_preparation_report_t),intent(out)::rep
    call prepare_static_prefix_arrival(req,accepted,geometry,cfg,1d0,[1.5d0,1.5d0], &
      [.33d0,.33d0],xn,wn,sat,prior,out,rep,limit)
  end subroutine

  subroutine export_source_context(trial)
    type(macropore_continuation_state_t),intent(in)::trial
    integer::u,j,ic
    open(newunit=u,file=trim(path)//'.context.txt',status='replace',action='write')
    write(u,*)1,2,size(config%source_nodes),0
    write(u,'(*(ES26.17,1X))')event%day,0d0,event%source%reference,1d0,10d0,.95d0,.405d0,.055d0, &
      config%sorptivity_max(1),config%sorptivity_alpha(1),2d-15
    write(u,*)1d0
    do j=1,size(config%source_nodes)
      write(u,'(*(ES26.17,1X))')config%source_nodes(j),config%source_weights(j)
    enddo
    do ic=1,size(trial%material_history%frames)
      associate(f=>trial%material_history%frames(ic))
        if(f%node/=1)cycle
        write(u,'(*(ES26.17,1X))')f%begin_day,f%end_day,f%theta_begin,f%theta_end
        write(u,'(*(ES26.17,1X))')f%capacity_begin_cm,f%capacity_end_cm,f%wet_upper_begin_cm,f%wet_upper_end_cm
      end associate
    enddo
    write(u,'(*(ES26.17,1X))')0d0,event%wet,1d0,1.5d0,.33d0,root_water(1),.95d0*.405d0, &
      .95d0*request%base_state%water_content(1),.04d0,0d0,0d0,event%duration
    write(u,*)size(xn)
    do j=1,size(xn)
      write(u,'(*(ES26.17,1X))')xn(j),wn(j)
    enddo
    close(u)
  end subroutine
  subroutine solve_event(horizon,limit,out)
    real(real64),intent(in)::horizon
    integer,intent(in)::limit
    type(arrival_diagnostic_t),intent(out)::out
    real(real64)::hh(2),tt(2),kk(2),cc(2),dd(2),inc(2),dmass,lo,hi,mid,rl,rh,rm,z,hs,age0,alpha,A,gamma,phi_upper,qmin,margin
    integer::used,it
    logical::alive
    type(arrival_source_result_t)::r,upper_source
    out=arrival_diagnostic_t();used=4;alive=.true.
    if(limit<4.or.limit>20000)return
    hh=[0d0,.5d0]
    call hyd%evaluate(hh,tt,kk,cc,dd)
    call hyd%evaluate_water_content_increment(hh,request%base_state%pressure_head,tt,request%base_state%water_content,inc)
    if(any(tt/=.405d0).or.any(kk/=1))return
    dmass=.95d0*sum(inc)
    lo=1d0+dmass
    if(lo-1d0<dmass)lo=nearest(lo,1d0)
    hi=1d0+horizon
    call event_value(lo,dmass,limit,used,rl,z,hs,r,alive)
    if(.not.alive)then
      out%work=used;out%status=r%status;out%source=r;return
    endif
    write(*,'(A,4ES27.17)')'ARRIVAL_SOURCE_LOWER ',lo,rl,r%old_excess,r%young_excess
    call event_value(hi,dmass,limit,used,rh,z,hs,upper_source,alive)
    if(.not.alive)then
      out%work=used;out%status=upper_source%status;out%source=upper_source;return
    endif
    if(rl<=0.or.rh>=0)return
    write(*,'(A,8ES27.17)')'ARRIVAL_SOURCE_UPPER ',hi,rh,z,upper_source%reference,upper_source%rate, &
      upper_source%old_excess,upper_source%young_excess,upper_source%cut
    alpha=config%sorptivity_alpha(1);age0=accepted%material_history%accepted_day-accepted%material_history%activation_begin_day(1)
    gamma=4*sqrt(.95d0)/10
    A=gamma*config%sorptivity_max(1)/(config%theta_s(1)-config%theta_r(1))**alpha
    phi_upper=A*upper_source%reference**alpha/(2*sqrt(age0))*(1+128*epsilon(1d0))
    hs=(.95d0+.12d0*(1+.04d0/.05d0-.5d0))/(.95d0+.12d0)
    qmin=(.95d0*(hs-1)+.12d0*(.04d0/.05d0)**2/2)*(1-128*epsilon(1d0))
    margin=qmin-(hi-1)*(.04d0/.05d0)*phi_upper/(2*age0)
    if(margin<=0.or.hi-1>=2*(alpha-.5d0)*age0/alpha)return
    do it=1,64
      if(hi-lo<=spacing(lo))exit
      mid=lo+(hi-lo)/2
      if(mid==lo.or.mid==hi)exit
      call event_value(mid,dmass,limit,used,rm,z,hs,r,alive)
      if(.not.alive)then
        out%work=used;out%status=r%status;out%source=r;return
      endif
      if(rm>0)then
        lo=mid;rl=rm
      else
        hi=mid;rh=rm
      endif
    enddo
    if(it>64)return
    call event_value(hi,dmass,limit,used,rh,z,hs,r,alive)
    out%work=used;out%source=r
    if(.not.alive)then
      out%status=r%status;return
    endif
    if(abs(rh)>2d-15)return
    out%valid=.true.;out%status=1;out%iterations=it;out%day=hi;out%duration=hi-1
    out%wet=z;out%lower_head=hs;out%matrix_amount=dmass;out%residual=rh;out%water_margin=margin
  end subroutine
    subroutine event_value(day,dmass,limit,used,res,z,hs,sr,alive)
      real(real64),intent(in)::day,dmass
      integer,intent(in)::limit
      integer,intent(inout)::used
      logical,intent(out)::alive
      real(real64),intent(out)::res,z,hs
      type(arrival_source_result_t),intent(out)::sr
      real(real64)::dt
      integer::remaining
      res=0;z=0;hs=0;alive=.true.
      if(limit-used<=4)then
        used=limit+1;sr=arrival_source_result_t();sr%status=2;alive=.false.;return
      endif
      used=used+4;dt=day-1
      z=(.04d0+(dt-dmass))/.05d0
      hs=(.95d0+.12d0*(1+z-.5d0))/(.95d0+.12d0)
      remaining=limit-used
      call evaluate_arrival_front_source(accepted,config,1,day,z,1d0,1.5d0,xn,wn,sr,remaining)
      used=used+sr%work_used
      if(.not.sr%valid)then
        alive=.false.;return
      endif
      res=dmass-dt*(.95d0*(hs-1)+sr%rate)
    end subroutine
end program
