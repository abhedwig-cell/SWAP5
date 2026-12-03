program science03_two_sided_receipt20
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
  integer::i,node,nq,cap,view_work,unit,which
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
  call get_command_argument(5,arg);bounded=trim(arg)=='bounded'
  allocate(native_before(430))
  open(newunit=unit,file=trim(macro_path),status='old',access='stream',form='unformatted');read(unit)native_before;close(unit)
  call decode_macropore_material_words(native_before,accepted,ok)
  if(.not.ok.or..not.accepted%ready())error stop 'native S7macro decode'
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
  call receipt_controls()
  stop
  call locate_static_prefix_arrival(request,accepted,geometry,config,1d0,[1.5d0,1.5d0],[.33d0,.33d0], &
    xn,wn,sat,located,location,20000,bounded)
  write(*,*)'BOUNDED_LOCATION_STATUS ',bounded,which,location%valid,located%ready(),location%status, &
    trim(location%stage),location%work_used,location%enclosed_source_queries,location%uncertain_sign_fallbacks
  write(*,'(A,6ES27.17)')'BOUNDED_LOCATION_VALUES ',location%previous_day,location%end_day, &
    location%maximum_sign_error,location%last_evaluation_day,location%last_evaluation_residual,location%last_evaluation_error
  if(location%valid)then
    if(.not.located%ready().or..not.location%unique_boundary_root)error stop 'root certificate absent'
    call located%snapshot(active,decoded,left_matrix,right_matrix,rates_out,rows_out,right_rows_out,macro_out,inventory_out,ok)
    if(.not.ok.or.maxval(abs(rows_out))+location%preparation%left_source_error_cm>2d-15.or. &
      abs(macro_out)+location%preparation%left_source_error_cm>2d-15.or.abs(inventory_out)>2d-14)error stop 'same state gates'
    cap=location%work_used-1
    call locate_static_prefix_arrival(request,accepted,geometry,config,1d0,[1.5d0,1.5d0],[.33d0,.33d0], &
      xn,wn,sat,located_rejected,location_failure,cap,bounded)
    if(location_failure%valid.or.located_rejected%ready().or.location_failure%status/=2)error stop 'late budget refusal'
    write(*,*)'BOUNDED_LOCATION_LATE_REFUSAL ',cap,location_failure%work_used
  else
    if(located%ready())error stop 'failed locator published preparation'
    if(location%status/=2.and.location%stage/='boundary-source-sign-uncertain')error stop 'unexpected locator refusal'
  endif
  call encode_macropore_material_words(accepted,native_after,ok)
  if(.not.ok.or.any(native_after/=native_before))error stop 'locator mutated native owner'
  write(*,*)'BOUNDED_LOCATION_NATIVE_OWNER_EXACT'
