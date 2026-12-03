program science03_pooled_stock_legacy_fixture
  use,intrinsic::iso_fortran_env,only:int64
  use mod_macropore_continuation_state
  use mod_macropore_material_codec
  implicit none
  type(macropore_continuation_state_t)::s
  integer(int64),allocatable::words(:)
  logical::ok
  integer::unit
  call s%initialize(1,1,ok)
  s%icp_bottom_domain=1;s%volume_domain_cp=.05d0;s%water_domain_cp=.02d0
  allocate(s%material_history)
  associate(h=>s%material_history)
    h%schema=1;h%num_domains=1;h%num_nodes=1
    h%physics_identity=1001;h%source_rule_identity=1010;h%lineage_id=7001;h%revision=0;h%accepted_day=1
    h%activation_epoch=[1_int64];h%common_reference=[0d0];h%matrix_reference_volume_cm=[.95d0];h%activation_begin_day=[0d0]
    allocate(h%patches(0),h%frames(1),h%closed_epochs(0))
    associate(f=>h%frames(1))
      f%node=1;f%frame_id=1;f%activation_epoch=1;f%begin_day=0;f%end_day=1;f%theta_begin=.3d0;f%theta_end=.3d0
      f%capacity_begin_cm=[.05d0];f%capacity_end_cm=[.05d0]
      f%wet_lower_begin_cm=[0d0];f%wet_lower_end_cm=[0d0]
      f%wet_upper_begin_cm=[.4d0];f%wet_upper_end_cm=[.4d0]
    end associate
  end associate
  if(.not.s%ready())error stop 'legacy fixture not ready'
  call encode_macropore_material_words(s,words,ok)
  if(.not.ok)error stop 'legacy fixture encode'
  open(newunit=unit,file='legacy1.bin',access='stream',form='unformatted',status='new');write(unit)words;close(unit)
  write(*,*)'LEGACY1_PRECHANGE_FIXTURE_PASS ',size(words)
end program
