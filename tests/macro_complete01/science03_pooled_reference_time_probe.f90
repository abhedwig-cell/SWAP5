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
      write(*,'(a,2es27.17,4i10)')'PAIR_BIRTH ',r%reference,r%error_allowance,paid,r%panels,r%maximum_depth,uses
    endif
  endif
  if(.not.valid)then
    values=0;errors=0
  endif
  write(*,'(a,4i10,2es46.36e4,l3)')'PAIR_RESULT ',cap,paid,stage,status,sum(values),sum(errors),valid
  call require(paid<=cap+1,'one paid whole-profile and selected birth counter')
  call require(state%same_values(before),'native source owner immutable')
  call encode_macropore_material_words(state,after,ok)
  call require(ok.and.all(after==words),'native source words exact')
  open(newunit=unit,file='own-component.bin',access='stream',form='unformatted',status='new');write(unit)after;close(unit)
contains
  subroutine require(valid,label)
    logical,intent(in)::valid
    character(*),intent(in)::label
    if(.not.valid)then
      write(*,*)'FACTORED_PAIR_PROBE_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
