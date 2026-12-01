! Independently coded integrated and instantaneous-rate Volterra collocation.
program newborn_reference
  use iso_fortran_env,only:real64
  implicit none
  real(real64),allocatable::speed(:),counter(:),height(:)
  real(real64)::dt,t,C,F,G,R,smax,alpha,theta0,Sinit,lo,hi,q,Tnew,res,old,integral,maxres
  real(real64)::beta,exact,x,zerores
  integer::n,method,constant,i,j,it
  character(80)::arg
  call get_command_argument(1,arg);read(arg,*)n
  call get_command_argument(2,arg);read(arg,*)method
  call get_command_argument(3,arg);read(arg,*)constant
  call get_command_argument(4,arg);read(arg,*)smax
  call get_command_argument(5,arg);read(arg,*)alpha
  call get_command_argument(6,arg);read(arg,*)theta0
  C=.05_real64;F=.95_real64;G=.4_real64*sqrt(.95_real64);R=.05_real64
  Sinit=smax*((.405_real64-theta0)/(.405_real64-.055_real64))**alpha
  dt=.3_real64/n
  allocate(speed(n),counter(0:n),height(0:n));speed=0;counter=0;height=0;maxres=0
  do i=1,n
    t=i*dt;old=0
    do j=1,i-1
      old=old+speed(j)*profile((j-1)*dt,j*dt,t,counter(j-1),counter(j))
    enddo
    lo=0;hi=R/C
    call residual(lo,zerores,Tnew,integral)
    if(zerores<=0)error stop 'No positive rising root bracket'
    call residual(hi,zerores,Tnew,integral)
    if(zerores>=0)error stop 'No negative rising root bracket'
    do it=1,64
      q=(lo+hi)/2
      call residual(q,res,Tnew,integral)
      if(method==1)then
        if(abs(F*res)<=2.e-15_real64)exit
      else
        if(abs(dt*res)<=2.e-15_real64)exit
      endif
      if(res>0)then
        lo=q
      else
        hi=q
      endif
    enddo
    if(it>64)error stop 'Native newborn scalar work bound'
    speed(i)=q;counter(i)=Tnew;height(i)=height(i-1)+q*dt
    if(method==1)maxres=max(maxres,abs(F*res))
    if(method==2)maxres=max(maxres,abs(dt*res))
  enddo
  exact=-1
  if(constant==1)then
    beta=G*Sinit*sqrt(acos(-1._real64))/(2*C)
    x=exp(beta*beta*.3_real64)*erfc(beta*sqrt(.3_real64))
    exact=R/C*(2*sqrt(.3_real64)/(beta*sqrt(acos(-1._real64)))+(x-1)/(beta*beta))
  endif
  write(*,'(3I8,5ES26.17)')n,method,constant,height(n),counter(n),exact,maxres, &
    F*counter(n)+C*height(n)-R*.3_real64
contains
  real(real64) function profile(a,b,finish,Ta,Tb)result(total)
    real(real64),intent(in)::a,b,finish,Ta,Tb
    real(real64),parameter::nodes(8)=[-.9602898564975363_real64,-.7966664774136267_real64, &
      -.5255324099163290_real64,-.1834346424956498_real64,.1834346424956498_real64, &
      .5255324099163290_real64,.7966664774136267_real64,.9602898564975363_real64]
    real(real64),parameter::weights(8)=[.1012285362903763_real64,.2223810344533745_real64, &
      .3137066458778873_real64,.3626837833783620_real64,.3626837833783620_real64, &
      .3137066458778873_real64,.2223810344533745_real64,.1012285362903763_real64]
    real(real64)::u0,u1,half,u,part,theta,S
    integer k
    u0=sqrt(max(0._real64,finish-b));u1=sqrt(finish-a);half=(u1-u0)/2;total=0
    do k=1,8
      u=u0+half*(1+nodes(k));part=min(1._real64,max(0._real64,(finish-u*u-a)/(b-a)))
      theta=theta0+Ta+(Tb-Ta)*part
      S=Sinit
      if(constant==0)S=smax*((.405_real64-theta)/(.405_real64-.055_real64))**alpha
      if(method==1)S=S*2*u*u
      total=total+half*weights(k)*S
    enddo
  end function
  subroutine residual(velocity,value,Tend,kernel)
    real(real64),intent(in)::velocity
    real(real64),intent(out)::value,Tend,kernel
    Tend=(R*t-C*(height(i-1)+velocity*dt))/F
    kernel=profile((i-1)*dt,t,t,counter(i-1),Tend)
    if(method==1)value=Tend-G/F*(old+velocity*kernel)
    if(method==2)value=R-C*velocity-G*(old+velocity*kernel)
  end subroutine
end program
