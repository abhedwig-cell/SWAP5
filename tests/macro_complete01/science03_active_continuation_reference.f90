! Direct original nonlinear finite-source clock, independent real128 flux.
program active_continuation_reference
  use iso_fortran_env,only:real128
  use science03_reference_gauss,only:gauss_rule
  implicit none
  integer,parameter::qp=real128
  real(qp)::tau,d0,d1,z0,z1,duration,width,T0,gamma,smax,alpha,normal,factor,a,ab,E0,Aphi,p,qnew,speed
  real(qp)::sx(32),sw(32),vsource(32),coefficient(32),age(32),tx(64),tw(64),ax(64),aw(64)
  real(qp)::B,bulk,old_excess,new_excess,f,v,weight,H,E,z,deficit,fc,left,right,u,Tnow,Llo,Lhi,M2,M2b,delta,dmin,dmax
  real(qp)::endpoints(5),old_rate,new_rate,TT,low,high,mid,Kfirst
  integer::nsource,ntime,nage,work,source_visits,clock_queries,i,j,iteration,npanel,panel
  character(2048)::filename
  call get_command_argument(1,filename)
  open(10,file=trim(filename),status='old',action='read')
  read(10,*)tau,d0,d1,z0,z1,duration,width,T0,gamma,smax,alpha,normal,factor,a,ab,E0
  read(10,*)nsource,ntime,nage
  if(nsource<1.or.nsource>32.or.ntime<2.or.ntime>64.or.nage<2.or.nage>64)error stop 'Reference sizes'
  do i=1,nsource
    read(10,*)sx(i),sw(i)
  enddo
  close(10)
  work=0;source_visits=0;clock_queries=0
  call gauss_rule(ntime,tx,tw);call gauss_rule(nage,ax,aw)
  Aphi=gamma*smax/normal**alpha;p=alpha+1.5_qp;qnew=z1-z0;speed=width/duration
  Llo=0;Lhi=0;M2=0;M2b=0
  do i=1,nsource
    call source_tick();vsource(i)=(sx(i)+1)/2
    v=vsource(i);age(i)=duration*v*v
    coefficient(i)=width*sw(i)*v*gamma*smax*(d0*(1-v*v)/normal)**alpha/.95_qp
    Llo=Llo+coefficient(i)/(2*sqrt(age(i)+tau));Lhi=Lhi+coefficient(i)/(2*sqrt(age(i)))
    M2=M2+sw(i)*v*v;M2b=M2b+sw(i)*v*v*(1-v*v)
  enddo
  delta=abs(d1-d0);dmin=min(d0,d1);dmax=max(d0,d1)
  Lhi=Lhi+gamma/.95_qp*qnew/sqrt(tau)*(1.5_qp*smax*(dmax/normal)**alpha*M2 &
    +alpha*delta*smax/normal**alpha*dmin**(alpha-1)*M2b)
  ! Full direct time quadrature of the native constitutive Darcy/boundary law.
  B=0;bulk=0
  do i=1,ntime
    call tick();f=(tx(i)+1)/2;weight=tau*tw(i)/2
    deficit=d0+(d1-d0)*f;H=deficit/(ab+a*deficit)
    E=E0*(1-(1-factor)*(deficit/normal)**alpha);z=z0+qnew*f
    B=B+weight*.001_qp*(-.5_qp+H);bulk=bulk+weight*E*(z*z/2+H*z)
  enddo
  fc=scalar_root(1,2._qp**(-52),.02_qp,0._qp,0._qp,0._qp,0._qp)
  old_excess=0;new_excess=0
  do i=1,ntime
    v=(tx(i)+1)/2;f=fc*v**4;weight=tau*tw(i)/2*4*fc*v**3
    call rates(f,.true.,old_rate,new_rate)
    old_excess=old_excess+weight*old_rate;new_excess=new_excess+weight*new_rate
  enddo
  endpoints(1)=sqrt(fc);npanel=1
  if(endpoints(1)<.1_qp)then
    npanel=npanel+1;endpoints(npanel)=.1_qp
  endif
  if(endpoints(1)<.3_qp)then
    npanel=npanel+1;endpoints(npanel)=.3_qp
  endif
  npanel=npanel+1;endpoints(npanel)=1
  do panel=1,npanel-1
    left=endpoints(panel);right=endpoints(panel+1)
    do i=1,ntime
      u=(left+right)/2+(right-left)*tx(i)/2;f=u*u;weight=tau*(right-left)*tw(i)*u
      call rates(f,.false.,old_rate,new_rate)
      old_excess=old_excess+weight*old_rate;new_excess=new_excess+weight*new_rate
    enddo
  enddo
  TT=clock(1._qp)
  write(*,'(*(ES45.34E4,1X))')B,bulk,old_excess,new_excess,bulk+old_excess+new_excess,TT,fc,Llo,Lhi, &
    real(work,qp),real(source_visits,qp),real(clock_queries,qp)
