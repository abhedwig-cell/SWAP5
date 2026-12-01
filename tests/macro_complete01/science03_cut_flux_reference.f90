! Independent cut-aware real128 flux integration and original soil ABI.
program cut_flux_reference
  use iso_c_binding
  use iso_fortran_env,only:real128
  implicit none
  integer,parameter::q=real128
  interface
    subroutine soil_init() bind(C,name='science03_soil_init')
    end subroutine
    subroutine soil_eval(layer,h,theta,k,c) bind(C,name='science03_soil_eval')
      import c_int,c_double
      integer(c_int),value::layer
      real(c_double),value::h
      real(c_double),intent(out)::theta,k,c
    end subroutine
  end interface
  real(q)::origin,Tanchor,th0,th1,z0,z1,dt,gamma,smax,alpha,factor,range
  real(q)::ts,Fmat,area,Rin,vertical,bh,geom,M0,M1,W0,W1
  real(q)::b(14,32),sn(64),sw(64),nn(32),nw(32),pn(32),pw(32),tn(32),tw(32)
  real(q)::ages(2048),weights(2048),Sbirth(2048),lo,hi,u,frac,theta,speed0,L,sp0,moment
  real(q)::t,th,h,k,Tcur,E,z,oldA,oldB,speed,umax,event,cuts(3),a0,a1,xcut,x,phi,darcy,flux,weight,Jtotal,Btotal
  real(q)::Jpanel(2),Bpanel(2),v,gap,Tb,cut,hh,kk
  integer::nb,ns,ng,np,nt,nsource,i,j,p,ib,work,panel,first,last
  character(2048)::path,option
  call get_command_argument(1,path);call get_command_argument(2,option);read(option,*)panel
  if(panel< -1.or.panel>1)error stop 'Reference panel'
  open(10,file=trim(path),status='old')
  read(10,*)origin,Tanchor,th0,th1,z0,z1,dt,gamma,smax,alpha,factor,range
  read(10,*)ts,Fmat,area,Rin,vertical,bh,geom,M0,M1,W0,W1
  read(10,*)nb,ns,ng,np,nt
  if(nb<1.or.nb>32.or.ns<1.or.ns>64.or.ng<1.or.ng>32.or.np<1.or.np>32.or.nt<1.or.nt>32)error stop 'Sizes'
  do i=1,nb
    read(10,*)b(:,i)
  enddo
  do i=1,ns
    read(10,*)sn(i),sw(i)
  enddo
  do i=1,ng
    read(10,*)nn(i),nw(i)
  enddo
  do i=1,np
    read(10,*)pn(i),pw(i)
  enddo
  do i=1,nt
    read(10,*)tn(i),tw(i)
  enddo
  close(10);call soil_init();work=0;nsource=0;L=0
  do ib=1,nb
    lo=sqrt(origin-b(1,ib)-(b(2,ib)-b(1,ib))*b(12,ib))
    hi=sqrt(origin-b(1,ib)-(b(2,ib)-b(1,ib))*b(11,ib))
    do i=1,ns
      call tick();nsource=nsource+1;u=(lo+hi)/2+(hi-lo)*sn(i)/2
      frac=(origin-b(1,ib)-u*u)/(b(2,ib)-b(1,ib))
      theta=b(3,ib)+(b(4,ib)-b(3,ib))*frac
      speed0=(b(8,ib)*b(9,ib)-b(7,ib)*b(10,ib))/((b(2,ib)-b(1,ib))*(b(9,ib)+b(10,ib)*frac)**2)
      ages(nsource)=u*u;weights(nsource)=(hi-lo)*sw(i)*u*speed0
      Sbirth(nsource)=smax*((ts-theta)/range)**alpha
      L=L+weights(nsource)*gamma*Sbirth(nsource)/(2*Fmat*u)
    enddo
  enddo
  speed=(z1-z0)/dt;sp0=smax*((ts-th0)/range)**alpha;moment=0
  do i=1,ng
    moment=moment+nw(i)*((nn(i)+1)/2)**2
  enddo
  L=L+1.5_q*gamma/Fmat*speed*sqrt(dt)*sp0*moment
  event=solve(3,0._q,sqrt(dt));cuts=[0._q,event,sqrt(dt)]
  first=1;last=2
  if(panel>=0)then
    first=panel+1;last=first
  endif
  Jpanel=0;Bpanel=0
  do p=first,last
    do i=1,nt
      u=(cuts(p)+cuts(p+1))/2+(cuts(p+1)-cuts(p))*tn(i)/2;t=u*u
      th=th0+(th1-th0)*t/dt;call inverse(th,h,k)
      E=geom*k*(1-(1-factor)*((ts-th)/range)**alpha);Tcur=theory(t);z=z0+speed*t;flux=0
      do ib=1,nb
        oldB=(b(6,ib)-b(5,ib))/(b(2,ib)-b(1,ib))
        oldA=ts-th+Tcur-b(5,ib)-oldB*(origin+t-b(1,ib))
        a0=origin+t-b(1,ib)-(b(2,ib)-b(1,ib))*b(12,ib)
        a1=origin+t-b(1,ib)-(b(2,ib)-b(1,ib))*b(11,ib)
        lo=sqrt(a0);hi=sqrt(a1)
        if(cross(1,lo)<=0)then
          cut=lo
        else if(cross(1,hi)>=0)then
          cut=hi
        else
          cut=solve(1,lo,hi)
        endif
        xcut=position(cut);phi=0
        if(cut>lo)then
          do j=1,np
            call tick();v=(lo+cut)/2+(cut-lo)*pn(j)/2
            frac=(origin+t-b(1,ib)-v*v)/(b(2,ib)-b(1,ib))
            speed0=(b(8,ib)*b(9,ib)-b(7,ib)*b(10,ib))/((b(2,ib)-b(1,ib))*(b(9,ib)+b(10,ib)*frac)**2)
            phi=phi+(cut-lo)*pw(j)/2*gamma*smax*((oldA+oldB*v*v)/range)**alpha*speed0
          enddo
        endif
        darcy=E*((z-h)*(xcut-b(13,ib))-(xcut*xcut-b(13,ib)**2)/2)
        flux=flux+phi+darcy
      enddo
      umax=sqrt(t)
      if(cross(2,umax)>=0)then
        cut=umax
      else
        lo=gamma*smax*((ts-th)/range)**alpha/(2*E*(-h+speed*t))
        hi=min(umax,gamma*smax*((ts-th+L*t)/range)**alpha/(2*E*(-h)))
        cut=solve(2,lo,hi)
      endif
      phi=0
      do j=1,np
        call tick();v=cut*(pn(j)+1)/2;Tb=theory(t-v*v)
        phi=phi+cut*pw(j)/2*gamma*speed*smax*((ts+Tcur-Tb-th)/range)**alpha
      enddo
      darcy=E*speed*(-h*(t-cut*cut)+speed*(t*t-cut**4)/2)
      weight=(cuts(p+1)-cuts(p))*tw(i)*u
      Jpanel(p)=Jpanel(p)+weight*(flux+phi+darcy)
      Bpanel(p)=Bpanel(p)+weight*vertical*(bh-h)
    enddo
  enddo
  Jtotal=sum(Jpanel);Btotal=sum(Bpanel)
  write(*,'(6(es45.34e4,1x),i0)')event*event,Jtotal,Btotal,theory(dt),M1-M0-Btotal-Jtotal,W1-W0-Rin*dt+Jtotal,work
