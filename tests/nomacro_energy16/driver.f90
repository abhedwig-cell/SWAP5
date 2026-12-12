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
 use variables,only:theta,thetm1,thetas,thetsl,t1900,dt,q,qtop,qrot,qimmob
 use atmosphere_interface,only:tav,rad
 use mod_swap_base,only:swetr,swmetdetail
 use mod_meteo,only:swdivide,lat,alt,altw,alth,angstroma,angstromb,fwind,tmn,tmx,hum,win,nraidt,grai
 use plant_interface,only:fl_cropemergence,vcover,lai,cofab,albedo,rsc,rsw,fco2tra,swcf,ch
 use variables,only:daynr,rsoil,swcfbs,cfbs,pond,pondm1,runon,runots,reva,epd
 use mod_irrigation,only:nird
 use mod_drain,only:qdra,nrlevs
 use mod_irrigation,only:qssdi
 implicit none
 integer(c_int)::status,task
 integer::i,j,top,bottom,u,frame_before,frame_after,surface_before,surface_after,branch
 character(len=64)::mode,label,arg
 character(len=:),allocatable::before,inputs,control,rejected
 real(real64)::save_tsoil(size(tsoil)),save_heacon(size(heacon)),save_heacap(size(heacap))
 real(real64)::save_theta(size(theta)),save_tetop,save_tebot,initial_reva,initial_hum
 integer::save_qtop,save_tetop_pos,save_tebot_pos
 interface
  subroutine parent(t)bind(C,name='energy16_parent_entry')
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
 call get_command_argument(5,arg);read(arg,*)branch
 swcalt=2;swmacro=0;numnod=3;numlay=1;layer=1
 dz=1;disnod=1;disnod(1)=.5d0;z=0
 z(1:3)=[-.5d0,-1.5d0,-2.5d0]
 theta=.2d0;thetm1=.2d0;thetas=.45d0;thetsl=.45d0
 orgmat=.02d0;pclay=.15d0;psand=.45d0;psilt=.4d0
 tsoil=10d0;heacon=100d0;heacap=0d0;tetop=12d0;tebot=8d0
 nrlevs=1;qdra=0d0;qssdi=0d0;q=0d0;qrot=0d0;qimmob=0d0
 ssnow=0d0;rfcp=1d0;tav=15d0;t1900=1.5d0;dt=.01d0
 ! Actual public original meteorology/water fields, labelled controlled input.
 swetr=0;swmetdetail=0;swdivide=branch;daynr=150
 lat=52d0;alt=7d0;altw=2d0;alth=2d0;angstroma=.25d0;angstromb=.5d0;fwind=1d0
 tmn=10d0;tmx=22d0;tav=.5d0*(tmn+tmx);hum=1.4d0;win=2d0;rad=18d6;grai=.52d0
 fl_cropemergence=.false.;vcover=0d0;lai=0d0;cofab=0d0;albedo=.23d0
 rsc=70d0;rsw=0d0;fco2tra=1d0;swcf=1;ch=0d0;rsoil=100d0;swcfbs=0;cfbs=1d0
 t1900=123.375d0;dt=.025d0;pond=0d0;pondm1=0d0;epd=0d0
 nraidt=.4d0;nird=.1d0;runon=.02d0;reva=.07d0;runots=.001d0
 if(trim(label)=='dry')then
  nraidt=0d0;nird=0d0;runon=0d0;reva=0d0;runots=0d0
 else if(trim(label)=='evap')then
  nraidt=0d0;nird=0d0;runon=0d0;reva=.05d0;runots=0d0
 else if(trim(label)=='rain')then
  reva=0d0;runots=0d0
 else if(trim(label)=='runoff')then
  runots=.003d0
 end if
 initial_reva=reva;initial_hum=hum
 q(1)=-(nraidt+nird+runon-reva-runots/dt)
 qtop=q(1)
 q(2)=.6d0*q(1);q(3)=.3d0*q(1);q(4)=0d0
 do i=1,numnod
  theta(i)=thetm1(i)+dt*(-q(i)+q(i+1))/dz(i)
 end do
 save_theta=theta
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
 if(index(trim(label),'refuse-')/=1)stop
 call restore()
 ! Change only trial inputs, then verify every such byte remains unchanged.
 select case(trim(label))
 case('refuse-surface-mass');reva=reva+.01d0
 case('refuse-meteo');swetr=1
 case('refuse-pond');pond=.01d0
 case('refuse-air');hum=-1d0
 case('refuse-water');theta(3)=theta(3)+.01d0
 case default;error stop 'unknown Energy16 refusal control'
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
 inquire(file='energy16-surface.txt',size=surface_before)
 call energy14_try_temperature(task,status)
 select case(trim(label))
 case('refuse-surface-mass');if(status/=103)error stop 'wrong surface mass refusal'
 case('refuse-meteo','refuse-pond');if(status/=201)error stop 'wrong actual surface domain refusal'
 case('refuse-air');if(status/=202)error stop 'wrong unavailable actual Penman refusal'
 case('refuse-water');if(status/=2)error stop 'wrong actual soil water refusal'
 end select
 inquire(file='energy16-surface.txt',size=surface_after)
 if(surface_after/=surface_before)error stop 'refused trial published accepted surface frame'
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
 theta=save_theta;swetr=0;pond=0d0;reva=initial_reva;hum=initial_hum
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
  s=real_bytes([theta,thetm1,thetas,thetsl,dz,disnod,z,q,qtop,qrot,qimmob,qssdi,rfcp, &
   reshape(qdra,[size(qdra)]),ssnow,tav,t1900,dt,orgmat,pclay,psand,psilt, &
   fquartz,fclay,forg,fkk_QCO_dry,fk_QCO_dry,fkk_QCO_wet,fk_QCO_wet, &
   tgtoptab,temtoptab,tembottab])// &
   integer_bytes([layer,numnod,numlay,nrlevs,swcalt,swmacro,swtopbhea,swbotbhea,ntgtoptab,ntemtoptab,ntembottab])// &
   real_bytes([rad,lat,alt,altw,alth,angstroma,angstromb,fwind,tmn,tmx,hum,win,nraidt,grai, &
    vcover,lai,cofab,albedo,rsc,rsw,fco2tra,ch,rsoil,cfbs,pond,pondm1,runon,runots,reva,epd,nird])// &
   integer_bytes([swetr,swmetdetail,swdivide,daynr,swcf,swcfbs,merge(1,0,fl_cropemergence)])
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
