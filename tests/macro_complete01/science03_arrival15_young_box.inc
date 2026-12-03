    subroutine enclose_whole_young(midpoint,error,boxed)
      use,intrinsic::iso_fortran_env,only:real128
      real(real64),intent(out)::midpoint,error
      logical,intent(out)::boxed
      real(real128)::eps,Mlo,Mhi,pad,root_age,power,Hmin,F,xc,den,jac,measure,lower,upper,amount_error
      real(real64)::lower64,upper64
      integer::qidx
      midpoint=0;error=0;boxed=.false.
      if(.not.all(ieee_is_finite([mean_lower,pending_clock_upper,uniform_mean_error,dt,speed,A,alpha,Dcoef])))return
      if(mean_lower<=0.or.pending_clock_upper<mean_lower.or.uniform_mean_error<0)return
      if(dt<=0.or.speed<=0.or.A<=0.or.Dcoef<=0.or.alpha<=.5d0.or.alpha>=1)return
      if(.not.tick())return
      eps=real(epsilon(1d0),real128)
      pad=512._real128*eps*max(real(mean_lower,real128),real(pending_clock_upper,real128))
      Mlo=max(0._real128,real(mean_lower,real128)-real(uniform_mean_error,real128)-pad)
      Mhi=real(pending_clock_upper,real128)+real(uniform_mean_error,real128)+pad
      root_age=sqrt(real(dt,real128));power=real(dt,real128)**(real(alpha,real128)+.5_real128)
      Hmin=real(A,real128)*Mlo**real(alpha,real128)- &
        2._real128*real(Dcoef,real128)*real(speed,real128)* &
        real(dt,real128)**((3._real128-2._real128*real(alpha,real128))/2._real128)
      if(Hmin<=0)return
      F=0
      do qidx=1,nq
        if(.not.tick())return
        xc=(real(flux_nodes(qidx),real128)+1._real128)/2._real128
        den=xc*xc+(1._real128-xc)**2;jac=2._real128*xc*(1._real128-xc)/den**2
        F=F+real(flux_weights(qidx),real128)/2._real128*(xc*xc/den)**(2._real128*real(alpha,real128))*jac
      enddo
      if(.not.tick())return
      measure=1._real128/(2._real128*real(alpha,real128)+1._real128)
      lower=real(speed,real128)*power*Hmin*min(F,measure)*(1._real128-2048._real128*eps)
      upper=real(speed,real128)*power*real(A,real128)*Mhi**real(alpha,real128)* &
        max(F,measure)*(1._real128+2048._real128*eps)
      if(.not.ieee_is_finite(lower).or..not.ieee_is_finite(upper).or.lower<0.or.upper<lower)return
      if(upper>=real(huge(1d0),real128))return
      lower64=max(0d0,nearest(real(lower,real64),-1d0));upper64=nearest(real(upper,real64),1d0)
      midpoint=real((real(lower64,real128)+real(upper64,real128))/2._real128,real64)
      error=max(midpoint-lower64,upper64-midpoint)+128*epsilon(1d0)*(abs(midpoint)+abs(upper64))
      amount_error=real(dt,real128)*(real(rate_error,real128)+real(error,real128))
      if(.not.ieee_is_finite(amount_error).or.amount_error>2.e-15_real128)then
        midpoint=0;error=0;return
      endif
      boxed=.true.
    end subroutine
