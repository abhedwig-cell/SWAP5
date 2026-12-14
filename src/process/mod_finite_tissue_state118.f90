! Optional explicit state owner; admitted117 physics and default B1 remain literal.
module mod_finite_tissue_state118
 use iso_fortran_env,only:int8,int64,real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_finite_canopy_tissue117,only:finite_tissue117_request_t,finite_tissue117_result_t,trial_finite_tissue117
 implicit none
 private
 integer,parameter,public::TS118_OK=0,TS118_INPUT=11801,TS118_TIME=11802,TS118_BINDING=11803
 integer,parameter,public::TS118_STALE=11804,TS118_EXHAUSTED=11805,TS118_BYTES=11806,TS118_PLATFORM=11807
 integer,parameter,public::TS118_BYTE_COUNT=136
 character(8),parameter::MAGIC='S5FT1181'
 type,public::tissue_material118_t
  private
  character(64)::identity=''
  real(real64)::cp=0d0,bounds(2)=0d0
  logical::known=.false.
 end type
 type,public::tissue_state118_t
  private
  type(tissue_material118_t)::material
  real(real64)::mass=0d0,temperature=0d0,clock=0d0
  integer(int64)::generation=0_int64
  logical::initialized=.false.
 end type
 type,public::tissue_candidate118_t
  private
  integer(int8)::parent(TS118_BYTE_COUNT)=0_int8
  type(tissue_state118_t)::next
  logical::valid=.false.
 end type
 type,public::tissue_view118_t
  character(64)::identity=''
  real(real64)::cp=0d0,bounds(2)=0d0,mass=0d0,temperature=0d0,clock=0d0
  integer(int64)::generation=0_int64
  logical::produced=.false.
 end type
 public::declare_material118,initialize_state118,view_state118,trial_state118,commit_state118,discard_candidate118
 public::encode_state118,restore_state118
