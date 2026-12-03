    subroutine enclose_current_young(M,reference_allowance,midpoint,error,full_support,boxed)
      use,intrinsic::iso_fortran_env,only:real128
      real(real64),intent(in)::M,reference_allowance
      real(real64),intent(out)::midpoint,error
      logical,intent(out)::full_support,boxed
      real(real128)::eps,time_pad,E,cut,phi_lower,phi_upper,Dmax,gmin,W,lower,upper,amount_error,pad
      real(real64)::lower64,upper64
      integer::q
      midpoint=0;error=0;boxed=.false.;full_support=.false.
      if(.not.ieee_is_finite(M).or.M<0.or.reference_allowance<0.or..not.ieee_is_finite(reference_allowance))return
      if(dt<=0.or.speed<=0.or.base<=0.or.Dcoef<=0.or.A<=0.or.d<=0)return
      if(.not.tick())return
      eps=real(epsilon(1d0),real128);cut=sqrt(real(dt,real128))
      time_pad=8._real128*eps*max(1._real128,abs(real(now,real128)))
      E=max(8.e-15_real128,real(reference_allowance,real128))+2._real128*real(M,real128)*time_pad+ &
        256._real128*eps*(abs(real(Tcurrent,real128))+8.e-15_real128)
      phi_lower=real(A,real128)*max(0._real128,real(d,real128)-E)**real(alpha,real128)
      phi_upper=real(A,real128)*(real(d,real128)+real(M,real128)*real(dt,real128)+E)**real(alpha,real128)
      Dmax=2._real128*cut*real(Dcoef,real128)*(real(base,real128)+real(speed,real128)*real(dt,real128))
      pad=512._real128*eps*(abs(phi_lower)+abs(Dmax))
      gmin=max(0._real128,phi_lower-Dmax-pad)
      W=0
      do q=1,nq
        if(.not.tick())return
        W=W+real(flux_weights(q),real128)
      enddo
      lower=real(speed,real128)*cut*gmin*min(1._real128,W/2._real128)*(1._real128-512._real128*eps)
      upper=real(speed,real128)*cut*phi_upper*max(1._real128,W/2._real128)*(1._real128+512._real128*eps)
      if(.not.ieee_is_finite(lower).or..not.ieee_is_finite(upper).or.lower<0.or.upper<lower)return
      if(upper>=real(huge(1d0),real128))return
      lower64=max(0d0,nearest(real(lower,real64),-1d0));upper64=nearest(real(upper,real64),1d0)
      midpoint=real((real(lower64,real128)+real(upper64,real128))/2._real128,real64)
      error=max(midpoint-lower64,upper64-midpoint)+128*epsilon(1d0)*(abs(midpoint)+abs(upper64))
      amount_error=real(dt,real128)*(real(result%rate_cache_error_cm_per_day,real128)+real(error,real128))
      if(.not.ieee_is_finite(amount_error).or.amount_error>2.e-15_real128)then
        midpoint=0;error=0;return
      endif
      full_support=gmin>0;boxed=.true.
    end subroutine
