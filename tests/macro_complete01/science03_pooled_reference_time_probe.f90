program science03_pooled_reference_time_probe
  use,intrinsic::iso_fortran_env,only:int64,real64,real128
  use mod_macropore_continuation_state
  use mod_macropore_material_codec
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_pooled_reference
  implicit none
  type(macropore_continuation_state_t)::state,before
  type(macropore_history_reference_config_t)::config
  type(pooled_reference_context_t)::context(2)
  type(pooled_reference_report_t)::prepared
  type(pooled_reference_enclosure_report_t)::r
  type(pooled_point_clock_report_t)::clock
  type(pooled_reference_time_bound_t)::time_bound
  integer(int64),allocatable::words(:),after(:)
  integer::unit,bytes,cap,node,paid,panels,uses,stage,status
  logical::ok,capture,valid
  real(real128)::query,values(3),errors(3)
  character(2048)::capsule,arg
  call get_command_argument(1,capsule);call get_command_argument(2,arg);read(arg,*)query
  cap=20000;call get_command_argument(3,arg);if(len_trim(arg)>0)read(arg,*)cap
  node=1;call get_command_argument(4,arg);if(len_trim(arg)>0)read(arg,*)node
  panels=256;call get_command_argument(5,arg);if(len_trim(arg)>0)read(arg,*)panels
  capture=.true.;call get_command_argument(6,arg);if(trim(arg)=='missing')capture=.false.
  inquire(file=trim(capsule),size=bytes);allocate(words(bytes/8))
  open(newunit=unit,file=trim(capsule),access='stream',form='unformatted',status='old');read(unit)words;close(unit)
  call decode_macropore_material_words(words,state,ok);call require(ok,'actual prior schema3 component')
  before=state
  config%physics_identity=state%material_history%physics_identity;config%source_rule_identity=state%material_history%source_rule_identity
  config%theta_s=[.405d0,.405d0];config%theta_r=[.055d0,.055d0]
  config%sorptivity_max=spread(2.129973435840454d0,1,2);config%sorptivity_alpha=spread(.7873493975544719d0,1,2)
  config%height_cm=[1d0,1d0];config%diameter_cm=[10d0,10d0]
  allocate(config%nominal_wall_fraction(2,2));config%nominal_wall_fraction=.5d0
  if(trim(arg)=='controls')then
    call run_controls()
    goto 900
  endif
  paid=0;values=0;errors=0;stage=0;status=0;valid=.false.
  do node=1,2
    stage=node
    call prepare_pooled_reference(state,config,node,context(node),prepared,cap-paid,.true.)
    paid=paid+prepared%work_used;status=prepared%status
    if(.not.prepared%available)exit
    if(node==1)then
      call evaluate_pooled_point_clock(context(1),2,real(.1d0,real128),4._real128,clock,cap-paid)
      paid=paid+clock%work_used;status=clock%status
      if(.not.clock%available.or..not.clock%active)exit
      query=clock%birth_day
      call bound_pooled_reference_query_time(context(1),query,clock%birth_error,time_bound,cap-paid)
      paid=paid+time_bound%work_used;status=time_bound%status
      if(.not.time_bound%available)exit
      write(*,'(a,4es46.36e4,3i10)')'POINT_CLOCK ',clock%birth_day,clock%birth_error,time_bound%slope_bound, &
        time_bound%error_allowance,clock%events,clock%work_used,time_bound%work_used
    endif
    call evaluate_pooled_reference_factored(context(node),4._real128,2d-15,r,cap-paid,panels,uses)
    paid=paid+r%work_used;status=r%status
    if(.not.r%available)exit
    values(node)=real(r%reference,real128);errors(node)=real(r%error_allowance,real128)
    write(*,'(a,i5,2es27.17,4i10)')'PAIR_CURRENT ',node,r%reference,r%error_allowance,paid,r%panels,r%maximum_depth,uses
  enddo
  if(node==3)then
    stage=3
    call evaluate_pooled_reference_factored(context(1),query,2d-15,r,cap-paid,panels,uses)
    paid=paid+r%work_used;status=r%status
    if(r%available)then
      values(3)=real(r%reference,real128);errors(3)=real(r%error_allowance,real128)+time_bound%error_allowance;valid=.true.
      call require(errors(3)<=real(2d-15,real128),'physical birth reference retains original gate')
      write(*,'(a,2es27.17,4i10)')'PAIR_BIRTH ',r%reference,r%error_allowance,paid,r%panels,r%maximum_depth,uses
    endif
  endif
  if(.not.valid)then
    values=0;errors=0
  endif
  write(*,'(a,4i10,2es46.36e4,l3)')'PAIR_RESULT ',cap,paid,stage,status,sum(values),sum(errors),valid
  call require(paid<=cap+1,'one paid whole-profile and selected birth counter')
