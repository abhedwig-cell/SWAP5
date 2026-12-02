program source_receipt_probe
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
  type(arrival_source_evaluation_t)::evaluation,gold,empty_evaluation,copy_evaluation
  type(grown_arrival_context_t)::evaluation_context,other_context,empty_context
  type(material_age_cache_build_t)::evaluation_build,other_build
  type(arrival_source_result_t)::minted,fresh_source,consumed,bad_result
  type(arrival_preparation_t)::ordinary_prepared,owned_prepared,late_prepared
  type(arrival_preparation_report_t)::ordinary_report,owned_report,late_report
  type(macropore_continuation_state_t)::ordinary_left,ordinary_right,owned_left,owned_right
  type(soil_water_physical_state_t)::ordinary_lmatrix,ordinary_rmatrix,owned_lmatrix,owned_rmatrix
  real(real64)::point_day,point_wet,point_theta(2),point_increment(2),native_mass,point_h(2)
  real(real64)::ordinary_values(9),owned_values(9)
  integer::mint_end,binding_work,test_case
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



  request%boundary%top_flux=0;request%boundary%bottom_flux=0;request%step_duration=2d0**(-17)
  call execute_pooled_material_step(solver,workspace,request,accepted,geometry,config,1d0,[1.5d0,1.5d0], &
    [.33d0,.33d0],xn,wn,direct,20000,sat)
  write(*,*)'GROWN_PREFIX_STATUS ',direct%valid,direct%work_used,direct%failure_stage
  if(.not.direct%valid)error stop 'original ordinary first half'
  if(.not.accepted%same_values(snapshot))error stop 'first half mutated origin'
  accepted=direct%macro;request%base_state=direct%matrix%candidate_state;snapshot=accepted;before=request
  write(*,'(A,8ES27.17)')'GROWN_PREFIX ',accepted%material_history%accepted_day,request%base_state%pressure_head, &
    request%base_state%water_content,accepted%water_domain_cp,accepted%material_history%common_reference(1)
  call encode_macropore_material_words(accepted,words,ok)
  if(.not.ok)error stop 'original grown prefix encoding'
  open(newunit=i,file=trim(path)//'.grown-prefix.bin',access='stream',form='unformatted',status='replace')
  write(i)words;close(i)

  point_day=1.00000910517328068d0
  big=request;big%step_duration=point_day-accepted%material_history%accepted_day
  point_h=[0d0,request%base_state%pressure_head(2)]
  call request%evaluation%constitutive%evaluate(point_h,point_theta,k,capacity,dk)
  call request%evaluation%constitutive%evaluate_water_content_increment(point_h,request%base_state%pressure_head, &
    point_theta,request%base_state%water_content,point_increment)
  native_mass=sum(accepted%material_history%matrix_reference_volume_cm*point_increment)
  point_wet=(accepted%water_domain_cp(1,1)+(big%step_duration-native_mass))/accepted%volume_domain_cp(1,1)* &
    config%height_cm(1)
  call prepare_grown_arrival_context(accepted,config,1,accepted%material_history%accepted_day+request%step_duration, &
    evaluation_context,evaluation_build,20000)
  call check(evaluation_build%valid,'source context')
  call mint_arrival_source_evaluation(big,accepted,config,evaluation_context,1,point_day,point_wet,1d0,1.5d0,xn,wn, &
    evaluation_build%work_used,20000,minted,evaluation)
  call check(minted%valid.and.evaluation%ready(),'fresh source receipt minted')
  mint_end=evaluation_build%work_used+minted%work_used;gold=evaluation
  call evaluate_grown_arrival_front_source(accepted,config,1,point_day,point_wet,1d0,1.5d0,xn,wn, &
    fresh_source,20000,evaluation_context)
  call check(fresh_source%valid.and.same_physics(minted,fresh_source),'mint uses exact fresh native source')
  call consume_arrival_source_evaluation(evaluation,big,accepted,config,evaluation_context,1,point_day,point_wet, &
    1d0,1.5d0,xn,wn,mint_end,20000-mint_end,consumed,binding_work)
  call check(consumed%valid.and..not.evaluation%ready().and.binding_work==5,'one consumed paid source')
  call check(same_physics(minted,consumed),'consumed source exact')
  do test_case=1,35
    call bad_binding(test_case)
  enddo
  copy_evaluation=gold
  call mint_arrival_source_evaluation(big,accepted,config,evaluation_context,1,point_day,point_wet,1d0,1.5d0,xn,wn, &
    evaluation_build%work_used,mint_end-1,bad_result,copy_evaluation)
  call check(.not.bad_result%valid.and.bad_result%status==2.and..not.copy_evaluation%ready(), &
    'genuine late mint invalidates prior receipt')
  call prepare_static_prefix_arrival(big,accepted,geometry,config,1d0,[1.5d0,1.5d0],[.33d0,.33d0],xn,wn, &
    sat,mint_end,ordinary_prepared,ordinary_report,20000,evaluation_context)
  copy_evaluation=gold
  call prepare_static_prefix_arrival(big,accepted,geometry,config,1d0,[1.5d0,1.5d0],[.33d0,.33d0],xn,wn, &
    sat,mint_end,owned_prepared,owned_report,20000,evaluation_context,copy_evaluation)
  call check(ordinary_report%valid.and.owned_report%valid.and..not.copy_evaluation%ready(),'both preparations valid')
  call ordinary_prepared%snapshot(ordinary_left,ordinary_right,ordinary_lmatrix,ordinary_rmatrix, &
    ordinary_values(1:2),ordinary_values(3:4),ordinary_values(5:6),ordinary_values(7),ordinary_values(8),ok)
  call check(ok,'ordinary snapshots')
  call owned_prepared%snapshot(owned_left,owned_right,owned_lmatrix,owned_rmatrix, &
    owned_values(1:2),owned_values(3:4),owned_values(5:6),owned_values(7),owned_values(8),ok)
  call check(ok,'owned snapshots')
  ordinary_values(9)=ordinary_report%left_source_error_cm;owned_values(9)=owned_report%left_source_error_cm
  call check(ordinary_left%same_values(owned_left).and.ordinary_right%same_values(owned_right),'exact macro owners')
  call check(all(transfer(ordinary_values,[0_int64],9)==transfer(owned_values,[0_int64],9)), &
    'exact source, rows, raw reference, closure and independent inventory')
  call check(all(transfer([ordinary_lmatrix%pressure_head,ordinary_rmatrix%pressure_head, &
      ordinary_lmatrix%water_content,ordinary_rmatrix%water_content,ordinary_lmatrix%ponding_depth, &
      ordinary_rmatrix%ponding_depth,ordinary_lmatrix%groundwater_level,ordinary_rmatrix%groundwater_level], &
      [0_int64],12)==transfer([owned_lmatrix%pressure_head,owned_rmatrix%pressure_head, &
      owned_lmatrix%water_content,owned_rmatrix%water_content,owned_lmatrix%ponding_depth, &
      owned_rmatrix%ponding_depth,owned_lmatrix%groundwater_level,owned_rmatrix%groundwater_level], &
      [0_int64],12)),'exact matrix owner bits')
  copy_evaluation=gold;cap=owned_report%work_used-1
  call prepare_static_prefix_arrival(big,accepted,geometry,config,1d0,[1.5d0,1.5d0],[.33d0,.33d0],xn,wn, &
    sat,mint_end,late_prepared,late_report,cap,evaluation_context,copy_evaluation)
  call check(.not.late_report%valid.and.late_report%status==2.and.late_report%work_used==cap+1.and. &
    .not.late_prepared%ready().and..not.copy_evaluation%ready(),'genuine late preparation no candidate/receipt')
  call check(accepted%same_values(snapshot),'all source ownership probes preserve original authority')
  write(*,'(A,5I8,3ES27.17)')'SOURCE_RECEIPT_PASS ',evaluation_build%work_used,minted%work_used, &
    ordinary_report%work_used,owned_report%work_used,cap,minted%rate,minted%reference,minted%rate_error

contains

  subroutine check(condition,label)
    logical,intent(in)::condition
    character(*),intent(in)::label
    if(.not.condition)then
      write(*,*)'SOURCE_RECEIPT_FAIL ',label
      error stop 1
    endif
  end subroutine
  logical function same_physics(a,b) result(equal)
    type(arrival_source_result_t),intent(in)::a,b
    real(real64)::x(6),y(6)
    x=[a%rate,a%reference,a%rate_error,a%old_excess,a%young_excess,a%past_crossing_margin]
    y=[b%rate,b%reference,b%rate_error,b%old_excess,b%young_excess,b%past_crossing_margin]
    equal=all(transfer(x,[0_int64],6)==transfer(y,[0_int64],6))
  end function
  subroutine bad_binding(which)
    integer,intent(in)::which
    type(arrival_source_evaluation_t)::receipt
    type(arrival_source_result_t)::result
    type(macropore_continuation_state_t)::owner
    type(soil_water_solve_request_t)::r
    type(soil_water_parameter_set_t),target::wrong_parameters
    type(macropore_history_reference_config_t)::cfg
    type(grown_arrival_context_t)::context
    type(macropore_geometry_result_t)::wrong_geometry
    type(arrival_preparation_t)::prepared
    type(arrival_preparation_report_t)::report
    real(real64),allocatable::x(:),w(:)
    real(real64)::day,wet,kh,shape
    integer::prefix,n,budget,work
    receipt=gold;owner=accepted;r=big;cfg=config;context=evaluation_context
    x=xn;w=wn;day=point_day;wet=point_wet;kh=1;shape=1.5d0;prefix=mint_end;n=1;budget=20000-mint_end
    select case(which)
    case(1);receipt=empty_evaluation
    case(2);owner%water_domain_cp(1,1)=nearest(owner%water_domain_cp(1,1),1d0)
    case(3);wrong_parameters=parameters;wrong_parameters%parameter_set_id=parameters%parameter_set_id+1;r%parameters=>wrong_parameters
    case(4);r%base_state%pressure_head(1)=nearest(r%base_state%pressure_head(1),1d0)
    case(5);r%base_state%water_content(1)=nearest(r%base_state%water_content(1),1d0)
    case(6);r%base_state%groundwater_level=nearest(r%base_state%groundwater_level,1d0)
    case(7);r%base_state%ponding_depth=nearest(r%base_state%ponding_depth,1d0)
    case(8);n=2
    case(9);owner%material_history%lineage_id=owner%material_history%lineage_id+1
    case(10);owner%material_history%revision=owner%material_history%revision+1
    case(11);owner%material_history%activation_epoch(1)=2
    case(12);cfg%physics_identity=cfg%physics_identity+1
    case(13);cfg%source_rule_identity=cfg%source_rule_identity+1
    case(14);cfg%sorptivity_alpha(1)=nearest(cfg%sorptivity_alpha(1),1d0)
    case(15);day=nearest(day,1d0)
    case(16);wet=nearest(wet,1d0)
    case(17);kh=nearest(kh,1d0)
    case(18);shape=nearest(shape,1d0)
    case(19);x(1)=nearest(x(1),1d0)
    case(20);w(1)=nearest(w(1),1d0)
    case(21);x=x(:size(x)-1)
    case(22);cfg%nominal_wall_fraction(1,1)=nearest(cfg%nominal_wall_fraction(1,1),-1d0)
    case(23);context=empty_context
    case(24)
      call prepare_grown_arrival_context(accepted,config,1,accepted%material_history%accepted_day+ &
        2*request%step_duration,context,other_build,20000)
      call check(other_build%valid,'different valid horizon constructor')
    case(25);prefix=mint_end-1
    case(26);prefix=0
    case(27);receipt=evaluation
    case(28);budget=4
    case(29)
      wrong_geometry=geometry;wrong_geometry%top_node=2
      call prepare_static_prefix_arrival(r,owner,wrong_geometry,cfg,1d0,[1.5d0,1.5d0],[.33d0,.33d0],x,w, &
        sat,prefix,prepared,report,20000,context,receipt)
      call check(.not.report%valid.and..not.receipt%ready(),'early native failure invalidates input receipt')
      write(*,*)'SOURCE_RECEIPT_BINDING_REFUSED ',which
      return
    case(30);cfg%source_nodes(1)=nearest(cfg%source_nodes(1),1d0)
    case(31);cfg%source_weights(1)=nearest(cfg%source_weights(1),1d0)
    case(32);cfg%source_nodes=cfg%source_nodes(:size(cfg%source_nodes)-1)
    case(33);w=w(:size(w)-1)
    case(34);owner%material_history%physics_identity=owner%material_history%physics_identity+1
    case(35);owner%material_history%source_rule_identity=owner%material_history%source_rule_identity+1
    end select
    call consume_arrival_source_evaluation(receipt,r,owner,cfg,context,n,day,wet,kh,shape,x,w,prefix,budget,result,work)
    call check(.not.result%valid.and..not.receipt%ready(),'wrong key/budget/consumption refuses')
    if(which==28)call check(result%status==2.and.work==5,'late binding budget refusal')
    write(*,*)'SOURCE_RECEIPT_BINDING_REFUSED ',which,work
  end subroutine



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
