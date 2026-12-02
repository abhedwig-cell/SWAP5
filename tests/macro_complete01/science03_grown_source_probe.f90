program grown_source_probe
  use,intrinsic::iso_fortran_env,only:int64,real64,real128
  use mod_macropore_continuation_state
  use mod_macropore_history_reference
  use mod_macropore_arrival_source
  use mod_macropore_history_prefix_cache
  use mod_macropore_material_age_cache
  implicit none
  type(macropore_continuation_state_t)::state,before,scratch
  type(arrival_source_result_t)::source_result,retry_source
  real(real64)::fn(24),fw(24),day,wet,dmass,lo_day
  type(macropore_material_frame_t),allocatable::newframes(:)
  type(arrival_source_result_t)::root_source
  type(grown_arrival_context_t)::context_guard
  type(macropore_history_reference_config_t)::bad_config
  integer::root_work,root_iterations,failed_work,retry_work,retry_iterations
  real(real64)::root_day,previous_day,failed_day,unused_previous,rr_left,rr_right,hsat,retry_day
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
  read(10,*)fn
  read(10,*)fw
  close(10)
  before=state
  dmass=head(6)*(head(7)-state%material_history%frames(nf)%theta_end)
  lo_day=head(1)+dmass
  if(lo_day-head(1)<dmass)lo_day=nearest(lo_day,1d0)
  call find_root(horizon,20000,root_day,previous_day,root_work,root_iterations,root_source,rr_left,rr_right,ok)
  if(.not.ok)then
    write(*,*)'GROWN_SOURCE_ROOT_REFUSED ',root_work,root_iterations
    error stop 'original grown-prefix scalar root'
  endif
  call find_root(horizon,root_work-1,failed_day,unused_previous,failed_work,retry_iterations,retry_source, &
    lower,upper,ok)
  if(ok.or.failed_day/=0.or.failed_work/=root_work)error stop 'late root work refusal'
  call find_root(head(1)+(horizon-head(1))/2,20000,retry_day,unused_previous,retry_work,retry_iterations,retry_source, &
    lower,upper,ok)
  if(.not.ok.or.retry_day/=root_day.or.retry_source%rate/=root_source%rate)error stop 'direct smaller root retry'
  if(.not.state%same_values(before))error stop 'root changed physical owner'
  call prepare_grown_arrival_context(state,config,1,horizon,context_guard,built,20000)
  if(.not.built%valid)error stop 'context guard preparation'
  bad_config=config;bad_config%theta_r(1)=nearest(config%theta_r(1),1d0)
  call evaluate_grown_arrival_front_source(state,bad_config,1,root_day, &
    state%material_history%frames(nf)%wet_upper_end_cm(1),1d0,1.5d0,fn,fw,retry_source,20000,context_guard)
  if(retry_source%valid.or.retry_source%rate/=0)error stop 'same identities changed literal config'
  scratch=state;scratch%sorptivity(1,1)=1d0
  call evaluate_grown_arrival_front_source(scratch,config,1,root_day, &
    state%material_history%frames(nf)%wet_upper_end_cm(1),1d0,1.5d0,fn,fw,retry_source,20000,context_guard)
  if(retry_source%valid.or.retry_source%rate/=0)error stop 'changed exact origin'
  call evaluate_grown_arrival_front_source(state,config,1,nearest(horizon,1d0), &
    state%material_history%frames(nf)%wet_upper_end_cm(1),1d0,1.5d0,fn,fw,retry_source,20000,context_guard)
  if(retry_source%valid.or.retry_source%rate/=0)error stop 'context horizon'
  call prepare_grown_arrival_context(state,config,1,horizon,context_guard,rejected,built%work_used-1)
  if(rejected%valid.or.rejected%status/=2)error stop 'context preparation budget'
  call evaluate_grown_arrival_front_source(state,config,1,root_day, &
    state%material_history%frames(nf)%wet_upper_end_cm(1),1d0,1.5d0,fn,fw,retry_source,20000,context_guard)
  if(retry_source%valid.or.retry_source%rate/=0)error stop 'failed preparation cannot reuse old context'
  write(*,*)'GROWN_SOURCE_CONTEXT_GUARDS_PASS'
  wet=(state%water_domain_cp(1,1)+((root_day-head(1))-dmass))/.05d0
  hsat=(.95d0+.12d0*(wet+.5d0))/(.95d0+.12d0)
  write(*,'(A,3I8,9ES27.17)')'GROWN_SOURCE_ROOT ',root_work,root_iterations,retry_work,previous_day,root_day, &
    rr_left,rr_right,wet,hsat,root_source%rate,root_source%reference,dmass
  do mode=1,5
    day=lo_day
    if(mode==2)day=1.0000106815981324d0
    if(mode>=3)day=horizon
    wet=(state%water_domain_cp(1,1)+((day-head(1))-dmass))/.05d0
    if(mode==4)wet=state%material_history%frames(nf)%wet_upper_end_cm(1)
    if(mode==5)then
      day=root_day
      wet=(state%water_domain_cp(1,1)+((day-head(1))-dmass))/.05d0
    endif
    call evaluate_grown_arrival_front_source(state,config,1,day,wet,1d0,1.5d0,fn,fw,source_result,20000)
    write(*,'(A,3I8,L2,1X,A,12ES27.17)')'GROWN_SOURCE ',mode,source_result%work_used,source_result%cut_iterations, &
      source_result%valid,trim(source_result%stage),day,wet,source_result%reference,source_result%rate, &
      source_result%old_excess,source_result%past_excess,source_result%young_excess,source_result%cut, &
      source_result%mean_lower,source_result%past_crossing_margin,source_result%rate_error,source_result%mean_error
    if(.not.source_result%valid)error stop 'native grown endpoint source'
    if(.not.state%same_values(before))error stop 'source mutated original history'
    cap=source_result%work_used-1
    call evaluate_grown_arrival_front_source(state,config,1,day,wet,1d0,1.5d0,fn,fw,retry_source,cap)
    if(retry_source%valid.or.retry_source%status/=2.or.retry_source%work_used/=cap+1.or. &
      retry_source%rate/=0.or.retry_source%reference/=0)error stop 'late source budget refusal'
    call evaluate_grown_arrival_front_source(state,config,1,day,wet,1d0,1.5d0,fn,fw,retry_source,20000)
    if(.not.retry_source%valid.or.retry_source%rate/=source_result%rate.or. &
      retry_source%reference/=source_result%reference)error stop 'direct source retry'
    scratch=state
    associate(h=>scratch%material_history)
      allocate(newframes(nf+1));newframes(:nf)=h%frames
      newframes(nf+1)=h%frames(nf)
      associate(f=>newframes(nf+1))
        f%frame_id=nf+1;f%begin_day=head(1);f%end_day=day
        f%theta_begin=h%frames(nf)%theta_end;f%theta_end=head(7)
        f%wet_upper_begin_cm=h%frames(nf)%wet_upper_end_cm;f%wet_upper_end_cm=[wet]
      end associate
      call move_alloc(newframes,h%frames)
      h%accepted_day=day;h%revision=h%revision+1
      call evaluate_history_reference(h,config,1,day,2d-15,reference)
      if(.not.reference%valid.or.abs(reference%reference-source_result%reference)>2d-15)error stop 'raw native theory closure'
      write(*,'(A,I8,2ES27.17)')'GROWN_SOURCE_THEORY_CLOSURE ',mode,reference%reference, &
        reference%reference-source_result%reference
    end associate
  enddo
  write(*,*)'GROWN_SOURCE_BUDGET_RETRY_AND_RAW_NATIVE_CLOSURE_PASS'
