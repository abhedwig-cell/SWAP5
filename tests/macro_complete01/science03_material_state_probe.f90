program material_state_probe
  use,intrinsic::iso_fortran_env,only:int64,real64
  use,intrinsic::ieee_arithmetic,only:ieee_next_after,ieee_value,ieee_quiet_nan
  use mod_macropore_continuation_state
  use mod_macropore_material_reference
  implicit none
  type(macropore_continuation_state_t)::accepted,before,copied,retry,direct,bad,closed
  type(macropore_material_frame_t),allocatable::expanded(:)
  type(macropore_material_patch_t),allocatable::expanded_patches(:)
  logical::ok
  integer::i,j,k,work,retry_work,controls
  integer(int64)::legacy_bytes,history_bytes
  character(2048)::filename
  character(8)::tag
  integer::nd,n
  call get_command_argument(1,filename)
  open(10,file=trim(filename),status='old',access='stream',form='unformatted',action='read')
  read(10)tag,nd,n
  if(tag/='S3WG0001'.or.nd/=2.or.n/=2)error stop 'input identity'
  call accepted%initialize(nd,n,ok)
  if(.not.ok)error stop 'init'
  read(10)accepted%icp_bottom_domain,accepted%sorptivity,accepted%theta_sorption_ref,accepted%absorption_time, &
    accepted%volume_domain_cp,accepted%water_domain_cp,accepted%dynamic_volume_cp
  close(10)
  legacy_bytes=accepted%payload_bytes()
  call copy_macropore_continuation_state(accepted,before,ok)
  if(.not.ok.or..not.before%same_values(accepted))error stop 'legacy copy'
  allocate(accepted%material_history)
  associate(h=>accepted%material_history)
    h%num_domains=2;h%num_nodes=2;h%physics_identity=1001;h%source_rule_identity=1002
    h%lineage_id=1003;h%revision=0;h%accepted_day=1
    h%activation_epoch=[1_int64,1_int64];h%common_reference=[.001d0,.001d0]
    h%matrix_reference_volume_cm=[.98d0,.98d0];h%activation_begin_day=[0d0,0d0]
    allocate(h%frames(2),h%patches(4),h%closed_epochs(0))
    do i=1,2
      associate(f=>h%frames(i))
        f%node=i;f%frame_id=i;f%activation_epoch=1;f%begin_day=0;f%end_day=1
        f%theta_begin=.3d0;f%theta_end=.31d0
        f%capacity_begin_cm=accepted%volume_domain_cp(:,i);f%capacity_end_cm=f%capacity_begin_cm
        f%wet_lower_begin_cm=[0d0,0d0];f%wet_lower_end_cm=f%wet_lower_begin_cm
        f%wet_upper_begin_cm=[1d0,1d0];f%wet_upper_end_cm=f%wet_upper_begin_cm
      end associate
      do j=1,2
        k=2*(i-1)+j
        associate(p=>h%patches(k))
          p%domain=j;p%node=i;p%material_id=k;p%activation_epoch=1;p%source_frame_id=i
          p%initial_sorptivity=.01d0;p%support_upper_cm=1
        end associate
      enddo
    enddo
  end associate
  if(.not.accepted%ready())error stop 'history fixture'
  if(accepted%same_values(before))error stop 'optional presence ignored'
  history_bytes=accepted%material_history%payload_bytes()
  if(accepted%payload_bytes()/=legacy_bytes+history_bytes)error stop 'payload'
  call copy_macropore_continuation_state(accepted,copied,ok)
  if(.not.ok.or..not.copied%same_values(accepted))error stop 'history copy'
  before=accepted;controls=0
  do i=1,15
    bad=accepted
    associate(h=>bad%material_history)
      select case(i)
      case(1);h%physics_identity=h%physics_identity+1
      case(2);h%source_rule_identity=h%source_rule_identity+1
      case(3);h%lineage_id=h%lineage_id+1
      case(4);h%revision=h%revision+1
      case(5);h%common_reference(1)=ieee_next_after(h%common_reference(1),1d0)
      case(6);h%matrix_reference_volume_cm(1)=ieee_next_after(h%matrix_reference_volume_cm(1),1d0)
      case(7);h%patches(1)%initial_sorptivity=ieee_next_after(h%patches(1)%initial_sorptivity,1d0)
      case(8);h%patches(1)%birth_reference=ieee_next_after(0d0,1d0)
      case(9);h%patches(1)%support_upper_cm=.9d0
      case(10);h%frames(1)%capacity_begin_cm(1)=ieee_next_after(h%frames(1)%capacity_begin_cm(1),1d0)
      case(11);h%frames(1)%theta_begin=.29d0
      case(12);h%frames(1)%wet_upper_end_cm(1)=.9d0
      case(13);h%patches(1)%wet_birth_day=.1d0;h%patches(1)%activation_day=.1d0
      case(14);h%accepted_day=1.01d0
      case(15);h%patches(1)%material_id=0
      end select
    end associate
    if(bad%same_values(accepted))error stop 'history equality omitted field'
    if(.not.accepted%same_values(before))error stop 'deep copy alias'
    controls=controls+1
  enddo
  do i=1,10
    bad=accepted
    associate(h=>bad%material_history)
      select case(i)
      case(1);h%physics_identity=0
      case(2);deallocate(h%patches)
      case(3);h%frames(1)%frame_id=2
      case(4);h%patches(2)%material_id=1
      case(5);h%patches(1)%source_frame_id=3
      case(6);h%patches(1)%birth_reference=.1d0
      case(7);h%common_reference(1)=ieee_value(0d0,ieee_quiet_nan)
      case(8);h%frames(1)%capacity_begin_cm=[.03d0]
      case(9);h%patches(1)%activation_epoch=2
      case(10);h%matrix_reference_volume_cm(1)=0
      end select
    end associate
    if(bad%ready())error stop 'invalid material state accepted'
    controls=controls+1
  enddo
  ! Closed activation and inherited physical contact are distinct state.
  closed=accepted
  associate(h=>closed%material_history)
    h%activation_epoch=2;h%activation_begin_day=.5d0
    deallocate(h%closed_epochs);allocate(h%closed_epochs(2))
    allocate(expanded(4));expanded(:2)=h%frames
    do i=1,2
      expanded(i)%end_day=.5d0
      expanded(i+2)=h%frames(i);expanded(i+2)%frame_id=i+2
      expanded(i+2)%begin_day=.5d0;expanded(i+2)%activation_epoch=2
      h%closed_epochs(i)%node=i;h%closed_epochs(i)%epoch_id=1
      h%closed_epochs(i)%end_day=.5d0;h%closed_epochs(i)%reference=.001d0
    enddo
    call move_alloc(expanded,h%frames)
    do i=1,4
      h%patches(i)%disposition=2;h%patches(i)%closed_day=.5d0;h%patches(i)%closed_reference=.001d0
    enddo
    allocate(expanded_patches(5));expanded_patches(1)=h%patches(1);expanded_patches(3:)=h%patches(2:)
    expanded_patches(2)=h%patches(1)
    expanded_patches(2)%activation_epoch=2;expanded_patches(2)%source_frame_id=3
    expanded_patches(2)%activation_day=.5d0;expanded_patches(2)%initial_sorptivity=0
    expanded_patches(2)%birth_reference=0;expanded_patches(2)%disposition=0
    expanded_patches(2)%closed_day=0;expanded_patches(2)%closed_reference=0
    call move_alloc(expanded_patches,h%patches)
  end associate
  if(.not.closed%ready())error stop 'closed epochs'
  call copy_macropore_continuation_state(closed,copied,ok)
  if(.not.ok.or..not.copied%same_values(closed))error stop 'closed copy'
  copied%material_history%closed_epochs(1)%reference=.0011d0
  if(copied%same_values(closed))error stop 'closed equality'
  call propose_reference(accepted,5,retry,work,ok)
  if(ok.or.work/=6.or.retry%ready())error stop 'actual partial work refusal'
  if(.not.accepted%same_values(before))error stop 'partial proposal rollback'
  call propose_reference(accepted,20000,retry,retry_work,ok)
  if(.not.ok.or.retry_work/=12)error stop 'retry'
  call propose_reference(before,20000,direct,work,ok)
  if(.not.ok.or..not.direct%same_values(retry))error stop 'direct retry'
  if(.not.accepted%same_values(before))error stop 'accepted mutated'
  call copied%clear()
  if(allocated(copied%material_history))error stop 'clear'
  call copied%initialize(2,2,ok)
  if(.not.ok.or.allocated(copied%material_history))error stop 'legacy initialize'
  write(*,'(A,3I8,2I12,2ES26.17)')'MATERIAL_STATE_OWNERSHIP_PASS ',controls,6,retry_work,legacy_bytes,history_bytes, &
    retry%material_history%common_reference
