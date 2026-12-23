! Real original thermal object and real changed adapter. Labelled small-step
! controls, not historical project periods or invented field measurements.
program pending_contact_rollback
 use iso_c_binding,only:c_int
 use iso_fortran_env,only:real64
 use mod_energy14_original_temperature,only:energy14_try_temperature,E14_OK,E14_DOMAIN
 use mod_soiltemperature,only:tsoil,heacon,heacap,tetop,tebot,swtopbhea,swbotbhea, &
  ipos_qtop,ipos_tetop,ipos_tebot,tgtoptab,ntgtoptab,temtoptab,ntemtoptab,tembottab,ntembottab, &
  fquartz,fclay,forg,fkk_QCO_dry,fk_QCO_dry,fkk_QCO_wet,fk_QCO_wet
 use mod_grid,only:numnod,numlay,layer,dz,disnod,z
 use mod_swap_base,only:swcalt,swmacro
 use mod_snow,only:ssnow,slw,swsublim,gsnow,snrai
 use mod_frost,only:rfcp
 use mod_texture_orgmat,only:orgmat,pclay,psand,psilt
 use variables,only:theta,thetm1,thetas,thetsl,t1900,dt,q,qtop,qrot,qimmob,pond,runon
 use atmosphere_interface,only:tav
 use mod_drain,only:qdra,nrlevs
 use mod_irrigation,only:qssdi,nird
 use mod_meteo,only:nraidt,epond,peva,empreva
 use mod_open_snow_energy43,only:seed43,snow43,test_arm44,test_snapshot44
 use mod_open_atmosphere_phase_soil42,only:AP42_SOIL
 implicit none
 integer(c_int)::status,task
 integer::i,j,top,bottom,u,frame_before,frame_after
 logical::trace_exists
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
 call get_command_argument(1,mode)
 swcalt=2;swmacro=0;numnod=3;numlay=1;layer=1
 dz=1;disnod=1;disnod(1)=.5d0;z=0
 z(1:3)=[-.5d0,-1.5d0,-2.5d0]
 theta=.2d0;thetm1=.2d0;thetas=.45d0;thetsl=.45d0
 orgmat=.02d0;pclay=.15d0;psand=.45d0;psilt=.4d0
 tsoil=10d0;heacon=100d0;heacap=0d0;tetop=12d0;tebot=8d0
 nrlevs=1;qdra=0d0;qssdi=0d0;q=0d0;qrot=0d0;qimmob=0d0
 ssnow=10d0;slw=0d0;swsublim=0;gsnow=0d0;snrai=0d0;nraidt=0d0;nird=0d0;pond=0d0;runon=0d0;qtop=0d0
 epond=0d0;peva=.025d0;empreva=0d0;rfcp=1d0;tav=15d0;t1900=1.5d0;dt=.01d0
 swtopbhea=1;swbotbhea=2
 ntgtoptab=5;ntemtoptab=5;ntembottab=5
 tgtoptab=0d0;temtoptab=0d0;tembottab=0d0
 do i=1,5
  tgtoptab(2*i-1)=real(i-1,real64);tgtoptab(2*i)=real(2*(i-1),real64)
  temtoptab(2*i-1)=real(i-1,real64);temtoptab(2*i)=10d0+real(2*(i-1),real64)
  tembottab(2*i-1)=real(i-1,real64);tembottab(2*i)=8d0+real(i-1,real64)
 end do
 ipos_qtop=0;ipos_tetop=0;ipos_tebot=0
 task=11;call energy14_try_temperature(task,status)
 if(status/=E14_OK)error stop 'E44 actual original material initialization refused'
 call seed43();call snow43(tsoil(1),tav,epond,peva,empreva)
 task=2
 call energy14_try_temperature(task,status)
 if(status/=E14_OK)error stop 'E44 actual radiative warmup refused'
 t1900=t1900+dt
 save_tsoil=tsoil;save_heacon=heacon;save_heacap=heacap;save_tetop=tetop;save_tebot=tebot
 save_qtop=ipos_qtop;save_tetop_pos=ipos_tetop;save_tebot_pos=ipos_tebot
 before=physical_bytes();inputs=input_bytes();call write_bytes('THERMAL_BEFORE.bin',before);call write_bytes('INPUT_BEFORE.bin',inputs)
 call test_snapshot44('BEFORE')
 ! Separate real original mutation witness, followed by fixture-only restoration.
 call original(task);rejected=physical_bytes();call write_bytes('UNWRAPPED_ORIGINAL_MUTATED.bin',rejected)
 if(rejected==before)error stop 'E44 fixture did not exercise original thermal mutation'
 call restore()
 if(physical_bytes()/=before.or.input_bytes()/=inputs)error stop 'E44 fixture initial restoration mismatch'
 if(trim(mode)=='retry')then
  call test_arm44();call energy14_try_temperature(task,status)
  if(status/=AP42_SOIL)error stop 'E44 expected genuine coupled E08 soil refusal'
  if(physical_bytes()/=before.or.input_bytes()/=inputs)error stop 'E44 managed refusal mutated original public state or input'
  call write_bytes('THERMAL_AFTER_REFUSAL.bin',physical_bytes());call write_bytes('INPUT_AFTER_REFUSAL.bin',input_bytes())
  call test_snapshot44('AFTER_REFUSAL')
  ! Neither task11 nor a refused task2 may publish an accepted thermal frame.
  inquire(file='energy08-trace.txt',exist=trace_exists)
  if(.not.trace_exists)error stop 'E44 already accepted warmup trace missing'
  block
   character(8192)::line
   integer::line_status,frames
   frames=0;open(newunit=u,file='energy08-trace.txt',status='old',action='read')
   do
    read(u,'(a)',iostat=line_status)line
    if(line_status/=0)exit
    if(index(line,'ENERGY08_STEP')==1)frames=frames+1
   enddo
   close(u);if(frames/=1)error stop 'E44 refusal changed accepted trace count'
  end block
  open(newunit=u,file='TYPED_REFUSAL.txt',status='new');write(u,*)status;close(u)
 else if(trim(mode)/='direct')then
  error stop 'E44 unknown test mode'
 endif
 ! No restoration of owned state occurs between managed refusal and valid retry.
 call energy14_try_temperature(task,status)
 if(status/=E14_OK)error stop 'E44 valid direct or same-process retry refused'
 call test_snapshot44('FINAL');call write_bytes('THERMAL_FINAL.bin',physical_bytes());call write_bytes('INPUT_FINAL.bin',input_bytes())
 if(physical_bytes()==before)error stop 'E44 accepted thermal trial did not change actual state'
 print '(a)','E44_ACTUAL_TYPED_PENDING_PHASE_SOIL_REFUSAL_AND_SAME_PROCESS_RETRY_PASS'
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
   reshape(qdra,[size(qdra)]),ssnow,slw,gsnow,snrai,nraidt,nird,pond,runon,qtop,epond,peva,empreva,tav,t1900,dt,orgmat,pclay,psand,psilt, &
   fquartz,fclay,forg,fkk_QCO_dry,fk_QCO_dry,fkk_QCO_wet,fk_QCO_wet, &
   tgtoptab,temtoptab,tembottab])// &
   integer_bytes([layer,numnod,numlay,nrlevs,swcalt,swmacro,swtopbhea,swbotbhea,ntgtoptab,ntemtoptab,ntembottab,swsublim])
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
