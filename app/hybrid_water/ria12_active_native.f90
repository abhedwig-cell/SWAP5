! New active-flag domain only. Original inactive codecs/providers are unchanged.
module hybrid_ria12_active_native
 use iso_fortran_env,only:int64
 use DoublePrec,only:dp
 use MOD_grid,only:numnod,numlay
 use MOD_swap_base,only:swmacro,swsolu,swsnow,swfrost,swhyst,swdra,swhea,swcalt
 use MOD_MvG,only:iHWCKmodel,swsophy
 use variables,only:swkimpl,swkmean,swbotb
 ! The active source patch must track definedness at the actual original
 ! SingleKcomponents temperature refresh, without changing its equations.
 use SHPvariables,only:nLayer,SWRCpars,UHCCpars,HeatOn,ria12_cache_initialized
 use KVapor,only:VaporCond,Temp,KvapV
 use,intrinsic::ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 public::ria12_active_capture,ria12_active_checkpoint
 integer,allocatable,save::expected(:)
 integer(int64),allocatable,save::parameter_bits(:),fixed_cache_bits(:)
contains
 subroutine ria12_active_capture()
  real(dp),allocatable::parameters(:),cache(:)
  integer,allocatable::current(:)
  integer(int64),allocatable::bits(:),cache_bits(:)
  integer::words
  if(numnod<1.or.numlay<1.or.numlay>size(iHWCKmodel).or.swmacro/=0.or.swfrost/=0.or. &
     swhyst/=0.or.swsophy/=0.or.swsolu<0.or.swsolu>1.or.swsnow<0.or.swsnow>1.or. &
     swkimpl<0.or.swkimpl>1.or.swkmean<1.or.swkmean>6.or.swdra<0.or.swdra>1.or. &
     (swbotb/=5.and.swbotb/=6.and.swbotb/=8)) &
   error stop 'Foreign active RIA native process domain'
  if(.not.(HeatOn.or.VaporCond))error stop 'Inactive RIA flags require original inactive codec'
  if(swhea==0)then
   if(HeatOn.or.swsnow/=0.or.swcalt/=0)error stop 'Foreign active RIA NoHeat composition'
  else
   if(swhea/=1.or.swcalt/=2.or.swdra/=1.or.swbotb/=6)error stop 'Foreign active RIA numerical heat composition'
  end if
  if(nLayer/=numlay.or.any(iHWCKmodel(1:numlay)/=12))error stop 'Foreign active RIA models'
  if(.not.allocated(SWRCpars).or..not.allocated(UHCCpars))error stop 'Missing active RIA parameters'
  if(size(SWRCpars,1)/=numlay.or.size(SWRCpars,2)/=5.or. &
     size(UHCCpars,1)/=numlay.or.size(UHCCpars,2)/=6)error stop 'Foreign active RIA parameter shape'
  if(mod(storage_size(0.0_dp),64)/=0)error stop 'Unsupported actual active RIA DP representation'
  allocate(parameters(11*numlay+1),current(14+numlay))
  parameters(1:5*numlay)=reshape(transpose(SWRCpars),[5*numlay])
  parameters(5*numlay+1:11*numlay)=reshape(transpose(UHCCpars),[6*numlay])
  parameters(11*numlay+1)=Temp
  if(.not.all(ieee_is_finite(parameters)))error stop 'Nonfinite active RIA input'
  ! Version2 binds the signed physical-pressure context; legacy experimental
  ! active-vapor version1 remains a separate preserved diagnostic.
  current(1:14)=[2,numnod,numlay,swsolu,swbotb,swdra,swhea,swcalt,swsnow, &
                 storage_size(0.0_dp)/8,swkimpl,swkmean,merge(1,0,HeatOn),merge(1,0,VaporCond)]
  current(15:)=iHWCKmodel(1:numlay)
  words=size(parameters)*storage_size(0.0_dp)/64
  allocate(bits(words));bits=transfer(parameters,bits,words)
  ! With HeatOn false the original reader initializes one immutable vapor cache.
  ! With VaporCond false KvapV is not initialized and must never be inspected.
  if(VaporCond.and..not.HeatOn)then
   allocate(cache(4));cache=[KvapV%WaterDensity,KvapV%T,KvapV%SaturatedVaporDensity,KvapV%Diffusivity]
  else
   allocate(cache(0))
  end if
  if(.not.all(ieee_is_finite(cache)))error stop 'Nonfinite original fixed RIA cache'
  allocate(cache_bits(size(cache)*storage_size(0.0_dp)/64))
  cache_bits=transfer(cache,cache_bits,size(cache_bits))
  if(allocated(expected))then
   if(size(expected)/=size(current).or.size(parameter_bits)/=words.or. &
      size(fixed_cache_bits)/=size(cache_bits))error stop 'Changed active RIA immutable shape'
   if(any(expected/=current).or.any(parameter_bits/=bits).or.any(fixed_cache_bits/=cache_bits)) &
    error stop 'Changed active RIA immutable input or fixed temperature cache'
  else
   call move_alloc(current,expected);call move_alloc(bits,parameter_bits)
   call move_alloc(cache_bits,fixed_cache_bits)
  end if
 end subroutine
 subroutine ria12_active_checkpoint(unit,restoring)
  integer,intent(in)::unit
  logical,intent(in)::restoring
  integer,allocatable::header(:),witness(:)
  integer(int64),allocatable::parameters(:),paired(:),fixed(:),fixed_pair(:)
  integer(int64),allocatable::cache_bits(:),cache_pair(:)
  real(dp),allocatable::cache(:)
  integer::ios,ncache,cache_present,cache_present_pair
  if(.not.allocated(expected))error stop 'Missing pre-read active RIA input capture'
  call ria12_active_capture()
  if(restoring)then
   allocate(header(size(expected)),witness(size(expected)),parameters(size(parameter_bits)), &
            paired(size(parameter_bits)),fixed(size(fixed_cache_bits)),fixed_pair(size(fixed_cache_bits)))
   read(unit,iostat=ios)parameters,paired,header,witness,fixed,fixed_pair,cache_present,cache_present_pair
   if(ios/=0)error stop 'Incomplete active RIA native witness'
   if(any(header/=expected).or.any(witness/=expected))error stop 'Foreign active RIA native flags'
   if(any(parameters/=parameter_bits).or.any(paired/=parameter_bits))error stop 'Foreign active RIA native inputs'
   if(any(fixed/=fixed_cache_bits).or.any(fixed_pair/=fixed_cache_bits))error stop 'Foreign active RIA fixed cache'
   if(cache_present/=cache_present_pair.or.cache_present<0.or.cache_present>1) &
    error stop 'Foreign active RIA dynamic cache definedness'
   if(.not.(VaporCond.and.HeatOn).and.cache_present/=0)error stop 'Foreign inactive RIA dynamic cache'
   ncache=4*cache_present
   allocate(cache(ncache),cache_bits(ncache*storage_size(0.0_dp)/64),cache_pair(ncache*storage_size(0.0_dp)/64))
   read(unit,iostat=ios)cache_bits,cache_pair
   if(ios/=0)error stop 'Incomplete active RIA dynamic cache'
   if(any(cache_bits/=cache_pair))error stop 'Foreign active RIA paired dynamic cache'
   cache=transfer(cache_bits,cache,ncache)
   if(.not.all(ieee_is_finite(cache)))error stop 'Nonfinite active RIA dynamic temperature cache'
   if(ncache>0)then
    if(cache(1)<=0.0_dp.or.cache(2)<=0.0_dp.or.cache(3)<0.0_dp.or.cache(4)<=0.0_dp) &
     error stop 'Foreign active RIA dynamic cache physical domain'
    ! Commit only mutable original cache, after every immutable/paired check.
    KvapV%WaterDensity=cache(1);KvapV%T=cache(2)
    KvapV%SaturatedVaporDensity=cache(3);KvapV%Diffusivity=cache(4)
   end if
   if(VaporCond.and.HeatOn)ria12_cache_initialized=cache_present==1
  else
   cache_present=0
   if(VaporCond.and.HeatOn.and.ria12_cache_initialized)cache_present=1
   ncache=4*cache_present
   allocate(cache(ncache),cache_bits(ncache*storage_size(0.0_dp)/64))
   if(ncache>0)cache=[KvapV%WaterDensity,KvapV%T,KvapV%SaturatedVaporDensity,KvapV%Diffusivity]
   if(.not.all(ieee_is_finite(cache)))error stop 'Nonfinite active RIA checkpoint cache'
   cache_bits=transfer(cache,cache_bits,size(cache_bits))
   write(unit)parameter_bits,parameter_bits,expected,expected,fixed_cache_bits,fixed_cache_bits,cache_present,cache_present
   write(unit)cache_bits,cache_bits
  end if
 end subroutine
end module
