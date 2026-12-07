! Real original thermal object and real changed adapter. Labelled small-step
! controls, not historical project periods or invented field measurements.
program thermal_rollback
 use iso_c_binding,only:c_int
 use iso_fortran_env,only:real64
 use mod_energy14_original_temperature,only:energy14_try_temperature,E14_OK,E14_DOMAIN
 use mod_soiltemperature,only:tsoil,heacon,heacap,tetop,tebot,swtopbhea,swbotbhea, &
  ipos_qtop,ipos_tetop,ipos_tebot,tgtoptab,ntgtoptab,temtoptab,ntemtoptab,tembottab,ntembottab, &
  fquartz,fclay,forg,fkk_QCO_dry,fk_QCO_dry,fkk_QCO_wet,fk_QCO_wet
 use mod_grid,only:numnod,numlay,layer,dz,disnod,z
 use mod_swap_base,only:swcalt,swmacro
 use mod_snow,only:ssnow
 use mod_frost,only:rfcp
 use mod_texture_orgmat,only:orgmat,pclay,psand,psilt
 use variables,only:theta,thetm1,thetas,thetsl,t1900,dt,q,qrot,qimmob
 use atmosphere_interface,only:tav
 use mod_drain,only:qdra,nrlevs
 use mod_irrigation,only:qssdi
 implicit none
 integer(c_int)::status,task
 integer::i,j,top,bottom,u,frame_before,frame_after
 character(len=64)::mode,label,arg
 character(len=:),allocatable::before,inputs,control,rejected
 real(real64)::save_tsoil(size(tsoil)),save_heacon(size(heacon)),save_heacap(size(heacap))
 real(real64)::save_tetop,save_tebot
 integer::save_qtop,save_tetop_pos,save_tebot_pos
 interface
  subroutine parent(t)bind(C,name='energy14_parent_entry')
   import c_int
   integer(c_int),intent(in)::t
  end subroutine
  subroutine original(t)bind(C,name='__real___mod_soiltemperature_MOD_soiltemperature')
   import c_int
   integer(c_int),intent(in)::t
  end subroutine
 end interface
 call get_command_argument(1,mode);call get_command_argument(2,arg);read(arg,*)top
 call get_command_argument(3,arg);read(arg,*)bottom
 call get_command_argument(4,label)
 swcalt=2;swmacro=0;numnod=3;numlay=1;layer=1
 dz=1;disnod=1;disnod(1)=.5d0;z=0
 z(1:3)=[-.5d0,-1.5d0,-2.5d0]
 theta=.2d0;thetm1=.2d0;thetas=.45d0;thetsl=.45d0
 orgmat=.02d0;pclay=.15d0;psand=.45d0;psilt=.4d0
 tsoil=10d0;heacon=100d0;heacap=0d0;tetop=12d0;tebot=8d0
 nrlevs=1;qdra=0d0;qssdi=0d0;q=0d0;qrot=0d0;qimmob=0d0
 ssnow=0d0;rfcp=1d0;tav=15d0;t1900=1.5d0;dt=.01d0
 if(trim(label)=='advective')then
  q(1:4)=-[.1d0,.08d0,.04d0,.02d0]
  qssdi(2)=.02d0;qdra(1,3)=.01d0;qrot(1)=.01d0;qrot(2)=-.005d0
  do i=1,numnod
   theta(i)=thetm1(i)+dt*(-q(i)+q(i+1)+qssdi(i)-sum(qdra(1:nrlevs,i))-qrot(i))/dz(i)
  end do
 end if
 swtopbhea=top;swbotbhea=bottom
 ntgtoptab=5;ntemtoptab=5;ntembottab=5
 tgtoptab=0d0;temtoptab=0d0;tembottab=0d0
 do i=1,5
  tgtoptab(2*i-1)=real(i-1,real64);tgtoptab(2*i)=real(2*(i-1),real64)
  temtoptab(2*i-1)=real(i-1,real64);temtoptab(2*i)=10d0+real(2*(i-1),real64)
  tembottab(2*i-1)=real(i-1,real64);tembottab(2*i)=8d0+real(i-1,real64)
 end do
 ipos_qtop=0;ipos_tetop=0;ipos_tebot=0
 task=11
 if(trim(mode)=='parent')then
  call parent(task)
 else if(trim(mode)=='original')then
  call original(task)
 else
  call energy14_try_temperature(task,status)
  if(status/=E14_OK)error stop 'checked setup refused'
 end if
 save_tsoil=tsoil;save_heacon=heacon;save_heacap=heacap
 save_tetop=tetop;save_tebot=tebot
 save_qtop=ipos_qtop;save_tetop_pos=ipos_tetop;save_tebot_pos=ipos_tebot
 before=physical_bytes();inputs=input_bytes();task=2
 if(trim(mode)=='parent')then
  call parent(task)
 else if(trim(mode)=='original')then
  call original(task)
 else
  call energy14_try_temperature(task,status)
  if(status/=E14_OK)error stop 'checked valid direct control refused'
 end if
 if(input_bytes()/=inputs)error stop 'valid control changed original input/material arrays'
 control=physical_bytes();call write_bytes('DIRECT_CONTROL_STATE.bin',control)
 if(control==before)error stop 'real original step did not change control state'
 open(newunit=u,file='CONTROL_VALUES.txt',status='new')
 write(u,'(*(es26.17e3,1x))')tsoil(1:3),heacon(1:3),heacap(1:3),tetop,tebot
 write(u,*)ipos_qtop,ipos_tetop,ipos_tebot
 close(u)
 if(trim(mode)=='parent')stop
 if(trim(label)=='none'.or.trim(label)=='advective')stop
 call restore()
 ! Change only trial inputs, then verify every such byte remains unchanged.
 select case(trim(label))
 case('water-imbalance');theta(3)=theta(3)+.01d0
 case('cold-post-solve')
  dt=.1d0;tgtoptab(2:10:2)=-500d0
  tembottab(2:10:2)=-20d0
 case('frost-domain');rfcp(3)=.5d0
 case('snow-domain');ssnow=.01d0
 case('immobile-domain');qimmob(3)=.001d0
 case default;error stop 'unknown selected control'
 end select
 before=physical_bytes();inputs=input_bytes()
 call write_bytes('REFUSAL_PHYSICAL_BEFORE.bin',before)
 call write_bytes('REFUSAL_INPUT_BEFORE.bin',inputs)
 ! On this exact input the actual unwrapped B1 call succeeds and mutates its
 ! thermal state. This separately demonstrates that restoration is exercised.
 call original(task)
 rejected=physical_bytes();call write_bytes('UNWRAPPED_ORIGINAL_MUTATED.bin',rejected)
 if(rejected==before)error stop 'refusal fixture did not exercise original thermal mutation'
 call restore()
 if(physical_bytes()/=before)error stop 'test restoration differs from original initial state'
 if(input_bytes()/=inputs)error stop 'unwrapped original unexpectedly changed input state'
 inquire(file='energy08-trace.txt',size=frame_before)
 call energy14_try_temperature(task,status)
 select case(trim(label))
 case('water-imbalance')
  if(status/=2)error stop 'wrong phase water refusal'
 case('cold-post-solve')
  if(status/=6)error stop 'expected real post-solve negative-liquid-domain refusal'
 case default
  if(status/=E14_DOMAIN)error stop 'wrong managed phase domain refusal'
 end select
 inquire(file='energy08-trace.txt',size=frame_after)
 if(frame_after/=frame_before)error stop 'refused trial published an accepted frame'
 if(physical_bytes()/=before)error stop 'managed refusal changed thermal physical state'
 if(input_bytes()/=inputs)error stop 'managed refusal changed any original input byte'
 call write_bytes('REFUSAL_PHYSICAL_AFTER.bin',physical_bytes())
 call write_bytes('REFUSAL_INPUT_AFTER.bin',input_bytes())
 open(newunit=u,file='REFUSAL.txt',status='new')
 write(u,*)status,frame_before,frame_after
 close(u)
 ! Restore only caller-owned inputs; the adapter already restored physical state.
 theta=.2d0;dt=.01d0;rfcp=1d0;ssnow=0d0;qimmob=0d0
 do i=1,5
  tgtoptab(2*i)=real(2*(i-1),real64)
  tembottab(2*i)=8d0+real(i-1,real64)
 end do
 call energy14_try_temperature(task,status)
 if(status/=E14_OK)error stop 'valid same-process retry refused'
 if(physical_bytes()/=control)error stop 'valid retry differs bitwise from direct control'
 call write_bytes('RETRY_STATE.bin',physical_bytes())
 print '(a)','ACTUAL_B1_MUTATION_MANAGED_REFUSAL_PHYSICAL_AND_INPUT_BYTES_EXACT_VALID_RETRY_PASS'
