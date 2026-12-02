! Independent real128 full new-wall bound and whole Darcy/boundary integrals.
program new_flux_reference
  use iso_fortran_env,only:real128
  use science03_reference_gauss,only:gauss_rule
  implicit none
  integer,parameter::q=real128
  real(q)::tau,target,d0,z0,gamma,smax,alpha,range,ab,a,Ksat,factor,Fmat,capacity,Rmacro,g,bhead
  real(q)::grid(33),L(32),prefix(33),an(64,2),aw(64,2),tn(64,6),tw(64,6),cuts(7)
  real(q)::growth,growth_target,hbar,P,C,Lmax,pf,pH,pE,pd,pT,maximum,speed,rate(2),total(2),bulk,bulk_target,boundary
  real(q)::s,weight,z,z_target,late,early_age,d,H,x,y
  integer::nb,na(2),nt(6),i,j,k,work,queries
  character(2048)::path
  call get_command_argument(1,path);open(10,file=trim(path),status='old')
  read(10,*)tau,target,d0,z0,gamma,smax,alpha,range,ab,a,Ksat,factor
  read(10,*)Fmat,capacity,Rmacro,g,bhead
  read(10,*)nb,na,nt
  if(nb<1.or.nb>32.or.any(na>64).or.any(nt>64))error stop 'Sizes'
  read(10,*)grid(1:nb+1)
  read(10,*)L(1:nb)
  do k=1,2
    call gauss_rule(na(k),an(:,k),aw(:,k))
  enddo
  do k=1,6
    call gauss_rule(nt(k),tn(:,k),tw(:,k))
  enddo
  close(10);work=0;queries=0;total=0;bulk=0;bulk_target=0;boundary=0;prefix(1)=0
  if(any(L(1:nb)<=0).or.alpha<=.5_q.or.alpha>=1)error stop 'Clock bound premise'
  hbar=-(1-ab/(a*d0)*log(1+a*d0/ab))/a;P=Rmacro+g*(bhead-hbar)
  growth=(P*tau-Fmat*d0)/capacity;growth_target=(P*target-Fmat*d0)/capacity
  if(growth<=0.or.growth_target<=0)error stop 'Growing source premise'
  C=gamma*smax/(2*range**alpha);Lmax=maxval(L(1:nb));speed=growth/tau
  do i=1,nb
    call tick();prefix(i+1)=prefix(i)+tau*(grid(i+1)-grid(i))*L(i)
  enddo
  late=root(1,0._q,sqrt(.1_q));early_age=root(2,0._q,sqrt(tau*.01_q))**2
  d=d0*(1-early_age/tau);H=d/(ab+a*d)
  cuts=[0._q,late,sqrt(.1_q),1._q,sqrt(5._q),sqrt(H),sqrt(d0/(ab+a*d0))]
  if(any(cuts(2:7)<=cuts(1:6)))error stop 'Time order'
  do k=1,6
    do j=1,nt(k)
      s=(cuts(k)+cuts(k+1))/2+(cuts(k+1)-cuts(k))*tn(j,k)/2
      H=s*s;pd=ab*H/(1-a*H);pf=1-pd/d0;pH=H
      pE=.12_q*Ksat*(1-(1-factor)*(pd/range)**alpha);pT=primitive(pf);maximum=sqrt(tau*pf)
      if(pf<=0.or.pf>=1)error stop 'Physical time point'
      call integrate_age(rate);queries=queries+1
      weight=tau*2*s*ab/((1-a*H)**2*d0)*(cuts(k+1)-cuts(k))*tw(j,k)/2
      total=total+weight*rate
      z=z0+growth*pf;z_target=z0+growth_target*pf
      call tick();bulk=bulk+weight*pE*(z*z/2+H*z)
      call tick();bulk_target=bulk_target+weight*target/tau*pE*(z_target*z_target/2+H*z_target)
      call tick();boundary=boundary+weight*g*(bhead+H)
    enddo
  enddo
  write(*,'(8(es45.34e4,1x),2(i0,1x))')total,total(2)-total(1),bulk,bulk_target,boundary,-late*late,early_age,work,queries
