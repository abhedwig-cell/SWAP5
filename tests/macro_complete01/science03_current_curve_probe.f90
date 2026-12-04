program science03_current_curve_probe
  use,intrinsic::iso_fortran_env,only:int64,real128
  use mod_macropore_continuation_state
  use mod_macropore_material_codec
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_current_reference_curve
  implicit none
  type(macropore_continuation_state_t)::state,before
  type(macropore_history_reference_config_t)::config,wrong
  type(current_reference_curve_t)::curve,bad,recovered
  type(current_reference_curve_report_t)::prep,r,refused,retry
  integer(int64),allocatable::words(:),after(:)
  integer::unit,bytes,j,total,cost,query_cost
  logical::ok
  real(real128),parameter::deltas(7)=[0._real128,1.e-400_real128,.1_real128,.25_real128,.5_real128,.9_real128,1._real128]
  character(2048)::capsule
  call get_command_argument(1,capsule)
  inquire(file=trim(capsule),size=bytes);allocate(words(bytes/8))
  open(newunit=unit,file=trim(capsule),access='stream',form='unformatted',status='old');read(unit)words;close(unit)
  call decode_macropore_material_words(words,state,ok);call require(ok,'actual native schema3 source');before=state
  config%physics_identity=state%material_history%physics_identity
  config%source_rule_identity=state%material_history%source_rule_identity
  config%theta_s=[.405d0,.405d0];config%theta_r=[.055d0,.055d0]
  config%sorptivity_max=spread(2.129973435840454d0,1,2)
  config%sorptivity_alpha=spread(.7873493975544719d0,1,2)
  config%height_cm=[1d0,1d0];config%diameter_cm=[10d0,10d0]
  allocate(config%nominal_wall_fraction(2,2));config%nominal_wall_fraction=.5d0
  total=0
  call prepare_current_reference_curve(state,config,1,curve,prep,20000-total);total=total+prep%work_used;cost=prep%work_used
  call require(prep%available,'actual typed source curve preparation')
  write(*,'(a,4i9)')'CURVE_PREP ',prep%status,prep%work_used,prep%orders
  do j=1,size(deltas)
    call evaluate_current_reference_delta(curve,deltas(j),r,20000-total);total=total+r%work_used
    call require(r%available,'actual current-group reference window')
    if(j==1)call require(r%value==0.and.r%error_allowance==0,'zero delta exact')
    if(j==2)call require(r%value>r%error_allowance.and.r%error_allowance>0.and.(4._real128-deltas(j)==4._real128),'tiny positive delta retained')
    write(*,'(a,i3,i8,3es48.37e4)')'CURVE_POINT ',j,r%work_used,deltas(j),r%value,r%error_allowance
  enddo
  call prepare_current_reference_curve(state,config,1,bad,refused,cost-1);total=total+refused%work_used
  call require(.not.refused%available.and.refused%status==2.and.refused%work_used==cost,'real preparation refusal')
  call evaluate_current_reference_delta(bad,.1_real128,refused,20000-total);total=total+refused%work_used
  call require(.not.refused%available.and.refused%value==0,'failed object has no curve value')
  call prepare_current_reference_curve(state,config,1,recovered,retry,20000-total);total=total+retry%work_used
  call require(retry%available.and.retry%work_used==cost.and.all(retry%orders==prep%orders),'fresh preparation recovery')
  call evaluate_current_reference_delta(recovered,1._real128,retry,20000-total);total=total+retry%work_used
  call require(retry%available.and.retry%value==r%value.and.retry%error_allowance==r%error_allowance,'fresh curve matches direct full window')
  call evaluate_current_reference_delta(curve,.1_real128,r,20000-total);total=total+r%work_used;query_cost=r%work_used
  call evaluate_current_reference_delta(curve,.1_real128,refused,query_cost-1);total=total+refused%work_used
  call require(.not.refused%available.and.refused%status==2.and.refused%work_used==query_cost,'real final query refusal')
  call require(refused%value==0.and.refused%error_allowance==0,'no partial query packet')
  call evaluate_current_reference_delta(curve,.1_real128,retry,20000-total);total=total+retry%work_used
  call require(retry%available.and.retry%value==r%value.and.retry%error_allowance==r%error_allowance,'immutable exact query retry')
  call evaluate_current_reference_delta(curve,.1_real128,retry,20000-total,1.e-18_real128);total=total+retry%work_used
  call require(retry%available,'input delta uncertainty propagated')
  write(*,'(a,2es48.37e4)')'CURVE_UNCERTAIN ',retry%value,retry%error_allowance
  call evaluate_current_reference_delta(curve,.1_real128,refused,20000-total,1.e-3_real128);total=total+refused%work_used
  call require(.not.refused%available.and.refused%status==4.and.refused%value==0,'excess query uncertainty refuses')
  call bound_current_reference_rate(curve,.1_real128,.05_real128,retry,20000-total);total=total+retry%work_used
  call require(retry%available.and.retry%value>0,'untruncated complex rate envelope')
  write(*,'(a,i8,es48.37e4)')'CURVE_RATE_BOUND ',retry%work_used,retry%value
  call bound_current_reference_rate(curve,.24_real128,.02_real128,refused,20000-total);total=total+refused%work_used
  call require(.not.refused%available.and.refused%value==0,'entry-crossing contour refuses')
  wrong=config;wrong%source_rule_identity=wrong%source_rule_identity+1
  call prepare_current_reference_curve(state,wrong,1,bad,refused,20000-total);total=total+refused%work_used
  call require(.not.refused%available,'foreign source config refuses')
  call prepare_current_reference_curve(state,config,2,bad,refused,20000-total);total=total+refused%work_used
  call require(.not.refused%available.and.refused%status==3,'unqualified clipped curve family refuses')
  call require(state%same_values(before),'native source immutable')
  call encode_macropore_material_words(state,after,ok)
  call require(ok.and.all(after==words),'native source words exact')
  call require(total<=20000,'one combined complete unit ledger')
  open(newunit=unit,file='own-component.bin',access='stream',form='unformatted',status='new');write(unit)after;close(unit)
  write(*,'(a,i9)')'CURVE_CONTROLS_PASS ',total
contains
  subroutine require(valid,label)
    logical,intent(in)::valid
    character(*),intent(in)::label
    if(.not.valid)then
      write(*,*)'CURVE_PROBE_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
