! External GNU link wrapper: no original source/object is edited.
! Both modes publish the same selected endpoint. Only mode1 copies pre-heat T
! and appends the detailed diagnostic. Equality covers recorded fields only.
subroutine wrapped_temperature95(task) bind(C,name='__wrap___mod_soiltemperature_MOD_soiltemperature')
 use iso_c_binding,only:c_int
 use iso_fortran_env,only:int64
 use mod_soiltemperature,only:tsoil,heacon,heacap,tetop,tebot,fquartz,fclay,forg,swtopbhea,swbotbhea
 use mod_grid,only:numnod,dz,disnod,layer
 use variables,only:theta,thetm1,thetas,t1900,dt,h,q,pond,qtop,qbot,qrot,qimmob,swbotb
 use mod_irrigation,only:qssdi
 use mod_swap_base,only:swcalt,swtill,swmacro,swdra
 implicit none
 integer(c_int),intent(in)::task
 real(8)::old(numnod)
 integer::u
 integer(int64),save::steps=0
 logical,save::configured=.false.,enabled=.false.
 character(len=8)::mode
 interface
  subroutine original_temperature95(t) bind(C,name='__real___mod_soiltemperature_MOD_soiltemperature')
   import c_int
   integer(c_int),intent(in)::t
  end subroutine
 end interface
 if(.not.configured)then
  call get_environment_variable('SWAP5_SCIENCE95_TRACE',mode)
  if(trim(mode)/='0'.and.trim(mode)/='1')error stop 'Explicit95 observer mode required'
  enabled=trim(mode)=='1';configured=.true.
 end if
 if(task==2.and.enabled)old=tsoil(1:numnod)
 call original_temperature95(task)
 if(task/=2)return
 steps=steps+1
 if(steps>100000)error stop 'SCIENCE95 diagnostic step cap'
 if(swtill/=0.or.swmacro/=0.or.swbotb/=6.or.swdra/=0.or.swcalt/=2)error stop 'Foreign95 water domain'
 if(swtopbhea/=3.or.swbotbhea/=1.or.numnod<2.or.dt<=0d0)error stop 'Foreign95 heat domain'
 open(newunit=u,file='selected-endpoint95.bin',access='stream',form='unformatted',status='replace',action='write')
 write(u)9502_int64,int(numnod,int64),steps,t1900,dt,pond,h(1:numnod),theta(1:numnod), &
  tsoil(1:numnod),q(1:numnod+1),qrot(1:numnod),qimmob(1:numnod),qssdi(1:numnod)
 close(u)
 if(.not.enabled)return
 open(newunit=u,file='accepted-water-heat95.bin',access='stream',form='unformatted',status='unknown',position='append',action='write')
 write(u)9501_int64,int(numnod,int64),steps,int(swtill,int64),int(swmacro,int64),int(swbotb,int64), &
  int(swdra,int64),int(swtopbhea,int64),int(swbotbhea,int64),t1900,dt,pond,qtop,qbot,tetop,tebot, &
  dz(1:numnod),disnod(1:numnod+1),thetas(1:numnod),thetm1(1:numnod),theta(1:numnod), &
  old,tsoil(1:numnod),heacap(1:numnod),heacon(1:numnod),fquartz(layer(1:numnod)), &
  fclay(layer(1:numnod)),forg(layer(1:numnod)),q(1:numnod+1),qrot(1:numnod),qimmob(1:numnod), &
  qssdi(1:numnod),h(1:numnod)
 close(u)
end subroutine
