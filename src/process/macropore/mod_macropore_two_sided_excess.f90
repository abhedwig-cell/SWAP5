! Experimental source-only enclosure. The caller owns the physical L/M/E
! certificate. Internal real128 arithmetic and conservative real64-scale
! elementary pads are conditional finite bounds, not a formal libm proof.
module mod_macropore_two_sided_excess
  use,intrinsic::iso_fortran_env,only:real64,real128
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_excess_enclosure,only:excess_enclosure_result_t
  implicit none
  private
  type,public::two_sided_excess_report_t
    integer::cut_iterations(2)=0,node_boxes=0
    real(real64)::lower=0,upper=0,cut_lower=0,cut_upper=0
  end type
  public::enclose_two_sided_past_excess
contains
  subroutine enclose_two_sided_past_excess(bounds_valid,lower_clock,upper_clock,gap_error,amplitude,alpha, &
      speed,tau,span,base,dc,nodes,weights,dt,nframes,result,report,work_limit)
    logical,intent(in)::bounds_valid
    real(real64),intent(in)::lower_clock,upper_clock,gap_error,amplitude,alpha,speed,tau,span,base,dc, &
      nodes(:),weights(:),dt
    integer,intent(in)::nframes,work_limit
    type(excess_enclosure_result_t),intent(out)::result
    type(two_sided_excess_report_t),intent(out)::report
    real(real128)::l,m,e,amp,al,v,t,s,bs,d,a,b,q,pad,total,qa,qb,qc,scale,sgn,mc,rho,margin,slope
    real(real128)::cutl,cuth,cutpad,map_pad,pl,pu,ul,ur,glo,ghi,lo,hi,mid,err,phimax,hmax,allowance
    real(real128)::wl,wu,fraction,xlo,xhi,derivative_upper,gap
    real(real64)::mid64,err64,upper64
    integer::i,k
    logical::alive
    result=excess_enclosure_result_t();report=two_sided_excess_report_t();alive=.true.
    if(work_limit<1.or.work_limit>20000)return
    if(.not.tick(1))return
    if(.not.bounds_valid.or.nframes<1.or.nframes>20000)return
    if(.not.all(ieee_is_finite([lower_clock,upper_clock,gap_error,amplitude,alpha,speed,tau,span,base,dc,dt])))return
    if(min(lower_clock,amplitude,speed,tau,span,dc,dt)<=0.or.gap_error<0.or.base<0)return
    if(upper_clock<lower_clock.or.alpha<=.5d0.or.alpha>=1)return
    if(size(nodes)<1.or.size(nodes)>64.or.size(weights)/=size(nodes))return
    l=real(lower_clock,real128);m=real(upper_clock,real128);e=real(gap_error,real128)
    amp=real(amplitude,real128);al=real(alpha,real128);v=real(speed,real128)
    t=real(tau,real128);s=real(span,real128);bs=real(base,real128);d=real(dc,real128)
    ! The finite-input real128 products stay inside its exponent range even
    ! for extreme binary64 inputs. Publication additionally requires real64.
    pad=256*real(epsilon(1d0),real128)
    total=0
    do i=1,size(nodes)
      if(.not.tick(1))return
      if(.not.ieee_is_finite(nodes(i)).or..not.ieee_is_finite(weights(i)))return
      if(abs(nodes(i))>=1.or.weights(i)<=0)return
      total=total+real(weights(i),real128)
    enddo
    if(abs(total-2)>32*size(nodes)*real(epsilon(1d0),real128))return
    if(.not.tick(1))return
    if(l*t-e<=pad*(l*t+e))return
    a=sqrt(t);b=sqrt(t+s);q=bs-v*t
    if(b<=a.or.q<=pad*(abs(bs)+v*t))return
    do k=1,2
      if(.not.tick(1))return
      mc=l;sgn=-1
      if(k==2)then
        mc=m;sgn=1
      endif
      qa=mc*v*(2*al-3);qb=mc*q*(2*al-1)-3*v*sgn*e;qc=-sgn*e*q
      scale=abs(qa)*t*t+abs(qb)*t+abs(qc)
      if(qa>=0.or.2*qa*t+qb>=-pad*(2*abs(qa)*t+abs(qb)))return
      if(qa*t*t+qb*t+qc>=-pad*scale)return
    enddo
    rho=max(1.0_real128,bs/(v*t));margin=2-rho*max(0.0_real128,2*al*m/l-1)
    if(margin<=pad*(2+rho*(2*al*m/l+1)))return
    slope=2*d*v*t*margin
    phimax=amp*(m*b*b+e)**al;hmax=H(b)
    if(.not.tick(2))return
    cutpad=2*(2e-20_real128+pad*(phimax+abs(hmax)))/slope+ &
      16*real(spacing(real(b,real64)),real128)
    call cut(l,-1.0_real128,cutl,report%cut_iterations(1))
    if(.not.alive)return
    call cut(m,1.0_real128,cuth,report%cut_iterations(2))
    if(.not.alive)return
    do k=1,2
      if(.not.tick(2))return
      mc=l;sgn=-1;mid=cutl
      if(k==2)then
        mc=m;sgn=1;mid=cuth
      endif
      ul=max(a,mid-cutpad);ur=min(b,mid+cutpad)
      if(mc*ul*ul*(2*al-1)+sgn*e<=pad*(mc*ul*ul*(2*al-1)+e))return
      gap=mc*ur*ur+sgn*e
      derivative_upper=2*al*amp*mc*ur*gap**(al-1)-2*d*(bs+v*(3*ul*ul-t))
      if(derivative_upper>=-slope/2-pad*(abs(derivative_upper)+slope))return
    enddo
    cutl=max(a,cutl-cutpad);cuth=min(b,cuth+cutpad)
    if(cutl>cuth)return
    map_pad=16*real(epsilon(1d0),real128)*b
    if(map_pad>=a/4)return
    wl=max(0.0_real128,cutl-a-map_pad);wu=max(0.0_real128,cuth-a+map_pad)
    lo=0;hi=0
    do i=1,size(nodes)
      if(.not.tick(4))return
      fraction=(real(nodes(i),real128)+1)/2
      ul=max(a-map_pad,a+(cutl-a)*fraction-map_pad)
      ur=min(b+map_pad,a+(cuth-a)*fraction+map_pad)
      xlo=max(t,min(t+s,ul*ul));xhi=max(t,min(t+s,ur*ur))
      pl=amp*(l*xlo-e)**al;pu=amp*(m*xhi+e)**al
      glo=max(pl*(1-pad)-H(ur)-pad*abs(H(ur)),0.0_real128)
      ghi=max(pu*(1+pad)-H(ul)+pad*abs(H(ul)),0.0_real128)
      if(ghi<glo)return
      lo=lo+v*wl*real(weights(i),real128)/2*glo
      hi=hi+v*wu*real(weights(i),real128)/2*ghi
      report%node_boxes=report%node_boxes+1
    enddo
    ! Include mapping, accumulation, and the original evaluation-width error.
    allowance=pad*v*(b-a+map_pad)*(phimax+abs(hmax))
    lo=max(0.0_real128,lo-allowance);hi=hi+allowance
    if(.not.tick(1))return
    if(.not.ieee_is_finite(lo).or..not.ieee_is_finite(hi))return
    if(hi>=real(huge(1d0),real128)*(1-pad).or.hi<lo)return
    if(real(dt,real128)*(hi-lo)>1e-15_real128/real(nframes,real128))then
      result%valid=.true.;result%status=1
      return
    endif
    mid=(hi+lo)/2;err=(hi-lo)/2
    ! Explicit outward conversion, including rounded midpoint displacement.
    mid64=real(mid,real64)
    err=err+abs(real(mid64,real128)-mid)
    if(err>real(huge(1d0),real128))return
    err64=nearest(real(err,real64),1d0);upper64=nearest(real(hi,real64),1d0)
    result%midpoint=mid64;result%error=err64;result%upper=upper64
    report%lower=max(0d0,nearest(real(lo,real64),-1d0));report%upper=result%upper
    report%cut_lower=nearest(real(cutl,real64),-1d0);report%cut_upper=nearest(real(cuth,real64),1d0)
    result%valid=.true.;result%selected=.true.;result%status=1
  contains
    logical function tick(n) result(ok)
      integer,intent(in)::n
      result%work_used=result%work_used+n;ok=result%work_used<=work_limit
      if(.not.ok)then
        result%work_used=min(result%work_used,work_limit+1);result%status=2;alive=.false.
      endif
    end function
    real(real128) function H(u) result(value)
      real(real128),intent(in)::u
      value=2*u*d*(bs+v*(u*u-t))
    end function
    real(real128) function G(u,clock,sign) result(value)
      real(real128),intent(in)::u,clock,sign
      value=0
      if(.not.tick(2))return
      value=amp*(clock*u*u+sign*e)**al-H(u)
    end function
    subroutine cut(clock,sign,value,iterations)
      real(real128),intent(in)::clock,sign
      real(real128),intent(out)::value
      integer,intent(out)::iterations
      real(real128)::left,right,p,y
      iterations=0;value=0
      y=G(a,clock,sign)
      if(.not.alive)return
      if(y<=0)then
        value=a;return
      endif
      y=G(b,clock,sign)
      if(.not.alive)return
      if(y>=0)then
        value=b;return
      endif
      left=a;right=b
      do iterations=1,64
        p=left+(right-left)/2;y=G(p,clock,sign)
        if(.not.alive)return
        if(y>0)then
          left=p
        else
          right=p
        endif
      enddo
      iterations=64;value=(left+right)/2
    end subroutine
  end subroutine
end module
