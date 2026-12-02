program growing_exchange_probe
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_continuation_state
  use mod_macropore_history_reference
  use mod_macropore_growing_history_exchange
  implicit none
  type(macropore_continuation_state_t)::state,before,stale
  type(macropore_history_reference_config_t)::config
  type(macropore_growing_exchange_result_t)::r,retry
  integer::nd,nf,nq,nt,nflux,i,cap
  real(real64)::head(11),flow(12),discard,matrix_residual,macro_residual
  real(real64),allocatable::x(:),w(:)
  logical::ok
  character(2048)::filename
  call get_command_argument(1,filename)
  open(10,file=trim(filename),status='old',action='read')
  read(10,*)nd,nf,nq,nt;read(10,*)head
  call state%initialize(nd,1,ok)
  if(.not.ok)error stop 'native state init'
  allocate(state%material_history)
  associate(h=>state%material_history)
    h%num_domains=nd;h%num_nodes=1;h%physics_identity=1001;h%source_rule_identity=1002
    h%lineage_id=1003;h%revision=nf;h%accepted_day=head(1)
    h%activation_epoch=[1_int64];h%activation_begin_day=[head(2)];h%common_reference=[head(3)]
    h%matrix_reference_volume_cm=[head(6)]
    config%physics_identity=1001;config%source_rule_identity=1002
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
    read(10,*)flow;read(10,*)nflux
    allocate(x(nflux),w(nflux))
    do i=1,nflux
      read(10,*)x(i),w(i)
    enddo
    state%volume_domain_cp(:,1)=h%frames(nf)%capacity_end_cm;state%water_domain_cp(1,1)=flow(6)
    state%icp_bottom_domain=1
  end associate
  close(10)
  before=state
  call evaluate_growing_history_exchange(state,config,1,1,flow(1),flow(2),flow(3),flow(4),flow(5),x,w,r)
  if(.not.r%valid)then
    write(*,*)'REFUSAL',r%status,r%work_used,r%old_darcy_margin,r%cut_derivative_margin
    error stop 'native growing-history candidate rate'
  endif
  matrix_residual=flow(7)-flow(8)-flow(10)-flow(12)*r%rate_cm_per_day
  macro_residual=flow(6)-flow(9)-flow(11)+flow(12)*r%rate_cm_per_day
  if(max(abs(matrix_residual),abs(macro_residual))>2d-15)error stop 'fresh actual candidate residual'
  if(.not.state%same_values(before))error stop 'candidate changed'
  cap=r%work_used-1
  call evaluate_growing_history_exchange(state,config,1,1,flow(1),flow(2),flow(3),flow(4),flow(5),x,w,retry,cap)
  if(retry%valid.or.retry%status/=2.or.retry%work_used/=cap+1.or.retry%rate_cm_per_day/=0)error stop 'late actual work refusal'
  if(.not.state%same_values(before))error stop 'refused state changed'
  call evaluate_growing_history_exchange(state,config,1,1,flow(1),flow(2),flow(3),flow(4),flow(5),x,w,retry)
  if(.not.retry%valid.or.retry%rate_cm_per_day/=r%rate_cm_per_day.or.retry%reference/=r%reference)error stop 'direct retry'
  stale=state;stale%material_history%common_reference=stale%material_history%common_reference+.123d0
  call evaluate_growing_history_exchange(stale,config,1,1,flow(1),flow(2),flow(3),flow(4),flow(5),x,w,retry)
  if(retry%valid.or.retry%rate_cm_per_day/=0)error stop 'stale reference accepted'
  write(*,'(4I8,10ES27.17)')r%work_used,r%birth_queries,r%cut_iterations,cap,r%rate_cm_per_day,r%darcy_rate_cm_per_day, &
    r%young_excess_cm_per_day,r%reference,r%clock_derivative_upper,r%old_darcy_margin,r%cut_derivative_margin, &
    r%cut_root_age,matrix_residual,macro_residual
end program
