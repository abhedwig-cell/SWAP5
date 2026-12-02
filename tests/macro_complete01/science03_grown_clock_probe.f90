program grown_clock_probe
  use,intrinsic::iso_fortran_env,only:int64,real64,real128
  use mod_macropore_continuation_state
  use mod_macropore_history_reference
  use mod_macropore_history_prefix_cache
  use mod_macropore_material_age_cache
  implicit none
  type(macropore_continuation_state_t)::state
  type(macropore_history_reference_config_t)::config
  type(macropore_history_reference_result_t)::reference
  type(material_age_cache_t)::cache,failed,ordinary,compressed
  type(material_age_cache_build_t)::built,rejected
  type(material_age_cache_value_t)::value,retry
  integer::nf,nq,i,j,mode,cap,total,k
  real(real64)::head(11),horizon,dt,query,lag,lower,upper,curvature
  real(real128)::coeff(65),birth(65),real_mean,real_lower,real_upper,real_curvature
  real(real128)::gamma,smax,alpha,normal,width,span,u,deficit,right,left
  real(real64)::ages(144),weights(144),cohort_age(9),cohort_weight(9)
  logical::ok
  character(2048)::filename
  call get_command_argument(1,filename)
  open(10,file=trim(filename),status='old')
  read(10,*)nf,nq
  if(nf/=2.or.nq/=8)error stop 'literal actual selected prefix'
  read(10,*)head,horizon
  call state%initialize(1,1,ok)
  if(.not.ok)error stop 'init'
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
        f%node=1;f%frame_id=i;f%activation_epoch=1
        allocate(f%capacity_begin_cm(1),f%capacity_end_cm(1),f%wet_lower_begin_cm(1),f%wet_lower_end_cm(1), &
          f%wet_upper_begin_cm(1),f%wet_upper_end_cm(1))
        read(10,*)f%begin_day,f%end_day,f%theta_begin,f%theta_end,f%capacity_begin_cm,f%capacity_end_cm, &
          f%wet_lower_begin_cm,f%wet_lower_end_cm,f%wet_upper_begin_cm,f%wet_upper_end_cm
      end associate
    enddo
    state%volume_domain_cp(:,1)=h%frames(nf)%capacity_end_cm
    state%water_domain_cp(:,1)=state%volume_domain_cp(:,1)*h%frames(nf)%wet_upper_end_cm/head(4)
    state%icp_bottom_domain=1
    call evaluate_history_reference(h,config,1,h%accepted_day,2d-15,reference)
    if(.not.reference%valid)error stop 'actual native reference'
    h%common_reference=[reference%reference]
  end associate
  close(10)
  call build_history_prefix_age_cache(state,config,1,horizon,.5d0,2d-15,cache,built,20000, &
    mean_absolute_tolerance=1d-16)
  if(.not.built%valid)then
    write(*,*)'BUILD_REFUSED ',built%status,built%work_used
    error stop 'bounded mean build'
  endif
  cap=built%work_used-1;total=built%work_used
  call build_history_prefix_age_cache(state,config,1,horizon,.5d0,2d-15,failed,rejected,cap, &
    mean_absolute_tolerance=1d-16)
  if(rejected%valid.or.failed%ready().or.rejected%status/=2.or.rejected%work_used/=cap+1)error stop 'late build budget'
  call build_history_prefix_age_cache(state,config,1,horizon,.5d0,2d-15,ordinary,rejected)
  if(.not.rejected%valid)error stop 'old value cache remains valid'
  call evaluate_material_age_cache_mean(ordinary,1001_int64,1010_int64,1004_int64,4_int64,1,1_int64,horizon,0d0,value)
  if(value%valid)error stop 'no implicit mean proof'
  call cache%clock_bounds(lower,upper,curvature,ok)
  if(.not.ok)error stop 'clock bounds'
  ! Independent real128 literal coefficients from binary input tuples.
  ! No use of native cache polynomial, recent/far split or error estimator.
  associate(h=>state%material_history)
    smax=real(head(9),real128);alpha=real(head(10),real128)
    normal=real(head(7),real128)-real(head(8),real128)
    gamma=4*real(head(11),real128)/real(head(5),real128)* &
      sqrt(1-real(h%frames(1)%capacity_begin_cm(1),real128)/real(head(4),real128))
    birth(1)=0
    coeff(1)=gamma*smax*((real(head(7),real128)-real(h%frames(1)%theta_begin,real128))/normal)**alpha* &
      real(h%frames(1)%wet_upper_begin_cm(1),real128)/real(head(6),real128)
    width=real(h%frames(2)%wet_upper_end_cm(1),real128)-real(h%frames(2)%wet_upper_begin_cm(1),real128)
    span=real(h%frames(2)%end_day,real128)-real(h%frames(2)%begin_day,real128)
    do j=1,nq
      u=(real(config%source_nodes(j),real128)+1)/2
      birth(j+1)=real(h%frames(2)%end_day,real128)-span*u*u
      deficit=(real(head(7),real128)-real(h%frames(2)%theta_begin,real128))+ &
        (real(h%frames(2)%theta_begin,real128)-real(h%frames(2)%theta_end,real128))*(1-u*u)
      coeff(j+1)=gamma/real(head(6),real128)*width*real(config%source_weights(j),real128)*u*smax*(deficit/normal)**alpha
    enddo
  end associate
  right=real(horizon,real128);left=real(head(1),real128)
  real_lower=sum(coeff(:nq+1)/(2*sqrt(right-birth(:nq+1))))
  real_upper=sum(coeff(:nq+1)/(2*sqrt(left-birth(:nq+1))))
  real_curvature=sum(coeff(:nq+1)/(4*(left-birth(:nq+1))**1.5_real128))
  if(real(lower,real128)>real_lower.or.real(upper,real128)<real_upper.or. &
    real(curvature,real128)<real_curvature)error stop 'independent endpoint bound'
  write(*,'(A,3I8,6ES45.34E4)')'GROWN_CLOCK_BOUNDS ',built%work_used,built%degree,built%recent_count, &
    real(lower,real128),real(upper,real128),real(curvature,real128),real_lower,real_upper,real_curvature
  dt=horizon-head(1)
  do i=1,3
    query=head(1)+dt*real(i-1,real64)/2
    do mode=0,3
      lag=0
      if(mode==1)lag=(query-head(1))/2d0**40
      if(mode==2)lag=(query-head(1))/2
      if(mode==3)lag=query-head(1)
      call evaluate_material_age_cache_mean(cache,1001_int64,1010_int64,1004_int64,4_int64,1,1_int64, &
        query,lag,value,20000-total)
      if(.not.value%valid)error stop 'mean query'
      total=total+value%work_used
      right=real(query,real128);left=right-real(lag,real128)
      if(lag==0)then
        real_mean=sum(coeff(:nq+1)/(2*sqrt(right-birth(:nq+1))))
      else
        ! Chronological subtraction in independent high precision.
        real_mean=(sum(coeff(:nq+1)*sqrt(right-birth(:nq+1)))- &
          sum(coeff(:nq+1)*sqrt(left-birth(:nq+1))))/real(lag,real128)
      endif
      if(real(value%lower,real128)>real_mean.or.real(value%upper,real128)<real_mean)error stop 'independent mean enclosure'
      write(*,'(A,3I8,6ES45.34E4)')'GROWN_CLOCK_MEAN ',i,mode,value%work_used,real(query,real128),real(lag,real128), &
        real(value%value,real128),real(value%lower,real128),real(value%upper,real128),real_mean
      cap=value%work_used-1
      call evaluate_material_age_cache_mean(cache,1001_int64,1010_int64,1004_int64,4_int64,1,1_int64,query,lag,retry,cap)
      if(retry%valid.or.retry%status/=2.or.retry%work_used/=cap+1.or.retry%value/=0)error stop 'late mean budget'
      call evaluate_material_age_cache_mean(cache,1001_int64,1010_int64,1004_int64,4_int64,1,1_int64,query,lag,retry)
      if(.not.retry%valid.or.retry%value/=value%value)error stop 'direct mean retry'
    enddo
  enddo
  call evaluate_material_age_cache_mean(cache,1001_int64,1010_int64,1004_int64,3_int64,1,1_int64,horizon,dt,value)
  if(value%valid)error stop 'stale revision'
  call evaluate_material_age_cache_mean(cache,1001_int64,1010_int64,1004_int64,4_int64,1,1_int64,horizon,2*dt,value)
  if(value%valid)error stop 'out of prefix horizon'
  write(*,*)'GROWN_CLOCK_MEAN_PASS ',total,cache%mean_error_bound()
  ! Identical positive shifted-root kernel, split into16 exact binary parts
  ! per coefficient, exercises the compressed branch without a new source rule.
  ! Its independent validation budget is separate from the preceding proposal.
  do j=1,9
    cohort_age(j)=real(real(head(1),real128)-birth(j),real64)
    cohort_weight(j)=real(coeff(j),real64)
    do k=1,16
      i=(j-1)*16+k;ages(i)=cohort_age(j);weights(i)=cohort_weight(j)/16
    enddo
  enddo
  call build_material_age_cache(ages,weights,head(1),horizon,.5d0,2d-15,1001_int64,1010_int64,1004_int64, &
    4_int64,1,1_int64,compressed,built,20000,mean_absolute_tolerance=1d-16)
  if(.not.built%valid.or.built%degree<=0.or.built%approximate_count==0)error stop 'compressed mean proof'
  total=built%work_used
  do mode=0,3
    lag=0
    if(mode==1)lag=dt/2d0**40
    if(mode==2)lag=dt/2
    if(mode==3)lag=dt
    call evaluate_material_age_cache_mean(compressed,1001_int64,1010_int64,1004_int64,4_int64,1,1_int64, &
      horizon,lag,value,20000-total)
    if(.not.value%valid)error stop 'compressed query'
    total=total+value%work_used
    right=real(dt,real128);left=right-real(lag,real128)
    real_mean=sum(real(cohort_weight,real128)/(sqrt(real(cohort_age,real128)+right)+sqrt(real(cohort_age,real128)+left)))
    if(real(value%lower,real128)>real_mean.or.real(value%upper,real128)<real_mean)error stop 'compressed independent enclosure'
    write(*,'(A,3I8,4ES45.34E4)')'GROWN_CLOCK_COMPRESSED ',mode,built%degree,value%work_used, &
      real(value%value,real128),real(value%lower,real128),real(value%upper,real128),real_mean
  enddo
  write(*,*)'GROWN_CLOCK_COMPRESSED_PASS ',total,built%work_used,built%degree
  call build_material_age_cache(ages,weights,head(1),horizon,.5d0,2d-15,1001_int64,1010_int64,1004_int64, &
    4_int64,1,1_int64,failed,rejected,20000,mean_absolute_tolerance=1d-30)
  if(rejected%valid.or.failed%ready().or.rejected%status/=3)error stop 'arithmetic floor refusal'
  call build_material_age_cache([0d0],[1d0],head(1),horizon,.5d0,2d-15,1001_int64,1010_int64,1004_int64, &
    4_int64,1,1_int64,failed,rejected,20000,mean_absolute_tolerance=1d-16)
  if(rejected%valid.or.failed%ready())error stop 'singular mean input refusal'
  call build_material_age_cache([0d0],[0d0],head(1),horizon,.5d0,2d-15,1001_int64,1010_int64,1004_int64, &
    4_int64,1,1_int64,failed,rejected,20000,mean_absolute_tolerance=1d-16)
  if(.not.rejected%valid)error stop 'zero kernel'
  call evaluate_material_age_cache_mean(failed,1001_int64,1010_int64,1004_int64,4_int64,1,1_int64,head(1),0d0,value)
  if(.not.value%valid.or.value%value/=0)error stop 'zero mean without division'
  call evaluate_material_age_cache_mean(cache,1002_int64,1010_int64,1004_int64,4_int64,1,1_int64,horizon,dt,value)
  if(value%valid)error stop 'wrong physics'
  call evaluate_material_age_cache_mean(cache,1001_int64,1011_int64,1004_int64,4_int64,1,1_int64,horizon,dt,value)
  if(value%valid)error stop 'wrong source'
  call evaluate_material_age_cache_mean(cache,1001_int64,1010_int64,1005_int64,4_int64,1,1_int64,horizon,dt,value)
  if(value%valid)error stop 'wrong lineage'
  call evaluate_material_age_cache_mean(cache,1001_int64,1010_int64,1004_int64,4_int64,2,1_int64,horizon,dt,value)
  if(value%valid)error stop 'wrong node'
  call evaluate_material_age_cache_mean(cache,1001_int64,1010_int64,1004_int64,4_int64,1,2_int64,horizon,dt,value)
  if(value%valid)error stop 'wrong activation'
  write(*,*)'GROWN_CLOCK_GUARDS_PASS'
end program
