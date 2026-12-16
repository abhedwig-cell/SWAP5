! Controlled invocation of ORIGINAL native PONDRUNOFF, not copied physics.
program pond_runoff_native_contract
 use iso_fortran_env,only:real128
 use MOD_top,only:pondrunoff,h0max,k1max,q0,hsurf
 use MOD_swap_base,only:swdra,swmacro,swpondmx
 use MOD_grid,only:disnod
 use MOD_swap_mp,only:ArMpSs
 use variables,only:dt,pond,pondm1,runots,pondmx,rsro,rsroexp,h
 implicit none
 real(8)::candidate(5),balance,words(4),zero,step
 integer::i,u
 swdra=0;swmacro=0;swpondmx=0;ArMpSs=0
 dt=6.5827838145196438d0/86400d0;rsro=.1d0;rsroexp=1;pondmx=1
 disnod(1)=.5d0;h(1)=-100;k1max=0
 ! First positive case uses actual Helsinki exhausted-corrector h0max.
 candidate=[1d0,1.0013055346573889d0,1d0+.5d-6*rsro/dt, &
  1d0+1.01d-6*rsro/dt,1d0+2d-6*rsro/dt]
 open(newunit=u,file='words.dat',access='stream',form='unformatted',status='new')
 do i=1,size(candidate)
  pondm1=1.0013681174058149d0;pond=candidate(i);h0max=candidate(i)
  q0=(h0max-pondm1)/dt;runots=0
  call pondrunoff()
  balance=real((real(pond,real128)-pondm1-real(q0,real128)*dt)+real(runots,real128),8)*10
  words=[pond,runots,hsurf,balance];write(u)words
  print *, 'ACTUAL_NATIVE_PONDRUNOFF',i,words
 enddo
 close(u)
end program