contains
  subroutine receipt_controls()
    type(grown_arrival_context_t)::ctx
    type(material_age_cache_build_t)::built
    type(arrival_source_evaluation_t)::ticket
    type(arrival_source_result_t)::source,replayed,bad
    real(real64)::day,wet,inc(2),dmass
    integer::used,binding,source_work
    day=accepted%material_history%accepted_day+request%step_duration
    call hyd%evaluate_water_content_increment([0d0,request%base_state%pressure_head(2)],request%base_state%pressure_head, &
      config%theta_s,request%base_state%water_content,inc)
    dmass=sum(accepted%material_history%matrix_reference_volume_cm*inc)
    wet=(accepted%water_domain_cp(1,1)+(request%step_duration-dmass))/.05d0
    call prepare_grown_arrival_context(accepted,config,1,day,ctx,built,20000)
    if(.not.built%valid)error stop 'receipt context prepare'
    used=built%work_used
    call mint_arrival_source_evaluation(request,accepted,config,ctx,1,day,wet,1d0,1.5d0,xn,wn,used,20000,source,ticket,.true.,ARRIVAL_SOURCE_TWO_SIDED)
    used=used+source%work_used
    if(.not.source%valid.or..not.ticket%ready().or.source%two_sided_supports<1)error stop 'active bounded receipt mint'
    call consume_arrival_source_evaluation(ticket,request,accepted,config,ctx,1,day,wet,1d0,1.5d0,xn,wn, &
      used,20000-used,bad,binding,.false.)
    used=used+binding
    if(bad%valid.or.ticket%ready())error stop 'bounded ticket accepted as raw policy'
    call mint_arrival_source_evaluation(request,accepted,config,ctx,1,day,wet,1d0,1.5d0,xn,wn,used,20000,source,ticket,.true.,ARRIVAL_SOURCE_TWO_SIDED)
    used=used+source%work_used
    if(.not.source%valid.or..not.ticket%ready())error stop 'fresh bounded receipt after wrongpolicy'
    call consume_arrival_source_evaluation(ticket,request,accepted,config,ctx,1,day,wet,1d0,1.5d0,xn,wn, &
      used,20000-used,replayed,binding,.true.,ARRIVAL_SOURCE_TWO_SIDED)
    used=used+binding
    if(.not.replayed%valid.or.ticket%ready().or.replayed%rate/=source%rate.or.replayed%rate_error/=source%rate_error.or. &
      replayed%enclosed_supports/=source%enclosed_supports)error stop 'bounded receipt changed source/error'
    call consume_arrival_source_evaluation(ticket,request,accepted,config,ctx,1,day,wet,1d0,1.5d0,xn,wn, &
      used,20000-used,bad,binding,.true.,ARRIVAL_SOURCE_TWO_SIDED)
    used=used+binding
    if(bad%valid.or.ticket%ready())error stop 'receipt used twice'
    call mint_arrival_source_evaluation(request,accepted,config,ctx,1,day,wet,1d0,1.5d0,xn,wn,used,20000,source,ticket,.false.)
    used=used+source%work_used
    if(.not.source%valid.or..not.ticket%ready().or.source%enclosed_supports/=0)error stop 'raw fallback receipt mint'
    call consume_arrival_source_evaluation(ticket,request,accepted,config,ctx,1,day,wet,1d0,1.5d0,xn,wn, &
      used,20000-used,bad,binding,.true.,ARRIVAL_SOURCE_TWO_SIDED)
    used=used+binding
    if(bad%valid.or.ticket%ready())error stop 'raw ticket accepted as bounded policy'
    call mint_arrival_source_evaluation(request,accepted,config,ctx,1,day,wet,1d0,1.5d0,xn,wn,used,20000,source,ticket, &
      .true.,ARRIVAL_SOURCE_ONE_SIDED)
    used=used+source%work_used
    if(.not.source%valid.or..not.ticket%ready())error stop 'one sided comparison mint'
    call consume_arrival_source_evaluation(ticket,request,accepted,config,ctx,1,day,wet,1d0,1.5d0,xn,wn, &
      used,20000-used,bad,binding,.true.,ARRIVAL_SOURCE_TWO_SIDED)
    used=used+binding
    if(bad%valid.or.ticket%ready())error stop 'one sided ticket accepted as two sided'
    call mint_arrival_source_evaluation(request,accepted,config,ctx,1,day,wet,1d0,1.5d0,xn,wn,used,20000,bad,ticket, &
      .false.,ARRIVAL_SOURCE_TWO_SIDED)
    if(bad%valid.or.ticket%ready().or.bad%work_used/=0)error stop 'inconsistent source policy accepted'
    if(used>20000)error stop 'whole receipt unit budget'
    call encode_macropore_material_words(accepted,native_after,ok)
    if(.not.ok.or.any(native_after/=native_before))error stop 'receipt changed native owner'
    write(*,*)'TWO_SIDED_RECEIPT_POLICY_EXACT_ONESHOT_PASS ',used,replayed%enclosed_supports
  end subroutine
end program
