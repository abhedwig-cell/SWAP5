program phase_state_probe
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_continuation_state
  use mod_macropore_material_codec
  use mod_macropore_history_reference
  use mod_macropore_history_prefix_cache
  use mod_macropore_material_age_cache,only:material_age_cache_t,material_age_cache_build_t
  use mod_macropore_absorption_epoch
  implicit none
  type(macropore_continuation_state_t)::base,before,sat,retry,direct,bad,physical,reactivated,copied
  type(macropore_history_reference_config_t)::config
  type(macropore_history_reference_result_t)::reference
  type(absorption_epoch_report_t)::report
  type(material_age_cache_t)::cache
  type(material_age_cache_build_t)::cache_report
  type(macropore_material_frame_t),allocatable::frames(:)
  type(macropore_material_patch_t),allocatable::patches(:)
  integer(int64),allocatable::words(:),again(:)
  real(real64)::coeff(42),theta(2),head(2),initial_reference(2)
  integer::i,node,nd,n,nq,controls,used,cap
  logical::ok
  character(2048)::path,input,folder,file
  character(8)::tag
  call get_command_argument(1,path);call get_command_argument(2,input);call get_command_argument(3,folder)
  open(10,file=trim(path),access='stream',form='unformatted',status='old',action='read')
  read(10)tag,nd,n
  if(tag/='S3WG0001'.or.nd/=2.or.n/=2)error stop 'phase geometry fixture identity'
  call base%initialize(nd,n,ok);call require(ok,'base allocation')
  read(10)base%icp_bottom_domain,base%sorptivity,base%theta_sorption_ref,base%absorption_time, &
    base%volume_domain_cp,base%water_domain_cp,base%dynamic_volume_cp
  close(10)
  open(10,file=trim(input),status='old',action='read');read(10,*)coeff;read(10,*)nq
  allocate(config%source_nodes(nq),config%source_weights(nq))
  do i=1,nq
    read(10,*)config%source_nodes(i),config%source_weights(i)
  enddo
  close(10)
  config%physics_identity=1001;config%source_rule_identity=1002+nq
  config%theta_s=[.405d0,.405d0];config%theta_r=[.055d0,.055d0]
  config%height_cm=[1d0,1d0];config%diameter_cm=[10d0,10d0]
  config%sorptivity_max=[2.129973435840454d0,2.129973435840454d0]
  config%sorptivity_alpha=[.7873493975544719d0,.7873493975544719d0]
  config%nominal_wall_fraction=.5d0+0*base%volume_domain_cp
  allocate(base%material_history)
  associate(h=>base%material_history)
    h%num_domains=nd;h%num_nodes=n;h%physics_identity=config%physics_identity
    h%source_rule_identity=config%source_rule_identity;h%lineage_id=7001;h%revision=0;h%accepted_day=1
    h%activation_epoch=[1_int64,1_int64];h%common_reference=[0d0,0d0];h%activation_begin_day=[0d0,0d0]
    h%matrix_reference_volume_cm=1-sum(base%volume_domain_cp,dim=1)
    allocate(h%frames(n),h%patches(0),h%closed_epochs(0))
    do node=1,n
      associate(f=>h%frames(node))
        f%node=node;f%frame_id=node;f%activation_epoch=1;f%begin_day=0;f%end_day=1
        f%theta_begin=.4049d0;f%theta_end=config%theta_s(node)
        f%capacity_begin_cm=base%volume_domain_cp(:,node);f%capacity_end_cm=f%capacity_begin_cm
        f%wet_lower_begin_cm=[0d0,0d0];f%wet_lower_end_cm=f%wet_lower_begin_cm
        f%wet_upper_begin_cm=base%water_domain_cp(:,node)/base%volume_domain_cp(:,node)
        f%wet_upper_end_cm=f%wet_upper_begin_cm
      end associate
    enddo
    do node=1,n
      call evaluate_history_reference(h,config,node,1d0,2d-15,reference)
      call require(reference%valid,'fresh affine-theta fixed-contact clock')
      h%common_reference(node)=reference%reference
    enddo
  end associate
  call require(base%ready(),'active arrival carrier')
  before=base;theta=config%theta_s;head=0;initial_reference=base%material_history%common_reference
  call close_macropore_absorption_epochs(base,config,head,theta,[.true.,.true.],sat,report)
  call require(report%valid,'actual inactive closure transform');used=report%work_used
  call require(sat%ready().and.sat%material_history%schema==2,'schema2 inactive valid')
  call require(all(sat%material_history%activation_epoch==0).and. &
    all(sat%material_history%common_reference==0),'no fictitious active saturation epoch')
  call require(all(transfer(sat%material_history%closed_epochs%reference,[0_int64],2)== &
    transfer(initial_reference,[0_int64],2)),'accepted counter bits frozen')
  call require(all(sat%material_history%closed_epochs%source_rule_identity==config%source_rule_identity),'closed source rule')
  call require(all(sat%water_domain_cp==base%water_domain_cp).and.all(sat%volume_domain_cp==base%volume_domain_cp), &
    'closure changes no physical stocks')
  call roundtrip(sat,'saturated')
  cap=used-1
  call close_macropore_absorption_epochs(base,config,head,theta,[.true.,.true.],bad,report,cap)
  call require(.not.report%valid.and.report%status==2.and..not.bad%ready(),'genuine late aggregate closure refusal')
  call require(base%same_values(before),'closure refusal preserves base')
  call close_macropore_absorption_epochs(base,config,head,theta,[.true.,.true.],retry,report)
  call close_macropore_absorption_epochs(before,config,head,theta,[.true.,.true.],direct,report)
  call require(report%valid.and.retry%same_values(direct),'direct closure retry exact')
  bad=base;bad%material_history%common_reference(1)=bad%material_history%common_reference(1)+.01d0
  call close_macropore_absorption_epochs(bad,config,head,theta,[.true.,.true.],copied,report)
  call require(.not.report%valid.and..not.copied%ready(),'stale accepted clock not silently repaired')
  head(1)=-1d-8
  call close_macropore_absorption_epochs(base,config,head,theta,[.true.,.true.],bad,report)
  call require(.not.report%valid,'negative pressure cannot close as saturated');head=0
  call evaluate_history_reference(sat%material_history,config,1,1d0,2d-15,reference)
  call require(.not.reference%valid.and.reference%status==3,'inactive episode cannot enter active reference')
  call build_history_prefix_age_cache(sat,config,1,1.1d0,.5d0,2d-15,cache,cache_report)
  call require(.not.cache_report%valid.and.cache_report%status==3,'inactive prefix is not an absorption clock')
  ! A separate explicitly declared physical-wetness carrier, never activated.
  ! No water evolution or coupled phase solution is claimed by this fixture.
  physical=base
  associate(h=>physical%material_history)
    h%schema=2;h%accepted_day=.5d0;h%activation_epoch=0;h%common_reference=0;h%activation_begin_day=0
    do i=1,n
      h%frames(i)%activation_epoch=0;h%frames(i)%end_day=.5d0
      h%frames(i)%theta_begin=.405d0;h%frames(i)%theta_end=.405d0
    enddo
    deallocate(h%patches);allocate(h%patches(1))
    associate(p=>h%patches(1))
      p%domain=1;p%node=1;p%material_id=1;p%source_frame_id=1;p%disposition=2
      p%support_upper_cm=1
    end associate
  end associate
  call require(physical%ready(),'never activated physical wet contact')
  call roundtrip(physical,'physical-only')
  reactivated=physical
  associate(h=>reactivated%material_history)
    allocate(frames(4));frames(:2)=h%frames
    do i=1,n
      frames(i+2)=h%frames(i);frames(i+2)%frame_id=i+2;frames(i+2)%activation_epoch=1
      frames(i+2)%begin_day=.5d0;frames(i+2)%end_day=1;frames(i+2)%theta_end=.4049d0
    enddo
    call move_alloc(frames,h%frames)
    h%accepted_day=1;h%activation_epoch=1;h%activation_begin_day=.5d0;h%revision=1
    allocate(patches(2));patches(1)=h%patches(1);patches(2)=patches(1)
    patches(2)%activation_epoch=1;patches(2)%activation_day=.5d0;patches(2)%source_frame_id=3;patches(2)%disposition=0
    call move_alloc(patches,h%patches)
  end associate
  call require(reactivated%ready(),'reactivation keeps physical birth separate')
  call evaluate_history_reference(reactivated%material_history,config,1,1d0,2d-15,reference)
  call require(reference%valid.and.reference%reference==0,'zero initial absorption seed gives fresh zero counter')
  call roundtrip(reactivated,'reactivated')
  controls=0
  do i=1,14
    bad=sat
    select case(i)
    case(1);bad%material_history%common_reference(1)=.01d0
    case(2);bad%material_history%activation_begin_day(1)=.1d0
    case(3);bad%material_history%activation_epoch(1)=-1
    case(4);bad%material_history%closed_epochs(1)%source_rule_identity=0
    case(5);bad%material_history%schema=1
    case(6);bad=physical;bad%material_history%patches(1)%disposition=0
    case(7);bad=physical;bad%material_history%patches(1)%activation_day=.1d0
    case(8);bad=physical;bad%material_history%patches(1)%initial_sorptivity=.01d0
    case(9);bad=physical;bad%material_history%patches(1)%birth_reference=.01d0
    case(10);bad=physical;bad%material_history%patches(1)%closed_day=.1d0
    case(11);bad=physical;bad%material_history%patches(1)%wet_birth_day=.75d0
    case(12);bad=reactivated;bad%material_history%patches(2)%wet_birth_day=.1d0
    case(13)
      bad=physical;deallocate(bad%material_history%closed_epochs);allocate(bad%material_history%closed_epochs(1))
      bad%material_history%closed_epochs(1)%node=1;bad%material_history%closed_epochs(1)%epoch_id=1
      bad%material_history%closed_epochs(1)%source_rule_identity=1010;bad%material_history%closed_epochs(1)%end_day=.25d0
    case(14);bad=base;bad%material_history%closed_epochs=[sat%material_history%closed_epochs(1)]
    end select
    call require(.not.bad%ready(),'malformed phase carrier rejected')
    controls=controls+1
  enddo
  copied=sat;copied%material_history%closed_epochs(1)%source_rule_identity=1034
  call require(copied%ready().and..not.copied%same_values(sat),'closed rule participates in exact identity')
  call roundtrip(copied,'mixed-rule-carrier')
  call require(base%same_values(before),'all operations preserve input')
  write(*,'(A,3I8,2ES27.17)')'NATIVE_PHASE_STATE_PASS ',used,cap,controls,initial_reference
