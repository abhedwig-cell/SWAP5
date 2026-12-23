program original_closed_column94
 use iso_fortran_env,only:int64
 use MOD_grid,only:numnod,numlay,layer,dz,z,disnod
 use variables,only:theta,thetm1,thetas,thetsl,dt,t1900
 use MOD_texture_orgmat,only:orgmat,pclay,psand,psilt
 use MOD_swap_base,only:swtill,swmacro,swhea,swcalt,swinco
 use MOD_snow,only:ssnow
 use atmosphere_interface,only:tav
 use MOD_SoilTemperature,only:temperature_numeric,tsoil,heacap,heacon,swtopbhea,swbotbhea, &
  tetop,tebot,fquartz,fclay,forg,ntgtoptab,tgtoptab,ipos_qtop
 implicit none
 integer::case_id,u,steps
 real(8)::old_temperature(2)
 character(len=1024)::folder,name
 call get_command_argument(1,folder);if(len_trim(folder)==0)error stop 'Output directory required'
 steps=0
 do case_id=0,3
  numnod=2;numlay=1;layer=1;dz=10d0;z=0d0;z(1:2)=[-5d0,-15d0]
  disnod=10d0;disnod(1)=5d0;disnod(3)=5d0
  theta=0d0;thetm1=0d0;thetm1(1:2)=[.25d0,.375d0];theta(1:2)=thetm1(1:2)
  if(case_id/=0)theta(1:2)=[.3125d0,.3125d0]
  thetas=.5d0;thetsl=.5d0;orgmat=.02d0;pclay=.1d0;psand=.6d0;psilt=.3d0
  dt=.25d0;t1900=0d0;ssnow=0d0;swtill=0;swmacro=0;swhea=1;swcalt=2;swinco=3
  swtopbhea=3;swbotbhea=1;ntgtoptab=2;tgtoptab=0d0;tgtoptab(1:4)=[-1d0,0d0,1d0,0d0];ipos_qtop=0
  tav=0d0;tsoil=0d0;heacap=0d0;heacon=0d0;tetop=0d0;tebot=0d0
  old_temperature=[5d0,20d0]
  if(case_id==1)old_temperature=[10d0,10d0]
  if(case_id==3)old_temperature=[20d0,5d0]
  tsoil(1:2)=old_temperature
  call temperature_numeric(11)
  call temperature_numeric(2);steps=steps+1
  if(tetop/=tsoil(1))error stop 'Declared zero top conductive flux not observed'
  if(sum(theta(1:2))/=sum(thetm1(1:2)))error stop 'Declared closed column water not conserved'
  write(name,'(a,"/case",i0,".bin")')trim(folder),case_id
  open(newunit=u,file=trim(name),access='stream',form='unformatted',status='new',action='write')
  write(u)2_int64,int(case_id,int64),dt,dz(1:2),disnod(1:3),thetm1(1:2),theta(1:2), &
   old_temperature,tsoil(1:2),heacap(1:2),heacon(1:2),fquartz(1),fclay(1),forg(1), &
   thetas(1:2),tetop,tebot,tgtoptab(2)
  close(u)
 enddo
 if(steps/=4)error stop 'Actual thermal-step count'
 print '(a)','ACTUAL_ORIGINAL94_FOUR_CLOSED_THERMAL_COMPONENT_STEPS_NO_HYDRAULIC_SOLVE_OR_PROJECT_PERIOD'
end program
