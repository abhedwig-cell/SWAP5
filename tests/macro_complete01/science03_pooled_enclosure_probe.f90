program science03_pooled_enclosure_probe
  use,intrinsic::iso_fortran_env,only:int64,real64,real128
  use mod_macropore_continuation_state
  use mod_macropore_material_codec
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_pooled_reference
  implicit none
  type(macropore_continuation_state_t)::state,before,cold
  type(macropore_history_reference_config_t)::config
  type(pooled_reference_context_t)::context
  type(pooled_reference_report_t)::prepared
  type(pooled_reference_enclosure_report_t)::r
  integer(int64),allocatable::words(:),after(:)
  integer::unit,bytes,cap,node,query,paid,panels
  logical::ok
  character(2048)::capsule,mode,arg
  call get_command_argument(1,capsule);call get_command_argument(2,mode);call get_command_argument(3,arg)
  cap=20000;if(len_trim(arg)>0)read(arg,*)cap
  node=1;call get_command_argument(4,arg);if(len_trim(arg)>0)read(arg,*)node
  panels=256;call get_command_argument(5,arg);if(len_trim(arg)>0)read(arg,*)panels
  inquire(file=trim(capsule),size=bytes);allocate(words(bytes/8))
  open(newunit=unit,file=trim(capsule),access='stream',form='unformatted',status='old');read(unit)words;close(unit)
  call decode_macropore_material_words(words,state,ok);call require(ok,'actual prior schema3 component')
  before=state
  config%physics_identity=state%material_history%physics_identity;config%source_rule_identity=state%material_history%source_rule_identity
  config%theta_s=[.405d0,.405d0];config%theta_r=[.055d0,.055d0]
  config%sorptivity_max=[.1d0,.1d0];config%sorptivity_alpha=[1d0,1d0]
  config%height_cm=[1d0,1d0];config%diameter_cm=[10d0,10d0]
  allocate(config%nominal_wall_fraction(2,2));config%nominal_wall_fraction=.5d0
  if(trim(mode)=='calibrated')then
    config%sorptivity_max=2.129973435840454d0;config%sorptivity_alpha=.7873493975544719d0
  endif
  if(trim(mode)=='zero')config%sorptivity_max=0
  do query=1,2
    if(2*query>state%material_history%accepted_day)exit
    call prepare_pooled_reference(state,config,node,context,prepared,cap);paid=prepared%work_used
    call require(prepared%available,'declared context within selected budget')
    call evaluate_pooled_reference_enclosed(context,real(2*query,real128),2d-15,r,cap-paid,panels)
    paid=paid+r%work_used
    write(*,'(A,3I8,2ES27.17,6I10,2L3)')'ENCLOSED_NATIVE ',node,2*query,cap,r%reference,r%error_allowance, &
      r%status,r%work_used,paid,r%panels,r%range_panels,r%maximum_depth,r%available,r%spatial_error_bound_available
    call require(paid<=cap+1,'single source budget including preparation')
    if(r%available)then
      call require(r%spatial_error_bound_available.and.r%error_allowance<=2d-15,'conditional complete spatial allowance')
    else
      call require(r%reference==0.and.r%error_allowance==0,'no partial source on refusal')
      ! A retry is an independent proposal with a fresh paid preparation.
      call prepare_pooled_reference(state,config,node,context,prepared,20000);paid=prepared%work_used
      call require(prepared%available,'fresh retry preparation')
      call evaluate_pooled_reference_enclosed(context,real(2*query,real128),2d-15,r,20000-paid)
      paid=paid+r%work_used
      call require(r%available.and.paid<=20000,'separate full-budget source retry')
      write(*,'(A,3I8,2ES27.17,6I10,2L3)')'ENCLOSED_RETRY ',node,2*query,20000,r%reference,r%error_allowance, &
        r%status,r%work_used,paid,r%panels,r%range_panels,r%maximum_depth,r%available,r%spatial_error_bound_available
    endif
    call require(state%same_values(before),'native source owner immutable')
  enddo
  call encode_macropore_material_words(state,after,ok)
  call require(ok.and.all(after==words),'native source words exact')
  open(newunit=unit,file='own-component.bin',access='stream',form='unformatted',status='new');write(unit)after;close(unit)
  write(*,*)'POOLED_ENCLOSURE_PROBE_PASS'
contains
  subroutine require(valid,label)
    logical,intent(in)::valid
    character(*),intent(in)::label
    if(.not.valid)then
      write(*,*)'POOLED_ENCLOSURE_PROBE_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