contains
  subroutine require(condition,label)
    logical,intent(in)::condition
    character(*),intent(in)::label
    if(.not.condition)then
      write(*,*)'NATIVE_PHASE_STATE_FAIL ',label
      error stop 1
    endif
  end subroutine
  subroutine roundtrip(value,label)
    type(macropore_continuation_state_t),intent(in)::value
    character(*),intent(in)::label
    type(macropore_continuation_state_t)::decoded
    integer(int64),allocatable::encoded(:),second(:),wrong(:)
    integer::prefix
    logical::valid
    call encode_macropore_material_words(value,encoded,valid);call require(valid,'phase encode '//label)
    call decode_macropore_material_words(encoded,decoded,valid)
    call require(valid.and.decoded%same_values(value),'phase roundtrip '//label)
    call encode_macropore_material_words(decoded,second,valid)
    call require(valid.and.all(encoded==second),'phase reencode '//label)
    do prefix=0,size(encoded)-1
      call decode_macropore_material_words(encoded(:prefix),decoded,valid)
      call require(.not.valid.and.decoded%same_values(value),'truncated phase is atomic '//label)
    enddo
    wrong=encoded;wrong(2)=1
    call decode_macropore_material_words(wrong,decoded,valid)
    call require(.not.valid.and.decoded%same_values(value),'phase cannot masquerade as schema1 '//label)
    file=trim(folder)//'/'//label//'.bin'
    open(71,file=trim(file),access='stream',form='unformatted',status='replace',action='write');write(71)encoded;close(71)
  end subroutine
end program