contains
 pure logical function platform()
  integer(int8)::b(8)
  b=transfer(1_int64,b)
  platform=storage_size(0_int8)==8.and.storage_size(0_int64)==64.and.storage_size(0d0)==64.and. &
   radix(0d0)==2.and.digits(0d0)==53.and.b(1)==1_int8.and.all(b(2:8)==0_int8)
 end function
 pure logical function same64(a,b)
  real(real64),intent(in)::a,b
  same64=transfer(a,0_int64)==transfer(b,0_int64)
 end function
 pure logical function material_known(m)
  type(tissue_material118_t),intent(in)::m
  integer::i
  material_known=.false.
  if(.not.m%known.or.len_trim(m%identity)/=64)return
  do i=1,64
   if(index('0123456789abcdefABCDEF',m%identity(i:i))==0)return
  enddo
  if(any(.not.ieee_is_finite([m%cp,m%bounds])))return
  if(m%cp<=0d0.or.m%bounds(1)<0d0.or.m%bounds(2)<=m%bounds(1))return
  material_known=.true.
 end function
 pure logical function same_material(a,b)
  type(tissue_material118_t),intent(in)::a,b
  same_material=a%identity==b%identity.and.same64(a%cp,b%cp).and. &
   same64(a%bounds(1),b%bounds(1)).and.same64(a%bounds(2),b%bounds(2))
 end function
 pure logical function state_known(s)
  type(tissue_state118_t),intent(in)::s
  real(real128)::stock
  state_known=.false.
  if(.not.s%initialized.or..not.material_known(s%material).or.s%generation<0_int64)return
  if(any(.not.ieee_is_finite([s%mass,s%temperature,s%clock])))return
  if(s%mass<0d0.or.s%temperature<s%material%bounds(1).or.s%temperature>s%material%bounds(2))return
  stock=real(s%material%cp,real128)*real(s%mass,real128)*real(s%temperature,real128)
  if(abs(stock)>real(huge(1d0),real128))return
  state_known=.true.
 end function
 pure subroutine declare_material118(identity,cp,bounds,material,status)
  character(*),intent(in)::identity
  real(real64),intent(in)::cp,bounds(2)
  type(tissue_material118_t),intent(inout)::material
  integer,intent(out)::status
  type(tissue_material118_t)::candidate
  status=TS118_INPUT
  if(len_trim(identity)/=64)return
  candidate%identity=identity;candidate%cp=cp;candidate%bounds=bounds;candidate%known=.true.
  if(.not.material_known(candidate))return
  material=candidate;status=0
 end subroutine
 pure subroutine initialize_state118(material,mass,temperature,clock,state,status)
  type(tissue_material118_t),intent(in)::material
  real(real64),intent(in)::mass,temperature,clock
  type(tissue_state118_t),intent(inout)::state
  integer,intent(out)::status
  type(tissue_state118_t)::candidate
  status=TS118_INPUT
  candidate%material=material;candidate%mass=mass;candidate%temperature=temperature;candidate%clock=clock
  candidate%initialized=.true.
  if(.not.state_known(candidate))return
  state=candidate;status=0
 end subroutine
 pure subroutine view_state118(state,view,status)
  type(tissue_state118_t),intent(in)::state
  type(tissue_view118_t),intent(out)::view
  integer,intent(out)::status
  view=tissue_view118_t();status=TS118_INPUT
  if(.not.state_known(state))return
  view%identity=state%material%identity;view%cp=state%material%cp;view%bounds=state%material%bounds
  view%mass=state%mass;view%temperature=state%temperature;view%clock=state%clock;view%generation=state%generation
  view%produced=.true.;status=0
 end subroutine
 pure function integrity(bytes)result(crc)
  integer(int8),intent(in)::bytes(:)
  integer(int64)::crc
  integer::i,j
  crc=0_int64
  do i=1,size(bytes)
   crc=ieor(crc,ishft(iand(int(bytes(i),int64),255_int64),56))
   do j=1,8
    if(btest(crc,63))then
     crc=ieor(ishft(crc,1),int(z'42F0E1EBA9EA3693',int64))
    else
     crc=ishft(crc,1)
    endif
   enddo
  enddo
 end function
 pure subroutine encode_state118(state,bytes,status)
  type(tissue_state118_t),intent(in)::state
  integer(int8),allocatable,intent(out)::bytes(:)
  integer,intent(out)::status
  integer(int8)::body(TS118_BYTE_COUNT)
  integer::i
  allocate(bytes(0));status=TS118_PLATFORM
  if(.not.platform())return
  status=TS118_INPUT
  if(.not.state_known(state))return
  body(1:8)=transfer(MAGIC,body(1:8));body(9:16)=transfer(state%generation,body(9:16))
  body(17:64)=transfer([state%material%cp,state%mass,state%temperature,state%clock,state%material%bounds],body(17:64))
  do i=1,64
   body(64+i)=int(iachar(state%material%identity(i:i)),int8)
  enddo
  body(129:136)=transfer(integrity(body(1:128)),body(129:136))
  bytes=body;status=0
 end subroutine
 pure subroutine restore_state118(bytes,material,state,status)
  integer(int8),intent(in)::bytes(:)
  type(tissue_material118_t),intent(in)::material
  type(tissue_state118_t),intent(inout)::state
  integer,intent(out)::status
  type(tissue_state118_t)::candidate
  real(real64)::fields(6)
  integer::i
  status=TS118_PLATFORM
  if(.not.platform())return
  status=TS118_BYTES
  if(size(bytes)/=TS118_BYTE_COUNT)return
  if(transfer(bytes(1:8),MAGIC)/=MAGIC)return
  if(transfer(bytes(129:136),0_int64)/=integrity(bytes(1:128)))return
  if(any(bytes(65:128)<0_int8))return
  candidate%generation=transfer(bytes(9:16),0_int64);fields=transfer(bytes(17:64),fields)
  candidate%material%cp=fields(1);candidate%mass=fields(2);candidate%temperature=fields(3);candidate%clock=fields(4)
  candidate%material%bounds=fields(5:6);candidate%material%known=.true.;candidate%initialized=.true.
  do i=1,64
   candidate%material%identity(i:i)=achar(int(bytes(64+i)))
  enddo
  status=TS118_INPUT
  if(.not.material_known(material).or..not.state_known(candidate))return
  status=TS118_BINDING
  if(.not.same_material(candidate%material,material))return
  state=candidate;status=0
 end subroutine
 pure subroutine trial_state118(state,time0,time1,request,candidate,result,status)
  type(tissue_state118_t),intent(in)::state
  real(real64),intent(in)::time0,time1
  type(finite_tissue117_request_t),intent(in)::request
  type(tissue_candidate118_t),intent(out)::candidate
  type(finite_tissue117_result_t),intent(out)::result
  integer,intent(out)::status
  integer(int8),allocatable::body(:)
  candidate=tissue_candidate118_t();result=finite_tissue117_result_t();status=TS118_INPUT
  if(.not.state_known(state))return
  status=TS118_TIME
  if(any(.not.ieee_is_finite([time0,time1])))return
  if(.not.same64(time0,state%clock).or.time1<=time0)return
  status=TS118_EXHAUSTED
  if(state%generation==huge(0_int64))return
  status=TS118_BINDING
  if(.not.same64(request%mass0_g_cm2,state%mass).or..not.same64(request%temperature0_C,state%temperature))return
  if(.not.same64(request%heat_capacity_J_g_K,state%material%cp))return
  if(request%caloric_identity/=state%material%identity.or. &
     request%inventory_caloric_identity/=state%material%identity.or.request%port_caloric_identity/=state%material%identity)return
  if(.not.same64(request%water%leaf%temperature_range(1),state%material%bounds(1)).or. &
     .not.same64(request%water%leaf%temperature_range(2),state%material%bounds(2)))return
  call encode_state118(state,body,status)
  if(status/=0)return
  call trial_finite_tissue117(request,result);status=result%status
  if(.not.result%produced)return
  status=TS118_INPUT
  if(.not.result%complete_for_declared_sensible_inventory)then
   result=finite_tissue117_result_t();return
  endif
  candidate%next=state;candidate%next%mass=request%mass1_g_cm2;candidate%next%temperature=result%temperature_C
  candidate%next%clock=time1;candidate%next%generation=state%generation+1_int64
  if(.not.state_known(candidate%next))then
   candidate=tissue_candidate118_t();result=finite_tissue117_result_t();return
  endif
  candidate%parent=body;candidate%valid=.true.;status=0
 end subroutine
 pure subroutine commit_state118(state,candidate,status)
  type(tissue_state118_t),intent(inout)::state
  type(tissue_candidate118_t),intent(inout)::candidate
  integer,intent(out)::status
  integer(int8),allocatable::body(:)
  status=TS118_STALE
  if(.not.candidate%valid)return
  call encode_state118(state,body,status)
  if(status/=0)return
  status=TS118_STALE
  if(any(body/=candidate%parent))return
  state=candidate%next;candidate%valid=.false.;status=0
 end subroutine
 pure subroutine discard_candidate118(candidate)
  type(tissue_candidate118_t),intent(inout)::candidate
  candidate=tissue_candidate118_t()
 end subroutine
end module
