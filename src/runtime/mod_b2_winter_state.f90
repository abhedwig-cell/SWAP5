! Optional experimental winter component. Shared B2 state remains caller-owned.
! Accept both staged components only after all parent interval checks succeed.
module mod_b2_winter_state
 use iso_fortran_env,only:int8,int32,int64,real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_interval_state,only:b2_crc64
 use mod_b2_winter_heat,only:b2_winter_heat_result_t
 use mod_b2_surface_phase_pool,only:b2_phase_pool_state_t,b2_phase_pool_result_t
 implicit none
 private
 integer,parameter,public::B2_WS_OK=0,B2_WS_INPUT=1,B2_WS_STALE=2,B2_WS_IO=3,B2_WS_FORMAT=4
 character(16),parameter::magic='SWAP5-B2-WINTER1'
 integer(int32),parameter::version=1,marker=int(z'01020304',int32)
 type,public::b2_winter_state_t
  character(64)::identity=''
  integer(int64)::accepted_steps=0,parent_fingerprint=0
  real(real64)::time_seconds=0
  real(real64),allocatable::liquid_theta(:),ice_theta(:)
  type(b2_phase_pool_state_t)::surface
 end type
 public::validate_b2_winter_state,b2_winter_fingerprint,stage_b2_winter_candidate,accept_b2_winter_candidate
 public::write_b2_winter_restart,read_b2_winter_restart
