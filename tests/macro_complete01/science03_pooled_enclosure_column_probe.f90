program science03_pooled_enclosure_column_probe
  use,intrinsic::iso_fortran_env,only:int64,real64,real128
  use mod_macropore_continuation_state
  use mod_macropore_material_codec
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_pooled_reference
  implicit none
  type(macropore_continuation_state_t)::state,before
  type(macropore_history_reference_config_t)::config
  type(pooled_reference_context_t)::context
  type(pooled_reference_report_t)::prep
  type(pooled_reference_enclosure_report_t)::r
  integer(int64),allocatable::words(:),after(:)
  integer::unit,bytes,node,q,paid,status
  real(real128)::value,error
  logical::ok,available
  character(2048)::capsule
  call get_command_argument(1,capsule);inquire(file=trim(capsule),size=bytes);allocate(words(bytes/8))
  open(newunit=unit,file=trim(capsule),access='stream',form='unformatted',status='old');read(unit)words;close(unit)
  call decode_macropore_material_words(words,state,ok);if(.not.ok)error stop 1
  before=state
  config%physics_identity=state%material_history%physics_identity;config%source_rule_identity=state%material_history%source_rule_identity
  config%theta_s=[.405d0,.405d0];config%theta_r=[.055d0,.055d0]
  config%sorptivity_max=[2.129973435840454d0,2.129973435840454d0]
  config%sorptivity_alpha=[.7873493975544719d0,.7873493975544719d0]
  config%height_cm=[1d0,1d0];config%diameter_cm=[10d0,10d0]
  allocate(config%nominal_wall_fraction(2,2));config%nominal_wall_fraction=.5d0
  do q=2,4,2
    paid=0;value=0;error=0;available=.true.;status=1
    do node=1,2
      call prepare_pooled_reference(state,config,node,context,prep,20000-paid);paid=paid+prep%work_used
      if(.not.prep%available)then
        available=.false.;status=prep%status;exit
      endif
      call evaluate_pooled_reference_enclosed(context,real(q,real128),2d-15,r,20000-paid)
      paid=paid+r%work_used
      write(*,'(A,2I5,2ES27.17,4I10,L3)')'COLUMN_CELL ',q,node,r%reference,r%error_allowance, &
        r%status,paid,r%panels,r%range_panels,r%available
      if(.not.r%available)then
        available=.false.;status=r%status;exit
      endif
      value=value+real(r%reference,real128);error=error+real(r%error_allowance,real128)
    enddo
    if(.not.available)then
      value=0;error=0
    endif
    write(*,'(A,3I10,2ES47.35E4,L3)')'COLUMN_REFERENCE ',q,paid,status,value,error,available
    if(paid>20001.or..not.state%same_values(before))error stop 2
  enddo
  call encode_macropore_material_words(state,after,ok)
  if(.not.ok.or.any(after/=words))error stop 3
  open(newunit=unit,file='own-component.bin',access='stream',form='unformatted',status='new');write(unit)after;close(unit)
  write(*,*)'POOLED_ENCLOSURE_COLUMN_PASS'
end program
