program cohort_darcy_reference
  use iso_fortran_env,only:real64
  implicit none
  integer::i,j,k,n,it
  real(real64)::dt,t,z,zold,lo,hi,mid,f,theta,snew,speed,zend,v(128),s0(128),q
  do k=4,7
    n=2**k;dt=1._real64/n;z=0;v=0;s0=0
    do i=1,n
      t=i*dt;zold=z;lo=zold;hi=zold+.05_real64*dt/.2_real64
      do it=1,64
        mid=(lo+hi)/2
        theta=.2_real64+.05_real64*t-.2_real64*mid
        snew=.03_real64*sqrt((.4_real64-theta)/.35_real64)
        speed=(mid-zold)/dt;q=0;zend=0
        do j=1,i-1
          zend=zend+v(j)*dt
          q=q+v(j)*integral(sqrt(t-j*dt),sqrt(t-(j-1)*dt),theta,s0(j),v(j),mid,zend,t-j*dt)
        enddo
        q=q+speed*integral(0._real64,sqrt(dt),theta,snew,speed,mid,mid,0._real64)
        f=.2_real64*speed+q-.05_real64
        if(abs(f)<2e-14_real64)exit
        if(f>0)then
          hi=mid
        else
          lo=mid
        endif
      enddo
      if(it>64)error stop 91
      z=mid;v(i)=speed;s0(i)=snew
    enddo
    write(*,'(I8,4ES26.17)')n,z,theta,q,f
  enddo
contains
  function integral(u0,u1,theta,s0,v,z,zend,since) result(amount)
    real(real64),intent(in)::u0,u1,theta,s0,v,z,zend,since
    real(real64)::amount,offset,lo,hi,mid,cross,a,b,span,u,phi,darcy,r0,r1
    real(real64),parameter::nodes(4)=[-.8611363115940525752_real64,-.3399810435848562648_real64, &
                                     .3399810435848562648_real64,.8611363115940525752_real64]
    real(real64),parameter::weights(4)=[.3478548451374538574_real64,.6521451548625461426_real64, &
                                       .6521451548625461426_real64,.3478548451374538574_real64]
    integer::kk
    offset=z-zend-v*since-(theta-.4_real64)/.1_real64
    r0=huge(1._real64)
    if(u0>0)r0=.012_real64*sqrt((.4_real64-theta+.4_real64*s0*u0)/.35_real64)/(2*u0)-.01_real64*(offset+v*u0*u0)
    r1=.012_real64*sqrt((.4_real64-theta+.4_real64*s0*u1)/.35_real64)/(2*u1)-.01_real64*(offset+v*u1*u1)
    cross=u1
    if(r0<=0)then
      cross=u0
    else if(r1<0)then
      lo=u0;hi=u1
      do kk=1,60
        mid=(lo+hi)/2
        phi=.012_real64*sqrt((.4_real64-theta+.4_real64*s0*mid)/.35_real64)/(2*mid)
        darcy=.01_real64*(offset+v*mid*mid)
        if(phi>darcy)then
          lo=mid
        else
          hi=mid
        endif
      enddo
      cross=(lo+hi)/2
    endif
    a=(u0+cross)/2;span=(cross-u0)/2;amount=0
    do kk=1,4
      u=a+span*nodes(kk)
      amount=amount+weights(kk)*.012_real64*sqrt((.4_real64-theta+.4_real64*s0*u)/.35_real64)*span
    enddo
    amount=amount+.01_real64*(offset*(u1*u1-cross*cross)+v*(u1**4-cross**4)/2)
  end function
end program
