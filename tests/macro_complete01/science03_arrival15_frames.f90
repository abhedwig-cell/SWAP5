program science03_arrival15_frames
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_macropore_material_codec,only:decode_macropore_material_words,encode_macropore_material_words
  implicit none
  type(macropore_continuation_state_t)::owner
  integer(int64),allocatable::words(:),after(:)
  integer::bytes,u,i
  logical::ok
  character(2048)::path
  call get_command_argument(1,path);inquire(file=trim(path),size=bytes)
  if(bytes<=0.or.mod(bytes,8)/=0.or.bytes>8*4194304)error stop 'component bytes'
  allocate(words(bytes/8))
  open(newunit=u,file=trim(path),access='stream',form='unformatted',status='old',action='read')
  read(u)words;close(u)
  call decode_macropore_material_words(words,owner,ok)
  if(.not.ok)error stop 'native decode'
  associate(h=>owner%material_history)
    write(*,'(A,*(ES27.17,1X))')'ARRIVAL15_OWNER ',h%accepted_day,h%activation_begin_day(1), &
      h%matrix_reference_volume_cm(1),sum(owner%volume_domain_cp(:,1)),sum(owner%water_domain_cp(:,1))
    do i=1,size(h%frames)
      associate(f=>h%frames(i))
        if(f%node/=1.or.f%activation_epoch/=h%activation_epoch(1))cycle
        write(*,'(A,I0,1X,*(ES27.17,1X))')'ARRIVAL15_FRAME ',i,f%begin_day,f%end_day,f%theta_begin,f%theta_end, &
          f%wet_upper_begin_cm(1),f%wet_upper_end_cm(1)
      end associate
    enddo
  end associate
  call encode_macropore_material_words(owner,after,ok)
  if(.not.ok)error stop 'native re-encode'
  if(size(words)/=size(after))error stop 'codec length changed'
  if(any(words/=after))error stop 'native roundtrip changed'
end program
