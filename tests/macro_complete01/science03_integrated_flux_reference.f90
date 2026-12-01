! Independent prescribed-path flux reference: real128 material arithmetic,
! actual original native theta/K ABI and a bounded numerical native inverse.
program integrated_flux_reference
  use iso_c_binding
  use iso_fortran_env,only:real128
  implicit none
  integer,parameter::q=real128
  interface
    subroutine soil_init() bind(C,name='science03_soil_init')
    end subroutine
    subroutine soil_eval(layer,h,theta,k,c) bind(C,name='science03_soil_eval')
      import c_int,c_double
      integer(c_int),value::layer
      real(c_double),value::h
      real(c_double),intent(out)::theta,k,c
    end subroutine
  end interface
  real(q)::origin,initial,theta0,theta1,level0,level1,dt,gamma,smax,alpha,factor,range
  real(q)::b(14,32),nodes(32),weights(32),xp(1024),wp(1024),bp(1024),sp(1024),tp(1024)
  real(q)::f,x,born,th,s0,t,Tcur,z,h,Kcur,ef,flux,Jtotal,Btotal,v,u,dx,Tbirth,gap,refend
  real(q)::target,oldm,oldw,newm,neww,newboundary
  integer::n,nb,np,i,j,work
  character(2048)::path
  call get_command_argument(1,path)
  open(10,file=trim(path),status='old')
  read(10,*)origin,initial,theta0,theta1,level0,level1,dt,gamma,smax,alpha,factor,range
  read(10,*)n,nb
  if(n<1.or.n>32.or.nb<1.or.nb>32)error stop 'Reference sizes'
  do i=1,n
    read(10,*)nodes(i),weights(i)
  enddo
  do i=1,nb
    read(10,*)b(:,i)
  enddo
  close(10)
  call soil_init();work=0;np=0
  do i=1,nb
    do j=1,n
      call tick();np=np+1
      x=(b(13,i)+b(14,i))/2+(b(14,i)-b(13,i))*nodes(j)/2
      f=(b(7,i)-x*b(9,i))/(x*b(10,i)-b(8,i))
      xp(np)=x;wp(np)=weights(j)*(b(14,i)-b(13,i))/2
      bp(np)=b(1,i)+(b(2,i)-b(1,i))*f
      th=b(3,i)+(b(4,i)-b(3,i))*f
      sp(np)=smax*((.405_q-th)/range)**alpha
      tp(np)=b(5,i)+(b(6,i)-b(5,i))*f
    enddo
  enddo
  Jtotal=0;Btotal=0
  do i=1,n
    f=(nodes(i)+1)/2;t=dt*f;target=theta0+(theta1-theta0)*f
    call inverse(target,h,Kcur)
    Tcur=theory(t);z=level0+(level1-level0)*f
    ef=.12_q*Kcur*(1-(1-factor)*((.405_q-target)/range)**alpha)
    flux=0
    do j=1,np
      call tick();gap=.405_q+Tcur-tp(j)-target
      flux=flux+wp(j)*max(gamma*smax*(max(0._q,gap)/range)**alpha/(2*sqrt(origin+t-bp(j))),ef*(z-h-xp(j)))
    enddo
    do j=1,n
      call tick();v=(nodes(j)+1)/2;u=sqrt(t)*v;born=t-u*u
      x=level0+(level1-level0)*born/dt
      dx=weights(j)*(level1-level0)/dt*t*v
      Tbirth=theory(born);gap=.405_q+Tcur-Tbirth-target
      flux=flux+dx*max(gamma*smax*(max(0._q,gap)/range)**alpha/(2*u),ef*(z-h-x))
    enddo
    Jtotal=Jtotal+dt*weights(i)*flux/2
    Btotal=Btotal+dt*weights(i)*.001_q*(.5_q-h)/2
  enddo
  refend=theory(dt)
  oldm=.95_q*theta0;oldw=.05_q*level0;newm=.95_q*theta1;neww=.05_q*level1
  write(*,'(6(es45.34e4,1x),i0)')Jtotal,Btotal,refend,newm-oldm-Btotal-Jtotal,neww-oldw-.05_q*dt+Jtotal, &
      newm+neww-oldm-oldw-.05_q*dt-Btotal,work
contains
  subroutine tick()
    work=work+1
    if(work>20000)error stop 'Reference work cap'
  end subroutine
  subroutine inverse(wanted,head,cond)
    real(q),intent(in)::wanted
    real(q),intent(out)::head,cond
    real(c_double)::lo,hi,hh,tt,kk,cc
    integer::iter
    lo=-100._c_double;hi=0._c_double
    do iter=1,64
      hh=(lo+hi)/2
      call tick();call soil_eval(1_c_int,hh,tt,kk,cc)
      if(abs(real(tt,q)-wanted)<2.e-14_q)exit
      if(real(tt,q)>wanted)then
        hi=hh
      else
        lo=hh
      endif
    enddo
    if(iter>64)error stop 'Reference inverse cap'
    head=real(hh,q);cond=real(kk,q)
  end subroutine
  function theory(elapsed) result(value)
    real(q),intent(in)::elapsed
    real(q)::value,amount,vv,uu,beta,theta_birth,S_birth,dxx
    integer::l
    value=initial
    if(elapsed==0)return
    amount=0
    do l=1,np
      call tick()
      amount=amount+wp(l)*gamma*sp(l)*(sqrt(origin+elapsed-bp(l))-sqrt(origin-bp(l)))
    enddo
    do l=1,n
      call tick();vv=(nodes(l)+1)/2;uu=sqrt(elapsed)*vv;beta=elapsed-uu*uu
      theta_birth=theta0+(theta1-theta0)*beta/dt
      S_birth=smax*((.405_q-theta_birth)/range)**alpha
      dxx=weights(l)*(level1-level0)/dt*elapsed*vv
      amount=amount+dxx*gamma*S_birth*uu
    enddo
    value=initial+amount/.95_q
  end function
end program
