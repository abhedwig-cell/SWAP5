program science03_reversal_publication_probe
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_continuation_state
  use mod_macropore_material_codec
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_pooled_reference,only:pooled_reference_publication_report_t
  use mod_macropore_reversal_publication
  implicit none
  type(macropore_continuation_state_t)::state,candidate,direct,negative
  type(macropore_history_reference_config_t)::config,wrong
  type(pooled_reference_publication_report_t)::r,refused,retry
  integer(int64),allocatable::words(:),after(:),expected(:),negwords(:)
  integer::unit,bytes,total,cost,j,offset
  logical::ok
  real(real64)::theta(2),wrong_theta(2)
  character(2048)::capsule,path,mode
  call get_command_argument(1,capsule);call get_command_argument(2,path)
  call load(capsule,words,state)
  config%physics_identity=state%material_history%physics_identity
  config%source_rule_identity=state%material_history%source_rule_identity
  config%theta_s=[.405d0,.405d0];config%theta_r=[.055d0,.055d0]
  config%sorptivity_max=spread(2.129973435840454d0,1,2)
  config%sorptivity_alpha=spread(.7873493975544719d0,1,2)
  config%height_cm=[1d0,1d0];config%diameter_cm=[10d0,10d0]
  allocate(config%nominal_wall_fraction(2,2));config%nominal_wall_fraction=.5d0
  theta=[state%material_history%frames(7)%theta_end,state%material_history%frames(8)%theta_end]
  call get_command_argument(3,mode)
  if(trim(mode)=='projection')then
    call require(all(state%material_history%common_reference>.1d0),'own published projection input')
    total=0;candidate=state
    candidate%material_history%common_reference(1)=nearest(candidate%material_history%common_reference(1),1d0)
    direct=candidate
    call complete_reversal_reference_candidate(candidate,config,4d0,theta,r,20000-total);total=total+r%work_used
    call require(r%valid.and.candidate%same_values(direct),'one-ULP upward reference retained within allowance')
    call require(r%maximum_reference_error<=2d-15,'projected clock has complete error allowance')
    do j=1,2
      write(*,'(a,i3,2es27.17)')'PROJECTED_CLOCK ',j,r%clocks(j)%reference,r%clocks(j)%error_allowance
    enddo
    candidate=state;candidate%material_history%common_reference(1)=candidate%material_history%common_reference(1)+1d-10
    negative=candidate
    call complete_reversal_reference_candidate(candidate,config,4d0,theta,refused,20000-total);total=total+refused%work_used
    call require(.not.refused%valid.and.refused%status==4.and.candidate%same_values(negative),'far reference refuses without mutation')
    call require(.not.allocated(refused%clocks),'no partial far-projection packet')
    candidate=state
    call complete_reversal_reference_candidate(candidate,config,4d0,theta,retry,20000-total);total=total+retry%work_used
    call require(retry%valid.and.candidate%same_values(state),'fresh direct recovery after projection refusal')
    call require(total<=20000,'one combined projection-control ledger')
    write(*,'(a,i9)')'PUBLICATION_PROJECTION_CONTROLS_PASS ',total
    stop
  endif
  total=0;candidate=state
  call complete_reversal_reference_candidate(candidate,config,4d0,theta,r,20000-total);total=total+r%work_used;cost=r%work_used
  call require(r%valid.and.r%reference_published.and.r%reconstructed_nodes==2,'actual native two-node publication')
  call require(r%maximum_reference_error<=2d-15.and.candidate%ready(),'all complete clock bounds and ready state')
  direct=candidate
  write(*,'(a,4i9,es27.17)')'PUBLICATION_NATIVE ',r%status,r%work_used,r%source_work,r%reconstructed_nodes,r%maximum_reference_error
  do j=1,2
    write(*,'(a,i3,2es27.17,2i9)')'PUBLICATION_CLOCK ',j,r%clocks(j)%reference,r%clocks(j)%error_allowance,r%clocks(j)%work_used,r%clocks(j)%panels
  enddo
  candidate=state
  call complete_reversal_reference_candidate(candidate,config,4d0,theta,refused,cost-1);total=total+refused%work_used
  call require(.not.refused%valid.and..not.refused%reference_published.and.refused%status==2,'real final publication refusal')
  call require(refused%work_used==cost.and.refused%failure_stage=='publication-budget','actual final write refused')
  call require(.not.allocated(refused%clocks).and.candidate%same_values(state),'no partial clocks or candidate mutation')
  call complete_reversal_reference_candidate(candidate,config,4d0,theta,retry,20000-total);total=total+retry%work_used
  call require(retry%valid.and.candidate%same_values(direct).and.retry%work_used==cost,'fresh full retry equals direct')
  call require(all(retry%clocks%reference==r%clocks%reference).and.all(retry%clocks%error_allowance==r%clocks%error_allowance),'exact retry clock certificate')
  candidate=state
  call complete_reversal_reference_candidate(candidate,config,3d0,theta,refused,20000-total);total=total+refused%work_used
  call require(.not.refused%valid.and.candidate%same_values(state),'wrong day exact refusal')
  wrong_theta=theta;wrong_theta(2)=nearest(wrong_theta(2),1d0)
  call complete_reversal_reference_candidate(candidate,config,4d0,wrong_theta,refused,20000-total);total=total+refused%work_used
  call require(.not.refused%valid.and.candidate%same_values(state),'wrong actual theta word refuses')
  wrong=config;wrong%source_rule_identity=wrong%source_rule_identity+1
  call complete_reversal_reference_candidate(candidate,wrong,4d0,theta,refused,20000-total);total=total+refused%work_used
  call require(.not.refused%valid.and.candidate%same_values(state),'foreign config refuses')
  call load(path,negwords,negative);candidate=negative
  call complete_reversal_reference_candidate(candidate,config,4d0,theta,refused,20000-total);total=total+refused%work_used
  call require(.not.refused%valid.and.candidate%same_values(negative),'native-ready geometry identity negative refuses')
  call encode_macropore_material_words(direct,after,ok);call require(ok,'own published native encoding')
  expected=words;offset=7+2+5*2*2+2+5+1+2
  do j=1,2
    expected(offset+j)=transfer(direct%material_history%common_reference(j),0_int64)
  enddo
  call require(all(after==expected),'only the two common-reference words may change')
  call require(total<=20000,'one combined complete control ledger')
  open(newunit=unit,file='own-component.bin',access='stream',form='unformatted',status='new');write(unit)after;close(unit)
  write(*,'(a,i9)')'PUBLICATION_CONTROLS_PASS ',total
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
      write(*,*)'PUBLICATION_PROBE_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
