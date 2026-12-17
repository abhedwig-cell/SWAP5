! EXPERIMENTAL_NOT_QUALIFIED. Accepted B2 physical state, independent of I/O.
module mod_b2_interval_state
 use iso_fortran_env,only:real64,int64,int8
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_water_solver_contract,only:soil_water_physical_state_t
 use mod_restricted_surface_evaporation,only:boesten_evaporation_state_t
 implicit none
 private
 integer,parameter,public::B2_STATE_OK=0,B2_STATE_INVALID=1,B2_STATE_STALE=2,B2_STATE_TRIAL_FAILED=3
 type,public::b2_interval_state_t
  type(soil_water_physical_state_t)::water
  real(real64),allocatable::soil_temperature_c(:)
  real(real64)::canopy_storage_mm=0,canopy_temperature_c=0,time_seconds=0
  type(boesten_evaporation_state_t)::boesten
  integer(int64)::accepted_steps=0
  integer(int64)::parent_fingerprint=0
  ! Zero is the original V1 arithmetic/neutral route. Nonzero binds new
  ! explicit physical routing to native restart and transaction identity.
  integer(int64)::configuration_fingerprint=0
  character(64)::identity=''
 end type
 public::validate_b2_interval_state,stage_b2_interval_candidate,accept_b2_interval_candidate
 public::b2_state_fingerprint,b2_crc64