contains
  subroutine tick()
    work=work+1
    if(work>20000)error stop 'Reference work cap'
  end subroutine
  subroutine inverse(wanted,head,cond)
    real(q),intent(in)::wanted
    real(q),intent(out)::head,cond
    real(c_double)::left,right,trial,tt,kk,cc
    integer::iter
    left=-100._c_double;right=0._c_double
    do iter=1,64
      trial=(left+right)/2;call tick();call soil_eval(1_c_int,trial,tt,kk,cc)
      if(abs(real(tt,q)-wanted)<2.e-16_q)exit
      if(real(tt,q)>wanted)then
        right=trial
      else
        left=trial
      endif
    enddo
    if(iter>64)error stop 'Reference inverse cap'
    head=real(trial,q);cond=real(kk,q)
  end subroutine
  function theory(elapsed) result(value)
    real(q),intent(in)::elapsed
    real(q)::value,amount,vv,uu,beta,theta_birth,dxx
    integer::l
    value=Tanchor
    if(elapsed<=0)return
    amount=0
    do l=1,nsource
      call tick();amount=amount+weights(l)*gamma*Sbirth(l)*(sqrt(elapsed+ages(l))-sqrt(ages(l)))
    enddo
    do l=1,ng
      call tick();vv=(nn(l)+1)/2;uu=sqrt(elapsed)*vv;beta=elapsed-uu*uu
      theta_birth=th0+(th1-th0)*beta/dt;dxx=nw(l)*speed*elapsed*vv
      amount=amount+dxx*gamma*smax*((ts-theta_birth)/range)**alpha*uu
    enddo
    value=Tanchor+amount/Fmat
  end function
  function position(v) result(xx)
    real(q),intent(in)::v
    real(q)::xx,ff
    ff=(origin+t-b(1,ib)-v*v)/(b(2,ib)-b(1,ib))
    xx=(b(7,ib)+b(8,ib)*ff)/(b(9,ib)+b(10,ib)*ff)
  end function
  function cross(kind,v) result(value)
    integer,intent(in)::kind
    real(q),intent(in)::v
    real(q)::value,elapsed,hh,kk,theta,ee,localgap
    call tick()
    if(kind==1)then
      value=gamma*smax*((oldA+oldB*v*v)/range)**alpha/(2*v)-E*(z-h-position(v))
    else if(kind==2)then
      elapsed=max(0._q,t-v*v)
      value=gamma*smax*((ts+Tcur-theory(elapsed)-th)/range)**alpha/2-v*E*(-h+speed*v*v)
    else
      if(v==0)then
        value=gamma*smax*((ts-th0)/range)**alpha/2
      else
        elapsed=min(dt,v*v);theta=th0+(th1-th0)*elapsed/dt;call inverse(theta,hh,kk)
        ee=geom*kk*(1-(1-factor)*((ts-theta)/range)**alpha);localgap=ts-theta+theory(elapsed)-Tanchor
        value=gamma*smax*(localgap/range)**alpha/2-v*ee*(-hh+speed*elapsed)
      endif
    endif
  end function
  function solve(kind,left,right) result(root)
    integer,intent(in)::kind
    real(q),intent(in)::left,right
    real(q)::root,a,b0,fa,fb,mid,fm,trial,ft
    integer::iter
    a=left;b0=right;fa=cross(kind,a);fb=cross(kind,b0)
    if(fa<=0.or.fb>=0)error stop 'Reference root signs'
    do iter=1,64
      mid=(a+b0)/2;fm=cross(kind,mid)
      if(abs(fm)<2.e-15_q)then
        root=mid;return
      endif
      trial=mid+(mid-a)*fm/sqrt(fm*fm-fa*fb)
      if(trial<=a.or.trial>=b0)error stop 'Reference root update'
      ft=cross(kind,trial)
      if(abs(ft)<2.e-15_q.or.b0-a<1.e-13_q)then
        root=trial;return
      endif
      if(fm*ft<0)then
        if(mid<trial)then
          a=mid;fa=fm;b0=trial;fb=ft
        else
          a=trial;fa=ft;b0=mid;fb=fm
        endif
      else if(fa*ft<0)then
        b0=trial;fb=ft
      else
        a=trial;fa=ft
      endif
    enddo
    error stop 'Reference root iteration cap'
  end function
end program
