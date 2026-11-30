module hybrid_implicit_ria12_noheat_state
 use iso_fortran_env,only:int64
 use DoublePrec,only:dp
 use MOD_grid,only:numnod,numlay
 use MOD_swap_base,only:swmacro,swsolu,swsnow,swfrost,swhyst,swdra,swhea,swcalt
 use MOD_MvG,only:iHWCKmodel,swsophy
 use variables,only:swkimpl,swkmean,swbotb
 use SHPvariables,only:nLayer,SWRCpars,UHCCpars,HeatOn
 use KVapor,only:VaporCond
 use,intrinsic::ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 public::ria12_capture_inputs,ria12_checkpoint
 integer,allocatable,save::expected(:)
 integer(int64),allocatable,save::parameter_bits(:)
contains
 subroutine ria12_capture_inputs()
   real(dp),allocatable::parameters(:,:)
   integer,allocatable::current(:)
   integer(int64),allocatable::bits(:)
   integer::words
   if(numnod<1.or.numlay<1.or.numlay>size(iHWCKmodel).or.swmacro/=0.or.swsolu<0.or.swsolu>1.or. &
      swsnow/=0.or.swfrost/=0.or.swhyst/=0.or.swdra<0.or.swdra>1.or.swhea/=0.or. &
      swsophy/=0.or.swkimpl/=1.or.swkmean<1.or.swkmean>6.or.(swbotb/=5.and.swbotb/=6.and.swbotb/=8).or.HeatOn.or.VaporCond) &
      error stop 'Foreign implicit RIA12 native domain'
   if(nLayer/=numlay.or.any(iHWCKmodel(1:numlay)/=12))error stop 'Foreign implicit RIA12 models'
   if(.not.allocated(SWRCpars).or..not.allocated(UHCCpars))error stop 'Missing implicit RIA12 parameters'
   if(size(SWRCpars,1)/=numlay.or.size(SWRCpars,2)/=5.or.size(UHCCpars,1)/=numlay.or.size(UHCCpars,2)/=6) &
      error stop 'Foreign implicit RIA12 parameter shape'
   if(mod(storage_size(0.0_dp),64)/=0)error stop 'Unsupported actual RIA12 DP representation'
   allocate(parameters(11,numlay),current(12+numlay))
   parameters(1:5,:)=transpose(SWRCpars);parameters(6:11,:)=transpose(UHCCpars)
   if(.not.all(ieee_is_finite(parameters)))error stop 'Nonfinite implicit RIA12 input'
   current(1:12)=[1,numnod,numlay,swsolu,swbotb,swdra,swhea,swcalt,swsnow,storage_size(0.0_dp)/8,swkimpl,swkmean]
   current(13:)=iHWCKmodel(1:numlay)
   words=size(parameters)*storage_size(0.0_dp)/64
   allocate(bits(words));bits=transfer(parameters,bits,words)
   if(allocated(expected))then
     if(size(expected)/=size(current).or.size(parameter_bits)/=words)error stop 'Changed implicit RIA12 immutable shape'
     if(any(expected/=current).or.any(parameter_bits/=bits))error stop 'Changed implicit RIA12 immutable input'
   else
     call move_alloc(current,expected);call move_alloc(bits,parameter_bits)
   end if
 end subroutine
 subroutine ria12_checkpoint(unit,restoring)
   integer,intent(in)::unit
   logical,intent(in)::restoring
   integer,allocatable::header(:),witness(:)
   integer(int64),allocatable::parameters(:),paired(:)
   integer::ios
   if(.not.allocated(expected))error stop 'Missing pre-read implicit RIA12 immutable capture'
   ! Recheck the original input cache after the parent's physical-state read.
   call ria12_capture_inputs()
   if(restoring)then
     allocate(header(size(expected)),witness(size(expected)),parameters(size(parameter_bits)),paired(size(parameter_bits)))
     read(unit,iostat=ios)parameters,paired,header,witness
     if(ios/=0)error stop 'Incomplete implicit RIA12 native witness'
     if(any(header/=expected).or.any(witness/=expected))error stop 'Foreign implicit RIA12 native flags'
     if(any(parameters/=parameter_bits).or.any(paired/=parameter_bits))error stop 'Foreign implicit RIA12 native parameters'
   else
     write(unit)parameter_bits,parameter_bits,expected,expected
   end if
 end subroutine
end module