contains
 function b2_crc64(bytes)result(crc)
  integer(int8),intent(in)::bytes(:)
  integer(int64)::crc
  integer::i
  crc=0
  do i=1,size(bytes)
   crc=ieor(crc,iand(int(bytes(i),int64),255_int64))
   ! Eight explicitly unrolled reflected CRC64/ECMA bit operations. The local
   ! Windows gfortran O2 nested-loop image emitted a nonterminating self-jump;
   ! retain this bounded form and the independent known-vector native control.
   if(btest(crc,0))then
    crc=ieor(shiftr(crc,1),int(z'C96C5795D7870F42',int64))
   else
    crc=shiftr(crc,1)
   endif
   if(btest(crc,0))then
    crc=ieor(shiftr(crc,1),int(z'C96C5795D7870F42',int64))
   else
    crc=shiftr(crc,1)
   endif
   if(btest(crc,0))then
    crc=ieor(shiftr(crc,1),int(z'C96C5795D7870F42',int64))
   else
    crc=shiftr(crc,1)
   endif
   if(btest(crc,0))then
    crc=ieor(shiftr(crc,1),int(z'C96C5795D7870F42',int64))
   else
    crc=shiftr(crc,1)
   endif
   if(btest(crc,0))then
    crc=ieor(shiftr(crc,1),int(z'C96C5795D7870F42',int64))
   else
    crc=shiftr(crc,1)
   endif
   if(btest(crc,0))then
    crc=ieor(shiftr(crc,1),int(z'C96C5795D7870F42',int64))
   else
    crc=shiftr(crc,1)
   endif
   if(btest(crc,0))then
    crc=ieor(shiftr(crc,1),int(z'C96C5795D7870F42',int64))
   else
    crc=shiftr(crc,1)
   endif
   if(btest(crc,0))then
    crc=ieor(shiftr(crc,1),int(z'C96C5795D7870F42',int64))
   else
    crc=shiftr(crc,1)
   endif
  enddo
 end function
 function b2_state_fingerprint(s)result(stamp)
  type(b2_interval_state_t),intent(in)::s
  integer(int64)::stamp
  integer(int8),allocatable::bytes(:)
  real(real64),allocatable::values(:)
  ! Native identity: CRC64 guards stale transactions, not adversarial hashes.
  values=[s%water%pressure_head,s%water%water_content,s%soil_temperature_c,s%time_seconds, &
   s%canopy_storage_mm,s%canopy_temperature_c,s%boesten%spev,s%boesten%saev, &
   s%water%ponding_depth,s%water%groundwater_level]
  bytes=[transfer(values,bytes,size(values)*8),transfer(s%accepted_steps,bytes,8), &
   transfer(s%identity,bytes,64)]
  if(s%configuration_fingerprint/=0)bytes=[bytes,transfer(s%configuration_fingerprint,bytes,8)]
  stamp=b2_crc64(bytes)
 end function
 logical function validate_b2_interval_state(s)result(ok)
  type(b2_interval_state_t),intent(in)::s
  integer::n,i,c
  ok=.false.;n=s%water%active_nodes
  if(n<1.or.s%accepted_steps<0)return
  do i=1,64
   c=iachar(s%identity(i:i))
   if(.not.((c>=48.and.c<=57).or.(c>=97.and.c<=102)))return
  enddo
  if(.not.allocated(s%water%pressure_head).or..not.allocated(s%water%water_content))return
  if(.not.allocated(s%soil_temperature_c))return
  if(size(s%water%pressure_head)/=n.or.size(s%water%water_content)/=n.or.size(s%soil_temperature_c)/=n)return
  if(any(.not.ieee_is_finite(s%water%pressure_head)).or.any(.not.ieee_is_finite(s%water%water_content)))return
  if(any(.not.ieee_is_finite(s%soil_temperature_c)))return
  if(any(s%water%water_content<0).or.any(s%water%water_content>1))return
  if(.not.all(ieee_is_finite([s%water%ponding_depth,s%water%groundwater_level,s%canopy_storage_mm, &
   s%canopy_temperature_c,s%time_seconds,s%boesten%spev,s%boesten%saev])))return
  if(min(s%water%ponding_depth,s%canopy_storage_mm,s%time_seconds,s%boesten%spev,s%boesten%saev)<0)return
  ok=.true.
 end function

 subroutine stage_b2_interval_candidate(base,water_candidate,soil_temperature_c,canopy_storage_mm, &
  canopy_temperature_c,boesten_candidate,seconds,trial_produced,candidate,status)
  type(b2_interval_state_t),intent(in)::base
  type(soil_water_physical_state_t),intent(in)::water_candidate
  real(real64),intent(in)::soil_temperature_c(:),canopy_storage_mm,canopy_temperature_c,seconds
  type(boesten_evaporation_state_t),intent(in)::boesten_candidate
  logical,intent(in)::trial_produced
  type(b2_interval_state_t),intent(inout)::candidate
  integer,intent(out)::status
  type(b2_interval_state_t)::local
  status=B2_STATE_TRIAL_FAILED
  if(.not.trial_produced)return
  status=B2_STATE_INVALID
  if(.not.validate_b2_interval_state(base))return
  if(.not.ieee_is_finite(seconds))return
  if(seconds<=0.or.base%accepted_steps==huge(base%accepted_steps))return
  if(water_candidate%active_nodes/=base%water%active_nodes)return
  local=base;local%water=water_candidate;local%soil_temperature_c=soil_temperature_c
  local%canopy_storage_mm=canopy_storage_mm;local%canopy_temperature_c=canopy_temperature_c
  local%boesten=boesten_candidate;local%time_seconds=base%time_seconds+seconds
  local%accepted_steps=base%accepted_steps+1
  local%parent_fingerprint=b2_state_fingerprint(base)
  if(.not.validate_b2_interval_state(local))return
  if(local%time_seconds<=base%time_seconds)return
  candidate=local;status=B2_STATE_OK
 end subroutine

 subroutine accept_b2_interval_candidate(committed,candidate,expected_steps,status)
  type(b2_interval_state_t),intent(inout)::committed
  type(b2_interval_state_t),intent(in)::candidate
  integer(int64),intent(in)::expected_steps
  integer,intent(out)::status
  status=B2_STATE_INVALID
  if(.not.validate_b2_interval_state(committed).or..not.validate_b2_interval_state(candidate))return
  status=B2_STATE_STALE
  if(expected_steps/=committed%accepted_steps)return
  if(expected_steps==huge(expected_steps))return
  if(candidate%accepted_steps/=expected_steps+1)return
  if(candidate%identity/=committed%identity.or.candidate%time_seconds<=committed%time_seconds)return
  if(candidate%configuration_fingerprint/=committed%configuration_fingerprint)return
  if(candidate%parent_fingerprint/=b2_state_fingerprint(committed))return
  if(candidate%water%active_nodes/=committed%water%active_nodes)return
  committed=candidate;status=B2_STATE_OK
 end subroutine
end module
