! Optional compact thermal transaction; unchanged119 supplies all physical work.
module mod_joint_soil_tissue_state120
 use iso_fortran_env,only:int8,int64,real64
 use ieee_arithmetic,only:ieee_is_finite,ieee_support_datatype
 use mod_linear_mixture_sensible_storage,only:linear_mixture_sensible_storage_parameters_t
 use mod_soil_tissue_energy119,only:soil_tissue119_request_t,soil_tissue119_result_t,trial_soil_tissue119
 use mod_finite_tissue_state118,only:tissue_state118_t,tissue_material118_t,tissue_view118_t, &
  view_state118,encode_state118,restore_state118,commit_state118,TS118_BYTE_COUNT
 implicit none
 private
 integer,parameter,public::JT120_OK=0,JT120_INPUT=12001,JT120_PARAMETERS=12002,JT120_BINDING=12003, &
  JT120_TIME=12004,JT120_STALE=12005,JT120_EXHAUSTED=12006,JT120_BYTES=12007, &
  JT120_TISSUE=12008,JT120_DIGEST=12009,JT120_PLATFORM=12010,JT120_STATE=12011
 integer,parameter,public::JT120_MAX_CELLS=1000000,JT120_FIXED_BYTES=440
 character(8),parameter::MAGIC='S5JT1201',PARAM_MAGIC='S5PC1201'
 integer(int64),parameter::M32=int(z'FFFFFFFF',int64)
 integer(int64),parameter::K256(0:63)=[ &
  int(z'428A2F98',int64),int(z'71374491',int64),int(z'B5C0FBCF',int64),int(z'E9B5DBA5',int64), &
  int(z'3956C25B',int64),int(z'59F111F1',int64),int(z'923F82A4',int64),int(z'AB1C5ED5',int64), &
  int(z'D807AA98',int64),int(z'12835B01',int64),int(z'243185BE',int64),int(z'550C7DC3',int64), &
  int(z'72BE5D74',int64),int(z'80DEB1FE',int64),int(z'9BDC06A7',int64),int(z'C19BF174',int64), &
  int(z'E49B69C1',int64),int(z'EFBE4786',int64),int(z'0FC19DC6',int64),int(z'240CA1CC',int64), &
  int(z'2DE92C6F',int64),int(z'4A7484AA',int64),int(z'5CB0A9DC',int64),int(z'76F988DA',int64), &
  int(z'983E5152',int64),int(z'A831C66D',int64),int(z'B00327C8',int64),int(z'BF597FC7',int64), &
  int(z'C6E00BF3',int64),int(z'D5A79147',int64),int(z'06CA6351',int64),int(z'14292967',int64), &
  int(z'27B70A85',int64),int(z'2E1B2138',int64),int(z'4D2C6DFC',int64),int(z'53380D13',int64), &
  int(z'650A7354',int64),int(z'766A0ABB',int64),int(z'81C2C92E',int64),int(z'92722C85',int64), &
  int(z'A2BFE8A1',int64),int(z'A81A664B',int64),int(z'C24B8B70',int64),int(z'C76C51A3',int64), &
  int(z'D192E819',int64),int(z'D6990624',int64),int(z'F40E3585',int64),int(z'106AA070',int64), &
  int(z'19A4C116',int64),int(z'1E376C08',int64),int(z'2748774C',int64),int(z'34B0BCB5',int64), &
  int(z'391C0CB3',int64),int(z'4ED8AA4A',int64),int(z'5B9CCA4F',int64),int(z'682E6FF3',int64), &
  int(z'748F82EE',int64),int(z'78A5636F',int64),int(z'84C87814',int64),int(z'8CC70208',int64), &
  int(z'90BEFFFA',int64),int(z'A4506CEB',int64),int(z'BEF9A3F7',int64),int(z'C67178F2',int64)]
 type,public::joint_parameters120_t
  private
  type(linear_mixture_sensible_storage_parameters_t),allocatable::material(:)
  real(real64),allocatable::dz(:)
  character(64)::material_identity='',geometry_identity='',key=''
  logical::known=.false.
 end type
 type,public::joint_state120_t
  private
  real(real64),allocatable::soil_water(:),soil_temperature(:)
  real(real64)::canopy_water=0d0,canopy_temperature=0d0
  type(tissue_state118_t)::tissue
  character(64)::parameter_key='',origin='',column='',clock_identity=''
  integer(int64)::runtime_epoch=0_int64
  logical::known=.false.
 end type
 type,public::joint_candidate120_t
  private
  type(joint_state120_t)::next
  integer(int8),allocatable::parent(:)
  integer(int64)::parent_epoch=-1_int64
  logical::valid=.false.
 end type
 type,public::joint_view120_t
  real(real64),allocatable::soil_water(:),soil_temperature(:)
  real(real64)::canopy_water=0d0,canopy_temperature=0d0
  type(tissue_view118_t)::tissue
  character(64)::parameter_key='',origin='',column='',clock_identity=''
  integer(int64)::runtime_epoch=0_int64
  logical::produced=.false.
 end type
 public::sha256120,declare_parameters120,encode_parameters120,parameters_key120
 public::initialize_joint120,view_joint120,encode_joint120,restore_joint120
 public::trial_joint120,commit_joint120,discard_joint120
