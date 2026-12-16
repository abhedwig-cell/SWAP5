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
 ! Immutable byte remainders for the exact declared polynomial; no bit-loop optimizer dependency.
 integer(int64),parameter::CRC_TABLE(0:255)=[ &
  int(z'0000000000000000',int64),int(z'42F0E1EBA9EA3693',int64),int(z'85E1C3D753D46D26',int64),int(z'C711223CFA3E5BB5',int64), &
  int(z'493366450E42ECDF',int64),int(z'0BC387AEA7A8DA4C',int64),int(z'CCD2A5925D9681F9',int64),int(z'8E224479F47CB76A',int64), &
  int(z'9266CC8A1C85D9BE',int64),int(z'D0962D61B56FEF2D',int64),int(z'17870F5D4F51B498',int64),int(z'5577EEB6E6BB820B',int64), &
  int(z'DB55AACF12C73561',int64),int(z'99A54B24BB2D03F2',int64),int(z'5EB4691841135847',int64),int(z'1C4488F3E8F96ED4',int64), &
  int(z'663D78FF90E185EF',int64),int(z'24CD9914390BB37C',int64),int(z'E3DCBB28C335E8C9',int64),int(z'A12C5AC36ADFDE5A',int64), &
  int(z'2F0E1EBA9EA36930',int64),int(z'6DFEFF5137495FA3',int64),int(z'AAEFDD6DCD770416',int64),int(z'E81F3C86649D3285',int64), &
  int(z'F45BB4758C645C51',int64),int(z'B6AB559E258E6AC2',int64),int(z'71BA77A2DFB03177',int64),int(z'334A9649765A07E4',int64), &
  int(z'BD68D2308226B08E',int64),int(z'FF9833DB2BCC861D',int64),int(z'388911E7D1F2DDA8',int64),int(z'7A79F00C7818EB3B',int64), &
  int(z'CC7AF1FF21C30BDE',int64),int(z'8E8A101488293D4D',int64),int(z'499B3228721766F8',int64),int(z'0B6BD3C3DBFD506B',int64), &
  int(z'854997BA2F81E701',int64),int(z'C7B97651866BD192',int64),int(z'00A8546D7C558A27',int64),int(z'4258B586D5BFBCB4',int64), &
  int(z'5E1C3D753D46D260',int64),int(z'1CECDC9E94ACE4F3',int64),int(z'DBFDFEA26E92BF46',int64),int(z'990D1F49C77889D5',int64), &
  int(z'172F5B3033043EBF',int64),int(z'55DFBADB9AEE082C',int64),int(z'92CE98E760D05399',int64),int(z'D03E790CC93A650A',int64), &
  int(z'AA478900B1228E31',int64),int(z'E8B768EB18C8B8A2',int64),int(z'2FA64AD7E2F6E317',int64),int(z'6D56AB3C4B1CD584',int64), &
  int(z'E374EF45BF6062EE',int64),int(z'A1840EAE168A547D',int64),int(z'66952C92ECB40FC8',int64),int(z'2465CD79455E395B',int64), &
  int(z'3821458AADA7578F',int64),int(z'7AD1A461044D611C',int64),int(z'BDC0865DFE733AA9',int64),int(z'FF3067B657990C3A',int64), &
  int(z'711223CFA3E5BB50',int64),int(z'33E2C2240A0F8DC3',int64),int(z'F4F3E018F031D676',int64),int(z'B60301F359DBE0E5',int64), &
  int(z'DA050215EA6C212F',int64),int(z'98F5E3FE438617BC',int64),int(z'5FE4C1C2B9B84C09',int64),int(z'1D14202910527A9A',int64), &
  int(z'93366450E42ECDF0',int64),int(z'D1C685BB4DC4FB63',int64),int(z'16D7A787B7FAA0D6',int64),int(z'5427466C1E109645',int64), &
  int(z'4863CE9FF6E9F891',int64),int(z'0A932F745F03CE02',int64),int(z'CD820D48A53D95B7',int64),int(z'8F72ECA30CD7A324',int64), &
  int(z'0150A8DAF8AB144E',int64),int(z'43A04931514122DD',int64),int(z'84B16B0DAB7F7968',int64),int(z'C6418AE602954FFB',int64), &
  int(z'BC387AEA7A8DA4C0',int64),int(z'FEC89B01D3679253',int64),int(z'39D9B93D2959C9E6',int64),int(z'7B2958D680B3FF75',int64), &
  int(z'F50B1CAF74CF481F',int64),int(z'B7FBFD44DD257E8C',int64),int(z'70EADF78271B2539',int64),int(z'321A3E938EF113AA',int64), &
  int(z'2E5EB66066087D7E',int64),int(z'6CAE578BCFE24BED',int64),int(z'ABBF75B735DC1058',int64),int(z'E94F945C9C3626CB',int64), &
  int(z'676DD025684A91A1',int64),int(z'259D31CEC1A0A732',int64),int(z'E28C13F23B9EFC87',int64),int(z'A07CF2199274CA14',int64), &
  int(z'167FF3EACBAF2AF1',int64),int(z'548F120162451C62',int64),int(z'939E303D987B47D7',int64),int(z'D16ED1D631917144',int64), &
  int(z'5F4C95AFC5EDC62E',int64),int(z'1DBC74446C07F0BD',int64),int(z'DAAD56789639AB08',int64),int(z'985DB7933FD39D9B',int64), &
  int(z'84193F60D72AF34F',int64),int(z'C6E9DE8B7EC0C5DC',int64),int(z'01F8FCB784FE9E69',int64),int(z'43081D5C2D14A8FA',int64), &
  int(z'CD2A5925D9681F90',int64),int(z'8FDAB8CE70822903',int64),int(z'48CB9AF28ABC72B6',int64),int(z'0A3B7B1923564425',int64), &
  int(z'70428B155B4EAF1E',int64),int(z'32B26AFEF2A4998D',int64),int(z'F5A348C2089AC238',int64),int(z'B753A929A170F4AB',int64), &
  int(z'3971ED50550C43C1',int64),int(z'7B810CBBFCE67552',int64),int(z'BC902E8706D82EE7',int64),int(z'FE60CF6CAF321874',int64), &
  int(z'E224479F47CB76A0',int64),int(z'A0D4A674EE214033',int64),int(z'67C58448141F1B86',int64),int(z'253565A3BDF52D15',int64), &
  int(z'AB1721DA49899A7F',int64),int(z'E9E7C031E063ACEC',int64),int(z'2EF6E20D1A5DF759',int64),int(z'6C0603E6B3B7C1CA',int64), &
  int(z'F6FAE5C07D3274CD',int64),int(z'B40A042BD4D8425E',int64),int(z'731B26172EE619EB',int64),int(z'31EBC7FC870C2F78',int64), &
  int(z'BFC9838573709812',int64),int(z'FD39626EDA9AAE81',int64),int(z'3A28405220A4F534',int64),int(z'78D8A1B9894EC3A7',int64), &
  int(z'649C294A61B7AD73',int64),int(z'266CC8A1C85D9BE0',int64),int(z'E17DEA9D3263C055',int64),int(z'A38D0B769B89F6C6',int64), &
  int(z'2DAF4F0F6FF541AC',int64),int(z'6F5FAEE4C61F773F',int64),int(z'A84E8CD83C212C8A',int64),int(z'EABE6D3395CB1A19',int64), &
  int(z'90C79D3FEDD3F122',int64),int(z'D2377CD44439C7B1',int64),int(z'15265EE8BE079C04',int64),int(z'57D6BF0317EDAA97',int64), &
  int(z'D9F4FB7AE3911DFD',int64),int(z'9B041A914A7B2B6E',int64),int(z'5C1538ADB04570DB',int64),int(z'1EE5D94619AF4648',int64), &
  int(z'02A151B5F156289C',int64),int(z'4051B05E58BC1E0F',int64),int(z'87409262A28245BA',int64),int(z'C5B073890B687329',int64), &
  int(z'4B9237F0FF14C443',int64),int(z'0962D61B56FEF2D0',int64),int(z'CE73F427ACC0A965',int64),int(z'8C8315CC052A9FF6',int64), &
  int(z'3A80143F5CF17F13',int64),int(z'7870F5D4F51B4980',int64),int(z'BF61D7E80F251235',int64),int(z'FD913603A6CF24A6',int64), &
  int(z'73B3727A52B393CC',int64),int(z'31439391FB59A55F',int64),int(z'F652B1AD0167FEEA',int64),int(z'B4A25046A88DC879',int64), &
  int(z'A8E6D8B54074A6AD',int64),int(z'EA16395EE99E903E',int64),int(z'2D071B6213A0CB8B',int64),int(z'6FF7FA89BA4AFD18',int64), &
  int(z'E1D5BEF04E364A72',int64),int(z'A3255F1BE7DC7CE1',int64),int(z'64347D271DE22754',int64),int(z'26C49CCCB40811C7',int64), &
  int(z'5CBD6CC0CC10FAFC',int64),int(z'1E4D8D2B65FACC6F',int64),int(z'D95CAF179FC497DA',int64),int(z'9BAC4EFC362EA149',int64), &
  int(z'158E0A85C2521623',int64),int(z'577EEB6E6BB820B0',int64),int(z'906FC95291867B05',int64),int(z'D29F28B9386C4D96',int64), &
  int(z'CEDBA04AD0952342',int64),int(z'8C2B41A1797F15D1',int64),int(z'4B3A639D83414E64',int64),int(z'09CA82762AAB78F7',int64), &
  int(z'87E8C60FDED7CF9D',int64),int(z'C51827E4773DF90E',int64),int(z'020905D88D03A2BB',int64),int(z'40F9E43324E99428',int64), &
  int(z'2CFFE7D5975E55E2',int64),int(z'6E0F063E3EB46371',int64),int(z'A91E2402C48A38C4',int64),int(z'EBEEC5E96D600E57',int64), &
  int(z'65CC8190991CB93D',int64),int(z'273C607B30F68FAE',int64),int(z'E02D4247CAC8D41B',int64),int(z'A2DDA3AC6322E288',int64), &
  int(z'BE992B5F8BDB8C5C',int64),int(z'FC69CAB42231BACF',int64),int(z'3B78E888D80FE17A',int64),int(z'7988096371E5D7E9',int64), &
  int(z'F7AA4D1A85996083',int64),int(z'B55AACF12C735610',int64),int(z'724B8ECDD64D0DA5',int64),int(z'30BB6F267FA73B36',int64), &
  int(z'4AC29F2A07BFD00D',int64),int(z'08327EC1AE55E69E',int64),int(z'CF235CFD546BBD2B',int64),int(z'8DD3BD16FD818BB8',int64), &
  int(z'03F1F96F09FD3CD2',int64),int(z'41011884A0170A41',int64),int(z'86103AB85A2951F4',int64),int(z'C4E0DB53F3C36767',int64), &
  int(z'D8A453A01B3A09B3',int64),int(z'9A54B24BB2D03F20',int64),int(z'5D45907748EE6495',int64),int(z'1FB5719CE1045206',int64), &
  int(z'919735E51578E56C',int64),int(z'D367D40EBC92D3FF',int64),int(z'1476F63246AC884A',int64),int(z'568617D9EF46BED9',int64), &
  int(z'E085162AB69D5E3C',int64),int(z'A275F7C11F7768AF',int64),int(z'6564D5FDE549331A',int64),int(z'279434164CA30589',int64), &
  int(z'A9B6706FB8DFB2E3',int64),int(z'EB46918411358470',int64),int(z'2C57B3B8EB0BDFC5',int64),int(z'6EA7525342E1E956',int64), &
  int(z'72E3DAA0AA188782',int64),int(z'30133B4B03F2B111',int64),int(z'F7021977F9CCEAA4',int64),int(z'B5F2F89C5026DC37',int64), &
  int(z'3BD0BCE5A45A6B5D',int64),int(z'79205D0E0DB05DCE',int64),int(z'BE317F32F78E067B',int64),int(z'FCC19ED95E6430E8',int64), &
  int(z'86B86ED5267CDBD3',int64),int(z'C4488F3E8F96ED40',int64),int(z'0359AD0275A8B6F5',int64),int(z'41A94CE9DC428066',int64), &
  int(z'CF8B0890283E370C',int64),int(z'8D7BE97B81D4019F',int64),int(z'4A6ACB477BEA5A2A',int64),int(z'089A2AACD2006CB9',int64), &
  int(z'14DEA25F3AF9026D',int64),int(z'562E43B4931334FE',int64),int(z'913F6188692D6F4B',int64),int(z'D3CF8063C0C759D8',int64), &
  int(z'5DEDC41A34BBEEB2',int64),int(z'1F1D25F19D51D821',int64),int(z'D80C07CD676F8394',int64),int(z'9AFCE626CE85B507',int64) ]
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
  integer::i,slot
  crc=0_int64
  do i=1,size(bytes)
   slot=int(iand(ieor(shiftr(crc,56),int(bytes(i),int64)),255_int64))
   crc=ieor(ishft(crc,8),CRC_TABLE(slot))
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
