program growing_exchange_oracle
  use,intrinsic::iso_fortran_env,only:real64,real128
  use science03_reference_gauss,only:gauss_rule
  implicit none
  integer,parameter::qp=real128
  real(qp),allocatable::begin(:),finish(:),theta0(:),theta1(:),left(:),right(:),nodes(:),weights(:)
  real(qp)::head(11),flow(12),P,C,current_T,gamma,Dcoef,alpha,normal,deficit,A,now,dt,speed,base,wet
  real(qp)::lo,hi,fl,fh,trial,ft,cut,gx(16),gw(16),amount(2),u,rate,darcy,mr,wr,old_margin,old_phi,birth_T
  real(real64)::input_header(11),input_flow(12),input_frame(4),input_geometry(4),input_point(2),discard
  integer::nd,nf,nq,nt,nflux,i,j,n,pass,work,iteration
  character(2048)::path
  call get_command_argument(1,path)
  open(10,file=trim(path),status='old',action='read')
  read(10,*)nd,nf,nq,nt;read(10,*)input_header;head=real(input_header,qp)
  if(nd/=1)error stop 'independent declared single-domain context'
  read(10,*)discard;P=real(discard,qp)
  allocate(begin(nf),finish(nf),theta0(nf),theta1(nf),left(nf),right(nf),nodes(nq),weights(nq))
  do i=1,nq
    read(10,*)input_point;nodes(i)=real(input_point(1),qp);weights(i)=real(input_point(2),qp)
  enddo
  do i=1,nf
    read(10,*)input_frame
    begin(i)=real(input_frame(1),qp);finish(i)=real(input_frame(2),qp)
    theta0(i)=real(input_frame(3),qp);theta1(i)=real(input_frame(4),qp)
    read(10,*)input_geometry
    if(i==1)C=real(input_geometry(1),qp)
    if(any(real(input_geometry(:2),qp)/=C))error stop 'independent fixed geometry contract'
    left(i)=real(input_geometry(3),qp);right(i)=real(input_geometry(4),qp)
  enddo
  do i=1,nt
    read(10,*)discard
  enddo
  read(10,*)input_flow;flow=real(input_flow,qp);read(10,*)nflux
  do i=1,nflux
    read(10,*)input_point
  enddo
  close(10)
  work=0;now=head(1);alpha=head(10);normal=head(7)-head(8);deficit=head(7)-theta1(nf)
  gamma=4*P/head(5)*sqrt(1-C/head(4));A=gamma*head(9)/normal**alpha
  Dcoef=flow(3)*flow(4)*8*P/head(5)**2*(1-(1-flow(5))*(deficit/normal)**alpha)
  dt=finish(nf)-begin(nf);speed=(right(nf)-left(nf))/dt;wet=right(nf)
  base=flow(2)-flow(1)-wet;current_T=clock(now)
  old_margin=Dcoef*(flow(2)-flow(1)-left(nf))-A*(deficit+current_T)**alpha/(2*sqrt(dt))
  if(old_margin<=0)then
    old_phi=0
    if(left(1)>0)old_phi=A*(deficit+current_T)**alpha/(2*sqrt(now-head(2)))
    do i=1,nf-1
      if(right(i)==left(i))cycle
      birth_T=clock(begin(i))
      old_phi=max(old_phi,A*(deficit+current_T-birth_T)**alpha/(2*sqrt(now-finish(i))))
    enddo
    old_margin=Dcoef*(flow(2)-flow(1)-left(nf))-old_phi
    if(old_margin<=0)error stop 'independent per-birth-frame old-support Darcy bound'
  endif
  if(right(nf)==left(nf))then
    cut=0;iteration=0;amount=0
  else
  lo=0;hi=sqrt(dt);fl=A*deficit**alpha;fh=G(hi)
  if(fh>=0)then
    cut=hi;iteration=0
  else
    cut=0
    ! Bracketed secant, independent of the native midpoint/Ridder update.
    do iteration=1,64
      trial=(lo*fh-hi*fl)/(fh-fl);ft=G(trial)
      if(abs(ft)<1e-30_qp)then
        cut=trial;exit
      endif
      if(ft>0)then
        lo=trial;fl=ft
      else
        hi=trial;fh=ft
      endif
    enddo
    if(cut==0)error stop 'independent cut iteration cap'
  endif
  amount=0
  do pass=1,2
    n=4*2**pass;call gauss_rule(n,gx,gw)
    do j=1,n
      u=cut*(gx(j)+1)/2;amount(pass)=amount(pass)+cut*gw(j)/2*max(G(u),0.0_qp)
    enddo
  enddo
  amount=amount*speed
  endif
  if(abs(amount(1)-amount(2))>1e-24_qp)error stop 'independent age quadrature unresolved'
  darcy=Dcoef*wet*(flow(2)-flow(1)-wet/2);rate=darcy+amount(2)
  mr=flow(7)-flow(8)-flow(10)-flow(12)*rate;wr=flow(6)-flow(9)-flow(11)+flow(12)*rate
  write(*,'(2I8,8ES45.34E4)')work,iteration,current_T,cut,darcy,amount,rate,mr,wr
contains
  function clock(time) result(value)
    real(qp),intent(in)::time
    real(qp)::value,elapsed,span,width,v,f,d,initial
    integer::k,m
    work=work+1
    if(work>20000)error stop 'independent source-work cap'
    initial=head(9)*((head(7)-theta0(1))/normal)**alpha
    value=gamma*initial*left(1)/head(6)*sqrt(time-head(2))
    do k=1,nf
      if(time<=begin(k))exit
      span=finish(k)-begin(k);elapsed=min(time,finish(k))-begin(k);width=(right(k)-left(k))*elapsed/span
      if(width==0)cycle
      do m=1,nq
        work=work+1
        if(work>20000)error stop 'independent source-work cap'
        v=(nodes(m)+1)/2;f=elapsed/span*(1-v*v)
        d=(head(7)-theta0(k))+((head(7)-theta1(k))-(head(7)-theta0(k)))*f
        value=value+gamma/head(6)*width*weights(m)*v*head(9)*(d/normal)**alpha*sqrt(time-min(time,finish(k))+elapsed*v*v)
      enddo
    enddo
  end function clock
  function G(root_age) result(value)
    real(qp),intent(in)::root_age
    real(qp)::value,Tbirth
    Tbirth=clock(now-root_age*root_age)
    value=A*(deficit+current_T-Tbirth)**alpha-2*root_age*Dcoef*(base+speed*root_age*root_age)
  end function G
end program
