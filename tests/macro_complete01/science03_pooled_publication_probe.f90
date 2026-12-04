program science03_pooled_publication_probe
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_continuation_state
  use mod_macropore_material_codec
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_pooled_reference
  implicit none
  type(macropore_continuation_state_t)::state,before,direct,published,forged,prior
  type(macropore_history_reference_config_t)::config,bad_config
  type(pooled_reference_publication_report_t)::report
  integer(int64),allocatable::words(:),after(:),reference_words(:)
  real(real64)::theta(2),bad_theta(2),day
  integer::unit,bytes,nf,i
  logical::ok
  character(2048)::capsule,mode
  call get_command_argument(1,capsule);call get_command_argument(2,mode)
  inquire(file=trim(capsule),size=bytes);allocate(words(bytes/8))
  open(newunit=unit,file=trim(capsule),access='stream',form='unformatted',status='old');read(unit)words;close(unit)
  call decode_macropore_material_words(words,state,ok);call require(ok,'actual prior schema3 component')
  before=state;nf=size(state%material_history%frames);day=state%material_history%accepted_day
  theta=[state%material_history%frames(nf-1)%theta_end,state%material_history%frames(nf)%theta_end]
  config%physics_identity=state%material_history%physics_identity;config%source_rule_identity=state%material_history%source_rule_identity
  config%theta_s=[.405d0,.405d0];config%theta_r=[.055d0,.055d0]
  config%sorptivity_max=[2.129973435840454d0,2.129973435840454d0]
  config%sorptivity_alpha=[.7873493975544719d0,.7873493975544719d0]
  config%height_cm=[1d0,1d0];config%diameter_cm=[10d0,10d0]
  allocate(config%nominal_wall_fraction(2,2));config%nominal_wall_fraction=.5d0
  if(trim(mode)=='cold'.or.trim(mode)=='recovery')then
    call complete_pooled_reference_candidate(state,config,day,theta,report,20000)
    call show('cold',report);call require(report%valid,'own cold completion')
    if(trim(mode)=='cold')call require(state%same_values(before),'published owner cold idempotence')
    call save('cold.bin',state)
  else
    call complete_pooled_reference_candidate(state,config,day,theta,report,19960)
    call show('late-refusal',report)
    call require(.not.report%valid.and.report%status==POOLED_REFERENCE_WORK_LIMIT,'real late source refusal')
    call require(report%failure_stage=='publication-budget'.and.report%source_work==19954.and.report%reconstructed_nodes==2, &
      'both source references complete before late refusal')
    call require(report%work_used==19961.and..not.allocated(report%clocks),'no partial clocks after late refusal')
    call require(state%same_values(before),'late refusal owner exact')
    call save('rejected-owner.bin',state)
    call complete_pooled_reference_candidate(state,config,day,theta,report,20000)
    call show('retry',report);call require(report%valid,'fresh fully paid retry')
    call save('retry.bin',state);published=state
    direct=before
    call complete_pooled_reference_candidate(direct,config,day,theta,report,20000)
    call show('direct',report)
    call require(report%valid.and.direct%same_values(published),'direct/retry same owner')
    call save('direct.bin',direct)
    call complete_pooled_reference_candidate(state,config,day,theta,report,20000)
    call show('idempotent',report)
    call require(report%valid.and.state%same_values(published),'published counter completion idempotent')
    call save('idempotent.bin',state)
    ! All guard controls act on a separate unchanged original candidate.
    forged=before
    call complete_pooled_reference_candidate(forged,config,day-1,theta,report,20000)
    call guard('wrong-time','candidate-time')
    bad_theta=theta;bad_theta(1)=nearest(theta(1),1d0)
    call complete_pooled_reference_candidate(forged,config,day,bad_theta,report,20000)
    call guard('wrong-theta','candidate-theta')
    bad_config=config;bad_config%physics_identity=bad_config%physics_identity+1
    call complete_pooled_reference_candidate(forged,bad_config,day,theta,report,20000)
    call guard('wrong-physics','configuration')
    bad_config=config;bad_config%source_nodes=[0d0];bad_config%source_weights=[2d0]
    call complete_pooled_reference_candidate(forged,bad_config,day,theta,report,20000)
    call guard('legacy-rule','legacy-source-rule')
    forged=before;forged%material_history%common_reference(1)=.5d0
    call require(forged%ready(),'declared incompatible counter format control');prior=forged
    call save('prior-high.bin',forged)
    call complete_pooled_reference_candidate(forged,config,day,theta,report,20000)
    call show('incompatible-counter',report)
    call require(.not.report%valid.and.report%status==POOLED_REFERENCE_PRECISION.and. &
      report%failure_stage=='reference-monotonicity'.and..not.allocated(report%clocks),'incompatible counter refuses')
    call require(forged%same_values(prior),'incompatible counter leaves target exact')
    call save('prior-high-after.bin',forged)
    forged=published;forged%material_history%common_reference(1)=nearest(forged%material_history%common_reference(1),1d0)
    prior=forged;call save('projection-input.bin',forged)
    call complete_pooled_reference_candidate(forged,config,day,theta,report,20000)
    call show('projection',report)
    call require(report%valid.and.forged%same_values(prior).and.report%maximum_reference_error<=2d-15, &
      'one ulp monotone projection remains bounded')
    call save('projection-output.bin',forged)
  endif
  write(*,*)'POOLED_REFERENCE_PUBLICATION_PASS'
contains
  subroutine require(valid,label)
    logical,intent(in)::valid
    character(*),intent(in)::label
    if(.not.valid)then
      write(*,*)'POOLED_REFERENCE_PUBLICATION_FAIL ',label
      error stop 1
    endif
  end subroutine
  subroutine save(name,target)
    character(*),intent(in)::name
    type(macropore_continuation_state_t),intent(in)::target
    integer(int64),allocatable::payload(:)
    integer::u
    logical::valid
    call encode_macropore_material_words(target,payload,valid);call require(valid,'owner encoding')
    open(newunit=u,file=name,access='stream',form='unformatted',status='new');write(u)payload;close(u)
  end subroutine
  subroutine show(label,r)
    character(*),intent(in)::label
    type(pooled_reference_publication_report_t),intent(in)::r
    integer::i
    write(*,'(A,1X,A,4I10,ES27.17,2L3,1X,A)')'PUB_REPORT',trim(label),r%status,r%work_used,r%source_work, &
      r%reconstructed_nodes,r%maximum_reference_error,r%valid,r%reference_published,trim(r%failure_stage)
    if(allocated(r%clocks))then
      do i=1,size(r%clocks)
        write(*,'(A,1X,A,I5,2ES27.17,2L3)')'PUB_CLOCK',trim(label),i,r%clocks(i)%reference, &
          r%clocks(i)%error_allowance,r%clocks(i)%available,r%clocks(i)%spatial_error_bound_available
      enddo
    endif
  end subroutine
  subroutine guard(label,stage)
    character(*),intent(in)::label,stage
    call show(label,report)
    call require(.not.report%valid.and..not.report%reference_published.and..not.allocated(report%clocks),label)
    call require(report%failure_stage==stage.and.forged%same_values(before),stage)
  end subroutine
end program
