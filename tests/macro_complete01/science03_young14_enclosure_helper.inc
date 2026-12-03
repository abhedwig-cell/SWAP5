    subroutine enclose_old_excess(ratio,base_value,extent,midpoint,error,boxed)
      use,intrinsic::iso_fortran_env,only:real128
      real(real64),intent(in)::ratio,base_value,extent
      real(real64),intent(out)::midpoint,error
      logical,intent(out)::boxed
      real(real128)::eps,time_pad,measure,Dmax,Qfac,W,WX,Bmax,amount_error
      real(real64)::Bup
      integer::q
      boxed=.false.;midpoint=0;error=0
      if(.not.ieee_is_finite(ratio).or.ratio<1.or.ratio==huge(1d0))return
      if(extent<=0.or.old_speed<=0)return
      eps=real(epsilon(1d0),real128);time_pad=8._real128*eps*max(1._real128,abs(real(now,real128)))
      W=0;WX=0
      do q=1,nq
        if(.not.tick())return
        W=W+real(flux_weights(q),real128);WX=WX+real(flux_weights(q),real128)*real(flux_nodes(q),real128)
      enddo
      if(.not.tick())return
      ! Positive quadrature of2u at any cut has a support-measure factor
      ! <=(sumw+abs(sumw*x))/2. Include continuous support measure as well.
      Qfac=max(1._real128,(W+abs(WX))/2._real128)*(1._real128+512._real128*eps)
      measure=real(extent,real128)+2._real128*real(old_speed,real128)*time_pad
      Dmax=real(Dcoef,real128)*(real(base_value,real128)+real(extent,real128)+ &
        2._real128*real(old_speed,real128)*time_pad+256._real128*eps* &
        (abs(real(macro_head_bottom_cm,real128))+abs(real(matrix_head_cm,real128))+abs(real(old_wet_end,real128))))
      if(Dmax<=0.or.measure<=0)return
      Bmax=measure*(real(ratio,real128)-1._real128)*Dmax*Qfac*(1._real128+512._real128*eps)
      if(.not.ieee_is_finite(Bmax).or.Bmax<0.or.Bmax>=real(huge(1d0),real128))return
      Bup=nearest(real(Bmax,real64),1d0);midpoint=Bup/2
      error=max(midpoint,Bup-midpoint)+128*epsilon(1d0)*abs(midpoint)
      amount_error=real(dt,real128)*(real(result%rate_cache_error_cm_per_day,real128)+real(error,real128))
      if(.not.ieee_is_finite(amount_error).or.amount_error>2.e-15_real128)then
        midpoint=0;error=0;return
      endif
      boxed=.true.
    end subroutine