contains
  subroutine tick()
    work=work+1
    if(work>20000)error stop 'Independent new source work cap'
  end subroutine
  function primitive(f)result(y)
    real(q),intent(in)::f
    real(q)::y
    integer::i
    if(f<0.or.f>1)error stop 'Primitive support'
    if(f==0)then
      y=0;return
    endif
    i=1
    do while(i<nb)
      if(f<grid(i+1))exit
      i=i+1
    enddo
    call tick();call tick();y=prefix(i)+tau*(f-grid(i))*L(i)
  end function
  function value(x,mode)result(y)
    real(q),intent(in)::x
    integer,intent(in)::mode
    real(q)::y,d,f,H,E,gap,birth
    call tick()
    if(mode==1)then
      H=x*x;d=ab*H/(1-a*H);f=1-d/d0;E=.12_q*Ksat*(1-(1-factor)*(d/range)**alpha)
      y=C*(d+primitive(f))**alpha-sqrt(tau*f)*E*(H+growth*f)
    else if(mode==2)then
      f=x*x/tau;d=d0*(1-f);H=d/(ab+a*d);E=.12_q*Ksat*(1-(1-factor)*(d/range)**alpha)
      y=C*(d+primitive(f))**alpha-x*E*(H+growth*f)
    else
      birth=max(0._q,min(pf,pf-x*x/tau));gap=pd+pT-primitive(birth)
      if(gap<=0)error stop 'Independent new deficit'
      y=C*gap**alpha-x*pE*(pH+speed*x*x)
    endif
  end function
  function root(mode,left0,right0)result(cut)
    integer,intent(in)::mode
    real(q),intent(in)::left0,right0
    real(q)::cut,left,right,fl,fr,mid,fm,trial,ft,disc
    integer::iteration
    left=left0;right=right0;fl=value(left,mode);fr=value(right,mode)
    if(fl*fr>=0)error stop 'Independent new root signs'
    do iteration=1,64
      mid=(left+right)/2;fm=value(mid,mode)
      if(abs(fm)<1.e-28_q)then
        cut=mid;return
      endif
      disc=fm*fm-fl*fr;trial=mid+sign(1._q,fl-fr)*(mid-left)*fm/sqrt(disc);ft=value(trial,mode)
      if(abs(ft)<1.e-28_q)then
        cut=trial;return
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
    error stop 'Independent new root cap'
  end function
  subroutine integrate_age(total)
    real(q),intent(out)::total(2)
    real(q)::A0,floor,upper,derivative,nodes(160),values(160),pieces(160),cut,mid,half,u,tmp
    integer::n,ncut,i,j,k,order
    logical::simple
    A0=C*pd**alpha;floor=pE*pH-C*Lmax**alpha*(tau*pf)**(alpha-.5_q);simple=.false.
    if(floor>0)then
      upper=min(maximum,A0/floor);derivative=2*upper*C*alpha*pd**(alpha-1)*Lmax-pE*pH
      if(derivative<0)then
        simple=.true.;cut=upper
        if(value(upper,3)<0)cut=root(3,0._q,upper)
        ncut=2;pieces(1:2)=[0._q,cut]
      endif
    endif
    if(.not.simple)then
      n=0
      do i=0,64
        n=n+1;nodes(n)=maximum*i/64
      enddo
      do i=1,20
        n=n+1;nodes(n)=maximum/2._q**i
      enddo
      call sort_unique(nodes,n)
      do i=1,n
        values(i)=value(nodes(i),3)
      enddo
      ncut=2;pieces(1:2)=[0._q,maximum]
      do i=1,n-1
        if(values(i)*values(i+1)<0)then
          ncut=ncut+1;pieces(ncut)=root(3,nodes(i),nodes(i+1))
        endif
      enddo
    endif
    do i=2,nb
      if(grid(i)<pf)then
        u=sqrt(tau*(pf-grid(i)))
        if(u<pieces(2))then
          ncut=ncut+1;pieces(ncut)=u
        endif
      endif
    enddo
    call sort_unique(pieces,ncut);total=0
    do k=1,ncut-1
      mid=(pieces(k)+pieces(k+1))/2;half=(pieces(k+1)-pieces(k))/2
      if(value(mid,3)<=0)cycle
      do order=1,2
        do i=1,na(order)
          u=mid+half*an(i,order)
          total(order)=total(order)+2*speed*half*aw(i,order)*max(value(u,3),0._q)
        enddo
      enddo
    enddo
  end subroutine
  subroutine sort_unique(values,n)
    real(q),intent(inout)::values(:)
    integer,intent(inout)::n
    real(q)::key
    integer::i,j,k
    do i=2,n
      key=values(i);j=i-1
      do while(j>=1)
        if(values(j)<=key)exit
        values(j+1)=values(j);j=j-1
      enddo
      values(j+1)=key
    enddo
    k=1
    do i=2,n
      if(values(i)>values(k))then
        k=k+1;values(k)=values(i)
      endif
    enddo
    n=k
  end subroutine
end program
