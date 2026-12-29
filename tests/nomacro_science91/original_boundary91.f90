program original_boundary91
 use iso_fortran_env,only:int64
 use MOD_arrays,only:macp
 use MOD_grid,only:numnod,numlay,layer,dz,z,disnod
 use variables,only:theta,thetm1,thetas,thetsl,dt,t1900
 use MOD_texture_orgmat,only:orgmat,pclay,psand,psilt
 use MOD_swap_base,only:swtill,swmacro,swhea,swcalt,swinco
 use MOD_snow,only:ssnow
 use atmosphere_interface,only:tav
 use MOD_SoilTemperature,only:temperature_numeric,tsoil,heacap,heacon,swtopbhea,swbotbhea,tetop,tebot
 implicit none
 integer::n,k,j,u,steps
 real(8)::air,zero
 character(len=256)::folder,name
 call get_command_argument(1,folder);if(len_trim(folder)==0)error stop 'Output directory required'
 steps=0;zero=0d0
 do n=1,2
  do k=0,1
   numnod=n;numlay=1;layer=1;dz=10d0;z=0d0;disnod=10d0;disnod(1)=5d0;disnod(n+1)=5d0
   do j=1,n;z(j)=-10d0*(real(j,8)-.5d0);enddo
   theta=.2d0;thetm1=.2d0;thetas=.4d0;thetsl=.4d0
   orgmat=.02d0;pclay=.1d0;psand=.6d0;psilt=.3d0
   dt=1d0;t1900=0d0;ssnow=0d0;swtill=0;swmacro=0;swhea=1;swcalt=2;swinco=3
   swtopbhea=1;swbotbhea=1;air=20d0*k;tav=air;tsoil=0d0;heacap=0d0;heacon=0d0;tetop=0d0;tebot=0d0
   call temperature_numeric(11)
   call temperature_numeric(2);steps=steps+1
   write(name,'(a,"/N",i0,"-AIR",i0,".bin")')trim(folder),n,k
   open(newunit=u,file=trim(name),access='stream',form='unformatted',status='new',action='write')
   write(u)int(n,int64),int(k,int64),dt,air,zero,dz(1:n),disnod(1:n+1),theta(1:n),thetm1(1:n), &
    heacap(1:n),heacon(1:n),tsoil(1:n),tetop,tebot
   close(u)
  enddo
 enddo
 if(steps/=4)error stop 'Actual thermal-step count'
 print '(a)', 'ACTUAL_ORIGINAL91_FOUR_THERMAL_STEPS_NO_PROJECT_PERIOD'
end program
