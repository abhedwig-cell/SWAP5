program science03_reversal_history_probe
  use,intrinsic::iso_fortran_env,only:int64,real128
  use mod_macropore_continuation_state
  use mod_macropore_material_codec
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_reversal_history
  use mod_macropore_reversal_kernel,only:reversal_kernel_report_t
  implicit none
  type(macropore_continuation_state_t)::state,before,negative
  type(macropore_history_reference_config_t)::config,wrong
  type(reversal_history_t)::history,bad,recovered
  type(reversal_kernel_report_t)::prep,r,refused,retry
  integer(int64),allocatable::words(:),after(:),negwords(:)
  integer::unit,bytes,j,total,prepaid,querypaid
  logical::ok
  real(real128),parameter::roots(6)=[0._real128,.25_real128,.5_real128,.75_real128,1._real128,1.e-200_real128]
  character(2048)::capsule,path
  call get_command_argument(1,capsule);call get_command_argument(2,path)
  call load(capsule,words,state);before=state
  config%physics_identity=state%material_history%physics_identity
  config%source_rule_identity=state%material_history%source_rule_identity
  config%theta_s=[.405d0,.405d0];config%theta_r=[.055d0,.055d0]
  config%sorptivity_max=spread(2.129973435840454d0,1,2)
  config%sorptivity_alpha=spread(.7873493975544719d0,1,2)
  config%height_cm=[1d0,1d0];config%diameter_cm=[10d0,10d0]
  allocate(config%nominal_wall_fraction(2,2));config%nominal_wall_fraction=.5d0
  total=0
  call prepare_reversal_history(state,config,1,history,prep,20000-total);total=total+prep%work_used
  call require(prep%available,'actual state/config binding');prepaid=prep%work_used
  write(*,'(a,2i8)')'HISTORY_PREP ',prep%status,prepaid
  do j=1,size(roots)
    call evaluate_reversal_cohort(history,roots(j),0._real128,r,20000-total);total=total+r%work_used
    call require(r%available,'bound original birth-S0 cohort')
    if(j==1)call require(r%value==0.and.r%error_allowance==0,'zero duration exact')
    if(j==6)call require(r%value>r%error_allowance.and.r%error_allowance>0,'tiny duration retained')
    write(*,'(a,i3,i8,3es48.37e4)')'HISTORY_COHORT ',j,r%work_used,roots(j),r%value,r%error_allowance
  enddo
  querypaid=r%work_used
  call prepare_reversal_history(state,config,1,bad,refused,prepaid-1);total=total+refused%work_used
  call require(.not.refused%available.and.refused%status==2.and.refused%work_used==prepaid,'real preparation refusal')
  call evaluate_reversal_cohort(bad,.5_real128,0._real128,refused,20000-total)
  total=total+refused%work_used
  call require(.not.refused%available.and.refused%value==0,'refused object remains unavailable')
  call prepare_reversal_history(state,config,1,recovered,retry,20000-total);total=total+retry%work_used
  call require(retry%available.and.retry%work_used==prepaid,'fresh preparation recovery')
  call evaluate_reversal_cohort(recovered,1.e-200_real128,0._real128,retry,20000-total);total=total+retry%work_used
  call require(retry%available.and.retry%value==r%value.and.retry%error_allowance==r%error_allowance,'direct recovery exact')
  call evaluate_reversal_cohort(history,1.e-200_real128,0._real128,refused,querypaid-1);total=total+refused%work_used
  call require(.not.refused%available.and.refused%status==2.and.refused%work_used==querypaid,'real late query refusal')
  call require(refused%value==0.and.refused%error_allowance==0,'no partial late result')
  call evaluate_reversal_cohort(history,1.e-200_real128,0._real128,retry,20000-total);total=total+retry%work_used
  call require(retry%available.and.retry%value==r%value.and.retry%error_allowance==r%error_allowance,'immutable query retry')
  wrong=config;wrong%source_rule_identity=wrong%source_rule_identity+1
  call prepare_reversal_history(state,wrong,1,bad,refused,20000-total);total=total+refused%work_used
  call require(.not.refused%available,'foreign source config refuses')
  call prepare_reversal_history(state,config,2,bad,refused,20000-total);total=total+refused%work_used
  call require(.not.refused%available.and.refused%status==3,'unqualified node refuses')
  call load(path,negwords,negative)
  call prepare_reversal_history(negative,config,1,bad,refused,20000-total);total=total+refused%work_used
  call require(.not.refused%available.and.refused%status==3,'native-ready original-word reversal negative')
  write(*,'(a,2i8)')'HISTORY_IDENTITY_NEGATIVE ',refused%status,refused%work_used
  call get_command_argument(3,path)
  inquire(file=trim(path),size=bytes);deallocate(negwords);allocate(negwords(bytes/8))
  open(newunit=unit,file=trim(path),access='stream',form='unformatted',status='old');read(unit)negwords;close(unit)
  call decode_macropore_material_words(negwords,negative,ok)
  call require(.not.ok,'prior subnormal above-partial-stock native decoder negative')
  write(*,'(a)')'HISTORY_PRIOR_NEGATIVE_DECODE_REFUSED'
  call require(state%same_values(before),'native source immutable')
  call encode_macropore_material_words(state,after,ok)
  call require(ok.and.all(after==words),'native source words exact')
  call require(total<=20000,'one combined control ledger')
  open(newunit=unit,file='own-component.bin',access='stream',form='unformatted',status='new');write(unit)after;close(unit)
  write(*,'(a,i8)')'HISTORY_CONTROLS_PASS ',total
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
      write(*,*)'HISTORY_PROBE_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
