! Full shared-origin memory codec. No model calls, globals, files or SAVE state.
module mod_phase_storage50_v2_codec
 use iso_fortran_env,only:int64,real64,real128
 use mod_owner_words48
 use mod_phase_cache50_codec
 use mod_phase_storage50_v2_owner
 use mod_actual_water_thermal47
 use mod_actual_water_thermal47_codec
 use mod_soil_energy08
 implicit none
 private
 integer,parameter,public::C50V2_OK=0,C50V2_FORMAT=5051,C50V2_CONTEXT=5052,C50V2_STATE=5053
 public::encode_phase_storage50_v2,decode_phase_storage50_v2
contains
 subroutine components50(c,s,phase,bare,status)
  type(phase_storage50_v2_context_t),intent(in)::c
  type(phase_storage50_v2_state_t),intent(in)::s
  integer(int64),allocatable,intent(out)::phase(:),bare(:)
  integer,intent(out)::status
  type(thermal47_state_t)::default_check
  type(soil_energy08_request_t)::r
  real(real128)::stock,water
  integer::code,n
  allocate(phase(0),bare(0));status=C50V2_CONTEXT
  call validate_phase_storage50_v2(c,s,code);if(code/=O50V2_OK)return
  status=C50V2_STATE;n=size(c%soil%dz)
  call encode_phase_cache50(s%last_phase,n,phase,code);if(code/=PC50_OK)return
  r%dz=c%soil%dz;r%material=c%soil%material
  if(s%phase_steps>0)then
   if(.not.s%last_phase%produced)return
   if(any(s%last_phase%phase%mix_request%cp/=[4180d0,1819d0,c%properties%ice_cp]))return
   if(s%last_phase%phase%mix_request%tmin/=c%properties%tmin.or. &
    s%last_phase%phase%mix_request%tmax/=c%properties%tmax)return
   if(any(s%last_phase_water<0d0).or.any(s%last_phase_water>c%soil%material%theta_sat))return
   if(s%bare_ready)then
    stock=thermal47_stock(r,s%last_phase_water,s%last_phase%soil%temperature)
    water=sum(real(c%soil%dz,real128)*real(s%last_phase_water,real128))
    if(stock/=s%bare%energy_origin.or.water/=s%bare%water_origin)return
   else
    if(any(s%water/=s%last_phase_water).or.any(s%temperature/=s%last_phase%soil%temperature))return
   endif
  elseif(s%last_phase%produced)then
   return
  endif
  if(s%bare_ready)then
   call encode_thermal47(c%soil,s%bare,bare,code);if(code/=C47_OK)return
   if(s%phase_steps==0)then
    if(s%energy_origin/=s%bare%energy_origin.or.s%water_origin/=10*s%bare%water_origin)return
   endif
  else
   ! Core validation covers every non-cache bare field. Reuse the unchanged
   ! pure codec's canonical default-cache check without running a model.
   r%water0=s%water;r%temperature0=s%temperature
   call seed_thermal47(c%soil,r,0d0,default_check,code);if(code/=T47_OK)return
   default_check%last=s%bare%last
   call encode_thermal47(c%soil,default_check,bare,code);if(code/=C47_OK)return
   deallocate(bare);allocate(bare(0))
  endif
  status=C50V2_OK
 end subroutine
 subroutine pack50(s,n,phase,bare,words)
  type(phase_storage50_v2_state_t),intent(in)::s
  integer,intent(in)::n
  integer(int64),intent(in)::phase(:),bare(:)
  integer(int64),allocatable,intent(out)::words(:)
  words=[transfer('S5PS5002',0_int64),2_int64,int(n,int64)]
  call put_l48(words,s%ready);call put_l48(words,s%bare_ready)
  words=[words,transfer(s%context_identity,[0_int64],8)]
  call put_i48(words,s%steps);call put_i48(words,s%phase_steps)
  call put_i48(words,s%bare_steps);call put_i48(words,s%last_kind);call put_d48(words,s%clock)
  call put_d148(words,s%water);call put_d148(words,s%temperature);call put_d148(words,s%last_phase_water)
  call put_d48(words,s%phase%water%liquid);call put_d48(words,s%phase%water%ice)
  call put_d48(words,s%phase%water%temperature);call put_l48(words,s%phase%temperature_available)
  call put_q48(words,s%energy_origin);call put_q48(words,s%energy_exterior)
  call put_q48(words,s%water_origin);call put_q48(words,s%water_exterior)
  call put_q48(words,s%phase_mass_kg_m2)
  call put_blob48(words,phase);call put_blob48(words,bare)
 end subroutine
 subroutine encode_phase_storage50_v2(c,s,words,status)
  type(phase_storage50_v2_context_t),intent(in)::c
  type(phase_storage50_v2_state_t),intent(in)::s
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  integer(int64),allocatable::phase(:),bare(:)
  allocate(words(0));call components50(c,s,phase,bare,status);if(status/=C50V2_OK)return
  call pack50(s,size(c%soil%dz),phase,bare,words)
 end subroutine
 subroutine decode_phase_storage50_v2(c,words,expected_clock,s,status)
  type(phase_storage50_v2_context_t),intent(in)::c
  integer(int64),intent(in)::words(:)
  real(real64),intent(in)::expected_clock
  type(phase_storage50_v2_state_t),intent(out)::s
  integer,intent(out)::status
  type(word_reader48_t)::r
  type(phase_storage50_v2_state_t)::candidate
  integer(int64),allocatable::phase(:),bare(:),canonical(:)
  integer::version,n,code
  s=phase_storage50_v2_state_t();status=C50V2_FORMAT
  call start48(r,words);if(word48(r)/=transfer('S5PS5002',0_int64))return
  version=get_i48(r);n=get_i48(r);if(.not.r%ok.or.version/=2)return
  status=C50V2_CONTEXT
  if(.not.c%ready.or..not.allocated(c%soil%dz).or..not.ieee_is_finite(expected_clock))return
  if(n/=size(c%soil%dz).or.n<1.or.n>1000)return
  status=C50V2_FORMAT;candidate%ready=get_l48(r);candidate%bare_ready=get_l48(r)
  if(.not.need48(r,8))return
  candidate%context_identity=transfer(words(r%pos:r%pos+7),candidate%context_identity);r%pos=r%pos+8
  candidate%steps=get_i48(r);candidate%phase_steps=get_i48(r)
  candidate%bare_steps=get_i48(r);candidate%last_kind=get_i48(r);candidate%clock=get_d48(r)
  call get_d148(r,candidate%water,[n]);call get_d148(r,candidate%temperature,[n])
  call get_d148(r,candidate%last_phase_water,[n])
  candidate%phase%water%liquid=get_d48(r);candidate%phase%water%ice=get_d48(r)
  candidate%phase%water%temperature=get_d48(r);candidate%phase%temperature_available=get_l48(r)
  candidate%energy_origin=get_q48(r);candidate%energy_exterior=get_q48(r)
  candidate%water_origin=get_q48(r);candidate%water_exterior=get_q48(r)
  candidate%phase_mass_kg_m2=get_q48(r)
  call get_blob48(r,phase);call get_blob48(r,bare)
  if(.not.r%ok.or.r%pos/=size(words)+1)return
  status=C50V2_CONTEXT
  if(candidate%context_identity/=c%identity.or.candidate%clock/=expected_clock)return
  status=C50V2_STATE
  call decode_phase_cache50(phase,n,candidate%last_phase,code);if(code/=PC50_OK)return
  if(candidate%bare_ready)then
   call decode_thermal47(c%soil,bare,expected_clock,candidate%bare,code);if(code/=C47_OK)return
  elseif(size(bare)/=0)then
   return
  endif
  call encode_phase_storage50_v2(c,candidate,canonical,code);if(code/=C50V2_OK)return
  if(size(canonical)/=size(words))return
  if(any(canonical/=words))return
  s=candidate;status=C50V2_OK
 end subroutine
end module
