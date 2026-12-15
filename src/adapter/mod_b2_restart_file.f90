! Native same-representation restart. Never claims cross-host byte portability.
module mod_b2_restart_file
 use iso_fortran_env,only:int8,int32,int64,real64,iostat_end
 use mod_b2_interval_state
 implicit none
 private
 integer,parameter,public::B2_RESTART_OK=0,B2_RESTART_IO=1,B2_RESTART_FORMAT=2,B2_RESTART_IDENTITY=3
 character(16),parameter::magic='SWAP5-B2-STATE01'
 integer(int32),parameter::version=2,byte_marker=int(z'01020304',int32),real_bits=storage_size(0d0)
 public::write_b2_restart,read_b2_restart
contains
 subroutine write_b2_restart(path,state,status)
  character(*),intent(in)::path
  type(b2_interval_state_t),intent(in)::state
  integer,intent(out)::status
  integer::unit,ios,close_ios,nbytes
  integer(int32)::n,v
  integer(int64)::crc
  integer(int8),allocatable::bytes(:)
  status=B2_RESTART_FORMAT
  if(.not.validate_b2_interval_state(state))return
  n=state%water%active_nodes
  status=B2_RESTART_IO
  ! Existing files are preserved. Caller owns unique checkpoint naming.
  open(newunit=unit,file=path,access='stream',form='unformatted',status='new',action='readwrite',iostat=ios)
  if(ios/=0)return
  v=1
  if(state%configuration_fingerprint/=0)v=version
  write(unit,iostat=ios)magic,v,byte_marker,real_bits,state%identity,n,state%accepted_steps,state%parent_fingerprint
  if(ios==0.and.v==2)write(unit,iostat=ios)state%configuration_fingerprint
  if(ios==0)write(unit,iostat=ios)state%time_seconds,state%canopy_storage_mm,state%canopy_temperature_c, &
   state%boesten%spev,state%boesten%saev,state%water%ponding_depth,state%water%groundwater_level, &
   state%water%pressure_head,state%water%water_content,state%soil_temperature_c
  if(ios==0)then
   inquire(unit=unit,pos=nbytes)
   nbytes=nbytes-1;allocate(bytes(nbytes))
   flush(unit)
   read(unit,pos=1,iostat=ios)bytes
   if(ios==0)then
    crc=b2_crc64(bytes)
    write(unit,pos=nbytes+1,iostat=ios)crc
   endif
  endif
  close(unit,iostat=close_ios)
  if(ios==0.and.close_ios==0)status=B2_RESTART_OK
 end subroutine

 subroutine read_b2_restart(path,expected_identity,state,status,expected_configuration_fingerprint)
  character(*),intent(in)::path,expected_identity
  type(b2_interval_state_t),intent(inout)::state
  integer,intent(out)::status
  integer(int64),intent(in),optional::expected_configuration_fingerprint
  type(b2_interval_state_t)::local
  integer::unit,ios,close_ios,nbytes,expected_size
  integer(int32)::v,marker,bits,n
  integer(int64)::crc,expected_configuration
  integer(int8),allocatable::bytes(:)
  character(16)::found
  status=B2_RESTART_IO
  open(newunit=unit,file=path,access='stream',form='unformatted',status='old',action='read',iostat=ios)
  if(ios/=0)return
  inquire(unit=unit,size=nbytes)
  status=B2_RESTART_FORMAT
  ! Header + footer and at least one node, with a bounded corrupt-file allocation.
  if(nbytes<192.or.nbytes>24000192)then
   close(unit);return
  endif
  allocate(bytes(nbytes-8))
  read(unit,iostat=ios)bytes,crc
  if(ios/=0)then
   close(unit);return
  endif
  if(crc/=b2_crc64(bytes))then
   close(unit);return
  endif
  read(unit,pos=1,iostat=ios)found,v,marker,bits,local%identity,n
  if(ios/=0)then
   close(unit);return
  endif
  if(found/=magic.or.(v/=1.and.v/=version).or.marker/=byte_marker.or.bits/=real_bits.or.n<1)then
   close(unit);return
  endif
  ! Match exact native length before trusting n as an allocation bound.
  if(n>1000000)then
   close(unit);return
  endif
  expected_size=16+3*4+64+4+2*8+7*8+3*8*int(n)+8
  if(v==2)expected_size=expected_size+8
  if(nbytes/=expected_size)then
   close(unit);return
  endif
  status=B2_RESTART_IDENTITY
  if(len_trim(expected_identity)/=64.or.local%identity/=expected_identity)then
   close(unit);return
  endif
  local%water%active_nodes=n
  allocate(local%water%pressure_head(n),local%water%water_content(n),local%soil_temperature_c(n))
  status=B2_RESTART_FORMAT
  read(unit,iostat=ios)local%accepted_steps,local%parent_fingerprint
  if(ios==0.and.v==2)read(unit,iostat=ios)local%configuration_fingerprint
  if(ios==0)read(unit,iostat=ios)local%time_seconds,local%canopy_storage_mm, &
   local%canopy_temperature_c,local%boesten%spev,local%boesten%saev,local%water%ponding_depth, &
   local%water%groundwater_level,local%water%pressure_head,local%water%water_content,local%soil_temperature_c
  close(unit,iostat=close_ios)
  if(ios/=0.or.close_ios/=0)return
  expected_configuration=0
  if(present(expected_configuration_fingerprint))expected_configuration=expected_configuration_fingerprint
  status=B2_RESTART_IDENTITY
  if(local%configuration_fingerprint/=expected_configuration)return
  status=B2_RESTART_FORMAT
  if(.not.validate_b2_interval_state(local))return
  state=local;status=B2_RESTART_OK
 end subroutine
end module
