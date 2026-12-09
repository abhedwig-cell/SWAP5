! Fresh worker, real codec, original populated state fixtures; no model calls.
program thermal47_codec_probe
 use iso_fortran_env,only:real64,real128,int64
 use mod_soil_energy08
 use mod_bare_surface_energy15
 use mod_bare_atmosphere_soil45
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_actual_water_thermal47
 use mod_actual_water_thermal47_codec
 implicit none
 type(soil_energy08_request_t)::r
 type(thermal47_context_t)::context
 type(thermal47_state_t)::state,empty
 integer(int64),allocatable::words(:),before(:),encoded(:)
 integer::u,nsteps,cut,refusal,i,j,total,expected,count,status,encode_status
 real(real64)::clock,dt,discard8(8),discard5(5)
 character(64)::binding,source_binding
 character(128)::name
 call get_command_argument(1,binding);if(len_trim(binding)/=64)error stop 'CODEC_CONTEXT_BINDING'
 open(newunit=u,file='INPUT.dat',status='old',action='read');read(u,*)nsteps,cut,refusal;read(u,'(a)')source_binding
 if(nsteps/=81.or.cut/=52.or.refusal/=30)error stop 'RETAINED_SOURCE_SHAPE'
 read(u,*)clock,dt;read(u,*)discard8;read(u,*)discard5;call read_packet(u,r);close(u)
 call create_thermal47_context(r,binding,context,status);if(status/=T47_OK)error stop 'ACTUAL_MATERIAL_CONTEXT'
 open(newunit=u,file='CASES.txt',status='old',action='read');read(u,*)total
 do i=1,total
  read(u,*)name,expected,clock,count
  if(count<1.or.count>10000)error stop 'FIXTURE_SHAPE'
  allocate(words(count));call read_words(trim(name)//'.words',words);before=words
  call decode_thermal47(context,words,clock,state,status)
  if(any(words/=before))error stop 'DECODE_INPUT_MUTATION'
  if(status/=expected)then
   write(*,'(a,1x,a,2(1x,i0))')'UNEXPECTED_CODEC_ROLE',trim(name),status,expected
   error stop 'CODEC_ACTUAL_ROLE'
  endif
  call save_state(trim(name)//'.snapshot',state)
  if(status==C47_OK)then
   call encode_thermal47(context,state,encoded,encode_status)
   if(encode_status/=C47_OK.or.size(encoded)/=size(words))error stop 'ENCODE_ROUNDTRIP_SHAPE'
   if(any(encoded/=words))error stop 'ALL_NATIVE_WORDS_ROUNDTRIP'
   call write_words(trim(name)//'.roundtrip',encoded)
  else
   call save_state(trim(name)//'.empty',empty)
   if(file_bytes(trim(name)//'.snapshot')/=file_bytes(trim(name)//'.empty'))error stop 'FAILED_DECODE_PARTIAL_CANDIDATE'
   call encode_thermal47(context,state,encoded,encode_status)
   if(encode_status==C47_OK.or.size(encoded)/=0)error stop 'FAILED_ENCODE_PARTIAL_PAYLOAD'
  endif
  write(*,'(a,1x,a,2(1x,i0))')'CODEC47',trim(name),status,count
  deallocate(words)
 enddo
 close(u)
contains
 subroutine read_words(path,v)
  character(*),intent(in)::path
  integer(int64),intent(out)::v(:)
  integer::unit,bytes
  inquire(file=path,size=bytes);if(bytes/=8*size(v))error stop 'WORD_FILE_LENGTH'
  open(newunit=unit,file=path,status='old',access='stream',form='unformatted');read(unit)v;close(unit)
 end subroutine
 subroutine write_words(path,v)
  character(*),intent(in)::path
  integer(int64),intent(in)::v(:)
  integer::unit
  open(newunit=unit,file=path,status='new',access='stream',form='unformatted');write(unit)v;close(unit)
 end subroutine
 function file_bytes(path)result(body)
  character(*),intent(in)::path
  character(:),allocatable::body
  integer::unit,bytes
  inquire(file=path,size=bytes);allocate(character(bytes)::body)
  open(newunit=unit,file=path,status='old',access='stream',form='unformatted');read(unit)body;close(unit)
 end function
 subroutine save_state(path,s)
  character(*),intent(in)::path
  type(thermal47_state_t),intent(in)::s
  integer::unit
  integer(int64),allocatable::cache(:)
  open(newunit=unit,file=path,status='new',access='stream',form='unformatted')
  write(unit)s%ready,s%context_identity,s%steps,s%clock,s%energy_origin,s%energy_exterior,s%water_origin,s%water_exterior,s%vapor_export
  write(unit)allocated(s%water)
  if(allocated(s%water))write(unit)size(s%water),s%water
  write(unit)allocated(s%temperature)
  if(allocated(s%temperature))write(unit)size(s%temperature),s%temperature
  cache=capture(s%last);write(unit)size(cache),cache;close(unit)
 end subroutine
 include 'owner_probe_io.inc'
end program
