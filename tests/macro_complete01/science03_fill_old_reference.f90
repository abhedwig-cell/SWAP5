! Independent real128 raw birth history and contact-aligned old-wall integral.
program fill_old_reference
  use iso_fortran_env,only:real128
  use science03_reference_gauss,only:gauss_rule
  implicit none
  integer,parameter::q=real128
  real(q)::ot,origin,gamma,Fmat,ts,smax,alpha,range,Tanchor,tau,d0,z0,growth,T1,L,ab,a,Ksat,factor
  real(q)::b(14,32),frames(6,32),sn(64),sw(64),nn(32),nw(32),mn(64),mw(64),tn(64,2),tw(64,2)
  real(q)::pc(2048),pa(2048),fc(64,32),fa(64,32),point_age,point_x,point_Tb,point_dx
  real(q)::low,high,u,fraction,speed,theta,dx,birth,cut,s,value,totals(2)
  real(q)::Tpublished,Told,Lfuture,Lpast,moment,dtlast,lastspeed,amin,smin,defmin,Hmin,Hmax,Emin,Emax,darcy_min,darcy_max
  real(q)::offsetlo,offsethi,gaplo,gaphi,Alo,Ahi,startlo,starthi,tail,older
  integer::nb,nf,ns,ng,nm,nt(2),np,i,j,k,v,work,points
  character(2048)::path
  call get_command_argument(1,path);open(10,file=trim(path),status='old')
  read(10,*)ot,origin,gamma,Fmat,ts,smax,alpha,range,Tanchor,Tpublished
  read(10,*)tau,d0,z0,growth,T1,L,ab,a,Ksat,factor
  read(10,*)nb,nf,ns,ng,nm,nt
  if(nb>32.or.nf>32.or.ns>64.or.ng>32.or.nm>64.or.any(nt>64))error stop 'Sizes'
  do i=1,nb
    read(10,*)b(:,i)
  enddo
  do i=1,nf
    read(10,*)frames(:,i)
  enddo
  do i=1,ns
    read(10,*)sn(i),sw(i)
  enddo
  do i=1,ng
    read(10,*)nn(i),nw(i)
  enddo
  call gauss_rule(nm,mn,mw)
  do k=1,2
    call gauss_rule(nt(k),tn(:,k),tw(:,k))
  enddo
  close(10);work=0;points=0;np=0;totals=0
  do i=1,nb
    low=sqrt(origin-b(1,i)-(b(2,i)-b(1,i))*b(12,i))
    high=sqrt(origin-b(1,i)-(b(2,i)-b(1,i))*b(11,i))
    do j=1,ns
      call tick();np=np+1;u=(low+high)/2+(high-low)*sn(j)/2
      fraction=(origin-b(1,i)-u*u)/(b(2,i)-b(1,i));theta=b(3,i)+(b(4,i)-b(3,i))*fraction
      speed=(b(8,i)*b(9,i)-b(7,i)*b(10,i))/((b(2,i)-b(1,i))*(b(9,i)+b(10,i)*fraction)**2)
      dx=(high-low)*sw(j)*u*speed;pa(np)=u*u;pc(np)=gamma/Fmat*dx*smax*((ts-theta)/range)**alpha
    enddo
  enddo
  do i=1,nf
    high=sqrt(frames(2,i)-frames(1,i));speed=(frames(6,i)-frames(5,i))/(high*high)
    do j=1,ng
      call tick();u=high*(nn(j)+1)/2;fraction=1-u*u/(high*high)
      theta=frames(3,i)+(frames(4,i)-frames(3,i))*fraction
      dx=high*nw(j)*u*speed;fa(j,i)=u*u;fc(j,i)=gamma/Fmat*dx*smax*((ts-theta)/range)**alpha
    enddo
  enddo
  do i=1,nb
    low=sqrt(ot-b(1,i)-(b(2,i)-b(1,i))*b(12,i))
    high=sqrt(ot-b(1,i)-(b(2,i)-b(1,i))*b(11,i))
    do j=1,nm
      call tick();u=(low+high)/2+(high-low)*mn(j)/2;fraction=(ot-b(1,i)-u*u)/(b(2,i)-b(1,i))
      point_x=(b(7,i)+b(8,i)*fraction)/(b(9,i)+b(10,i)*fraction)
      speed=(b(8,i)*b(9,i)-b(7,i)*b(10,i))/((b(2,i)-b(1,i))*(b(9,i)+b(10,i)*fraction)**2)
      point_dx=(high-low)*mw(j)*u*speed;point_age=u*u;point_Tb=b(5,i)+(b(6,i)-b(5,i))*fraction
      call integrate_point()
    enddo
  enddo
  do i=1,nf
    low=sqrt(ot-frames(2,i));high=sqrt(ot-frames(1,i));speed=(frames(6,i)-frames(5,i))/(frames(2,i)-frames(1,i))
    do j=1,nm
      call tick();u=(low+high)/2+(high-low)*mn(j)/2;birth=ot-u*u
      point_x=frames(5,i)+speed*(birth-frames(1,i));point_dx=(high-low)*mw(j)*u*speed
      point_age=u*u;point_Tb=reference(birth,i);call integrate_point()
    enddo
  enddo
  Lfuture=0;Lpast=0;moment=0;dtlast=frames(2,nf)-frames(1,nf)
  lastspeed=(frames(6,nf)-frames(5,nf))/dtlast
  do i=1,np
    call tick();Lfuture=Lfuture+pc(i)/(2*sqrt(pa(i)+ot-origin))
    call tick();Lpast=Lpast+pc(i)/(2*sqrt(pa(i)+frames(1,nf)-origin))
  enddo
  do i=1,nf
    do j=1,ng
      call tick();Lfuture=Lfuture+fc(j,i)/(2*sqrt(fa(j,i)+ot-frames(2,i)))
      if(i<nf)then
        call tick();Lpast=Lpast+fc(j,i)/(2*sqrt(fa(j,i)+frames(1,nf)-frames(2,i)))
      endif
    enddo
  enddo
  do j=1,ng
    call tick();moment=moment+nw(j)*((nn(j)+1)/2)**2
  enddo
  Lfuture=Lfuture+1.5_q*gamma/Fmat*growth/sqrt(tau)*smax*(d0/range)**alpha*moment
  Lpast=Lpast+1.5_q*gamma/Fmat*lastspeed*sqrt(dtlast)*smax*((ts-frames(3,nf))/range)**alpha*moment
  Told=reference(ot,nf);offsetlo=min(0._q,Tpublished-Told);offsethi=max(0._q,Tpublished-Told)
  amin=1.e-6_q;smin=1.e-5_q;defmin=d0*(1-smin/tau)
  gaplo=defmin+offsetlo;gaphi=d0+offsethi+Lfuture*smin+Lpast*amin
  Hmin=defmin/(ab+a*defmin);Hmax=d0/(ab+a*d0)
  Emin=.12_q*Ksat*(1-(1-factor)*(d0/range)**alpha);Emax=.12_q*Ksat*(1-(1-factor)*(defmin/range)**alpha)
  darcy_min=Emin*Hmin;darcy_max=Emax*(Hmax+growth*smin/tau+lastspeed*amin)
  Alo=gamma*smax*(gaplo/range)**alpha/2;Ahi=gamma*smax*(gaphi/range)**alpha/2
  if((Ahi/darcy_min)**2>=min(amin,smin))error stop 'Independent startup support'
  startlo=lastspeed*Alo**4/(6*darcy_max**3);starthi=lastspeed*Ahi**4/(6*darcy_min**3)
  tail=gamma*smax/(2*range**alpha)*((d0+offsethi+Lfuture*smin)**alpha/sqrt(amin)+Lpast**alpha*dtlast**(alpha-.5_q))
  older=gamma*smax*((d0+max(Told,Tpublished)+Lfuture*smin-min(Tanchor,minval(b(5:6,1:nb))))/range)**alpha/(2*sqrt(dtlast))
  if(tail>=darcy_min.or.older>=darcy_min)error stop 'Independent startup outer support'
  write(*,'(7(es45.34e4,1x),2(i0,1x))')totals,totals(2)-totals(1),startlo,starthi,Lfuture,Lpast,work,points