contains
  subroutine tick()
    work=work+1
    if(work>20000)error stop 'Independent nonlinear clock work cap'
  end subroutine
  subroutine source_tick()
    call tick();source_visits=source_visits+1
  end subroutine
  function clock(ff) result(value)
    real(qp),intent(in)::ff
    real(qp)::value,elapsed,amount,dd,vv
    integer::m
    clock_queries=clock_queries+1;value=T0
    if(ff==0)return
    elapsed=tau*ff
    do m=1,nsource
      call source_tick()
      value=value+coefficient(m)*elapsed/(sqrt(age(m)+elapsed)+sqrt(age(m)))
    enddo
    amount=0
    do m=1,nsource
      call source_tick();vv=vsource(m);dd=d0+(d1-d0)*ff*(1-vv*vv)
      amount=amount+sw(m)*vv*vv*smax*(dd/normal)**alpha
    enddo
    value=value+gamma/.95_qp*qnew*sqrt(tau)*ff**1.5_qp*amount
  end function
  function fun(kind,x,ff,HH,EE,now) result(value)
    integer,intent(in)::kind
    real(qp),intent(in)::x,ff,HH,EE,now
    real(qp)::value,dd,hh1,ee1,gap,elapsed,born
    call tick()
    select case(kind)
    case(1)
      dd=d0+(d1-d0)*x;hh1=dd/(ab+a*dd);ee1=E0*(1-(1-factor)*(dd/normal)**alpha)
      gap=dd+clock(x)-T0
      value=log(Aphi)+alpha*log(gap)-log(2*sqrt(tau))-.5_qp*log(x)-log(ee1*(hh1+qnew*x))
    case(2)
      dd=d0+(d1-d0)*ff;gap=dd+(Llo+Lhi)/2*tau*x*x
      value=Aphi*gap**alpha-2*sqrt(tau)*x*EE*(HH+qnew*x*x)
    case(3)
      elapsed=tau*ff;born=min(1._qp,max(0._qp,(duration+elapsed-x*x)/duration))
      dd=d0+(d1-d0)*ff;gap=dd+now-T0*born**p
      value=Aphi*gap**alpha-2*x*EE*(HH+qnew*ff+speed*(x*x-elapsed))
    case(4)
      dd=d0+(d1-d0)*ff;born=max(0._qp,ff-x*x);gap=dd+now-clock(born)
      value=Aphi*gap**alpha-2*sqrt(tau)*x*EE*(HH+qnew*x*x)
    case default
      error stop 'Reference function selector'
    end select
  end function
  function scalar_root(kind,initial_lo,initial_hi,ff,HH,EE,now) result(value)
    integer,intent(in)::kind
    real(qp),intent(in)::initial_lo,initial_hi,ff,HH,EE,now
    real(qp)::value,lo,hi,fl,fh,mid,fm,trial,ft,square
    integer::it
    lo=initial_lo;hi=initial_hi;fl=fun(kind,lo,ff,HH,EE,now);fh=fun(kind,hi,ff,HH,EE,now)
    if(fl<=0.or.fh>=0)error stop 'Reference positive-negative bracket'
    do it=1,64
      mid=(lo+hi)/2;fm=fun(kind,mid,ff,HH,EE,now)
      if(abs(fm)<1.e-27_qp)then
        value=mid;return
      endif
      square=fm*fm-fl*fh
      if(square<=0)error stop 'Reference root square'
      trial=mid+(mid-lo)*fm/sqrt(square);ft=fun(kind,trial,ff,HH,EE,now)
      if(abs(ft)<1.e-27_qp)then
        value=trial;return
      endif
      if(fm*ft<0)then
        if(mid<trial)then
          lo=mid;fl=fm;hi=trial;fh=ft
        else
          lo=trial;fl=ft;hi=mid;fh=fm
        endif
      else if(fl*ft<0)then
        hi=trial;fh=ft
      else
        lo=trial;fl=ft
      endif
    enddo
    error stop 'Reference root iteration cap'
  end function
  subroutine rates(ff,old_active,old_value,new_value)
    real(qp),intent(in)::ff
    logical,intent(in)::old_active
    real(qp),intent(out)::old_value,new_value
    real(qp)::dd,hh1,ee1,now,upper,cut,lo,hi,mm,value,derivative,uu
    integer::m,it
    call tick();dd=d0+(d1-d0)*ff;hh1=dd/(ab+a*dd);ee1=E0*(1-(1-factor)*(dd/normal)**alpha)
    now=clock(ff);upper=sqrt(ff)
    if(fun(4,upper,ff,hh1,ee1,now)>0)then
      cut=upper
    else
      cut=scalar_root(2,0._qp,upper,ff,hh1,ee1,now)
      ! The actual nonlinear-clock curve is strictly decreasing. A cheap
      ! bounding-clock cut initializes direct physical evaluations; the Darcy
      ! derivative is a quasi-Newton slope only. The final physical residual
      ! must meet its own quota; no predictor is integrated as physical flux.
      do it=1,8
        value=fun(4,cut,ff,hh1,ee1,now)
        if(abs(value)<1.e-25_qp)exit
        derivative=-2*sqrt(tau)*ee1*(hh1+3*qnew*cut*cut)
        cut=cut-value/derivative
        if(cut<=0.or.cut>=upper)error stop 'Actual clock cut escaped bracket'
      enddo
      if(it>8)error stop 'Actual clock cut residual quota'
    endif
    new_value=0
    do m=1,nage
      uu=cut*(ax(m)+1)/2;new_value=new_value+cut*aw(m)/2*max(0._qp,fun(4,uu,ff,hh1,ee1,now))
    enddo
    new_value=new_value*qnew/sqrt(tau);old_value=0
    if(old_active)then
      lo=sqrt(tau*ff);hi=sqrt(duration+tau*ff)
      cut=scalar_root(3,lo,hi,ff,hh1,ee1,now)
      do m=1,nage
        uu=(lo+cut)/2+(cut-lo)*ax(m)/2
        old_value=old_value+(cut-lo)*aw(m)/2*max(0._qp,fun(3,uu,ff,hh1,ee1,now))
      enddo
      old_value=old_value*speed
    endif
  end subroutine
end program
