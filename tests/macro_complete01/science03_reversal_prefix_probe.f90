program science03_reversal_prefix_probe
  use,intrinsic::iso_fortran_env,only:int64,real128
  use mod_macropore_continuation_state
  use mod_macropore_material_codec
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_reversal_prefix
  implicit none
  type(macropore_continuation_state_t)::state,before,negative
  type(macropore_history_reference_config_t)::config,wrong
  type(reversal_prefix_report_t)::r,refused,retry
  integer(int64),allocatable::words(:),after(:),negwords(:)
  integer::unit,bytes,total,cap,node
  logical::ok
  character(2048)::capsule,path,mode,arg
  call get_command_argument(1,capsule);call get_command_argument(2,path)
  call load(capsule,words,state);before=state
  config%physics_identity=state%material_history%physics_identity
  config%source_rule_identity=state%material_history%source_rule_identity
  config%theta_s=[.405d0,.405d0];config%theta_r=[.055d0,.055d0]
  config%sorptivity_max=spread(2.129973435840454d0,1,2)
  config%sorptivity_alpha=spread(.7873493975544719d0,1,2)
  config%height_cm=[1d0,1d0];config%diameter_cm=[10d0,10d0]
  allocate(config%nominal_wall_fraction(2,2));config%nominal_wall_fraction=.5d0
  call get_command_argument(3,mode)
  node=1;if(trim(mode)=='node2')node=2
  if(trim(mode)=='direct')then
    cap=20000;call get_command_argument(4,arg);if(len_trim(arg)>0)read(arg,*)cap
    call evaluate_reversal_prefix(state,config,1,r,cap,256)
    write(*,'(a,3i8,3es48.37e4,2es27.17)')'PREFIX_NATIVE ',r%status,r%work_used,r%panels, &
      r%query_day,r%value,r%error_allowance,r%reference,r%reference_error
    call require(state%same_values(before),'direct source immutable')
    call encode_macropore_material_words(state,after,ok)
    call require(ok.and.all(after==words),'direct native words exact')
    open(newunit=unit,file='own-component.bin',access='stream',form='unformatted',status='new');write(unit)after;close(unit)
    stop
  endif
  total=0
  call evaluate_reversal_prefix(state,config,node,r,20000-total,256);total=total+r%work_used
  call require(r%available.and.r%query_day==3,'actual native prefix query3')
  write(*,'(a,3i8,3es48.37e4,2es27.17)')'PREFIX_NATIVE ',r%status,r%work_used,r%panels, &
    r%query_day,r%value,r%error_allowance,r%reference,r%reference_error
  call evaluate_reversal_prefix(state,config,node,refused,r%work_used-1,256);total=total+refused%work_used
  call require(.not.refused%available.and.refused%status==2.and.refused%work_used==r%work_used,'actual final visit refusal')
  call require(refused%value==0.and.refused%reference==0.and.refused%query_day==0,'no partial prefix packet')
  call evaluate_reversal_prefix(state,config,node,retry,20000-total,256);total=total+retry%work_used
  call require(retry%available.and.retry%value==r%value.and.retry%error_allowance==r%error_allowance,'fresh prefix retry exact')
  call require(retry%reference==r%reference.and.retry%reference_error==r%reference_error.and.retry%work_used==r%work_used,'real64 retry exact')
  call evaluate_reversal_prefix(state,config,node,refused,20000-total,3);total=total+refused%work_used
  call require(.not.refused%available.and.refused%status==5.and.refused%reference==0,'four-panel requirement')
  wrong=config;wrong%source_rule_identity=wrong%source_rule_identity+1
  call evaluate_reversal_prefix(state,wrong,node,refused,20000-total,256);total=total+refused%work_used
  call require(.not.refused%available.and.refused%reference==0,'foreign source config refuses')
  call load(path,negwords,negative)
  call evaluate_reversal_prefix(negative,config,node,refused,20000-total,256);total=total+refused%work_used
  call require(.not.refused%available.and.refused%status==3.and.refused%reference==0,'native-ready reversal negative')
  call require(state%same_values(before),'native source immutable')
  call encode_macropore_material_words(state,after,ok)
  call require(ok.and.all(after==words),'native source words exact')
  call require(total<=20000,'one combined control ledger')
  open(newunit=unit,file='own-component.bin',access='stream',form='unformatted',status='new');write(unit)after;close(unit)
  write(*,'(a,i8)')'PREFIX_NATIVE_CONTROLS_PASS ',total
contains
  subroutine load(file,w,s)
    character(*),intent(in)::file
    integer(int64),allocatable,intent(out)::w(:)
    type(macropore_continuation_state_t),intent(out)::s
    inquire(file=trim(file),size=bytes);allocate(w(bytes/8))
    open(newunit=unit,file=trim(file),access='stream',form='unformatted',status='old');read(unit)w;close(unit)
    call decode_macropore_material_words(w,s,ok);call require(ok,'native schema3 decode and readiness')
  end subroutine
  subroutine require(valid,label)
    logical,intent(in)::valid
    character(*),intent(in)::label
    if(.not.valid)then
      write(*,*)'PREFIX_NATIVE_PROBE_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