contains
 pure logical function identity_known(s)
  character(*),intent(in)::s
  integer::i
  identity_known=.false.
  if(len_trim(s)/=64)return
  do i=1,64
   if(index('0123456789abcdefABCDEF',s(i:i))==0)return
  enddo
  identity_known=.true.
 end function
 pure logical function same64(a,b)
  real(real64),intent(in)::a,b
  same64=transfer(a,0_int64)==transfer(b,0_int64)
 end function
 pure integer(int8) function byte_value(x)result(b)
  integer(int64),intent(in)::x
  integer(int64)::v
  v=iand(x,255_int64)
  if(v>127)v=v-256
  b=int(v,int8)
 end function
 pure function sha256120(bytes)result(hex)
  ! FIPS180-4 sections4.1.2/4.2.2/5/6.2. All sums use bounded int64,
  ! then explicit32-bit masks; no signed32-bit arithmetic overflow.
  integer(int8),intent(in)::bytes(:)
  character(64)::hex
  character(16),parameter::digits='0123456789abcdef'
  integer(int8),allocatable::padded(:)
  integer(int64)::hs(0:7),w(0:63),a,b,c,d,e,f,g,h,s0,s1,t1,t2,n,total,bits
  integer::off,i,j,t,slot
  hex='';n=size(bytes,kind=int64)
  if(n>1073741824_int64)return
  total=((n+72_int64)/64_int64)*64_int64;allocate(padded(int(total)),source=0_int8)
  padded(1:int(n))=bytes;padded(int(n)+1)=byte_value(128_int64);bits=n*8_int64
  do i=0,7
   padded(int(total)-i)=byte_value(shiftr(bits,8*i))
  enddo
  hs=[int(z'6A09E667',int64),int(z'BB67AE85',int64),int(z'3C6EF372',int64),int(z'A54FF53A',int64), &
   int(z'510E527F',int64),int(z'9B05688C',int64),int(z'1F83D9AB',int64),int(z'5BE0CD19',int64)]
  do off=0,int(total)-64,64
   do t=0,15
    w(t)=0_int64
    do j=1,4
     w(t)=ior(shiftl(w(t),8),iand(int(padded(off+4*t+j),int64),255_int64))
    enddo
   enddo
   do t=16,63
    s0=ieor(ieor(ishftc(w(t-15),-7,32),ishftc(w(t-15),-18,32)),shiftr(w(t-15),3))
    s1=ieor(ieor(ishftc(w(t-2),-17,32),ishftc(w(t-2),-19,32)),shiftr(w(t-2),10))
    w(t)=iand(w(t-16)+s0+w(t-7)+s1,M32)
   enddo
   a=hs(0);b=hs(1);c=hs(2);d=hs(3);e=hs(4);f=hs(5);g=hs(6);h=hs(7)
   do t=0,63
    s1=ieor(ieor(ishftc(e,-6,32),ishftc(e,-11,32)),ishftc(e,-25,32))
    t1=iand(h+s1+ieor(iand(e,f),iand(not(e),g))+K256(t)+w(t),M32)
    s0=ieor(ieor(ishftc(a,-2,32),ishftc(a,-13,32)),ishftc(a,-22,32))
    t2=iand(s0+ieor(ieor(iand(a,b),iand(a,c)),iand(b,c)),M32)
    h=g;g=f;f=e;e=iand(d+t1,M32);d=c;c=b;b=a;a=iand(t1+t2,M32)
   enddo
   hs=iand(hs+[a,b,c,d,e,f,g,h],M32)
  enddo
  do i=0,7
   do j=0,7
    slot=int(iand(shiftr(hs(i),4*(7-j)),15_int64))+1
    hex(8*i+j+1:8*i+j+1)=digits(slot:slot)
   enddo
  enddo
 end function
 logical function supported()result(ok)
  integer(int8)::order(8)
  order=transfer(1_int64,order)
  ok=storage_size(0_int8)==8.and.storage_size(0_int64)==64.and.storage_size(0d0)==64.and. &
   ieee_support_datatype(0d0).and.all(order==[1_int8,0_int8,0_int8,0_int8,0_int8,0_int8,0_int8,0_int8])
 end function
 subroutine put_id(body,pos,s)
  integer(int8),intent(inout)::body(:)
  integer,intent(inout)::pos
  character(64),intent(in)::s
  integer::i
  do i=1,64
   body(pos)=int(iachar(s(i:i)),int8);pos=pos+1
  enddo
 end subroutine
 function get_id(body,pos)result(s)
  integer(int8),intent(in)::body(:)
  integer,intent(inout)::pos
  character(64)::s
  integer::i
  do i=1,64
   s(i:i)=achar(int(iand(int(body(pos),int64),255_int64)));pos=pos+1
  enddo
 end function
 subroutine encode_parameters120(parameters,bytes,status)
  type(joint_parameters120_t),intent(in)::parameters
  integer(int8),allocatable,intent(out)::bytes(:)
  integer,intent(out)::status
  integer::n,i,pos
  allocate(bytes(0));status=JT120_PLATFORM
  if(.not.supported())return
  status=JT120_PARAMETERS
  if(.not.parameters%known)return
  n=size(parameters%dz);deallocate(bytes);allocate(bytes(144+48*n))
  bytes(1:8)=transfer(PARAM_MAGIC,bytes(1:8));bytes(9:16)=transfer(int(n,int64),bytes(9:16));pos=17
  call put_id(bytes,pos,parameters%material_identity);call put_id(bytes,pos,parameters%geometry_identity)
  do i=1,n
   bytes(pos:pos+47)=transfer([parameters%material(i)%theta_sat,parameters%material(i)%solid_heat_capacity_j_cm3_k, &
    parameters%material(i)%liquid_heat_capacity_j_cm3_k,parameters%material(i)%gas_heat_capacity_j_cm3_k, &
    parameters%material(i)%reference_temperature_c,parameters%dz(i)],bytes(pos:pos+47));pos=pos+48
  enddo
  status=0
 end subroutine
 subroutine declare_parameters120(material,geometry,material_identity,geometry_identity,parameters,status)
  type(linear_mixture_sensible_storage_parameters_t),intent(in)::material(:)
  real(real64),intent(in)::geometry(:)
  character(*),intent(in)::material_identity,geometry_identity
  type(joint_parameters120_t),intent(inout)::parameters
  integer,intent(out)::status
  type(joint_parameters120_t)::candidate
  integer(int8),allocatable::body(:)
  integer::n,i
  status=JT120_PARAMETERS
  if(parameters%known)return
  n=size(material)
  if(n<1.or.n>JT120_MAX_CELLS.or.size(geometry)/=n)return
  if(.not.identity_known(material_identity).or..not.identity_known(geometry_identity))return
  if(any(.not.ieee_is_finite(geometry)).or.any(geometry<=0d0))return
  do i=1,n
   if(.not.material(i)%ready())return
   if(material(i)%reference_temperature_c/=0d0.or.material(i)%liquid_heat_capacity_j_cm3_k/=4.18d0)return
   if(.not.same64(material(i)%gas_heat_capacity_j_cm3_k,material(1)%gas_heat_capacity_j_cm3_k))return
  enddo
  candidate%material=material;candidate%dz=geometry;candidate%material_identity=material_identity
  candidate%geometry_identity=geometry_identity;candidate%known=.true.
  call encode_parameters120(candidate,body,status)
  if(status/=0)return
  candidate%key=sha256120(body);status=JT120_PARAMETERS
  if(.not.identity_known(candidate%key))return
  parameters=candidate;status=0
 end subroutine
 subroutine parameters_key120(parameters,key,status)
  type(joint_parameters120_t),intent(in)::parameters
  character(64),intent(out)::key
  integer,intent(out)::status
  key='';status=JT120_PARAMETERS
  if(.not.parameters%known)return
  key=parameters%key;status=0
 end subroutine
 logical function basic_state(state)result(ok)
  type(joint_state120_t),intent(in)::state
  type(tissue_view118_t)::v
  integer::status,n
  ok=.false.
  if(.not.state%known.or.state%runtime_epoch<1_int64)return
  if(.not.allocated(state%soil_water).or..not.allocated(state%soil_temperature))return
  n=size(state%soil_water)
  if(n<1.or.n>JT120_MAX_CELLS.or.size(state%soil_temperature)/=n)return
  if(.not.identity_known(state%parameter_key).or..not.identity_known(state%origin).or. &
   .not.identity_known(state%column).or..not.identity_known(state%clock_identity))return
  call view_state118(state%tissue,v,status)
  if(status/=0)return
  if(any(.not.ieee_is_finite(state%soil_water)).or.any(state%soil_water<0d0))return
  if(any(.not.ieee_is_finite(state%soil_temperature)))return
  if(any(state%soil_temperature<v%bounds(1)).or.any(state%soil_temperature>v%bounds(2)))return
  if(.not.ieee_is_finite(state%canopy_water).or.state%canopy_water<0d0)return
  if(.not.ieee_is_finite(state%canopy_temperature))return
  if(state%canopy_temperature<v%bounds(1).or.state%canopy_temperature>v%bounds(2))return
  ok=.true.
 end function
 logical function bound_state(state,parameters)result(ok)
  type(joint_state120_t),intent(in)::state
  type(joint_parameters120_t),intent(in)::parameters
  ok=.false.
  if(.not.parameters%known.or..not.basic_state(state))return
  if(state%parameter_key/=parameters%key)return
  if(size(state%soil_water)/=size(parameters%dz))return
  if(any(state%soil_water>parameters%material%theta_sat))return
  ok=.true.
 end function
 subroutine initialize_joint120(parameters,tissue,soil_water,soil_temperature,canopy_water,canopy_temperature, &
  origin,column,clock_identity,state,status)
  type(joint_parameters120_t),intent(in)::parameters
  type(tissue_state118_t),intent(in)::tissue
  real(real64),intent(in)::soil_water(:),soil_temperature(:),canopy_water,canopy_temperature
  character(*),intent(in)::origin,column,clock_identity
  type(joint_state120_t),intent(inout)::state
  integer,intent(out)::status
  type(joint_state120_t)::candidate
  status=JT120_STATE
  if(state%known)return
  status=JT120_INPUT
  if(.not.identity_known(origin).or..not.identity_known(column).or..not.identity_known(clock_identity))return
  candidate%soil_water=soil_water;candidate%soil_temperature=soil_temperature
  candidate%canopy_water=canopy_water;candidate%canopy_temperature=canopy_temperature
  candidate%tissue=tissue;candidate%origin=origin;candidate%column=column;candidate%clock_identity=clock_identity
  candidate%parameter_key=parameters%key;candidate%runtime_epoch=1_int64;candidate%known=.true.
  if(.not.bound_state(candidate,parameters))return
  state=candidate;status=0
 end subroutine
 subroutine view_joint120(state,view,status)
  type(joint_state120_t),intent(in)::state
  type(joint_view120_t),intent(out)::view
  integer,intent(out)::status
  view=joint_view120_t();status=JT120_STATE
  if(.not.basic_state(state))return
  view%soil_water=state%soil_water;view%soil_temperature=state%soil_temperature
  view%canopy_water=state%canopy_water;view%canopy_temperature=state%canopy_temperature
  view%parameter_key=state%parameter_key;view%origin=state%origin;view%column=state%column
  view%clock_identity=state%clock_identity;view%runtime_epoch=state%runtime_epoch
  call view_state118(state%tissue,view%tissue,status)
  if(status/=0)return
  view%produced=.true.;status=0
 end subroutine
 subroutine encode_joint120(state,bytes,status)
  type(joint_state120_t),intent(in)::state
  integer(int8),allocatable,intent(out)::bytes(:)
  integer,intent(out)::status
  type(tissue_view118_t)::v
  integer(int8),allocatable::tissue_body(:)
  integer::n,pos
  allocate(bytes(0));status=JT120_PLATFORM
  if(.not.supported())return
  status=JT120_STATE
  if(.not.basic_state(state))return
  call encode_state118(state%tissue,tissue_body,status)
  if(status/=0)return
  call view_state118(state%tissue,v,status)
  if(status/=0)return
  n=size(state%soil_water);deallocate(bytes);allocate(bytes(JT120_FIXED_BYTES+16*n))
  bytes(1:8)=transfer(MAGIC,bytes(1:8));bytes(9:16)=transfer(int(n,int64),bytes(9:16))
  bytes(17:24)=transfer(v%generation,bytes(17:24));pos=25
  call put_id(bytes,pos,state%parameter_key);call put_id(bytes,pos,state%origin)
  call put_id(bytes,pos,state%column);call put_id(bytes,pos,state%clock_identity)
  bytes(pos:pos+23)=transfer([v%clock,state%canopy_water,state%canopy_temperature],bytes(pos:pos+23));pos=pos+24
  bytes(pos:pos+8*n-1)=transfer(state%soil_water,bytes(pos:pos+8*n-1));pos=pos+8*n
  bytes(pos:pos+8*n-1)=transfer(state%soil_temperature,bytes(pos:pos+8*n-1));pos=pos+8*n
  bytes(pos:)=tissue_body;status=0
 end subroutine
 subroutine restore_joint120(bytes,parameters,material,origin,column,clock_identity,expected_sha256,state,status,tissue_status)
  integer(int8),intent(in)::bytes(:)
  type(joint_parameters120_t),intent(in)::parameters
  type(tissue_material118_t),intent(in)::material
  character(*),intent(in)::origin,column,clock_identity,expected_sha256
  type(joint_state120_t),intent(inout)::state
  integer,intent(out)::status
  integer,intent(out),optional::tissue_status
  type(joint_state120_t)::candidate
  type(tissue_state118_t)::tissue
  type(tissue_view118_t)::view
  integer(int64)::n64,generation
  real(real64),allocatable::water(:),temperature(:)
  real(real64)::scalars(3)
  character(64)::key,source,tile,clock_id
  integer::n,pos,parent_status
  if(present(tissue_status))tissue_status=0
  status=JT120_PLATFORM
  if(.not.supported())return
  status=JT120_EXHAUSTED
  if(state%runtime_epoch==huge(0_int64))return
  status=JT120_BYTES
  if(size(bytes)<JT120_FIXED_BYTES)return
  if(transfer(bytes(1:8),MAGIC)/=MAGIC)return
  n64=transfer(bytes(9:16),0_int64)
  if(n64<1_int64.or.n64>int(JT120_MAX_CELLS,int64))return
  if(size(bytes,kind=int64)/=int(JT120_FIXED_BYTES,int64)+16_int64*n64)return
  status=JT120_DIGEST
  if(.not.identity_known(expected_sha256))return
  if(sha256120(bytes)/=expected_sha256)return
  status=JT120_BINDING
  if(.not.parameters%known.or..not.identity_known(origin).or..not.identity_known(column).or. &
   .not.identity_known(clock_identity))return
  generation=transfer(bytes(17:24),0_int64);pos=25
  key=get_id(bytes,pos);source=get_id(bytes,pos);tile=get_id(bytes,pos);clock_id=get_id(bytes,pos)
  if(key/=parameters%key.or.source/=origin.or.tile/=column.or.clock_id/=clock_identity)return
  n=int(n64)
  if(n/=size(parameters%dz))return
  scalars=transfer(bytes(pos:pos+23),scalars);pos=pos+24
  allocate(water(n),temperature(n));water=transfer(bytes(pos:pos+8*n-1),water);pos=pos+8*n
  temperature=transfer(bytes(pos:pos+8*n-1),temperature);pos=pos+8*n
  call restore_state118(bytes(pos:),material,tissue,parent_status)
  if(present(tissue_status))tissue_status=parent_status
  status=JT120_TISSUE
  if(parent_status/=0)return
  call view_state118(tissue,view,parent_status)
  if(parent_status/=0)return
  status=JT120_BINDING
  if(view%generation/=generation.or..not.same64(view%clock,scalars(1)))return
  call initialize_joint120(parameters,tissue,water,temperature,scalars(2),scalars(3),source,tile,clock_id,candidate,status)
  if(status/=0)return
  candidate%runtime_epoch=state%runtime_epoch+1_int64
  state=candidate;status=0
 end subroutine
 logical function same_material(a,b)result(ok)
  type(linear_mixture_sensible_storage_parameters_t),intent(in)::a,b
  ok=(a%initialized.eqv.b%initialized).and.same64(a%theta_sat,b%theta_sat).and. &
   same64(a%solid_heat_capacity_j_cm3_k,b%solid_heat_capacity_j_cm3_k).and. &
   same64(a%liquid_heat_capacity_j_cm3_k,b%liquid_heat_capacity_j_cm3_k).and. &
   same64(a%gas_heat_capacity_j_cm3_k,b%gas_heat_capacity_j_cm3_k).and. &
   same64(a%reference_temperature_c,b%reference_temperature_c)
 end function
 subroutine trial_joint120(parameters,state,request,candidate,result,status)
  type(joint_parameters120_t),intent(in)::parameters
  type(joint_state120_t),intent(in)::state
  type(soil_tissue119_request_t),intent(in)::request
  type(joint_candidate120_t),intent(out)::candidate
  type(soil_tissue119_result_t),intent(out)::result
  integer,intent(out)::status
  type(joint_state120_t)::next
  type(tissue_view118_t)::view
  integer(int8),allocatable::body(:)
  integer::n,i,parent_status
  candidate=joint_candidate120_t();result=soil_tissue119_result_t();status=JT120_STATE
  if(.not.bound_state(state,parameters))return
  call view_state118(state%tissue,view,parent_status)
  if(parent_status/=0)return
  status=JT120_EXHAUSTED
  if(state%runtime_epoch==huge(0_int64).or.view%generation==huge(0_int64))return
  status=JT120_TIME
  if(any(.not.ieee_is_finite([request%time0,request%time1])))return
  if(.not.same64(request%time0,view%clock).or.request%time1<=request%time0)return
  status=JT120_BINDING;n=size(state%soil_water)
  if(.not.allocated(request%coupled%soil%material).or..not.allocated(request%coupled%soil%dz).or. &
   .not.allocated(request%coupled%soil%water0).or..not.allocated(request%coupled%soil%temperature0))return
  if(any([size(request%coupled%soil%material),size(request%coupled%soil%dz), &
   size(request%coupled%soil%water0),size(request%coupled%soil%temperature0)]/=n))return
  do i=1,n
   if(.not.same_material(request%coupled%soil%material(i),parameters%material(i)))return
   if(.not.same64(request%coupled%soil%dz(i),parameters%dz(i)))return
   if(.not.same64(request%coupled%soil%water0(i),state%soil_water(i)))return
   if(.not.same64(request%coupled%soil%temperature0(i),state%soil_temperature(i)))return
  enddo
  if(.not.same64(request%tissue%water%water0,state%canopy_water).or. &
   .not.same64(request%tissue%water%temperature0,state%canopy_temperature))return
  call encode_joint120(state,body,status)
  if(status/=0)return
  call trial_soil_tissue119(request,state%tissue,result)
  status=result%status
  if(status/=0.or..not.result%produced)return
  next=state
  ! Consume the partial118 proposal only in a private whole-state copy. The
  ! returned diagnostics contain no valid independently committable tissue.
  call commit_state118(next%tissue,result%tissue_candidate,parent_status)
  if(parent_status/=0)then
   result=soil_tissue119_result_t();status=JT120_TISSUE;return
  endif
  next%soil_water=request%coupled%soil%water1;next%soil_temperature=result%soil%temperature
  next%canopy_water=request%tissue%water%water1;next%canopy_temperature=result%tissue%temperature_C
  next%runtime_epoch=state%runtime_epoch+1_int64
  status=JT120_STATE
  if(.not.bound_state(next,parameters))then
   result=soil_tissue119_result_t();return
  endif
  candidate%next=next;candidate%parent=body;candidate%parent_epoch=state%runtime_epoch
  candidate%valid=.true.;status=0
 end subroutine
 subroutine commit_joint120(state,candidate,status)
  type(joint_state120_t),intent(inout)::state
  type(joint_candidate120_t),intent(inout)::candidate
  integer,intent(out)::status
  integer(int8),allocatable::body(:)
  status=JT120_STALE
  if(.not.candidate%valid)return
  if(state%runtime_epoch/=candidate%parent_epoch)return
  call encode_joint120(state,body,status)
  if(status/=0)return
  status=JT120_STALE
  if(size(body)/=size(candidate%parent))return
  if(any(body/=candidate%parent))return
  state=candidate%next;candidate%valid=.false.;status=0
 end subroutine
 subroutine discard_joint120(candidate)
  type(joint_candidate120_t),intent(inout)::candidate
  candidate=joint_candidate120_t()
 end subroutine
end module
