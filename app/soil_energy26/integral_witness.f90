! New opt-in event delivery. Original crop, integral and B1 bodies stay literal.
module mod_event_delivery26
 use iso_c_binding,only:c_int
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use variables,only:t1900,dt
 use plant_interface,only:sicact,siccap,crsflx_in,crsflx_out,siccaploss,fl_cropharvest
 use MOD_integral,only:iintc,caintc,isintc
 use mod_canopy_state24
 implicit none
 private
 public::deliver_integral26,deliver_reset26,native_export26,deliver_crop26
 logical,save::configuration_ready26=.false.
 integer,save::inventory_trace26=0,event_trace26=0
 interface
  subroutine real_integral26(task)bind(C,name='__real___mod_integral_MOD_integral')
   import c_int
   integer(c_int),intent(in)::task
  end subroutine
  subroutine real_reset26()bind(C,name='__real___mod_cropdevelopment_MOD_reset_crop')
  end subroutine
  subroutine real_crop26(task)bind(C,name='__real___mod_cropdevelopment_MOD_cropdevelopment')
   import c_int
   integer(c_int),intent(in)::task
  end subroutine
 end interface
contains
 subroutine deliver_crop26(task)
  use plant_interface,only:dvs,lai,icrop,fl_cropemergence
  integer(c_int),intent(in)::task
  call real_crop26(task)
  if(.not.selected26())return
  call event_unit26()
  write(event_trace26,'(a,2(1x,i0),6(1x,es26.17e3),2(1x,l1))')'CROP26',task,icrop,t1900,dvs,lai,sicact,siccap,siccaploss,fl_cropemergence,fl_cropharvest
  flush(event_trace26)
 end subroutine
 logical function selected26()result(active)
  character(8)::selection
  call get_environment_variable('SWAP5_ENERGY26',selection)
  active=trim(selection)=='1'
 end function

 subroutine ensure_configuration26()
  character(1024)::path
  character(128)::header,policy,extra
  integer::unit,ios,mode,status
  real(real64)::donors(6),reservoirs(2),range(2),initial
  if(configuration_ready26)return
  call get_environment_variable('SWAP5_ENERGY08_CONFIG',path)
  open(newunit=unit,file=trim(path),status='old',action='read',iostat=ios)
  if(ios/=0)error stop 'Missing explicit Energy26 liquid-export forcing'
  read(unit,'(a)',iostat=ios)header
  if(ios/=0.or.trim(header)/='ENERGY26_FINITE_RUTTER_LIQUID_EXPORT_SIMPLE_CROP_V1')error stop 'Invalid Energy26 model header'
  read(unit,*,iostat=ios)mode
  if(ios/=0.or.mode/=0)error stop 'Invalid Energy26 forcing mode'
  read(unit,*,iostat=ios)donors
  if(ios/=0)error stop 'Invalid Energy26 explicit heat donors'
  read(unit,*,iostat=ios)reservoirs
  if(ios/=0)error stop 'Invalid Energy26 explicit thermal reservoirs'
  read(unit,*,iostat=ios)range
  if(ios/=0)error stop 'Invalid Energy26 caloric bounds'
  read(unit,*,iostat=ios)initial
  if(ios/=0)error stop 'Missing Energy26 initial water temperature'
  read(unit,'(a)',iostat=ios)policy
  if(ios/=0.or.trim(policy)/='LIQUID_EXPORT')error stop 'Energy26 requires explicit standing-canopy liquid export'
  read(unit,'(a)',iostat=ios)extra;close(unit)
  if(ios>=0)error stop 'Unexpected Energy26 forcing rows'
  if(any(.not.ieee_is_finite(donors)).or.any(.not.ieee_is_finite(reservoirs)))error stop 'Nonfinite Energy26 heat forcing'
  call configure_export_model26(range,initial,EXPORT26_LIQUID,status)
  if(status/=0)error stop 'Invalid Energy26 initial or restored heat configuration'
  configuration_ready26=.true.
 end subroutine

 subroutine event_unit26()
  if(event_trace26==0)open(newunit=event_trace26,file='energy26-export.txt',status='new',action='write')
 end subroutine

 subroutine write_export26(trial,actual_stock)
  type(canopy_export26_trial),intent(in)::trial
  real(real64),intent(in)::actual_stock
  real(real128)::residual
  call event_unit26()
  residual=real(4.18d0,real128)*(real(actual_stock,real128)*real(trial%temperature,real128)- &
   real(trial%stock0,real128)*real(trial%temperature,real128))+real(trial%heat,real128)
  write(event_trace26,'(a,1x,i0,1x,i0,1x,8(es26.17e3,1x))')'EXPORT26',trial%kind,trial%policy, &
   trial%time,trial%stock0,trial%stock_seen,actual_stock,trial%loss,trial%temperature,trial%heat,real(residual,real64)
  flush(event_trace26)
 end subroutine

 subroutine native_export26(stock,reading)
  real(real64),intent(in)::stock
  logical,intent(in)::reading
  integer::status
  if(.not.selected26())error stop 'Energy26 checkpoint requires explicit model selection'
  call ensure_configuration26()
  if(reading)then
   call bind_native_export26(stock,status)
  else
   call validate_export_stock26(stock,status)
  endif
  if(status/=0)error stop 'Energy26 native water and accepted heat ownership disagree'
  call event_unit26()
  write(event_trace26,'(a,1x,l1,2(1x,es26.17e3))')'NATIVE26',reading,t1900,stock
  flush(event_trace26)
 end subroutine

 subroutine deliver_integral26(task)
  integer(c_int),intent(in)::task
  real(real64)::before,loss,counters(3)
  integer::status,kind
  logical::has_pending
  type(canopy_export26_trial)::trial,existing
  if(.not.selected26().or.(task/=3.and.task/=4))then
   call real_integral26(task);return
  endif
  call ensure_configuration26()
  if(task==3)then
   ! Observe the actual pre-integral stock, including an early bound native
   ! observation. Never rebind an already-owned stock after an unlogged loss.
   call bind_export_stock26(sicact,siccap,status)
   if(status/=0)error stop 'Unowned Energy26 reservoir before original water integration'
   before=sicact
   call real_integral26(task)
   call observe_inventory24(t1900,dt,before,sicact,crsflx_in,crsflx_out,siccaploss,siccap,status)
   if(inventory_trace26==0)open(newunit=inventory_trace26,file='energy24-inventory.txt',status='new',action='write')
   write(inventory_trace26,'(a,8(1x,es26.17e3),1x,i0)')'INVENTORY24', &
    t1900,dt,before,sicact,crsflx_in,crsflx_out,siccaploss,siccap,status
   flush(inventory_trace26)
   if(status/=0)error stop 'Energy26 original inventory witness refused'
   return
  endif
  call peek_export26(existing,has_pending,status)
  if(status/=0.or.has_pending)error stop 'Overlapping Energy26 crop-water loss events'
  loss=siccaploss;before=sicact
  if(loss==0d0)then
   call validate_export_stock26(before,status)
   if(status/=0)error stop 'Unowned Energy26 stock change without loss accounting'
   call real_integral26(task);return
  endif
  kind=EXPORT26_CAPACITY
  if(fl_cropharvest)kind=EXPORT26_HARVEST
  call prepare_export26(t1900,kind,loss,before,trial,status)
  if(status/=0)error stop 'Energy26 crop-water export trial refused'
  counters=[iintc,caintc,isintc]
  call real_integral26(task)
  if(sicact/=before.or.siccaploss/=0d0)error stop 'Original Energy26 loss accounting changed its stock ownership'
  if(iintc/=counters(1)+loss.or.caintc/=counters(2)+loss.or.isintc/=counters(3)-loss)error stop 'Original Energy26 loss accounting differs'
  if(trial%delayed)then
   call stage_export26(trial,status)
   if(status/=0)error stop 'Energy26 delayed harvest staging refused'
   call event_unit26()
   write(event_trace26,'(a,5(1x,es26.17e3))')'STAGED26',t1900,trial%stock0,trial%stock_seen,trial%loss,trial%temperature
   flush(event_trace26)
  else
   call commit_export26(trial,sicact,status)
   if(status/=0)error stop 'Energy26 immediate capacity export refused'
   call write_export26(trial,sicact)
  endif
 end subroutine

 subroutine deliver_reset26()
  type(canopy_export26_trial)::trial,completed
  integer::status
  logical::has_pending
  if(.not.selected26())then
   call real_reset26();return
  endif
  call peek_export26(trial,has_pending,status)
  if(status/=0)error stop 'Invalid pending Energy26 harvest event'
  if(.not.has_pending)then
   if(sicact/=0d0)error stop 'Positive canopy-water reset has no Energy26 loss-event witness'
   call real_reset26();return
  endif
  if(sicact/=trial%stock_seen.or.t1900/=trial%time.or.siccaploss/=0d0)error stop 'Unowned change before Energy26 harvest reset'
  call real_reset26()
  call finish_export26(t1900,sicact,completed,status)
  if(status/=0)error stop 'Energy26 observed harvest reset did not close its event'
  call write_export26(completed,sicact)
 end subroutine
end module

subroutine energy26_integral(task)bind(C,name='__wrap___mod_integral_MOD_integral')
 use iso_c_binding,only:c_int
 use mod_event_delivery26,only:deliver_integral26
 implicit none
 integer(c_int),intent(in)::task
 call deliver_integral26(task)
end subroutine

subroutine energy26_crop(task)bind(C,name='__wrap___mod_cropdevelopment_MOD_cropdevelopment')
 use iso_c_binding,only:c_int
 use mod_event_delivery26,only:deliver_crop26
 implicit none
 integer(c_int),intent(in)::task
 call deliver_crop26(task)
end subroutine

subroutine energy26_reset_crop()bind(C,name='__wrap___mod_cropdevelopment_MOD_reset_crop')
 use mod_event_delivery26,only:deliver_reset26
 implicit none
 call deliver_reset26()
end subroutine