contains
 logical function validate_b2_winter_state(s)result(ok)
  type(b2_winter_state_t),intent(in)::s
  ok=.false.
  if(len_trim(s%identity)/=64.or.s%accepted_steps<0)return
  if(verify(s%identity,'0123456789abcdefABCDEF')/=0)return
  if(.not.ieee_is_finite(s%time_seconds).or.s%time_seconds<0)return
  if(.not.allocated(s%liquid_theta).or..not.allocated(s%ice_theta))return
  if(size(s%liquid_theta)<1.or.size(s%liquid_theta)/=size(s%ice_theta))return
  if(any(.not.ieee_is_finite(s%liquid_theta)).or.any(.not.ieee_is_finite(s%ice_theta)))return
  if(any(s%liquid_theta<0).or.any(s%ice_theta<0).or.any(s%liquid_theta+s%ice_theta>1))return
  associate(w=>s%surface%water)
   if(any(.not.ieee_is_finite([w%liquid,w%ice,w%temperature,s%surface%snow_ice])))return
   if(min(w%liquid,w%ice,s%surface%snow_ice)<0.or.s%surface%snow_ice>w%ice)return
   if(w%temperature<0.and.w%liquid/=0)return
   if(w%temperature>0.and.w%ice/=0)return
  end associate
  ok=.true.
 end function
 function b2_winter_fingerprint(s)result(crc)
  type(b2_winter_state_t),intent(in)::s
  integer(int64)::crc
  integer(int8),allocatable::bytes(:)
  bytes=[transfer(s%identity,[0_int8]),transfer(s%accepted_steps,[0_int8]), &
   transfer(s%time_seconds,[0_int8]),transfer(s%liquid_theta,[0_int8]),transfer(s%ice_theta,[0_int8]), &
   transfer([s%surface%water%liquid,s%surface%water%ice,s%surface%water%temperature,s%surface%snow_ice],[0_int8])]
  crc=b2_crc64(bytes)
 end function
 subroutine stage_b2_winter_candidate(base,heat,pool,seconds,candidate,status)
  type(b2_winter_state_t),intent(in)::base
  type(b2_winter_heat_result_t),intent(in)::heat
  type(b2_phase_pool_result_t),intent(in)::pool
  real(real64),intent(in)::seconds
  type(b2_winter_state_t),intent(out)::candidate
  integer,intent(out)::status
  type(b2_winter_state_t)::local
  status=B2_WS_INPUT
  if(.not.validate_b2_winter_state(base).or..not.heat%produced.or..not.pool%produced)return
  if(.not.ieee_is_finite(seconds).or.seconds<=0)return
  if(.not.allocated(heat%liquid_theta).or..not.allocated(heat%ice_theta))return
  if(size(heat%liquid_theta)/=size(base%liquid_theta))return
  local=base;local%liquid_theta=heat%liquid_theta;local%ice_theta=heat%ice_theta;local%surface=pool%candidate
  local%time_seconds=base%time_seconds+seconds;local%accepted_steps=base%accepted_steps+1
  local%parent_fingerprint=b2_winter_fingerprint(base)
  if(.not.validate_b2_winter_state(local))return
  candidate=local;status=B2_WS_OK
 end subroutine
 subroutine accept_b2_winter_candidate(candidate,committed,status)
  type(b2_winter_state_t),intent(in)::candidate
  type(b2_winter_state_t),intent(inout)::committed
  integer,intent(out)::status
  status=B2_WS_INPUT
  if(.not.validate_b2_winter_state(candidate).or..not.validate_b2_winter_state(committed))return
  status=B2_WS_STALE
  if(candidate%identity/=committed%identity.or.candidate%accepted_steps/=committed%accepted_steps+1)return
  if(candidate%parent_fingerprint/=b2_winter_fingerprint(committed))return
  if(candidate%time_seconds<=committed%time_seconds)return
  committed=candidate;status=B2_WS_OK
 end subroutine
 subroutine write_b2_winter_restart(path,s,status)
  character(*),intent(in)::path
  type(b2_winter_state_t),intent(in)::s
  integer,intent(out)::status
  integer::u,ios,nbytes,ci
  integer(int8),allocatable::bytes(:)
  integer(int64)::crc
  status=B2_WS_INPUT
  if(.not.validate_b2_winter_state(s))return
  status=B2_WS_IO
  open(newunit=u,file=path,status='new',access='stream',form='unformatted',action='readwrite',iostat=ios)
  if(ios/=0)return
  write(u,iostat=ios)magic,version,marker,int(storage_size(0d0),int32),s%identity,int(size(s%liquid_theta),int32), &
   s%accepted_steps,s%parent_fingerprint,s%time_seconds,s%surface%water%liquid,s%surface%water%ice, &
   s%surface%water%temperature,s%surface%snow_ice,s%liquid_theta,s%ice_theta
  if(ios==0)then
   inquire(unit=u,pos=nbytes);nbytes=nbytes-1;allocate(bytes(nbytes));flush(u)
   read(u,pos=1,iostat=ios)bytes
   if(ios==0)then
    crc=b2_crc64(bytes);write(u,pos=nbytes+1,iostat=ios)crc
   endif
  endif
  close(u,iostat=ci)
  if(ios==0.and.ci==0)status=B2_WS_OK
 end subroutine
 subroutine read_b2_winter_restart(path,identity,s,status)
  character(*),intent(in)::path,identity
  type(b2_winter_state_t),intent(inout)::s
  integer,intent(out)::status
  type(b2_winter_state_t)::local
  integer::u,ios,nbytes,ci
  integer(int32)::v,m,bits,n
  character(16)::found
  integer(int64)::crc
  integer(int8),allocatable::bytes(:)
  status=B2_WS_IO
  open(newunit=u,file=path,status='old',access='stream',form='unformatted',action='read',iostat=ios)
  if(ios/=0)return
  status=B2_WS_FORMAT;inquire(unit=u,size=nbytes)
  if(nbytes<176.or.nbytes>16000160)then
   close(u);return
  endif
  allocate(bytes(nbytes-8));read(u,iostat=ios)bytes,crc
  if(ios/=0)then
   close(u);return
  endif
  if(crc/=b2_crc64(bytes))then
   close(u);return
  endif
  read(u,pos=1,iostat=ios)found,v,m,bits,local%identity,n
  if(ios/=0)then
   close(u);return
  endif
  if(found/=magic.or.v/=version.or.m/=marker.or.bits/=storage_size(0d0).or.n<1.or.n>1000000)then
   close(u);return
  endif
  if(nbytes/=160+16*int(n).or.local%identity/=identity.or.len_trim(identity)/=64)then
   close(u);return
  endif
  allocate(local%liquid_theta(n),local%ice_theta(n))
  read(u,iostat=ios)local%accepted_steps,local%parent_fingerprint,local%time_seconds,local%surface%water%liquid, &
   local%surface%water%ice,local%surface%water%temperature,local%surface%snow_ice,local%liquid_theta,local%ice_theta
  close(u,iostat=ci)
  if(ios/=0.or.ci/=0)return
  if(.not.validate_b2_winter_state(local))return
  s=local;status=B2_WS_OK
 end subroutine
end module