contains
  subroutine propose_reference(old,cap,candidate,used,available)
    type(macropore_continuation_state_t),intent(in)::old
    integer,intent(in)::cap
    type(macropore_continuation_state_t),intent(out)::candidate
    integer,intent(out)::used
    logical,intent(out)::available
    type(macropore_continuation_state_t)::local
    type(macropore_wall_geometry_epoch_t)::epoch
    type(macropore_material_reference_increment_t)::r
    type(macropore_material_frame_t),allocatable::newframes(:)
    integer::i,node,remaining,count
    used=0;available=.false.
    if(.not.old%ready().or.cap<1.or.cap>20000)return
    if(.not.allocated(old%material_history))return
    local=old
    epoch%begin_day=1;epoch%end_day=1.01d0;epoch%height_cm=1;epoch%diameter_cm=10
    epoch%nominal_wall_fraction=.5d0;epoch%matrix_reference_fraction=.98d0
    do i=1,size(old%material_history%patches)
      associate(p=>old%material_history%patches(i))
        if(p%disposition/=0)cycle
        node=p%node
        epoch%volume_begin_cm=sum(old%volume_domain_cp(:,node));epoch%volume_end_cm=epoch%volume_begin_cm
        remaining=cap-used
        if(remaining==0)then
          used=used+1;return
        endif
        call evaluate_material_reference_increment(epoch,p%activation_day,p%initial_sorptivity, &
          p%support_upper_cm-p%support_lower_cm,1d0,1.01d0,1d-16,r,remaining)
        used=used+r%work_used
        if(.not.r%valid)return
        local%material_history%common_reference(node)=local%material_history%common_reference(node)+r%increment
      end associate
    enddo
    associate(h=>local%material_history)
      count=size(h%frames);allocate(newframes(count+2));newframes(:count)=h%frames
      do i=1,2
        newframes(count+i)=h%frames(i);newframes(count+i)%frame_id=count+i
        newframes(count+i)%begin_day=1;newframes(count+i)%end_day=1.01d0
        newframes(count+i)%theta_begin=h%frames(i)%theta_end
      enddo
      call move_alloc(newframes,h%frames)
      h%accepted_day=1.01d0;h%revision=h%revision+1
    end associate
    if(.not.local%ready())return
    candidate=local;available=.true.
  end subroutine
end program
