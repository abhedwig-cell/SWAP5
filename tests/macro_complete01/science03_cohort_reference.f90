! Independent 4-point Gauss age quadrature and bisection; no Python integral code.
program cohort_reference
  use iso_fortran_env,only:real64
  implicit none
  integer::i,j,k,n,mode,it,nn
  real(real64)::alpha,z,zold,lo,hi,mid,f,theta,s0(512),v(512),dt,t,snew,speed
  real(real64)::maximum_residual
  do mode=1,3
    alpha=.25_real64
    if(mode==2)alpha=.5_real64
    if(mode==3)alpha=1._real64
    do nn=4,9
      n=2**nn;dt=1._real64/n;z=0;s0=0;v=0;maximum_residual=0
      do i=1,n
        t=i*dt;zold=z;lo=zold;hi=zold+.05_real64*dt/.2_real64
        do it=1,64
          mid=(lo+hi)/2
          theta=.2_real64+.05_real64*t-.2_real64*mid
          snew=.03_real64*((.4_real64-theta)/.35_real64)**alpha
          speed=(mid-zold)/dt
          f=.2_real64*speed-.05_real64
          do j=1,i-1
            f=f+v(j)*age_integral(sqrt(t-j*dt),sqrt(t-(j-1)*dt),theta,s0(j),alpha)
          enddo
          f=f+speed*age_integral(0._real64,sqrt(dt),theta,snew,alpha)
          if(abs(f)<2e-14_real64)exit
          if(f>0)then
            hi=mid
          else
            lo=mid
          endif
        enddo
        if(it>64)error stop 91
        maximum_residual=max(maximum_residual,abs(f))
        z=mid;v(i)=speed;s0(i)=snew
      enddo
      write(*,'(2I8,5ES26.17)')mode,n,alpha,z,theta,.05_real64-.2_real64*z,maximum_residual
    enddo
  enddo
contains
  function age_integral(u0,u1,theta,s0,alpha) result(amount)
    real(real64),intent(in)::u0,u1,theta,s0,alpha
    real(real64)::amount,mid,span,u
    real(real64),parameter::nodes(4)=[-.8611363115940525752_real64,-.3399810435848562648_real64, &
                                     .3399810435848562648_real64,.8611363115940525752_real64]
    real(real64),parameter::weights(4)=[.3478548451374538574_real64,.6521451548625461426_real64, &
                                       .6521451548625461426_real64,.3478548451374538574_real64]
    integer::q
    mid=(u0+u1)/2;span=(u1-u0)/2;amount=0
    do q=1,4
      u=mid+span*nodes(q)
      amount=amount+weights(q)*.012_real64*((.4_real64-theta+.4_real64*s0*u)/.35_real64)**alpha
    enddo
    amount=amount*span
  end function
end program
