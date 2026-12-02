program prefix_cache_probe
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_continuation_state
  use mod_macropore_history_reference
  use mod_macropore_material_age_cache
  use mod_macropore_history_prefix_cache
  use mod_macropore_growing_history_exchange
  implicit none
  type(macropore_continuation_state_t)::state,old,before,old_before
  type(macropore_material_frame_t),allocatable::prefix_frames(:)
  type(macropore_history_reference_config_t)::config
  type(material_age_cache_t)::prefix,kernel,failed
  type(material_age_cache_build_t)::bp,bk,bad
  type(material_age_cache_value_t)::vp,vk,again
  type(macropore_growing_exchange_result_t)::raw,fast,retry
  integer::nd,nf,nq,nt,nflux,i,cap,total_work,mid_work,np_queries
  real(real64)::head(11),flow(12),discard,old_reference,mr,wr,query,t0,t1
  real(real64),allocatable::x(:),w(:),queries(:)
  logical::ok
  character(2048)::filename,query_file
  call get_command_argument(1,filename);call get_command_argument(2,query_file)
  open(10,file=trim(filename),status='old',action='read')
  read(10,*)nd,nf,nq,nt;read(10,*)head
  if(nd/=1.or.nf<2)error stop 'retained prefix context'
  call state%initialize(nd,1,ok);allocate(state%material_history)
  associate(h=>state%material_history)
    h%num_domains=nd;h%num_nodes=1;h%physics_identity=1001;h%source_rule_identity=1002+nq
    h%lineage_id=1003;h%revision=nf;h%accepted_day=head(1)
    h%activation_epoch=[1_int64];h%activation_begin_day=[head(2)];h%common_reference=[head(3)]
    h%matrix_reference_volume_cm=[head(6)]
    config%physics_identity=1001;config%source_rule_identity=1002+nq
    config%height_cm=[head(4)];config%diameter_cm=[head(5)];config%theta_s=[head(7)];config%theta_r=[head(8)]
    config%sorptivity_max=[head(9)];config%sorptivity_alpha=[head(10)]
    allocate(config%nominal_wall_fraction(nd,1),config%source_nodes(nq),config%source_weights(nq))
    read(10,*)config%nominal_wall_fraction
    do i=1,nq
      read(10,*)config%source_nodes(i),config%source_weights(i)
    enddo
    allocate(h%frames(nf),h%patches(0),h%closed_epochs(0))
    do i=1,nf
      associate(f=>h%frames(i))
        f%node=1;f%frame_id=i;f%activation_epoch=1
        allocate(f%capacity_begin_cm(nd),f%capacity_end_cm(nd),f%wet_lower_begin_cm(nd),f%wet_lower_end_cm(nd), &
          f%wet_upper_begin_cm(nd),f%wet_upper_end_cm(nd))
        f%wet_lower_begin_cm=0;f%wet_lower_end_cm=0
        read(10,*)f%begin_day,f%end_day,f%theta_begin,f%theta_end
        read(10,*)f%capacity_begin_cm,f%capacity_end_cm,f%wet_upper_begin_cm,f%wet_upper_end_cm
      end associate
    enddo
    do i=1,nt
      read(10,*)discard
    enddo
    read(10,*)flow;read(10,*)nflux;allocate(x(nflux),w(nflux))
    do i=1,nflux
      read(10,*)x(i),w(i)
    enddo
    read(10,*)old_reference
    state%volume_domain_cp(:,1)=h%frames(nf)%capacity_end_cm;state%water_domain_cp(1,1)=flow(6)
    state%icp_bottom_domain=1;t0=h%frames(nf)%begin_day;t1=h%accepted_day
  end associate
  close(10)
  old=state;old%water_domain_cp(1,1)=flow(9)
  associate(h=>old%material_history)
    allocate(prefix_frames(nf-1));prefix_frames=h%frames(:nf-1);call move_alloc(prefix_frames,h%frames)
    h%accepted_day=t0;h%revision=h%revision-1;h%common_reference=[old_reference]
  end associate
  if(.not.old%ready().or..not.state%ready())error stop 'typed accepted/candidate states'
  before=state;old_before=old
  call build_history_prefix_age_cache(old,config,1,t1,.5d0,2d-15,prefix,bp)
  if(.not.bp%valid.or..not.prefix%ready())error stop 'reference prefix build'
  call build_history_prefix_age_cache(old,config,1,t1,-.5d0,2d-15,kernel,bk)
  if(.not.bk%valid)error stop 'inverse-root kernel build'
  call evaluate_growing_history_exchange(state,config,1,1,flow(1),flow(2),flow(3),flow(4),flow(5),x,w,raw)
  if(.not.raw%valid)error stop 'uncached comparison'
  call evaluate_growing_history_exchange(state,config,1,1,flow(1),flow(2),flow(3),flow(4),flow(5),x,w,fast, &
    20000-bp%work_used,prefix)
  if(.not.fast%valid)then
    write(*,*)'FAST_REFUSAL',fast%status,fast%work_used,bp%work_used
    error stop 'cached same-state flux'
  endif
  total_work=bp%work_used+fast%work_used
  if(total_work>=raw%work_used.or.total_work>20000)error stop 'cache failed to reduce total query work'
  if(abs(raw%rate_cm_per_day-fast%rate_cm_per_day)>fast%rate_cache_error_cm_per_day)error stop 'cache flux enclosure'
  mr=flow(7)-flow(8)-flow(10)-flow(12)*fast%rate_cm_per_day
  wr=flow(6)-flow(9)-flow(11)+flow(12)*fast%rate_cm_per_day
  if(max(abs(mr),abs(wr))+flow(12)*fast%rate_cache_error_cm_per_day>2d-15)error stop 'uncertainty residual gate'
  if(.not.state%same_values(before).or..not.old%same_values(old_before))error stop 'owned state changed'
  call build_history_prefix_age_cache(old,config,1,t1,.5d0,2d-15,failed,bad,bp%work_used-1)
  if(bad%valid.or.failed%ready().or.bad%status/=2.or.bad%work_used/=bp%work_used)error stop 'late prefix build refusal'
  call build_history_prefix_age_cache(old,config,1,t1,.5d0,1d-40,failed,bad)
  if(bad%valid.or.failed%ready().or.bad%status/=3)error stop 'unresolved precision silently admitted'
  cap=fast%work_used-1
  call evaluate_growing_history_exchange(state,config,1,1,flow(1),flow(2),flow(3),flow(4),flow(5),x,w,retry,cap,prefix)
  if(retry%valid.or.retry%status/=2.or.retry%rate_cm_per_day/=0.or.retry%work_used/=cap+1)error stop 'late cached flux refusal'
  call evaluate_growing_history_exchange(state,config,1,1,flow(1),flow(2),flow(3),flow(4),flow(5),x,w,retry, &
    20000-bp%work_used,prefix)
  if(.not.retry%valid.or.retry%rate_cm_per_day/=fast%rate_cm_per_day)error stop 'cached direct retry'
  if(.not.state%same_values(before).or..not.old%same_values(old_before))error stop 'rollback state changed'
  call evaluate_growing_history_exchange(state,config,1,1,flow(1),flow(2),flow(3),flow(4),flow(5),x,w,retry,20000,kernel)
  if(retry%valid.or.retry%rate_cm_per_day/=0.or.retry%birth_queries/=0)error stop 'inverse kernel used as reference cache'
  np_queries=nflux+3;allocate(queries(np_queries));queries(:3)=[t0,(t0+t1)/2,t1]
  do i=1,nflux
    queries(i+3)=t1-(fast%cut_root_age*(x(i)+1)/2)**2
  enddo
  open(20,file=trim(query_file),status='replace',action='write')
  write(20,*)np_queries
  do i=1,np_queries
    query=queries(i);write(20,'(ES26.17)')query
    call evaluate_material_age_cache(prefix,1001_int64,int(1002+nq,int64),1003_int64,int(nf,int64),1,1_int64,query,vp)
    call evaluate_material_age_cache(kernel,1001_int64,int(1002+nq,int64),1003_int64,int(nf,int64),1,1_int64,query,vk)
    if(.not.vp%valid.or..not.vk%valid)error stop 'cache kernel query'
    write(*,'(3I8,9ES27.17)')i,vp%work_used,vk%work_used,query,vp%value,vp%lower,vp%upper,vp%error_allowance, &
      vk%value,vk%lower,vk%upper,vk%error_allowance
    if(i==2)then
      mid_work=vp%work_used
      call evaluate_material_age_cache(prefix,1001_int64,int(1002+nq,int64),1003_int64,int(nf,int64),1,1_int64, &
        query,again,mid_work-1)
      if(again%valid.or.again%status/=2.or.again%work_used/=mid_work.or.again%value/=0)error stop 'partial kernel refusal'
    endif
  enddo
  close(20)
  call evaluate_material_age_cache(prefix,1001_int64,int(1002+nq,int64),1003_int64,int(nf+1,int64),1,1_int64,t0,again)
  if(again%valid)error stop 'foreign revision'
  call evaluate_material_age_cache(prefix,1001_int64,int(1002+nq,int64),1003_int64,int(nf,int64),1,1_int64,t1+flow(12),again)
  if(again%valid)error stop 'foreign horizon'
  call evaluate_material_age_cache(prefix,1001_int64,int(1002+nq,int64),1003_int64,int(nf,int64),2,1_int64,t0,again)
  if(again%valid)error stop 'foreign node'
  call evaluate_material_age_cache(prefix,1001_int64,int(1002+nq,int64),1003_int64,int(nf,int64),1,2_int64,t0,again)
  if(again%valid)error stop 'foreign activation epoch'
  call evaluate_material_age_cache(prefix,1001_int64,int(1003+nq,int64),1003_int64,int(nf,int64),1,1_int64,t0,again)
  if(again%valid)error stop 'foreign source rule'
  write(*,'(A,9I8,9ES27.17)')'PREFIX_CACHE_PASS ',raw%work_used,bp%work_used,fast%work_used,total_work, &
    bp%degree,bp%recent_count,bk%degree,bk%recent_count,bk%work_used,raw%rate_cm_per_day,fast%rate_cm_per_day, &
    fast%rate_cache_error_cm_per_day,mr,wr,bp%analytic_remainder,bp%roundoff_allowance,bk%analytic_remainder,bk%roundoff_allowance
end program
