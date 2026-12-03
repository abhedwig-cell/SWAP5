module mod_macropore_pooled_geometry_integral
  use,intrinsic::iso_fortran_env,only:real64,real128
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  implicit none
  private
  type,public::pooled_geometry_increment_t
    logical::available=.false.
    integer::status=0,work_used=0,panels=0
    real(real128)::value=0,error_allowance=0
  end type
  public::evaluate_pooled_geometry_increment
  real(real128),parameter::gx(16)=[ &
    -0.989400934991649932596154173450332627426274071658_real128, &
    -0.944575023073232576077988415534608345091139272591_real128, &
    -0.865631202387831743880467897712393132387335384848_real128, &
    -0.755404408355003033895101194847442268353813656458_real128, &
    -0.617876244402643748446671764048791018991882217766_real128, &
    -0.458016777657227386342419442983577573540031613036_real128, &
    -0.281603550779258913230460501460496106486069490771_real128, &
    -0.0950125098376374401853193354249580631303530556891_real128, &
    0.0950125098376374401853193354249580631303530556891_real128, &
    0.281603550779258913230460501460496106486069490771_real128, &
    0.458016777657227386342419442983577573540031613036_real128, &
    0.617876244402643748446671764048791018991882217766_real128, &
    0.755404408355003033895101194847442268353813656458_real128, &
    0.865631202387831743880467897712393132387335384848_real128, &
    0.944575023073232576077988415534608345091139272591_real128, &
    0.989400934991649932596154173450332627426274071658_real128]
  real(real128),parameter::gw(16)=[ &
    0.0271524594117540948517805724560181035122673755668_real128, &
    0.0622535239386478928628438369943776942749865083529_real128, &
    0.0951585116824927848099251076022462263552635031837_real128, &
    0.124628971255533872052476282192016420144886859222_real128, &
    0.149595988816576732081501730547478548970491068208_real128, &
    0.169156519395002538189312079030359962211639473416_real128, &
    0.182603415044923588866763667969219939383556223655_real128, &
    0.189450610455068496285396723208283105146908988396_real128, &
    0.189450610455068496285396723208283105146908988396_real128, &
    0.182603415044923588866763667969219939383556223655_real128, &
    0.169156519395002538189312079030359962211639473416_real128, &
    0.149595988816576732081501730547478548970491068208_real128, &
    0.124628971255533872052476282192016420144886859222_real128, &
    0.0951585116824927848099251076022462263552635031837_real128, &
    0.0622535239386478928628438369943776942749865083529_real128, &
    0.0271524594117540948517805724560181035122673755668_real128]
