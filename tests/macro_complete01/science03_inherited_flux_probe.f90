program inherited_flux_probe
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_continuation_state
  use mod_macropore_history_reference
  use mod_macropore_growing_history_exchange
  implicit none
  type(macropore_continuation_state_t)::state,before
  type(macropore_history_reference_config_t)::config
  type(macropore_history_reference_result_t)::clock
  type(macropore_growing_exchange_result_t)::r,retry
  real(real64),allocatable::x(:),w(:)
  real(real64)::dt,head,theta,k,initial_wet,growth
  integer::i,j,nq,nflux,ncases,icase,limit
  logical::ok
  character(2048)::path,mode
  call get_command_argument(1,path);call get_command_argument(2,mode)
  open(10,file=trim(path),status='old',action='read')
  read(10,*)nq;allocate(config%source_nodes(nq),config%source_weights(nq))
  do i=1,nq
    read(10,*)config%source_nodes(i),config%source_weights(i)
  enddo
  read(10,*)nflux;allocate(x(nflux),w(nflux))
  do i=1,nflux
    read(10,*)x(i),w(i)
  enddo
  config%physics_identity=1001;config%source_rule_identity=1010
  config%height_cm=[1d0];config%diameter_cm=[10d0];config%theta_s=[.405d0];config%theta_r=[.055d0]
  config%sorptivity_max=[2.129973435840454d0];config%sorptivity_alpha=[.7873493975544719d0]
  config%nominal_wall_fraction=reshape([1d0],[1,1])
  read(10,*)ncases
  do icase=1,ncases
    read(10,*)dt,head,theta,k,initial_wet,growth
    call state%initialize(1,1,ok)
    if(.not.ok)error stop 'inherited state init'
    state%volume_domain_cp=.05d0;state%water_domain_cp=.05d0*(initial_wet+growth);state%icp_bottom_domain=1
    allocate(state%material_history)
    associate(h=>state%material_history)
      h%schema=2;h%num_domains=1;h%num_nodes=1;h%physics_identity=1001;h%source_rule_identity=1010
      h%lineage_id=1004;h%revision=2;h%accepted_day=1d0+dt
      h%activation_epoch=[1_int64];h%activation_begin_day=[1d0];h%common_reference=[0d0]
      h%matrix_reference_volume_cm=[.95d0]
      allocate(h%frames(2),h%patches(0),h%closed_epochs(0))
      do j=1,2
        associate(f=>h%frames(j))
          f%node=1;f%frame_id=j;f%activation_epoch=j-1;f%theta_begin=.405d0;f%theta_end=.405d0
          f%begin_day=0;f%end_day=1
          if(j==2)then
            f%begin_day=1;f%end_day=1d0+dt;f%theta_end=theta
          endif
          f%capacity_begin_cm=[.05d0];f%capacity_end_cm=[.05d0]
          f%wet_lower_begin_cm=[0d0];f%wet_lower_end_cm=[0d0]
          f%wet_upper_begin_cm=[initial_wet];f%wet_upper_end_cm=[initial_wet]
          if(j==2)f%wet_upper_end_cm=[initial_wet+growth]
        end associate
      enddo
      call evaluate_history_reference(h,config,1,h%accepted_day,2d-15,clock)
      if(.not.clock%valid)error stop 'inherited reference'
      h%common_reference(1)=clock%reference
    end associate
    if(.not.state%ready())error stop 'inherited owner invalid'
    before=state
    call rate(r)
    write(*,'(A,I4,L2,3I8,5ES27.17,1X,A)')'INHERITED_FLUX ',icase,r%valid,r%status,r%work_used,r%birth_queries, &
      r%rate_cm_per_day,r%darcy_rate_cm_per_day,r%young_excess_cm_per_day,r%reference,r%old_darcy_margin,trim(r%failure_stage)
    if(.not.state%same_values(before))error stop 'inherited source mutated owner'
    if(trim(mode)=='diagnose')cycle
    if(.not.r%valid)error stop 'inherited max law unresolved'
    write(*,'(A,I4,L2,4ES27.17)')'INHERITED_MAX_DETAILS ',icase,r%uniform_initial_max_integrated, &
      r%initial_excess_cm_per_day,r%rate_cache_error_cm_per_day,r%cut_derivative_margin,r%cut_root_age
    limit=r%work_used-1;call rate(retry,limit)
    if(retry%valid.or.retry%status/=2.or.retry%work_used/=limit+1.or.retry%rate_cm_per_day/=0) &
      error stop 'inherited late work refusal'
    if(.not.state%same_values(before))error stop 'inherited refusal mutated owner'
    call rate(retry)
    if(.not.retry%valid.or.retry%rate_cm_per_day/=r%rate_cm_per_day.or.retry%reference/=r%reference) &
      error stop 'inherited direct source retry'
    print '(A,I4,I8)','INHERITED_RETRY_PASS ',icase,limit
    call state%clear()
  enddo
  close(10)
contains
  subroutine rate(out,cap)
    type(macropore_growing_exchange_result_t),intent(out)::out
    integer,intent(in),optional::cap
    call evaluate_growing_history_exchange(state,config,1,1,head,initial_wet+growth,k,1.5d0,.33d0,x,w,out,cap)
  end subroutine
end program
