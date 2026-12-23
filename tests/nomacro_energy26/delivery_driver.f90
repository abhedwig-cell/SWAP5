! Actual original scalar crop/integral/reset delivery, not a B1/model period.
program delivery26
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use MOD_swap_base,only:swmacro,swtill,swsolu,swhea
 use plant_interface,only:sw_inter,sicact,siccap,siccaploss,siccaplai,lai,crsflx_in,crsflx_out,fl_cropisreset,fl_cropharvest
 use variables,only:t1900,dt
 use MOD_cropdevelopment,only:interception,reset_crop
 use MOD_integral,only:integral,iintc,caintc,isintc
 use mod_canopy_state24
 use mod_event_delivery26,only:native_export26
 implicit none
 character(40)::mode
 character(len=:),allocatable::before
 type(canopy_export26_trial)::peek
 real(real64)::s0,nan
 integer::status,unit,k
 logical::has_pending
 call get_command_argument(1,mode);nan=ieee_value(0d0,ieee_quiet_nan)
 swmacro=0;swtill=0;swsolu=0;swhea=0;t1900=2d0;dt=.025d0
 sw_inter=3;siccaplai=.0035d0;lai=2d0;siccap=siccaplai*lai;sicact=.005d0
 siccaploss=0d0;crsflx_in=0d0;crsflx_out=0d0;iintc=0d0;caintc=0d0;isintc=sicact
 fl_cropisreset=.false.;fl_cropharvest=index(trim(mode),'harvest')>0.or.trim(mode)=='pending-native'
 s0=sicact
 if(trim(mode)=='guards')then
  call configure_state24([0d0,80d0],18d0,status);call ok(status)
 else
  call configure_export_model26([0d0,80d0],18d0,EXPORT26_LIQUID,status);call ok(status)
 endif
 call observe_inventory24(1d0,dt,s0,s0,0d0,0d0,0d0,siccap,status);call ok(status)
 call commit_inventory24(1d0,dt,18d0,status);call ok(status)
 if(trim(mode)=='guards')then
  do k=1,6
   before=owner_bytes()
   select case(k)
   case(1);call configure_export_model26([0d0,5d0],4d0,EXPORT26_LIQUID,status)
   case(2);call configure_export_model26([nan,80d0],18d0,EXPORT26_LIQUID,status)
   case(3);call configure_export_model26([0d0,80d0],nan,EXPORT26_LIQUID,status)
   case(4);call configure_export_model26([0d0,80d0],18d0,0,status)
   case(5);call configure_export_model26([5d0,4d0],18d0,EXPORT26_LIQUID,status)
   case(6);call configure_export_model26([0d0,80d0],-1d0,EXPORT26_LIQUID,status)
   end select
   if(status/=E26_EXPORT.or.owner_bytes()/=before)error stop 'atomic configuration refusal changed owner'
  enddo
  call configure_export_model26([0d0,80d0],18d0,EXPORT26_LIQUID,status);call ok(status)
  before=owner_bytes();call bind_native_export26(.004d0,status)
  if(status/=E26_EXPORT.or.owner_bytes()/=before)error stop 'native binding overwrote known stock'
  call validate_export_stock26(.004d0,status)
  if(status/=E26_EXPORT.or.owner_bytes()/=before)error stop 'invalid writer stock changed owner'
  write(*,'(a)')'ATOMIC_NATIVE_CONFIGURATION_GUARDS26 8'
 endif
 if(trim(mode)=='native')then
  open(newunit=unit,file='RESTORE_TEMPERATURE.bin',status='new',access='stream',form='unformatted')
  call checkpoint_state24(unit,.false.,status);close(unit);call ok(status)
  open(newunit=unit,file='RESTORE_TEMPERATURE.bin',status='old',access='stream',form='unformatted')
  call checkpoint_state24(unit,.true.,status);close(unit);call ok(status)
  call native_export26(sicact,.true.)
 endif
 call snapshot('BEFORE_OWNER.bin')
 if(trim(mode)=='unowned-reset')then
  call reset_crop();error stop 'unowned positive reset must refuse before original reset'
 endif
 if(trim(mode)/='harvest'.and.trim(mode)/='pending-native')then
  if(trim(mode)/='zero')lai=1d0
  call interception(2)
 endif
 if(fl_cropharvest)call interception(3)
 write(*,'(a,4(es26.17e3,1x))')'ACTUAL_ORIGINAL_BEFORE_ACCOUNT26 ',s0,sicact,siccaploss,siccap
 call integral(4)
 call peek_export26(peek,has_pending,status);call ok(status)
 if(trim(mode)=='pending-native')then
  if(.not.has_pending)error stop 'harvest failed to stage'
  call native_export26(sicact,.false.);error stop 'pending native write must refuse'
 endif
 if(fl_cropharvest)then
  if(.not.has_pending)error stop 'missing deferred actual harvest event'
  call reset_crop()
 else
  if(has_pending)error stop 'immediate event incorrectly remained pending'
 endif
 call validate_export_stock26(sicact,status);call ok(status)
 call native_export26(sicact,.false.)
 open(newunit=unit,file='FINAL_TEMPERATURE.bin',status='new',access='stream',form='unformatted')
 call checkpoint_state24(unit,.false.,status);close(unit);call ok(status)
 call snapshot('FINAL_OWNER.bin')
 write(*,'(a,5(es26.17e3,1x))')'ACTUAL_ORIGINAL_AFTER_EVENT26 ',sicact,siccaploss,iintc,caintc,isintc
 write(*,'(a,a)')'ACTUAL_ORIGINAL_DELIVERY26_PASS ',trim(mode)
contains
 subroutine ok(st)
  integer,intent(in)::st
  if(st/=0)then
   write(*,*)'UNEXPECTED_STATUS ',st;error stop 'expected accepted operator delivery'
  endif
 end subroutine
 function owner_bytes()result(bytes)
  character(len=:),allocatable::bytes
  integer::u,n
  open(newunit=u,status='scratch',access='stream',form='unformatted')
  call snapshot_export26(u);inquire(unit=u,size=n);allocate(character(len=n)::bytes);read(u,pos=1)bytes;close(u)
 end function
 subroutine snapshot(name)
  character(*),intent(in)::name
  integer::u
  open(newunit=u,file=name,status='new',access='stream',form='unformatted')
  call snapshot_export26(u);close(u)
 end subroutine
end program
