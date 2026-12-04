program science03_pooled_birth_window_probe
  use,intrinsic::iso_fortran_env,only:int64,real64,real128
  use mod_macropore_continuation_state
  use mod_macropore_material_codec
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_pooled_reference
  implicit none
  type(macropore_continuation_state_t)::state,before
  type(macropore_history_reference_config_t)::config
  type(pooled_reference_context_t)::context
  type(pooled_reference_report_t)::prepared
  type(pooled_reference_enclosure_report_t)::r
  type(pooled_point_clock_report_t)::clock
  type(pooled_reference_time_bound_t)::time_bound
  integer(int64),allocatable::words(:),after(:)
  integer::unit,bytes,cap,node,paid,panels,uses
  logical::ok,capture
  real(real128)::query,window_begin,height,physical_error
  real(real64)::input_height
  character(2048)::capsule,arg
  call get_command_argument(1,capsule);call get_command_argument(2,arg);read(arg,*)input_height
  height=real(input_height,real128)
  query=4;uses=0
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
  call prepare_pooled_reference(state,config,node,context,prepared,cap,capture);paid=prepared%work_used
  call require(prepared%available,'declared paid front provenance')
  if(trim(arg)=='absolute')then
    call evaluate_pooled_reference_factored(context,query,2d-15,r,cap-paid,panels,uses)
    window_begin=0;physical_error=0
  else if(trim(arg)=='full-window'.or.trim(arg)=='zero-window'.or.trim(arg)=='reverse-window'.or.trim(arg)=='seam-window')then
    window_begin=0;physical_error=0
    if(trim(arg)=='zero-window')window_begin=query
    if(trim(arg)=='reverse-window')window_begin=query+1
    if(trim(arg)=='seam-window')window_begin=2
    call evaluate_pooled_reference_birth_window(context,window_begin,query,2d-15,r,cap-paid,panels)
  else
    call evaluate_pooled_point_clock(context,2,height,query,clock,cap-paid)
    paid=paid+clock%work_used;call require(clock%available.and.clock%active,'actual selected clock')
    window_begin=clock%birth_day
    call bound_pooled_reference_query_time(context,window_begin,clock%birth_error,time_bound,cap-paid)
    paid=paid+time_bound%work_used;call require(time_bound%available,'actual selected time bound')
    call evaluate_pooled_reference_birth_window(context,window_begin,query,2d-15,r,cap-paid,panels)
    physical_error=time_bound%error_allowance
  endif
  paid=paid+r%work_used
  write(*,'(a,1x,es46.36e4)')'WINDOW_HEIGHT',height
  write(*,'(a,3(1x,es46.36e4))')'WINDOW_QUERY',window_begin,query,physical_error
  write(*,'(a,3i8,2es27.17,7i10,2l3)')'WINDOW_NATIVE ',node,cap,panels,r%reference,r%error_allowance, &
    r%status,r%work_used,paid,r%panels,r%range_panels,r%maximum_depth,uses,r%available,r%spatial_error_bound_available
  call require(paid<=cap+1,'one paid source counter')
  if(r%available)then
    call require(r%spatial_error_bound_available.and.r%error_allowance<=2d-15,'conditional complete spatial allowance')
  else
    call require(r%reference==0.and.r%error_allowance==0,'no partial source on refusal')
  endif
  call require(state%same_values(before),'native source owner immutable')
  call encode_macropore_material_words(state,after,ok)
  call require(ok.and.all(after==words),'native source words exact')
  open(newunit=unit,file='own-component.bin',access='stream',form='unformatted',status='new');write(unit)after;close(unit)
contains
  subroutine require(valid,label)
    logical,intent(in)::valid
    character(*),intent(in)::label
    if(.not.valid)then
      write(*,*)'FACTORED_PROBE_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