contains
  subroutine tick()
    work=work+1
    if(work>20000)error stop 'Independent old source work cap'
  end subroutine
  function reference(t,frame)result(y)
    real(q),intent(in)::t
    integer,intent(in)::frame
    real(q)::y,dt,v,theta,fraction,partial
    integer::ii,jj
    dt=t-origin;y=Tanchor
    do ii=1,np
      call tick();y=y+pc(ii)*dt/(sqrt(pa(ii)+dt)+sqrt(pa(ii)))
    enddo
    do ii=1,frame-1
      do jj=1,ng
        call tick();y=y+fc(jj,ii)*sqrt(fa(jj,ii)+t-frames(2,ii))
      enddo
    enddo
    dt=t-frames(1,frame);partial=0
    do jj=1,ng
      call tick();v=(nn(jj)+1)/2;fraction=dt*(1-v*v)/(frames(2,frame)-frames(1,frame))
      theta=frames(3,frame)+(frames(4,frame)-frames(3,frame))*fraction
      partial=partial+nw(jj)*v*v*smax*((ts-theta)/range)**alpha
    enddo
    y=y+gamma/Fmat*(frames(6,frame)-frames(5,frame))/(frames(2,frame)-frames(1,frame))*dt**1.5_q*partial
  end function
  function difference(s)result(y)
    real(q),intent(in)::s
    real(q)::y,H,d,f,E,gap,Phi
    call tick();H=s*s;d=ab*H/(1-a*H);f=1-d/d0
    E=.12_q*Ksat*(1-(1-factor)*(d/range)**alpha);gap=d+T1-L*tau*(1-f)-point_Tb
    if(gap<=0)error stop 'Independent old deficit'
    Phi=gamma*smax*(gap/range)**alpha/(2*sqrt(point_age+tau*f))
    y=Phi-E*(z0+growth*f+H-point_x)
  end function
  subroutine integrate_point()
    real(q)::left,right,fl,fr,mid,fm,trial,ft,disc,measure,s,total
    integer::iteration,order,node
    points=points+1;left=0;right=sqrt(.1_q);fl=difference(left);fr=difference(right)
    if(fl<=0.or.fr>=0)error stop 'Independent old late signs'
    do iteration=1,64
      mid=(left+right)/2;fm=difference(mid)
      if(abs(fm)<1.e-28_q)then
        cut=mid;exit
      endif
      disc=fm*fm-fl*fr;trial=mid+(mid-left)*fm/sqrt(disc);ft=difference(trial)
      if(abs(ft)<1.e-28_q)then
        cut=trial;exit
      endif
      if(fm*ft<0)then
        if(mid<trial)then
          left=mid;fl=fm;right=trial;fr=ft
        else
          left=trial;fl=ft;right=mid;fr=fm
        endif
      else if(fl*ft<0)then
        right=trial;fr=ft
      else
        left=trial;fl=ft
      endif
    enddo
    if(iteration>64)error stop 'Independent old root cap'
    do order=1,2
      total=0
      do node=1,nt(order)
        s=cut*(tn(node,order)+1)/2;measure=2*s*ab/((1-a*s*s)**2*d0)
        total=total+tau*point_dx*cut*tw(node,order)/2*measure*max(difference(s),0._q)
      enddo
      totals(order)=totals(order)+total
    enddo
  end subroutine
end program
