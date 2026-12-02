! Replay the actual refused source trial. This is not a converged matrix state.
program young_bound_probe
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_continuation_state
  use mod_macropore_history_reference
  use mod_macropore_growing_history_exchange
  implicit none
  type(macropore_continuation_state_t)::state,before
  type(macropore_history_reference_config_t)::config
  type(macropore_history_reference_result_t)::clock
  type(macropore_growing_exchange_result_t)::r,retry
  integer::nf,nq,nflux,i
  real(real64)::head(11),flow(5),published
  real(real64),allocatable::x(:),w(:)
  logical::ok
  character(2048)::filename
  call get_command_argument(1,filename)
  open(10,file=trim(filename),status='old',action='read')
  read(10,*)nf,nq,nflux
  read(10,*)head
  read(10,*)flow
  call state%initialize(1,1,ok)
  if(.not.ok)error stop 'initialize'
  allocate(state%material_history)
  associate(h=>state%material_history)
    h%num_domains=1;h%num_nodes=1;h%physics_identity=1001;h%source_rule_identity=1010
    h%lineage_id=1004;h%revision=3;h%accepted_day=head(1)
    h%activation_epoch=[1_int64];h%activation_begin_day=[0d0];h%common_reference=[0d0]
    h%matrix_reference_volume_cm=[head(6)]
    config%physics_identity=1001;config%source_rule_identity=1010
    config%height_cm=[head(4)];config%diameter_cm=[head(5)];config%theta_s=[head(7)];config%theta_r=[head(8)]
    config%sorptivity_max=[head(9)];config%sorptivity_alpha=[head(10)]
    config%nominal_wall_fraction=reshape([head(11)],[1,1])
    allocate(config%source_nodes(nq),config%source_weights(nq))
    do i=1,nq
      read(10,*)config%source_nodes(i),config%source_weights(i)
    enddo
    allocate(h%frames(nf),h%patches(0),h%closed_epochs(0))
    do i=1,nf
      associate(f=>h%frames(i))
        ! One-cell source projection renumbers the original node1 frames1/3.
        f%node=1;f%frame_id=i;f%activation_epoch=1
        allocate(f%capacity_begin_cm(1),f%capacity_end_cm(1),f%wet_lower_begin_cm(1),f%wet_lower_end_cm(1), &
          f%wet_upper_begin_cm(1),f%wet_upper_end_cm(1))
        read(10,*)f%begin_day,f%end_day,f%theta_begin,f%theta_end,f%capacity_begin_cm,f%capacity_end_cm, &
          f%wet_lower_begin_cm,f%wet_lower_end_cm,f%wet_upper_begin_cm,f%wet_upper_end_cm
      end associate
    enddo
    allocate(x(nflux),w(nflux))
    do i=1,nflux
      read(10,*)x(i),w(i)
    enddo
    state%volume_domain_cp(:,1)=h%frames(nf)%capacity_end_cm
    state%water_domain_cp(:,1)=state%volume_domain_cp(:,1)*flow(2)/head(4)
    state%icp_bottom_domain=1
    call evaluate_history_reference(h,config,1,h%accepted_day,2d-15,clock,20000)
    if(.not.clock%valid.or.abs(clock%reference-head(3))>2d-15)error stop 'actual reference replay'
    h%common_reference=[clock%reference]
  end associate
  close(10)
  before=state
  call evaluate_growing_history_exchange(state,config,1,1,flow(1),flow(2),flow(3),flow(4),flow(5),x,w,r)
  write(*,'(A,L2,2I8,A,5ES27.17)')'YOUNG_BOUND_REPLAY ',r%valid,r%status,r%work_used,trim(r%failure_stage), &
    r%clock_derivative_upper,r%cut_derivative_margin,r%reference,r%rate_cm_per_day,r%young_excess_cm_per_day
  if(.not.r%valid)error stop 'actual trial still refused'
  call evaluate_growing_history_exchange(state,config,1,1,flow(1),flow(2),flow(3),flow(4),flow(5),x,w,retry,r%work_used-1)
  if(retry%valid.or.retry%status/=2.or.retry%rate_cm_per_day/=0)error stop 'late budget refusal'
  if(.not.state%same_values(before))error stop 'rollback'
  call evaluate_growing_history_exchange(state,config,1,1,flow(1),flow(2),flow(3),flow(4),flow(5),x,w,retry)
  if(.not.retry%valid.or.retry%rate_cm_per_day/=r%rate_cm_per_day)error stop 'direct retry'
  write(*,*)'YOUNG_BOUND_SOURCE_RETRY_EXACT'
end program
