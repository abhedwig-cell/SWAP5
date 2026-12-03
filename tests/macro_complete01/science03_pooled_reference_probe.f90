program science03_pooled_reference_probe
  use,intrinsic::iso_fortran_env,only:int64,real64,real128
  use mod_macropore_continuation_state
  use mod_macropore_material_codec
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_pooled_reference
  implicit none
  type(macropore_continuation_state_t)::state,before,cold
  type(macropore_material_frame_t),allocatable::frames(:)
  type(macropore_history_reference_config_t)::config
  type(pooled_reference_context_t)::context,failed
  type(pooled_reference_report_t)::report,point,result,retried
  integer(int64),allocatable::words(:),after(:)
  real(real64),allocatable::nodes(:),weights(:)
  real(real64)::times(5),heights(4),theta(5),column,allowance
  integer::unit,bytes,g,i,j,nq,domain,query,paid,cut
  logical::ok
  character(2048)::capsule,rule,mode,argument
  call get_command_argument(1,capsule);call get_command_argument(2,rule);call get_command_argument(3,mode)
  call get_command_argument(4,argument)
  inquire(file=trim(capsule),size=bytes);allocate(words(bytes/8))
  open(newunit=unit,file=trim(capsule),access='stream',form='unformatted',status='old');read(unit)words;close(unit)
  call decode_macropore_material_words(words,state,ok);call require(ok,'existing source-derived schema3 words')
  if(trim(mode)/='base'.and.trim(argument)/='cold')then
    allocate(frames(8));frames(:4)=state%material_history%frames
    do i=5,8
      j=mod(i-1,2)+3;frames(i)=state%material_history%frames(j);frames(i)%frame_id=i
      frames(i)%begin_day=(i-1)/2;frames(i)%end_day=frames(i)%begin_day+1
      if(i<=6)then
        frames(i)%capacity_begin_cm=state%material_history%frames(j)%capacity_end_cm
        frames(i)%capacity_end_cm=state%material_history%frames(j)%capacity_begin_cm
        frames(i)%water_begin_cm=state%material_history%frames(j)%water_end_cm
        frames(i)%water_end_cm=state%material_history%frames(j)%water_begin_cm
        frames(i)%wet_upper_begin_cm=state%material_history%frames(j)%wet_upper_end_cm
        frames(i)%wet_upper_end_cm=state%material_history%frames(j)%wet_upper_begin_cm
      endif
    enddo
    call move_alloc(frames,state%material_history%frames)
    state%material_history%accepted_day=4;state%material_history%revision=3
  endif
  config%physics_identity=state%material_history%physics_identity;config%source_rule_identity=state%material_history%source_rule_identity
  config%theta_s=[.405d0,.405d0];config%theta_r=[.055d0,.055d0]
  config%sorptivity_max=[.1d0,.1d0];config%sorptivity_alpha=[1d0,1d0]
  config%height_cm=[1d0,1d0];config%diameter_cm=[10d0,10d0]
  allocate(config%nominal_wall_fraction(2,2));config%nominal_wall_fraction=.5d0
  if(trim(mode)=='calibrated')then
    config%sorptivity_max=2.129973435840454d0;config%sorptivity_alpha=.7873493975544719d0
    theta=[.3d0,.32d0,.34d0,.31d0,.33d0]
    do g=1,4
      do i=1,2
        state%material_history%frames((g-1)*2+i)%theta_begin=theta(g)
        state%material_history%frames((g-1)*2+i)%theta_end=theta(g+1)
      enddo
    enddo
  endif
  call require(state%ready(),'declared source path state')
  before=state;call encode_macropore_material_words(state,words,ok);call require(ok,'probe raw input encode')
  open(newunit=unit,file='input-state.bin',access='stream',form='unformatted',status='new');write(unit)words;close(unit)
  write(*,'(A,*(ES27.17,1X))')'REFERENCE_CONFIG ',config%theta_s(1),config%theta_r(1),config%sorptivity_max(1), &
    config%sorptivity_alpha(1),config%height_cm(1),config%diameter_cm(1),config%nominal_wall_fraction(:,1), &
    state%material_history%matrix_reference_volume_cm(1)
  do i=1,size(state%material_history%frames)
    associate(f=>state%material_history%frames(i))
      write(*,'(A,2I5,*(ES27.17,1X))')'REFERENCE_FRAME ',i,f%node,f%begin_day,f%end_day,f%theta_begin,f%theta_end, &
        f%capacity_begin_cm,f%capacity_end_cm,f%water_begin_cm,f%water_end_cm
    end associate
  enddo
  open(newunit=unit,file=trim(rule),status='old',action='read');read(unit,*)nq
  allocate(nodes(nq),weights(nq))
  do i=1,nq
    read(unit,*)nodes(i),weights(i)
  enddo
  close(unit)
  times=[1.5d0,2d0,2.5d0,3.5d0,4d0];heights=[.1d0,.8d0,.1d0,.3d0]
  if(trim(mode)=='base')times(3:)=2d0
  call prepare_pooled_reference(state,config,1,context,report,20000)
  paid=report%work_used;call require(report%available,'actual stock reference context')
  write(*,*)'REFERENCE_PREP ',report%work_used
  do query=1,merge(2,5,trim(mode)=='base')
    do i=1,4
      domain=1;if(i>2)domain=2
      call evaluate_pooled_reference_point(context,domain,real(heights(i),real128),real(times(query),real128), &
        2d-15,point,20000-paid)
      paid=paid+point%work_used
      write(*,'(A,3I5,3ES27.17,ES46.35E4,5I10,2L3)')'REFERENCE_POINT ',query,domain,i,times(query), &
        point%reference,point%inner_error_allowance,point%last_activation_day,point%status,point%work_used,paid, &
        point%events,point%pieces,point%available,point%active_at_query
      if(point%status==POOLED_REFERENCE_WORK_LIMIT)exit
    enddo
    if(point%status==POOLED_REFERENCE_WORK_LIMIT)exit
  enddo
  call require(state%same_values(before),'point profile immutable raw owner')
  ! Full-rule attempts are independent complete source proposals: each owns a
  ! preparation + all actual inner/outer source queries under one20000 cap.
  do query=1,merge(1,2,trim(mode)=='base')
    call prepare_pooled_reference(state,config,1,context,report,20000);paid=report%work_used
    call require(report%available,'full proposal context')
    call evaluate_pooled_reference_rule(context,real(2*query,real128),nodes,weights,2d-15,result,20000-paid)
    paid=paid+result%work_used
    write(*,'(A,2I5,2ES27.17,4I10,2L3)')'REFERENCE_FULL ',nq,2*query,result%reference,result%inner_error_allowance, &
      result%status,result%work_used,paid,result%panels,result%available,result%spatial_error_bound_available
  enddo
  cut=result%work_used-1
  call evaluate_pooled_reference_rule(context,real(state%material_history%accepted_day,real128),nodes,weights,2d-15,retried,cut)
  call require(.not.retried%available.and.retried%status==POOLED_REFERENCE_WORK_LIMIT,'actual full-rule work refusal')
  call require(retried%work_used==cut+1,'exact full-rule refusal work')
  write(*,*)'REFERENCE_FULL_WORK_REFUSAL ',cut,retried%work_used
  call prepare_pooled_reference(state,config,1,failed,report,1)
  call require(.not.report%available.and.report%status==POOLED_REFERENCE_WORK_LIMIT,'real preparation budget refusal')
  call require(state%same_values(before),'work refusal leaves source exact')
  call encode_macropore_material_words(state,after,ok)
  call require(ok.and.all(after==words),'all source words unchanged')
  call decode_macropore_material_words(words,cold,ok);call require(ok.and.cold%same_values(state),'own source component read')
  call prepare_pooled_reference(cold,config,1,context,report,20000);paid=report%work_used
  call evaluate_pooled_reference_rule(context,real(state%material_history%accepted_day,real128),nodes,weights,2d-15,retried,20000-paid)
  call require(retried%status==result%status.and.(retried%available.eqv.result%available),'own recomputation status exact')
  call require(retried%reference==result%reference.and.retried%inner_error_allowance==result%inner_error_allowance,'own recomputation exact')
  ! One complete two-cell source proposal has one counter, including both
  ! preparations. There is no per-cell work reset or borrowed unused budget.
  paid=0;column=0;allowance=0
  do i=1,2
    call prepare_pooled_reference(state,config,i,context,report,20000-paid);paid=paid+report%work_used
    call require(report%available,'column preparation under common budget')
    call evaluate_pooled_reference_rule(context,real(state%material_history%accepted_day,real128),nodes,weights,2d-15,result,20000-paid)
    paid=paid+result%work_used
    if(.not.result%available)exit
    column=column+result%reference;allowance=allowance+result%inner_error_allowance
  enddo
  write(*,'(A,3I8,2ES27.17,2L3)')'REFERENCE_COLUMN ',nq,paid,result%status,column,allowance, &
    result%available,result%spatial_error_bound_available
  call require(paid<=20001,'column cap unchanged')
  call require(state%same_values(before),'column leaves physical owner exact')
  write(*,*)'POOLED_REFERENCE_PROBE_PASS'
contains
  subroutine require(valid,label)
    logical,intent(in)::valid
    character(*),intent(in)::label
    if(.not.valid)then
      write(*,*)'POOLED_REFERENCE_PROBE_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