contains
  subroutine evaluate_pooled_geometry_increment(age0,age1,volume0,volume1,height,diameter,wall,matrix_volume,s0, &
      tolerance,result,work_limit)
    real(real128),intent(in)::age0,age1,volume0,volume1,height,diameter,wall,matrix_volume,s0,tolerance
    type(pooled_geometry_increment_t),intent(out)::result
    integer,intent(in),optional::work_limit
    real(real128)::left(256),right(256),value(256),error(256)
    real(real128)::r0,r1,delta,du,beta,alpha,coefficient,total,remainder,mid,v0,v1,e0,e1,rounding
    integer::limit,n,worst
    logical::ok
    result=pooled_geometry_increment_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000)return
    if(.not.all(ieee_is_finite([age0,age1,volume0,volume1,height,diameter,wall,matrix_volume,s0,tolerance])))return
    if(age0<0.or.age1<=age0.or.height<=0.or.diameter<=0.or.matrix_volume<=0.or.matrix_volume>height.or. &
       wall<0.or.wall>1.or.s0<0.or.tolerance<=0.or.min(volume0,volume1)<0.or.max(volume0,volume1)>=height)return
    ! Native parameters are binary64; only their working age/volume/deficit
    ! arithmetic is extended. Bound intermediate ranges before evaluating.
    if(max(age1,height,diameter,matrix_volume,s0)>real(huge(1d0),real128))return
    if(min(height,diameter,matrix_volume)<real(nearest(0d0,1d0),real128))return
    if(s0==0.or.wall==0)then
      result%available=.true.;result%status=1;return
    endif
    r0=(height-volume0)/height;r1=(height-volume1)/height;delta=r1-r0
    du=(age1-age0)/(sqrt(age1)+sqrt(age0));beta=du/(sqrt(age1)+sqrt(age0));alpha=1-beta
    coefficient=s0*4/diameter*wall*height/matrix_volume
    if(delta==0)then
      result%work_used=1;result%value=coefficient*du*sqrt(r0)
      result%error_allowance=256*epsilon(1._real128)*abs(result%value)
      if(result%error_allowance>tolerance)then
        result%status=4;return
      endif
      result%panels=1;result%available=.true.;result%status=1;return
    endif
    call analytic_increment(total,remainder,ok)
    if(result%status==2)return
    if(ok)then
      result%value=total;result%error_allowance=remainder
      result%available=.true.;result%status=1;result%panels=1;return
    endif
    n=1;left(1)=0;right(1)=1
    call panel(left(1),right(1),value(1),error(1),ok)
    if(.not.ok)return
    do
      total=sum(value(:n));remainder=sum(error(:n))
      rounding=(256._real128+4*n)*epsilon(1._real128)*abs(total)
      result%panels=n
      if(remainder+rounding<=tolerance)exit
      if(n==256)then
        result%status=3;return
      endif
      if(rounding>=tolerance)then
        result%status=4;return
      endif
      worst=maxloc(error(:n),dim=1);mid=(left(worst)+right(worst))/2
      call panel(left(worst),mid,v0,e0,ok)
      if(.not.ok)return
      call panel(mid,right(worst),v1,e1,ok)
      if(.not.ok)return
      n=n+1;left(n)=mid;right(n)=right(worst);value(n)=v1;error(n)=e1
      right(worst)=mid;value(worst)=v0;error(worst)=e0
    enddo
    result%value=total;result%error_allowance=remainder+rounding
    result%available=.true.;result%status=1
  contains
    subroutine analytic_increment(amount,bound,available)
      real(real128),intent(out)::amount,bound
      logical,intent(out)::available
      real(real128)::small,linear,curvature,guard,a,b,c,disc,rootc,pref,term1,term2,arg0,arg1,x0,x1,scale
      available=.false.;amount=0;bound=0
      if(.not.pay())return
      small=min(r0,r1);scale=abs(coefficient*du)
      guard=4096*epsilon(1._real128)*(1+abs(delta))/sqrt(small)
      if(small<=4096*epsilon(1._real128))return
      linear=2._real128/3*(r0+r1+sqrt(r0*r1))/(sqrt(r0)+sqrt(r1))
      curvature=abs(delta*beta)/(12*sqrt(small))
      bound=scale*(curvature+guard)
      if(bound<=tolerance)then
        amount=coefficient*du*linear;available=.true.;return
      endif
      a=r0;b=delta*alpha;c=delta*beta
      if(c==0)return
      term1=((2*c+b)*sqrt(r1)-b*sqrt(r0))/(4*c)
      if(c>0)then
        rootc=sqrt(c)
        x0=2*rootc*sqrt(r0)+b;x1=2*rootc*sqrt(r1)+2*c+b
        if(min(x0,x1)<=0)return
        pref=(4*a*c-b*b)/(8*c*rootc)
        term2=pref*log(x1/x0)
      else
        disc=b*b-4*a*c
        if(disc<=0)return
        arg0=b/sqrt(disc);arg1=(2*c+b)/sqrt(disc)
        if(max(abs(arg0),abs(arg1))>=1)return
        ! Asin endpoint conditioning is part of the guard below. A near-zero
        ! void must not acquire an apparently exact primitive by cancellation.
        if(1-max(abs(arg0),abs(arg1))<=4096*epsilon(1._real128))return
        pref=disc/(8*c*sqrt(-c));term2=pref*(asin(arg1)-asin(arg0))
      endif
      if(.not.all(ieee_is_finite([term1,term2,pref])))return
      guard=4096*epsilon(1._real128)*(1+abs(term1)+abs(term2)+abs(pref))* &
        (1+1/small+1/abs(c))
      bound=scale*guard;amount=coefficient*du*(term1+term2)
      if(.not.all(ieee_is_finite([amount,bound])))return
      if(amount<0.or.bound>tolerance)return
      available=.true.
    end subroutine

    subroutine panel(l,r,amount,bound,available)
      real(real128),intent(in)::l,r
      real(real128),intent(out)::amount,bound
      logical,intent(out)::available
      real(real128)::s,t,g0,g1,small,large,q,center,rect,tail,guard,scale,sampled
      integer::k
      available=.false.;amount=0;bound=0
      if(.not.pay())return
      t=l*(alpha+beta*l);g0=(1-t)*r0+t*r1
      if(.not.pay())return
      t=r*(alpha+beta*r);g1=(1-t)*r0+t*r1
      if(min(g0,g1)<=0)return
      small=min(g0,g1);large=max(g0,g1);center=(small+large)/2
      guard=256*epsilon(1._real128)*(1+abs(delta))
      if(small<=guard)then
        result%status=4;return
      endif
      small=small-guard;large=large+guard
      q=(large-small)/(large+small)
      rect=sqrt(large)-sqrt(small)
      if(q<1)then
        ! sqrt(center)*sum binomial(1/2,k)*X(s)**k through k15 is
        ! degree30 in s, hence exact under the ideal16point Gauss rule.
        ! |X|<=q, |binomial(1/2,k)|<=1, so both integral and positive
        ! rule tails are bounded by sqrt(center)*q**16/(1-q).
        tail=min(rect,2*sqrt(center)*q**16/(1-q))
      else
        tail=rect
      endif
      sampled=0
      do k=1,16
        if(.not.pay())return
        s=(l+r)/2+(r-l)*gx(k)/2;t=s*(alpha+beta*s)
        sampled=sampled+gw(k)*sqrt((1-t)*r0+t*r1)
      enddo
      scale=abs(coefficient*du*(r-l));amount=coefficient*du*(r-l)*sampled/2
      ! Conditional real128/libquadmath guard, including the rounded
      ! tabulated nodes/weights and the positive-radicand evaluation.
      bound=scale*(tail+2048*epsilon(1._real128)*(sqrt(large)+(1+abs(delta))/sqrt(small)))
      available=.true.
    end subroutine
    logical function pay()
      result%work_used=result%work_used+1;pay=result%work_used<=limit
      if(.not.pay)result%status=2
    end function
  end subroutine
end module mod_macropore_pooled_geometry_integral