contains
 subroutine restore()
  tsoil=save_tsoil;heacon=save_heacon;heacap=save_heacap
  tetop=save_tetop;tebot=save_tebot
  ipos_qtop=save_qtop;ipos_tetop=save_tetop_pos;ipos_tebot=save_tebot_pos
 end subroutine
 function physical_bytes()result(s)
  character(len=:),allocatable::s
  s=real_bytes([tsoil,heacon,heacap,tetop,tebot])//integer_bytes([ipos_qtop,ipos_tetop,ipos_tebot])
 end function
 function input_bytes()result(s)
  character(len=:),allocatable::s
  s=real_bytes([theta,thetm1,thetas,thetsl,dz,disnod,z,q,qrot,qimmob,qssdi,rfcp, &
   reshape(qdra,[size(qdra)]),ssnow,tav,t1900,dt,orgmat,pclay,psand,psilt, &
   fquartz,fclay,forg,fkk_QCO_dry,fk_QCO_dry,fkk_QCO_wet,fk_QCO_wet, &
   tgtoptab,temtoptab,tembottab])// &
   integer_bytes([layer,numnod,numlay,nrlevs,swcalt,swmacro,swtopbhea,swbotbhea,ntgtoptab,ntemtoptab,ntembottab])
 end function
 function real_bytes(v)result(s)
  real(real64),intent(in)::v(:)
  character(len=:),allocatable::s
  integer::length
  length=size(v)*storage_size(v)/8;s=repeat(' ',length);s=transfer(v,s)
 end function
 function integer_bytes(v)result(s)
  integer,intent(in)::v(:)
  character(len=:),allocatable::s
  integer::length
  length=size(v)*storage_size(v)/8;s=repeat(' ',length);s=transfer(v,s)
 end function
 subroutine write_bytes(path,s)
  character(len=*),intent(in)::path,s
  integer::unit
  open(newunit=unit,file=path,status='new',access='stream',form='unformatted')
  write(unit)s
  close(unit)
 end subroutine
end program
