program test_composition_macro_disk
  use, intrinsic :: iso_fortran_env, only: real64, int64
  use mod_macropore_continuation_state, only: macropore_continuation_state_t
  use mod_macropore_standard_codec, only: encode_macropore_standard_words, decode_macropore_standard_words
  implicit none
  type(macropore_continuation_state_t) :: state, restored, before
  integer(int64), allocatable :: words(:), disk(:), bad(:)
  integer :: unit, i
  logical :: ok

  call state%initialize(2, 4, ok)
  if (.not.ok) error stop 'initialize'
  state%icp_bottom_domain=[3,4]
  state%sorptivity=reshape([(real(i,real64)/100, i=1,8)],[2,4])
  state%theta_sorption_ref=0.25_real64
  state%absorption_time=2.0_real64
  state%volume_domain_cp=0.5_real64
  state%water_domain_cp=0.125_real64
  state%dynamic_volume_cp=[0.0_real64,0.01_real64,0.02_real64,0.03_real64]
  before=state
  call encode_macropore_standard_words(state,words,ok)
  if (.not.ok.or..not.state%same_values(before)) error stop 'encode/nonmutation'
  open(newunit=unit,file='standard-macro.bin',access='stream',form='unformatted',status='replace')
  write(unit) words
  close(unit)
  allocate(disk(size(words)))
  open(newunit=unit,file='standard-macro.bin',access='stream',form='unformatted',status='old')
  read(unit) disk
  close(unit)
  if (any(disk/=words)) error stop 'disk byte identity'
  call decode_macropore_standard_words(disk,restored,ok)
  if (.not.ok.or..not.restored%same_values(before)) error stop 'all seven fields roundtrip'
  ! Malformed and nonfinite payloads must leave an existing destination intact.
  bad=disk;bad(1)=0_int64
  call decode_macropore_standard_words(bad,restored,ok)
  if (ok.or..not.restored%same_values(before)) error stop 'magic refusal isolation'
  bad=disk;bad(size(bad))=int(z'7FF0000000000001',int64)
  call decode_macropore_standard_words(bad,restored,ok)
  if (ok.or..not.restored%same_values(before)) error stop 'signalling nan refusal isolation'
  call decode_macropore_standard_words(disk(:size(disk)-1),restored,ok)
  if (ok.or..not.restored%same_values(before)) error stop 'truncation refusal isolation'
  print '(a)', 'MACRO_STANDARD_DISK_ALL_FIELDS_REFUSAL_ISOLATION=PASS'
end program
