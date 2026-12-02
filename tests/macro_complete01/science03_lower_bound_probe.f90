program lower_bound_probe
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
  use mod_macropore_material_age_cache,only:material_age_cache_t,material_age_cache_build_t, &
    material_age_cache_value_t,evaluate_material_age_cache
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
  type(material_age_cache_t)::prefix_cache
  type(material_age_cache_value_t)::prefix_value
  type(material_age_cache_build_t)::prefix_build
  character(2048)::snapshot_folder
  integer(int64)::matrix_tuple(7)
  real(real64)::begin_day,end_day,lo,wet,a0,a1,lower_head,lower_rate,deriv_lo,deriv_hi,curvature
  integer::bytes,last
  type(arrival_source_bound_t)::source_bound,bad_bound
  type(grown_arrival_context_t)::empty_bound_context
  integer::bound_cap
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



  call get_command_argument(3,snapshot_folder)
  inquire(file=trim(snapshot_folder)//'/private-half-macro.bin',size=bytes)
  if(bytes<=0.or.mod(bytes,8)/=0)error stop 'private macro size'
  allocate(words(bytes/8))
  open(10,file=trim(snapshot_folder)//'/private-half-macro.bin',access='stream',form='unformatted',status='old')
  read(10)words;close(10)
  call decode_macropore_material_words(words,accepted,ok)
  if(.not.ok)error stop 'private macro decode'
  open(10,file=trim(snapshot_folder)//'/private-half-matrix.bin',access='stream',form='unformatted',status='old')
  read(10)matrix_tuple;close(10)
  if(matrix_tuple(1)/=2)error stop 'private matrix shape'
  request%base_state%ponding_depth=transfer(matrix_tuple(2),0d0)
  request%base_state%groundwater_level=transfer(matrix_tuple(3),0d0)
  request%base_state%pressure_head=transfer(matrix_tuple(4:5),[0d0],2)
  request%base_state%water_content=transfer(matrix_tuple(6:7),[0d0],2)
  snapshot=accepted
  geometry%volume_domain_cp=accepted%volume_domain_cp
  request%boundary%top_flux=0;request%boundary%bottom_flux=0;request%step_duration=2d0**(-20)
  begin_day=accepted%material_history%accepted_day;end_day=begin_day+request%step_duration
  point_h=[0d0,request%base_state%pressure_head(2)]
  call request%evaluation%constitutive%evaluate(point_h,point_theta,k,capacity,dk)
  call request%evaluation%constitutive%evaluate_water_content_increment(point_h,request%base_state%pressure_head, &
    point_theta,request%base_state%water_content,point_increment)
  native_mass=sum(accepted%material_history%matrix_reference_volume_cm*point_increment)
  lo=begin_day+native_mass
  if(lo-begin_day<native_mass)lo=nearest(lo,1d0)
  wet=(accepted%water_domain_cp(1,1)+((lo-begin_day)-native_mass))/accepted%volume_domain_cp(1,1)*config%height_cm(1)
  call evaluate_signed_saturated_exchange(0d0,1+wet,1d0,1d0,10d0,1.5d0,1d0,.12d0,0,a0,ok)
  if(.not.ok)error stop 'lower affine intercept'
  call evaluate_signed_saturated_exchange(1d0,1+wet,1d0,1d0,10d0,1.5d0,1d0,.12d0,0,a1,ok)
  if(.not.ok)error stop 'lower affine slope'
  lower_head=(.95d0+a0)/(.95d0+(a0-a1));lower_rate=.95d0*(lower_head-1)
  call prepare_grown_arrival_context(accepted,config,1,end_day,evaluation_context,evaluation_build,20000)
  if(.not.evaluation_build%valid)error stop 'matched context'
  call evaluate_grown_arrival_front_source(accepted,config,1,lo,wet,1d0,1.5d0,xn,wn,fresh_source, &
    20000-evaluation_build%work_used,evaluation_context)
  if(.not.fresh_source%valid)error stop 'literal lower source'
  call build_history_prefix_age_cache(accepted,config,1,end_day,.5d0,2d-15,prefix_cache,prefix_build,20000, &
    mean_absolute_tolerance=1d-16)
  if(.not.prefix_build%valid)error stop 'prefix cache'
  associate(h=>accepted%material_history)
    call evaluate_material_age_cache(prefix_cache,h%physics_identity,h%source_rule_identity,h%lineage_id,h%revision+1, &
      1,h%activation_epoch(1),lo,prefix_value,20000-prefix_build%work_used)
  end associate
  if(.not.prefix_value%valid)error stop 'prefix query'
  call prefix_cache%clock_bounds(deriv_lo,deriv_hi,curvature,ok)
  if(.not.ok)error stop 'prefix derivative bounds'
  write(*,'(A,8ES27.17)')'LOWER_POINT ',begin_day,end_day,lo,wet,native_mass,lower_head,lower_rate, &
    native_mass-(lo-begin_day)*(lower_rate+fresh_source%rate)
  write(*,'(A,8ES27.17)')'LOWER_SOURCE ',fresh_source%rate,fresh_source%reference,fresh_source%rate_error, &
    fresh_source%darcy,fresh_source%old_excess,fresh_source%past_excess,fresh_source%young_excess,fresh_source%p1_end
  write(*,'(A,6ES27.17)')'LOWER_CACHE ',prefix_value%value,prefix_value%error_allowance, &
    deriv_lo,deriv_hi,curvature,prefix_cache%mean_error_bound()
  write(*,'(A,4I8)')'LOWER_WORK ',evaluation_build%work_used,fresh_source%work_used,prefix_build%work_used,prefix_value%work_used
  do i=1,size(accepted%material_history%frames)
    associate(f=>accepted%material_history%frames(i))
      write(*,'(A,I4,6ES27.17)')'LOWER_FRAME ',f%node,f%begin_day,f%end_day,f%theta_begin,f%theta_end, &
        f%wet_upper_begin_cm(1),f%wet_upper_end_cm(1)
    end associate
  enddo
  write(*,'(A,7ES27.17)')'LOWER_CONFIG ',config%height_cm(1),config%diameter_cm(1),config%theta_s(1), &
    config%theta_r(1),config%sorptivity_max(1),config%sorptivity_alpha(1),accepted%material_history%matrix_reference_volume_cm(1)
  call bound_grown_arrival_front_source(accepted,config,1,lo,wet,1d0,1.5d0,xn,wn, &
    evaluation_context,source_bound,20000-evaluation_build%work_used)
  if(.not.source_bound%valid)error stop 'bound unavailable'
  if(source_bound%rate_upper<=fresh_source%rate+fresh_source%rate_error)error stop 'bound misses fresh source'
  if(source_bound%past_upper<=fresh_source%past_excess.or.source_bound%young_upper<fresh_source%young_excess) &
    error stop 'component bound misses fresh source'
  if(native_mass-(lo-begin_day)*(max(lower_rate,0d0)+source_bound%rate_upper)<=0)error stop 'not positive lower sign'
  write(*,'(A,I8,7ES27.17)')'LOWER_BOUND ',source_bound%work_used,source_bound%rate_upper, &
    source_bound%reference_upper,source_bound%chronological_derivative_upper,source_bound%initial_upper, &
    source_bound%past_upper,source_bound%young_upper,source_bound%p1_end
  bound_cap=source_bound%work_used-1
  call bound_grown_arrival_front_source(accepted,config,1,lo,wet,1d0,1.5d0,xn,wn,evaluation_context,bad_bound,bound_cap)
  if(bad_bound%valid.or.bad_bound%status/=2.or.bad_bound%work_used/=bound_cap+1)error stop 'late bound budget'
  do test_case=1,16
    call bad_binding(test_case)
  enddo
  if(.not.accepted%same_values(snapshot))error stop 'read-only owner mutation'
  write(*,*)'LOWER_BOUND_PASS'
contains
  subroutine bad_binding(which)
    integer,intent(in)::which
    type(macropore_continuation_state_t)::owner
    type(macropore_history_reference_config_t)::cfg
    type(grown_arrival_context_t)::ctx
    type(arrival_source_bound_t)::value
    type(material_age_cache_build_t)::built
    real(real64),allocatable::x(:),w(:)
    real(real64)::day,z,kh,shape
    integer::n,budget
    owner=accepted;cfg=config;ctx=evaluation_context;x=xn;w=wn;day=lo;z=wet;kh=1;shape=1.5d0;n=1;budget=20000
    select case(which)
    case(1);ctx=empty_bound_context
    case(2);owner%water_domain_cp(1,1)=nearest(owner%water_domain_cp(1,1),1d0)
    case(3);owner%material_history%common_reference(1)=nearest(owner%material_history%common_reference(1),1d0)
    case(4);owner%material_history%lineage_id=owner%material_history%lineage_id+1
    case(5);cfg%source_rule_identity=cfg%source_rule_identity+1
    case(6);cfg%source_weights(1)=nearest(cfg%source_weights(1),1d0)
    case(7);cfg%sorptivity_alpha(1)=nearest(cfg%sorptivity_alpha(1),1d0)
    case(8);day=nearest(end_day,1d0)
    case(9);day=begin_day
    case(10);n=2
    case(11);z=nearest(accepted%material_history%frames(size(accepted%material_history%frames)-1)%wet_upper_end_cm(1),-1d0)
    case(12);kh=-1
    case(13);shape=0
    case(14);w(1)=-w(1)
    case(15);w=w(:size(w)-1)
    case(16);budget=0
    end select
    call bound_grown_arrival_front_source(owner,cfg,n,day,z,kh,shape,x,w,ctx,value,budget)
    if(value%valid)then
      write(*,*)'BOUND_WRONG_BINDING_ACCEPTED ',which
      error stop 'bound binding'
    endif
    write(*,*)'BOUND_BINDING_REFUSED ',which,value%status,value%work_used
  end subroutine
end program