900 continue
  call require(state%same_values(before),'native source owner immutable')
  call encode_macropore_material_words(state,after,ok)
  call require(ok.and.all(after==words),'native source words exact')
  open(newunit=unit,file='own-component.bin',access='stream',form='unformatted',status='new');write(unit)after;close(unit)
contains
  subroutine run_controls()
    type(macropore_continuation_state_t)::scaled
    type(pooled_point_clock_report_t)::c0,c1
    type(pooled_reference_time_bound_t)::b0,b1
    integer::i
    call prepare_pooled_reference(state,config,1,context(1),prepared,20000,.true.)
    call require(prepared%available,'control original context')
    call evaluate_pooled_point_clock(context(1),2,real(.1d0,real128),4._real128,c0,20000)
    call require(c0%available.and.c0%active.and.c0%events==2,'actual active rebirth')
    call bound_pooled_reference_query_time(context(1),c0%birth_day,1.e-6_real128,b0,20000)
    call require(b0%available,'original finite radius')
    write(*,'(a,4es46.36e4)')'TIME_CONTROL ',c0%birth_day,1.e-6_real128,b0%slope_bound,b0%error_allowance
    call bound_pooled_reference_query_time(context(1),3._real128,1.e-6_real128,b1,20000)
    call require(.not.b1%available.and.b1%status==3.and.b1%slope_bound==0.and.b1%error_allowance==0,'seam interval refused')
    call bound_pooled_reference_query_time(context(1),c0%birth_day,1.e-6_real128,b1,1)
    call require(.not.b1%available.and.b1%status==2.and.b1%work_used==2.and.b1%slope_bound==0,'time budget refused')
    call evaluate_pooled_point_clock(context(1),2,real(.1d0,real128),4._real128,c1,1)
    call require(.not.c1%available.and.c1%status==2.and.c1%work_used==2.and.c1%birth_day==0,'clock budget refused')
    call evaluate_pooled_point_clock(context(1),2,real(.1d0,real128),0._real128,c1,20000)
    call require(.not.c1%available.and.c1%status==3,'zero-age epoch begin refused')
    call evaluate_pooled_point_clock(context(1),2,real(.8d0,real128),4._real128,c1,20000)
    call require(c1%available.and..not.c1%active.and.c1%birth_day==0.and.c1%birth_error==0,'actual dry material')
    call bound_pooled_reference_query_time(context(1),3._real128,0._real128,b1,20000)
    call require(b1%available.and.b1%error_allowance==0.and.b1%slope_bound==0,'exact query has zero shift')
    scaled=state
    scaled%material_history%accepted_day=2*scaled%material_history%accepted_day
    scaled%material_history%activation_begin_day=2*scaled%material_history%activation_begin_day
    do i=1,size(scaled%material_history%frames)
      scaled%material_history%frames(i)%begin_day=2*scaled%material_history%frames(i)%begin_day
      scaled%material_history%frames(i)%end_day=2*scaled%material_history%frames(i)%end_day
    enddo
    call require(scaled%ready(),'manufactured factor2 time-scaled raw history')
    call prepare_pooled_reference(scaled,config,1,context(2),prepared,20000,.true.)
    call require(prepared%available,'manufactured time-scaled context')
    call evaluate_pooled_point_clock(context(2),2,real(.1d0,real128),8._real128,c1,20000)
    call require(c1%available.and.c1%active.and.c1%birth_day==2*c0%birth_day,'scaled actual clock')
    call bound_pooled_reference_query_time(context(2),c1%birth_day,2.e-6_real128,b1,20000)
    call require(b1%available,'scaled finite radius')
    call require(abs(b1%slope_bound-b0%slope_bound/sqrt(2._real128))<1.e-27_real128,'span dimensional scaling')
    write(*,'(a,4es46.36e4)')'TIME_SCALED_CONTROL ',c1%birth_day,2.e-6_real128,b1%slope_bound,b1%error_allowance
    call encode_macropore_material_words(scaled,after,ok)
    call require(ok,'scaled input encoding')
    open(newunit=unit,file='scaled-input.bin',access='stream',form='unformatted',status='new');write(unit)after;close(unit)
    deallocate(after)
    write(*,'(a)')'TIME_CLOCK_SEAM_BUDGET_DRY_BEGIN_ZERO_SHIFT_AND_SPAN_CONTROLS_PASS'
  end subroutine
  subroutine require(valid,label)
    logical,intent(in)::valid
    character(*),intent(in)::label
    if(.not.valid)then
      write(*,*)'FACTORED_PAIR_PROBE_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
