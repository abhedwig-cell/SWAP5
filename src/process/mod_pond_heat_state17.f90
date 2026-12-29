! Compact owned pond state and an I/O-free optional native byte codec.
module mod_pond_heat_state17
 use iso_fortran_env,only:int8,int32,int64,real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_energy08,only:soil_energy08_request_t
 use mod_pond_surface_energy17,only:pond_surface17_forcing_t,pond_surface17_result_t,trial_pond_surface17
 implicit none
 private
 integer,parameter,public::P17_OK=0,P17_STATE=181,P17_DEPTH=182,P17_CODEC=183
 integer,parameter,public::P17_NATIVE_BYTES=28
 character(8),parameter::MAGIC='S5PE1701'
 type,public::pond_heat17_state_t
  logical::initialized=.false.
  real(real64)::depth_cm=0d0,temperature_c=0d0
 end type
 public::initialize_pond_heat17,trial_pond_heat17,pack_pond_heat17,restore_pond_heat17
contains
 logical function valid(state)
  type(pond_heat17_state_t),intent(in)::state
  valid=.false.
  if(.not.state%initialized)return
  if(.not.ieee_is_finite(state%depth_cm).or..not.ieee_is_finite(state%temperature_c))return
  if(state%depth_cm<0d0.or.state%temperature_c<0d0)return
  if(state%depth_cm==0d0.and.state%temperature_c/=0d0)return
  valid=.true.
 end function

 subroutine initialize_pond_heat17(depth,temperature,temperature_available,state,status)
  real(real64),intent(in)::depth,temperature
  logical,intent(in)::temperature_available
  type(pond_heat17_state_t),intent(out)::state
  integer,intent(out)::status
  state=pond_heat17_state_t();status=P17_STATE
  if(.not.ieee_is_finite(depth).or.depth<0d0)return
  if(depth>0d0)then
   if(.not.temperature_available.or..not.ieee_is_finite(temperature).or.temperature<0d0)return
   state%temperature_c=temperature
  end if
  state%depth_cm=depth;state%initialized=.true.;status=P17_OK
 end subroutine

 subroutine trial_pond_heat17(r,forcing,committed,candidate,result,status)
  type(soil_energy08_request_t),intent(in)::r
  type(pond_surface17_forcing_t),intent(in)::forcing
  type(pond_heat17_state_t),intent(in)::committed
  type(pond_heat17_state_t),intent(out)::candidate
  type(pond_surface17_result_t),intent(out)::result
  integer,intent(out)::status
  type(pond_surface17_forcing_t)::f
  candidate=pond_heat17_state_t();result=pond_surface17_result_t();status=P17_STATE
  if(.not.valid(committed))return
  status=P17_DEPTH
  if(.not.ieee_is_finite(forcing%pond0).or.forcing%pond0/=committed%depth_cm)return
  f=forcing
  ! Owned history supplies the donor, never caller-prescribed future temperature.
  f%pond_temperature0=committed%temperature_c;f%initial_temperature_available=.true.
  call trial_pond_surface17(r,f,result);status=result%status
  if(.not.result%produced)return
  candidate%depth_cm=forcing%pond1;candidate%initialized=.true.
  if(candidate%depth_cm>0d0)candidate%temperature_c=result%surface_temperature
  status=P17_OK
 end subroutine

 integer(int8) function byte(value)
  integer(int64),intent(in)::value
  integer(int64)::v
  v=iand(value,255_int64)
  if(v>=128)v=v-256
  byte=int(v,int8)
 end function

 integer(int32) function crc32(bytes)result(crc)
  integer(int8),intent(in)::bytes(:)
  integer::i,j
  integer(int64)::work
  ! Keep every CRC intermediate nonnegative in a wide integer. Besides making
  ! the unsigned32 arithmetic explicit, this avoids the observed GNU16 O2
  ! signed32 loop miscompilation; native bytes and polynomial do not change.
  work=4294967295_int64
  do i=1,size(bytes)
   work=ieor(work,iand(int(bytes(i),int64),255_int64))
   do j=1,8
    if(btest(work,0))then
     work=ieor(ishft(work,-1),3988292384_int64)
    else
     work=ishft(work,-1)
    end if
   end do
  end do
  work=ieor(work,4294967295_int64)
  if(work>2147483647_int64)work=work-4294967296_int64
  crc=int(work,int32)
 end function

 subroutine put64(bytes,offset,value)
  integer(int8),intent(inout)::bytes(:)
  integer,intent(in)::offset
  real(real64),intent(in)::value
  integer(int64)::bits
  integer::j
  bits=transfer(value,bits)
  do j=0,7
   bytes(offset+j)=byte(ishft(bits,-8*j))
  end do
 end subroutine

 real(real64) function get64(bytes,offset)result(value)
  integer(int8),intent(in)::bytes(:)
  integer,intent(in)::offset
  integer(int64)::bits
  integer::j
  bits=0_int64
  do j=0,7
   bits=ior(bits,ishft(iand(int(bytes(offset+j),int64),255_int64),8*j))
  end do
  value=transfer(bits,value)
 end function

 subroutine pack_pond_heat17(state,bytes,status)
  type(pond_heat17_state_t),intent(in)::state
  integer(int8),allocatable,intent(out)::bytes(:)
  integer,intent(out)::status
  integer(int32)::crc
  integer::j
  status=P17_STATE
  if(.not.valid(state))return
  allocate(bytes(P17_NATIVE_BYTES))
  do j=1,8
   bytes(j)=int(iachar(MAGIC(j:j)),int8)
  end do
  call put64(bytes,9,state%depth_cm);call put64(bytes,17,state%temperature_c)
  crc=crc32(bytes(:24))
  do j=0,3
   bytes(25+j)=byte(int(ishft(crc,-8*j),int64))
  end do
  status=P17_OK
 end subroutine

 subroutine restore_pond_heat17(bytes,expected_depth,candidate,status)
  integer(int8),intent(in)::bytes(:)
  real(real64),intent(in)::expected_depth
  type(pond_heat17_state_t),intent(out)::candidate
  integer,intent(out)::status
  type(pond_heat17_state_t)::trial
  integer(int32)::stored,actual
  integer::j
  candidate=pond_heat17_state_t();status=P17_CODEC
  if(size(bytes)/=P17_NATIVE_BYTES)return
  do j=1,8
   if(bytes(j)/=int(iachar(MAGIC(j:j)),int8))return
  end do
  stored=0_int32
  do j=0,3
   stored=ior(stored,ishft(iand(int(bytes(25+j),int32),255_int32),8*j))
  end do
  actual=crc32(bytes(:24));if(stored/=actual)return
  trial%depth_cm=get64(bytes,9);trial%temperature_c=get64(bytes,17);trial%initialized=.true.
  status=P17_STATE
  if(.not.valid(trial))return
  status=P17_DEPTH
  if(.not.ieee_is_finite(expected_depth).or.expected_depth/=trial%depth_cm)return
  candidate=trial;status=P17_OK
 end subroutine
end module
