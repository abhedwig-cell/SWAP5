! Independent raw-source closed counter and saturated AVF/continuous controls.
program closed_phase_reference
  use iso_fortran_env,only:real128
  use science03_reference_gauss,only:gauss_rule
  implicit none
  integer,parameter::q=real128
  real(q)::time,anchor,base,gamma,smax,alpha,normal,theta_s,E,z0,dt
  real(q)::birth(14,32),future(6,64),xn(64),wn(64),xf(32),wf(32)
  real(q)::clock,lo,hi,half,u,age,f,theta,S0,dx,speed,duration,elapsed
  real(q)::z,exact_z,lower,upper,mid,fl,r,amount,results(4),errors(4),t16,t32,kk
  real(q),parameter::C=.05_q,g=.001_q,bh=.5_q,Rain=.05_q
  integer::i,j,nold,nfuture,np,nf,work,source_visits,iteration,k,n,step
  character(2048)::filename
  call get_command_argument(1,filename)
  open(10,file=trim(filename),status='old',action='read')
  read(10,*)time,anchor,base,gamma,smax,alpha,normal,theta_s,E,z0,dt
  read(10,*)nold,nfuture,np,nf
  if(nold<1.or.nold>32.or.nfuture<1.or.nfuture>64.or.np<1.or.np>64.or.nf<1.or.nf>32)error stop 'Input sizes'
  do i=1,nold
    read(10,*)birth(:,i)
  enddo
  do i=1,nfuture
    read(10,*)future(:,i)
  enddo
  do i=1,np
    read(10,*)xn(i),wn(i)
  enddo
  do i=1,nf
    read(10,*)xf(i),wf(i)
  enddo
  close(10)
  work=0;source_visits=0;clock=base
  elapsed=time-anchor
  do i=1,nold
    lo=sqrt(anchor-born(birth(14,i),i));hi=sqrt(anchor-born(birth(13,i),i));half=(hi-lo)/2
    do j=1,np
      call tick();source_visits=source_visits+1
      u=lo+half*(1+xn(j));f=((anchor-birth(1,i))-u*u)/(birth(2,i)-birth(1,i))
      theta=birth(3,i)+(birth(4,i)-birth(3,i))*f
      S0=smax*((theta_s-theta)/normal)**alpha
      ! Birth fields are begin,end,theta0,theta1,T0,T1,w0,dw,c0,dc,first,last,left,right.
      speed=(birth(8,i)*birth(9,i)-birth(7,i)*birth(10,i))/ &
        ((birth(2,i)-birth(1,i))*(birth(9,i)+birth(10,i)*f)**2)
      dx=half*wn(j)*2*u*speed
      clock=clock+dx*gamma*S0*elapsed/(sqrt(elapsed+u*u)+u)/.95_q
    enddo
  enddo
  do i=1,nfuture
    duration=future(2,i)-future(1,i);half=sqrt(duration)/2
    speed=(future(6,i)-future(5,i))/duration
    do j=1,nf
      call tick();source_visits=source_visits+1
      u=half*(1+xf(j));f=(duration-u*u)/duration
      theta=future(3,i)+(future(4,i)-future(3,i))*f
      S0=smax*((theta_s-theta)/normal)**alpha
      dx=half*wf(j)*2*u*speed
      clock=clock+dx*gamma*S0*sqrt(time-future(2,i)+u*u)/.95_q
    enddo
  enddo
  kk=g/E
  lower=z0;upper=z0+dt*(Rain+g*bh)/C
  do iteration=1,64
    mid=(lower+upper)/2;r=travel(mid)-dt
    if(r>0)then
      upper=mid
    else
      lower=mid
    endif
  enddo
  exact_z=(lower+upper)/2
  t16=travel_quadrature(exact_z,16);t32=travel_quadrature(exact_z,32)
  do k=1,4
    n=2**(k-1);z=z0
    do step=1,n
      lower=z;upper=z+dt/n*(Rain+g*bh)/C
      do iteration=1,64
        mid=(lower+upper)/2;r=C*(mid-z)-dt/n*(Rain+mean_B(z,mid))
        if(r>0)then
          upper=mid
        else
          lower=mid
        endif
      enddo
      z=(lower+upper)/2
    enddo
    results(k)=C*z;errors(k)=C*(z-exact_z)
  enddo
  write(*,'(*(ES45.34E4,1X))')clock,C*exact_z,results,errors,t16-dt,t32-dt, &
    errors(1)/errors(2),errors(2)/errors(3),errors(3)/errors(4),real(source_visits,q),real(work,q)
contains
  subroutine tick()
    work=work+1
    if(work>20000)error stop 'Reference work cap'
  end subroutine
  function born(x,index) result(t)
    real(q),intent(in)::x
    integer,intent(in)::index
    real(q)::t,ff
    if(x==birth(13,index))then
      ff=birth(11,index)
    else if(x==birth(14,index))then
      ff=birth(12,index)
    else
      ff=(birth(7,index)-x*birth(9,index))/(x*birth(10,index)-birth(8,index))
    endif
    t=birth(1,index)+(birth(2,index)-birth(1,index))*ff
  end function
  function lp(x) result(v)
    real(q),intent(in)::x
    real(q)::v,term
    integer::m
    if(abs(x)>=.1_q)then
      v=log(1+x);return
    endif
    term=x;v=0
    do m=1,64
      v=v+term/m
      term=-term*x
      if(abs(term)<epsilon(v)*abs(v))exit
    enddo
    if(m>64)error stop 'Log1p cap'
  end function
  function boundary(z) result(v)
    real(q),intent(in)::z
    real(q)::v
    v=g*z*(bh-z/2)/(z+kk)
  end function
  function mean_B(a,b) result(v)
    real(q),intent(in)::a,b
    real(q)::v
    call tick()
    if(a==b)then
      v=boundary(a)
    else
      v=g*(-(a+b)/4+(bh+kk/2)-kk*(bh+kk/2)*lp((b-a)/(a+kk))/(b-a))
    endif
  end function
  function travel(z) result(v)
    real(q),intent(in)::z
    real(q)::v,b,cc,disc,positive,negative,ap,an
    call tick()
    b=Rain+g*bh;cc=Rain*kk;disc=sqrt(b*b+2*g*cc)
    positive=(b+disc)/g;negative=-2*cc/(b+disc)
    an=(2/g)*(kk+negative)/(positive-negative);ap=an+2/g
    v=C*(-ap*lp(-(z-z0)/(positive-z0))+an*lp((z-z0)/(z0-negative)))
  end function
  function travel_quadrature(z,nodes) result(v)
    real(q),intent(in)::z
    integer,intent(in)::nodes
    real(q)::v,x(32),w(32),zz
    integer::m
    call gauss_rule(nodes,x,w);v=0
    do m=1,nodes
      call tick();zz=z0+(z-z0)*(x(m)+1)/2
      v=v+C*(z-z0)*w(m)/2/(Rain+boundary(zz))
    enddo
  end function
end program
