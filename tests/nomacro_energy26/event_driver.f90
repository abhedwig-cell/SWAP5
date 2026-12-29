! Source-event observation only: admitted state API seeds a controlled warm
! stock. No B1 step, original project period or new heat phase is executed.
program event26_original
 use iso_fortran_env,only:real64
 use MOD_swap_base,only:swmacro,swtill,swsolu,swhea
 use plant_interface,only:sw_inter,sicact,siccap,siccaploss,siccaplai,lai,crsflx_in,crsflx_out,fl_cropisreset
 use MOD_cropdevelopment,only:interception,reset_crop
 use MOD_integral,only:integral,iintc,caintc,isintc
 use mod_canopy_state24,only:configure_state24,observe_inventory24,commit_inventory24,checkpoint_state24,E24_STATE
 implicit none
 integer::status
 real(real64)::s0,s1,loss,harvest0,harvest_loss,harvest_after_accounting
 swmacro=0;swtill=0;swsolu=0;swhea=0
 sw_inter=3;siccaplai=0.0035d0;lai=2d0;siccap=siccaplai*lai
 sicact=0.005d0;siccaploss=0d0;crsflx_in=0d0;crsflx_out=0d0
 iintc=0d0;caintc=0d0;isintc=sicact;fl_cropisreset=.false.
 s0=sicact
 call configure_state24([0d0,80d0],18d0,status)
 if(status/=0)error stop 'controlled state configuration refused'
 call observe_inventory24(1d0,0.025d0,s0,s0,0d0,0d0,0d0,siccap,status)
 if(status/=0)error stop 'controlled accepted stock seed refused'
 call commit_inventory24(1d0,0.025d0,18d0,status)
 if(status/=0)error stop 'controlled accepted heat seed refused'
 call heat_file('SEEDED_HEAT.bin')
 lai=1d0
 call interception(2)
 s1=sicact;loss=siccaploss
 write(*,'(a,8(es26.17e3,1x))')'CAPACITY26 ',s0,s1,loss,siccap,iintc,caintc,isintc,18d0
 call observe_inventory24(2d0,0.025d0,s1,s1,0d0,0d0,siccaploss,siccap,status)
 if(status/=E24_STATE)error stop 'old profile must refuse visible unowned capacity event'
 write(*,'(a,i0)')'EXPECTED_VISIBLE_CAPACITY_REFUSAL ',status
 call integral(4)
 write(*,'(a,6(es26.17e3,1x))')'CAPACITY_ACCOUNTED26 ',sicact,siccaploss,iintc,caintc,isintc,18d0
 call observe_inventory24(2d0,0.025d0,sicact,sicact,0d0,0d0,siccaploss,siccap,status)
 if(status/=E24_STATE)error stop 'old profile must refuse changed stock after loss counter reset'
 write(*,'(a,i0)')'EXPECTED_CLEARED_COUNTER_STOCK_REFUSAL ',status
 call heat_file('AFTER_CAPACITY_REFUSALS_HEAT.bin')
 harvest0=sicact
 call interception(3)
 harvest_loss=siccaploss
 write(*,'(a,5(es26.17e3,1x))')'HARVEST_REGISTERED26 ',harvest0,sicact,harvest_loss,siccap,isintc
 call integral(4)
 harvest_after_accounting=sicact
 write(*,'(a,5(es26.17e3,1x))')'HARVEST_ACCOUNTED26 ',sicact,siccaploss,iintc,caintc,isintc
 call reset_crop()
 write(*,'(a,7(es26.17e3,1x),l1)')'HARVEST_RESET26 ',harvest0,harvest_loss,harvest_after_accounting,sicact,siccap,siccaploss,18d0,fl_cropisreset
 call heat_file('AFTER_ORIGINAL_HARVEST_RESET_HEAT.bin')
 write(*,'(a)')'ORIGINAL_EVENT26_OBSERVATION_WITH_EXPECTED_UNQUALIFIED_HEAT_EVENT_PASS'
contains
 subroutine heat_file(name)
  character(*),intent(in)::name
  integer::unit,st
  open(newunit=unit,file=name,status='new',access='stream',form='unformatted')
  call checkpoint_state24(unit,.false.,st);close(unit)
  if(st/=0)error stop 'admitted heat checkpoint refused'
 end subroutine
end program
