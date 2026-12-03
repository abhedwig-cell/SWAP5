program science03_two_sided_interval20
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


  type(arrival_interval_t)::whole,whole_failed,whole_retry,whole_direct
  type(arrival_interval_report_t)::rep,rep_failed,rep_retry,rep_direct
  type(macropore_continuation_state_t)::final_macro,retry_macro,direct_macro
  type(soil_water_physical_state_t)::final_matrix,retry_matrix,direct_matrix
  type(pooled_material_step_t)::cont
  real(real64)::mean_rate(2),whole_rows(2),whole_macro,whole_inventory,tbegin,tend,tarrival
  character(2048)::runmode,outdir,tag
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
  integer::i,node,nq,cap,view_work,unit,which,source_policy
  real(real64)::projection(5)
  integer(int64),allocatable::native_before(:),native_after(:)
  logical::bounded
  character(2048)::macro_path,matrix_path,arg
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
  call get_command_argument(2,macro_path);call get_command_argument(3,matrix_path)
  call get_command_argument(4,arg);read(arg,*)which
  call get_command_argument(5,arg);source_policy=ARRIVAL_SOURCE_ORIGINAL
  if(trim(arg)=='bounded')source_policy=ARRIVAL_SOURCE_ONE_SIDED
  if(trim(arg)=='two-sided')source_policy=ARRIVAL_SOURCE_TWO_SIDED
  bounded=source_policy/=ARRIVAL_SOURCE_ORIGINAL
  inquire(file=trim(macro_path),size=cap)
  if(cap<=0.or.mod(cap,8)/=0.or.cap>8*4194304)error stop 'component packet size contract'
  allocate(native_before(cap/8))
  open(newunit=unit,file=trim(macro_path),status='old',access='stream',form='unformatted');read(unit)native_before;close(unit)
  call decode_macropore_material_words(native_before,accepted,ok)
  if(.not.ok.or..not.accepted%ready())error stop 'native original/component macro decode'
  if(accepted%num_domains/=1.or.accepted%num_nodes/=2)error stop 'component topology'
  open(newunit=unit,file=trim(matrix_path),status='old',access='stream',form='unformatted');read(unit)projection;close(unit)
  request%base_state%pressure_head=projection(1:2);request%base_state%water_content=projection(3:4)
  request%base_state%groundwater_level=projection(5)
  call hyd%evaluate(request%base_state%pressure_head,root_water,k,capacity,dk)
  if(any(root_water/=request%base_state%water_content))error stop 'native matrix constitutive binding'
  request%step_duration=2d0**(-20)
  if(which==2)request%step_duration=request%step_duration/2
  config%physics_identity=1001;config%source_rule_identity=1002+nq
  config%height_cm=[1d0,1d0];config%diameter_cm=[10d0,10d0]
  config%theta_s=[.405d0,.405d0];config%theta_r=[.055d0,.055d0]
  config%sorptivity_max=[2.129973435840454d0,2.129973435840454d0]
  config%sorptivity_alpha=[.7873493975544719d0,.7873493975544719d0]
  config%nominal_wall_fraction=reshape([1d0,1d0],[1,n])
  sat%swsep=0;sat%horizontal_conductivity=[1d0,1d0];sat%wet_wall_conductance=[.12d0,.12d0]
  geometry%valid=.true.;geometry%num_domains=1;geometry%num_nodes=n;geometry%top_node=1
  geometry%volume_domain_cp=accepted%volume_domain_cp;geometry%total_volume_cp=[.05d0,.05d0]
  geometry%dynamic_volume_cp=[0d0,0d0];geometry%bottom_domain=[n]
  call get_command_argument(6,runmode);call get_command_argument(7,outdir)
  if(trim(runmode)=='read')then
    call continue_sat(accepted,request%base_state,'cold')
    write(*,*)'TWO_SIDED_INTERVAL_COMPONENT_COLD_PASS'
    stop
  endif
  call compose(request,workspace,20000,whole,rep)
  write(*,*)'TWO_SIDED_INTERVAL_STATUS ',which,source_policy,rep%valid,whole%ready(),rep%status,trim(rep%stage),rep%work_used
  if(source_policy/=ARRIVAL_SOURCE_TWO_SIDED)then
    if(rep%valid.or.whole%ready().or.rep%status/=2)error stop 'original source policy control changed'
  else
    if(.not.rep%valid.or..not.whole%ready())error stop 'full native interval still refused'
    if(.not.rep%phase_path%declared_history_ordered)error stop 'missing phase order'
    call whole%snapshot(final_macro,final_matrix,mean_rate,whole_rows,whole_macro,whole_inventory,tbegin,tend,tarrival,ok)
    if(.not.ok.or.tend/=accepted%material_history%accepted_day+request%step_duration)error stop 'whole interval time'
    if(maxval(abs(whole_rows))+rep%whole_source_error_cm>2d-15.or. &
      abs(whole_macro)+rep%whole_source_error_cm>2d-15.or.abs(whole_inventory)>2d-14)error stop 'whole uncertainty mass gate'
    call whole%event_snapshots(active,decoded,small_matrix,left_matrix,right_matrix,rates_out,rows_out,right_rows_out, &
      macro_out,inventory_out,ok)
    if(.not.ok)error stop 'event snapshots'
    write(*,'(A,5I8,2ES27.17)')'TWO_SIDED_INTERVAL_WORK ',rep%location%work_used,rep%phase_path%work_used, &
      rep%remainder_work,rep%work_used,rep%location%two_sided_source_queries,rep%whole_source_error_cm, &
      rep%location%preparation%left_source_error_cm
    write(*,'(A,9ES27.17)')'TWO_SIDED_INTERVAL_FINAL ',final_matrix%pressure_head,final_macro%water_domain_cp, &
      mean_rate,whole_rows,whole_macro
    call save_state(final_macro,final_matrix,'final')
    open(newunit=unit,file=trim(outdir)//'/interval-record.bin',status='new',access='stream',form='unformatted')
    write(unit)final_matrix%pressure_head,final_matrix%water_content,mean_rate,whole_rows,whole_macro,whole_inventory, &
      rep%whole_source_error_cm,tbegin,tend,tarrival,left_matrix%pressure_head,left_matrix%water_content, &
      rates_out,rep%location%preparation%left_source_error_cm
    close(unit)
    cap=rep%work_used-1
    call compose(request,workspace,cap,whole_failed,rep_failed)
    if(rep_failed%valid.or.whole_failed%ready().or.rep_failed%status/=2.or.rep_failed%work_used/=cap+1) &
      error stop 'true late whole interval refusal'
    call encode_macropore_material_words(accepted,native_after,ok)
    if(.not.ok.or.any(native_after/=native_before))error stop 'interval refusal changed accepted owner'
    if(which==1)then
      small=request;small%step_duration=small%step_duration/2
      call compose(small,workspace,20000,whole_retry,rep_retry)
      call compose(small,fresh,20000,whole_direct,rep_direct)
      if(.not.rep_retry%valid.or..not.rep_direct%valid)error stop 'smaller whole interval retry'
      call whole_retry%snapshot(retry_macro,retry_matrix,mean_rate,whole_rows,whole_macro,whole_inventory,tbegin,tend,tarrival,ok)
      call whole_direct%snapshot(direct_macro,direct_matrix,mean_rate,whole_rows,whole_macro,whole_inventory,tbegin,tend,tarrival,ok)
      if(.not.ok.or..not.retry_macro%same_values(direct_macro).or. &
        any(retry_matrix%pressure_head/=direct_matrix%pressure_head).or. &
        any(retry_matrix%water_content/=direct_matrix%water_content).or.rep_retry%work_used/=rep_direct%work_used) &
        error stop 'after refusal/direct whole retry differs'
      call save_state(retry_macro,retry_matrix,'retry')
      write(*,*)'TWO_SIDED_INTERVAL_REFUSAL_RETRY_PASS ',cap,rep_failed%work_used,rep_retry%work_used
    else
      write(*,*)'TWO_SIDED_INTERVAL_LATE_REFUSAL_PASS ',cap,rep_failed%work_used
    endif
    call continue_sat(final_macro,final_matrix,'direct')
  endif
  call encode_macropore_material_words(accepted,native_after,ok)
  if(.not.ok.or.any(native_after/=native_before))error stop 'whole interval changed accepted owner'
  write(*,*)'TWO_SIDED_INTERVAL_NATIVE_OWNER_EXACT'
contains
  subroutine compose(req,work,limit,out,report)
    type(soil_water_solve_request_t),intent(in)::req
    type(reference_richards_legacy_workspace_t),intent(inout)::work
    integer,intent(in)::limit
    type(arrival_interval_t),intent(out)::out
    type(arrival_interval_report_t),intent(out)::report
    call execute_arrival_material_interval(solver,work,req,accepted,geometry,config,1d0,[1.5d0,1.5d0], &
      [.33d0,.33d0],xn,wn,sat,out,report,limit,past_excess_policy=source_policy)
  end subroutine
  subroutine save_state(macro,matrix,label)
    type(macropore_continuation_state_t),intent(in)::macro
    type(soil_water_physical_state_t),intent(in)::matrix
    character(*),intent(in)::label
    integer(int64),allocatable::packet(:),back(:)
    type(macropore_continuation_state_t)::decoded_packet
    integer::io
    logical::valid
    call encode_macropore_material_words(macro,packet,valid)
    if(.not.valid)error stop 'whole interval macro encoding'
    call decode_macropore_material_words(packet,decoded_packet,valid)
    if(.not.valid.or..not.decoded_packet%same_values(macro))error stop 'whole interval codec roundtrip'
    open(newunit=io,file=trim(outdir)//'/'//label//'-macro.bin',status='new',access='stream',form='unformatted')
    write(io)packet;close(io)
    open(newunit=io,file=trim(outdir)//'/'//label//'-matrix.bin',status='new',access='stream',form='unformatted')
    write(io)matrix%pressure_head,matrix%water_content,matrix%groundwater_level;close(io)
  end subroutine
  subroutine continue_sat(base,physical,label)
    type(macropore_continuation_state_t),intent(in)::base
    type(soil_water_physical_state_t),intent(in)::physical
    character(*),intent(in)::label
    type(soil_water_solve_request_t)::next
    type(reference_richards_legacy_workspace_t)::newwork
    type(pooled_material_step_t)::step
    next=request;next%base_state=physical;next%step_duration=2d0**(-20)
    call execute_pooled_material_step(solver,newwork,next,base,geometry,config,1d0,[1.5d0,1.5d0], &
      [.33d0,.33d0],xn,wn,step,20000,sat)
    write(*,*)'TWO_SIDED_SAT_CONTINUATION ',step%valid,step%status,step%work_used,trim(step%failure_stage)
    if(.not.step%valid.or.step%work_used>20000)error stop 'native SAT continuation'
    call save_state(step%macro,step%matrix%candidate_state,label)
  end subroutine
end program
