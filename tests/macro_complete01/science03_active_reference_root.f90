! Independent real128 evaluation of the declared age-Gauss event law.
! Input is the retained physical prefix and frozen native/quadrature constants.
program active_reference_root
  use iso_fortran_env, only: real128
  implicit none
  integer,parameter::q=real128
  real(q)::oldtime,oldtheta,oldm,oldw,oldt,rate,vertical,emax,gamma,smax,alpha,range
  real(q)::node(8),weight(8),b(14,32),lo,hi,t,r,theory,j,mid,reference
  integer::n,k,i,it,queries
  character(2048)::path
  call get_command_argument(1,path)
  open(10,file=trim(path),status='old')
  read(10,*)oldtime,oldtheta,oldm,oldw,oldt,rate,vertical,emax,gamma,smax,alpha,range
  read(10,*)n,hi
  if(n<1.or.n>32)error stop 'Selected birth bound'
  do i=1,8
    read(10,*)node(i),weight(i)
  enddo
  do k=1,n
    read(10,*)b(:,k)
  enddo
  close(10)
  lo=(.95_q*.405_q-oldm)/(rate+vertical*.5_q);queries=0
  call evaluate(lo,r,reference,j)
  if(r<=0)error stop 'Reference left sign'
  call evaluate(hi,r,reference,j)
  if(r>=0)error stop 'Reference right sign'
  do it=1,128
    mid=(lo+hi)/2
    call evaluate(mid,r,reference,j)
    if(abs(r)<1.e-30_q)exit
    if(r>0)then
      lo=mid
    else
      hi=mid
    endif
  enddo
  if(it>128)error stop 'Reference root iteration cap'
  write(*,'(5(es45.34e4,1x),i0)')mid,r,reference,j,oldw-(.95_q*.405_q-oldm)+(rate+vertical*.5_q)*mid,queries
contains
  subroutine evaluate(dt,res,ref,exchange)
    real(q),intent(in)::dt
    real(q),intent(out)::res,ref,exchange
    real(q)::dw,z,u0,u1,u,dx,f,x,speed,s0,tb,theta,age,amp,v
    real(q)::amps(8,33),tbs(8,33),darcy(8,33),sumtheory
    integer::kk,ii
    queries=queries+1
    if(queries>20000)error stop 'Reference query cap'
    dw=(rate+vertical*.5_q)*dt-(.95_q*.405_q-oldm)
    z=(oldw+dw)/.05_q;sumtheory=0
    do kk=1,n
      ! Columns: begin,end,theta0,theta1,T0,T1,w0,dw,c0,dc,first,last,left,right.
      f=(b(7,kk)-b(14,kk)*b(9,kk))/(b(14,kk)*b(10,kk)-b(8,kk))
      if(b(14,kk)==(b(7,kk)+b(8,kk)*b(12,kk))/(b(9,kk)+b(10,kk)*b(12,kk)))f=b(12,kk)
      u0=sqrt(oldtime+dt-(b(1,kk)+(b(2,kk)-b(1,kk))*f))
      f=(b(7,kk)-b(13,kk)*b(9,kk))/(b(13,kk)*b(10,kk)-b(8,kk))
      if(b(13,kk)==(b(7,kk)+b(8,kk)*b(11,kk))/(b(9,kk)+b(10,kk)*b(11,kk)))f=b(11,kk)
      u1=sqrt(oldtime+dt-(b(1,kk)+(b(2,kk)-b(1,kk))*f))
      do ii=1,8
        u=(u0+u1)/2+(u1-u0)*node(ii)/2
        age=u*u-dt
        f=(oldtime-b(1,kk)-age)/(b(2,kk)-b(1,kk))
        x=(b(7,kk)+b(8,kk)*f)/(b(9,kk)+b(10,kk)*f)
        speed=(b(8,kk)*b(9,kk)-b(7,kk)*b(10,kk))/((b(2,kk)-b(1,kk))*(b(9,kk)+b(10,kk)*f)**2)
        theta=b(3,kk)+(b(4,kk)-b(3,kk))*f
        s0=smax*((.405_q-theta)/range)**alpha
        amp=dt*gamma*(u1-u0)*weight(ii)*speed/2
        amps(ii,kk)=amp;tbs(ii,kk)=b(5,kk)+(b(6,kk)-b(5,kk))*f
        dx=(u1-u0)*weight(ii)*u*speed
        darcy(ii,kk)=dt*emax*dx*(z-x)
        sumtheory=sumtheory+amp*s0
      enddo
    enddo
    do ii=1,8
      v=(node(ii)+1)/2;f=1-v*v
      theta=oldtheta+(.405_q-oldtheta)*f
      s0=smax*((.405_q-theta)/range)**alpha
      amp=weight(ii)*gamma*dw*sqrt(dt)/(.1_q)
      amps(ii,n+1)=amp
      darcy(ii,n+1)=weight(ii)*v**3*emax*dt*dw**2/(.05_q**2)
      sumtheory=sumtheory+amp*s0
    enddo
    ref=oldt+sumtheory/.95_q;exchange=0
    do kk=1,n
      do ii=1,8
        exchange=exchange+max(amps(ii,kk)*smax*((ref-tbs(ii,kk))/range)**alpha,darcy(ii,kk))
      enddo
    enddo
    do ii=1,8
      v=(node(ii)+1)/2
      exchange=exchange+max(amps(ii,n+1)*smax*(((ref-oldt)*v*v)/range)**alpha,darcy(ii,n+1))
    enddo
    res=.95_q*.405_q-oldm-dt*vertical*.5_q-exchange
  end subroutine
end program