contains
  subroutine family_value(time,limit,used,residual,s,yes,context)
    real(real64),intent(in)::time
    integer,intent(in)::limit
    integer,intent(inout)::used
    real(real64),intent(out)::residual
    type(arrival_source_result_t),intent(out)::s
    logical,intent(out)::yes
    type(grown_arrival_context_t),intent(in)::context
    real(real64)::duration,wet_end,lower_head
    yes=.false.;residual=0;s=arrival_source_result_t()
    if(limit-used<=4)then
      used=limit+1;return
    endif
    used=used+4
    duration=time-head(1)
    wet_end=(state%water_domain_cp(1,1)+(duration-dmass))/.05d0
    lower_head=(.95d0+.12d0*(wet_end+.5d0))/(.95d0+.12d0)
    call evaluate_grown_arrival_front_source(state,config,1,time,wet_end,1d0,1.5d0,fn,fw,s,limit-used,context)
    used=used+s%work_used
    if(.not.s%valid)return
    residual=dmass-duration*(.95d0*(lower_head-1)+s%rate);yes=.true.
    write(*,'(A,2I8,2ES27.17)')'GROWN_ROOT_QUERY ',used,s%work_used,time,residual
  end subroutine
  subroutine find_root(final_time,limit,day,previous,used,iterations,s,left_res,right_res,yes)
    real(real64),intent(in)::final_time
    integer,intent(in)::limit
    real(real64),intent(out)::day,previous,left_res,right_res
    integer,intent(out)::used,iterations
    type(arrival_source_result_t),intent(out)::s
    logical,intent(out)::yes
    real(real64)::a0,a1,fa,fb,m,vm,radicand,point,vpoint
    integer::iteration
    type(grown_arrival_context_t)::context
    type(material_age_cache_build_t)::prepared
    logical::closed,query_ok
    yes=.false.;day=0;previous=0;used=0;iterations=0;s=arrival_source_result_t();left_res=0;right_res=0
    call prepare_grown_arrival_context(state,config,1,final_time,context,prepared,limit)
    used=prepared%work_used
    if(.not.prepared%valid)return
    a0=lo_day;a1=final_time
    call family_value(a0,limit,used,fa,s,yes,context)
    if(.not.yes)return
    call family_value(a1,limit,used,fb,s,yes,context)
    if(.not.yes)return
    yes=.false.
    if(fa<=0.or.fb>=0)return
    do iteration=1,64
      iterations=iteration
      if(a1-a0<=spacing(a0))exit
      m=a0+(a1-a0)/2
      call family_value(m,limit,used,vm,s,yes,context)
      if(.not.yes)return
      call adjacent_bracket(m,vm,a0,a1,fa,fb,limit,used,context,closed,query_ok)
      if(.not.query_ok)return
      if(closed)exit
      yes=.false.;radicand=vm*vm-fa*fb;point=m
      if(radicand>0)point=m+(m-a0)*vm/sqrt(radicand)
      if(point<=a0.or.point>=a1.or.point==m)then
        if(vm>0)then
          a0=m;fa=vm
        else
          a1=m;fb=vm
        endif
      else
        call family_value(point,limit,used,vpoint,s,yes,context)
        if(.not.yes)return
        call adjacent_bracket(point,vpoint,a0,a1,fa,fb,limit,used,context,closed,query_ok)
        if(.not.query_ok)return
        if(closed)exit
        yes=.false.
        if(vm*vpoint<0)then
          if(m<point)then
            a0=m;fa=vm;a1=point;fb=vpoint
          else
            a0=point;fa=vpoint;a1=m;fb=vm
          endif
        else if(fa*vpoint<0)then
          a1=point;fb=vpoint
        else
          a0=point;fa=vpoint
        endif
      endif
    enddo
    if(iteration>64)return
    call family_value(a1,limit,used,fb,s,yes,context)
    if(.not.yes)return
    yes=.false.
    if(abs(fb)>2d-15.or.fa<=0.or.fb>=0)return
    day=a1;previous=a0;left_res=fa;right_res=fb;yes=.true.
  end subroutine
  subroutine adjacent_bracket(time,residual,a0,a1,fa,fb,limit,used,context,closed,yes)
    real(real64),intent(in)::time,residual
    real(real64),intent(inout)::a0,a1,fa,fb
    integer,intent(in)::limit
    integer,intent(inout)::used
    type(grown_arrival_context_t),intent(in)::context
    logical,intent(out)::closed,yes
    type(arrival_source_result_t)::s
    real(real64)::matrix_lower,neighbor,fneighbor
    closed=.false.;yes=.true.
    matrix_lower=.95d0*((.95d0+.12d0*(state%material_history%frames(nf)%wet_upper_end_cm(1)+.5d0))/1.07d0-1)
    if(matrix_lower<=0.or.abs(residual)>4*matrix_lower*spacing(time).or.residual==0)return
    neighbor=nearest(time,sign(1d0,residual))
    if(neighbor<a0.or.neighbor>a1)return
    if(neighbor==a0)then
      fneighbor=fa
    else if(neighbor==a1)then
      fneighbor=fb
    else
      call family_value(neighbor,limit,used,fneighbor,s,yes,context)
      if(.not.yes)return
    endif
    if(residual*fneighbor>=0)return
    if(residual>0)then
      a0=time;fa=residual;a1=neighbor;fb=fneighbor
    else
      a0=neighbor;fa=fneighbor;a1=time;fb=residual
    endif
    closed=.true.
  end subroutine
end program
