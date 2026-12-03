    subroutine enclose_current_young_cut(M,reference_allowance,midpoint,error,full_support,boxed)
      use,intrinsic::iso_fortran_env,only:real128
      real(real64),intent(in)::M,reference_allowance
      real(real64),intent(out)::midpoint,error
      logical,intent(out)::full_support,boxed
      real(real128)::eps,time_pad,E,R,Plo,Phi,rl,rh,pad,v,glo,ghi,lower,upper,amount_error
      real(real64)::lower64,upper64
      integer::q
      midpoint=0;error=0;full_support=.false.;boxed=.false.
      if(.not.all(ieee_is_finite([M,reference_allowance])))return
      if(M<0.or.reference_allowance<0.or.alpha<=0.or.alpha>1)return
      if(dt<=0.or.speed<=0.or.base<=0.or.Dcoef<=0.or.A<=0.or.d<=0)return
      if(.not.tick())return
      eps=real(epsilon(1d0),real128);R=sqrt(real(dt,real128));pad=4096._real128*eps
      time_pad=8._real128*eps*max(1._real128,abs(real(now,real128)))
      E=max(8.e-15_real128,real(reference_allowance,real128))+2._real128*real(M,real128)*time_pad+ &
        256._real128*eps*(abs(real(Tcurrent,real128))+8.e-15_real128)
      if(real(d,real128)<=E)return
      Plo=real(A,real128)*(real(d,real128)-E)**real(alpha,real128)
      Phi=real(A,real128)*(real(d,real128)+real(M,real128)*real(dt,real128)+E)**real(alpha,real128)
      ! The exact pointwise root and every original finite solver exit are
      ! enclosed: residual<=2e-20 or an eight-spacing sign bracket. The
      ! all-point amplitude interval also covers rounded birth timestamps.
      rl=max(0._real128,min(R,(Plo-2.e-20_real128)/(2._real128*real(Dcoef,real128)* &
        (real(base,real128)+real(speed,real128)*real(dt,real128))))-16._real128*eps*R)*(1._real128-pad)
      rh=min(R,max(0._real128,(Phi+2.e-20_real128)/(2._real128*real(Dcoef,real128)* &
        real(base,real128)))+16._real128*eps*R)*(1._real128+pad)
      if(.not.all(ieee_is_finite([rl,rh,Plo,Phi])).or.rl<0.or.rh<rl)return
      lower=0;upper=0
      do q=1,nq
        if(.not.tick())return
        if(flux_weights(q)<=0.or.flux_nodes(q)<=-1.or.flux_nodes(q)>=1)return
        v=(real(flux_nodes(q),real128)+1._real128)/2._real128
        glo=Plo-2._real128*rh*v*real(Dcoef,real128)*(real(base,real128)+real(speed,real128)*(rh*v)**2)
        ghi=Phi-2._real128*rl*v*real(Dcoef,real128)*(real(base,real128)+real(speed,real128)*(rl*v)**2)
        lower=lower+real(speed,real128)*rl*real(flux_weights(q),real128)/2._real128*max(0._real128,glo)
        upper=upper+real(speed,real128)*rh*real(flux_weights(q),real128)/2._real128*max(0._real128,ghi)
      enddo
      lower=max(0._real128,lower*(1._real128-pad));upper=upper*(1._real128+pad)
      if(.not.all(ieee_is_finite([lower,upper])).or.lower<0.or.upper<lower.or.upper>=real(huge(1d0),real128))return
      lower64=max(0d0,nearest(real(lower,real64),-1d0));upper64=nearest(real(upper,real64),1d0)
      midpoint=real((real(lower64,real128)+real(upper64,real128))/2._real128,real64)
      error=max(midpoint-lower64,upper64-midpoint)+128*epsilon(1d0)*(abs(midpoint)+abs(upper64))
      amount_error=real(dt,real128)*(real(result%rate_cache_error_cm_per_day,real128)+real(error,real128))
      if(.not.ieee_is_finite(amount_error).or.amount_error>2.e-15_real128)then
        midpoint=0;error=0;return
      endif
      ! The outward lower cut is intentionally below R even when clipped.
      ! Certify full support from a strict all-point amplitude/Darcy gap.
      full_support=Plo>2._real128*R*real(Dcoef,real128)*(real(base,real128)+ &
        real(speed,real128)*real(dt,real128))*(1._real128+pad)+2.e-20_real128
      boxed=.true.
    end subroutine
