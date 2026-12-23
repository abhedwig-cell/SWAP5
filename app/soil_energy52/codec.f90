! Full E52 physical-state memory codec. No hidden accepted diagnostic cache.
module mod_transition52_codec
 use iso_fortran_env,only:int64
 use mod_owner_words48
 use mod_transition52_owner
 implicit none
 private
 integer,parameter,public::C52_OK=0,C52_FORMAT=5251,C52_CONTEXT=5252,C52_STATE=5253
 public::encode_transition52,decode_transition52
 contains
 subroutine pack52(s,n,words)
  type(transition52_state_t),intent(in)::s
  integer,intent(in)::n
  integer(int64),allocatable,intent(out)::words(:)
  words=[transfer('S5TE5201',0_int64),1_int64,int(n,int64)]
  call put_l48(words,s%ready);words=[words,transfer(s%identity,[0_int64],8)]
  call put_l48(words,s%phase_empty);call put_i48(words,s%steps);call put_d48(words,s%clock);call put_d48(words,s%liquid)
  call put_q48(words,s%phase_mass_balance);call put_q48(words,s%energy_origin);call put_q48(words,s%energy_exterior)
  call put_q48(words,s%mass_origin);call put_q48(words,s%mass_exterior)
  call put_d148(words,s%water);call put_d148(words,s%temperature)
 end subroutine
 subroutine encode_transition52(c,s,words,status)
  type(transition52_context_t),intent(in)::c
  type(transition52_state_t),intent(in)::s
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  integer::code
  allocate(words(0));call validate_transition52(c,s,code);status=C52_STATE;if(code/=T52_OK)return
  call pack52(s,size(c%dz),words);status=C52_OK
 end subroutine
 subroutine decode_transition52(c,words,s,status)
  type(transition52_context_t),intent(in)::c
  integer(int64),intent(in)::words(:)
  type(transition52_state_t),intent(inout)::s
  integer,intent(out)::status
  type(transition52_state_t)::candidate
  type(word_reader48_t)::reader
  integer(int64),allocatable::canonical(:)
  integer(int64)::magic
  integer::version,n,i,code
  status=C52_CONTEXT
  if(.not.c%ready.or..not.allocated(c%dz))return
  n=size(c%dz);if(n<1.or.n>1000)return
  status=C52_FORMAT
  if(size(words)/=30+2*n)return
  call start48(reader,words);magic=word48(reader);version=get_i48(reader);i=get_i48(reader)
  if(.not.reader%ok.or.magic/=transfer('S5TE5201',0_int64).or.version/=1.or.i/=n)return
  candidate%ready=get_l48(reader)
  if(.not.need48(reader,8))return
  candidate%identity=transfer(reader%body(reader%pos:reader%pos+7),candidate%identity);reader%pos=reader%pos+8
  status=C52_CONTEXT;if(candidate%identity/=c%identity)return
  candidate%phase_empty=get_l48(reader);candidate%steps=get_i48(reader);candidate%clock=get_d48(reader);candidate%liquid=get_d48(reader)
  candidate%phase_mass_balance=get_q48(reader);candidate%energy_origin=get_q48(reader);candidate%energy_exterior=get_q48(reader)
  candidate%mass_origin=get_q48(reader);candidate%mass_exterior=get_q48(reader)
  call get_d148(reader,candidate%water,[n]);call get_d148(reader,candidate%temperature,[n])
  status=C52_FORMAT;if(.not.reader%ok.or.reader%pos/=size(words)+1)return
  status=C52_STATE;call validate_transition52(c,candidate,code);if(code/=T52_OK)return
  call pack52(candidate,n,canonical)
  if(size(canonical)/=size(words))return
  if(any(canonical/=words))return
  s=candidate;status=C52_OK
 end subroutine
end module
