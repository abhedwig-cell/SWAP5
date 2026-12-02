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
  integer::old_index,panels,panel,it
  real(qp)::old_excess,old_left,old_width,fcut,aa,bb,mid,old_amount(2),fraction,x,jacobian
  logical::old_max
  character(2048)::path
  character(32)::mode
  character(32)::trace
  call get_command_argument(1,path)
  call get_command_argument(2,mode);old_max=trim(mode)=='old-max'
  call get_command_argument(3,trace)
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
  old_excess=0
  if(old_max)then
    ! Independent integration in continuous birth fraction, not native sqrt-age G.
    old_phi=A*(deficit+current_T)**alpha/(2*sqrt(now-head(2)))
    if(left(1)>0)then
      aa=old_phi-Dcoef*(flow(2)-flow(1));bb=aa+Dcoef*left(1)
      if(aa>=0)then
        old_excess=left(1)*(aa+bb)/2
      else if(bb>0)then
        old_excess=bb*bb/(2*Dcoef)
      endif
    endif
    do old_index=1,nf-1
      old_left=left(old_index);old_width=right(old_index)-old_left
      if(old_width==0)cycle
      aa=0;bb=1
      if(old_H(1.0_qp)<=0)cycle
      if(old_H(0.0_qp)>=0)then
        fcut=0
      else
        do it=1,64
          mid=(aa+bb)/2
          if(old_H(mid)>0)then
            bb=mid
          else
            aa=mid
          endif
        enddo
        fcut=(aa+bb)/2
      endif
      panels=1
      do
        old_amount=0
        do pass=1,2
          n=4*2**pass;call gauss_rule(n,gx,gw)
          do panel=1,panels
            aa=real(panel-1,qp)/panels;bb=real(panel,qp)/panels
            do j=1,n
              ! f=x^4 regularizes the fractional-power activation endpoint.
              ! This independent birth-fraction rule is distinct from native age quadrature.
              x=(aa+bb)/2+(bb-aa)*gx(j)/2
              fraction=fcut+(1-fcut)*x**4;jacobian=4*(1-fcut)*x**3
              old_amount(pass)=old_amount(pass)+(bb-aa)*gw(j)/2*max(old_H(fraction),0.0_qp)*old_width*jacobian
            enddo
          enddo
        enddo
        if(trim(trace)=='trace')write(*,*)'OLD_RESOLUTION',old_index,panels,work,old_amount,abs(old_amount(1)-old_amount(2))
        if(abs(old_amount(1)-old_amount(2))<=1e-24_qp)exit
        panels=panels*2
        if(panels>256)error stop 'independent old-source quadrature cap'
      enddo
      old_excess=old_excess+old_amount(2)
    enddo
  else if(old_margin<=0)then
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
  panels=1
  do
    amount=0
    do pass=1,2
      n=4*2**pass;call gauss_rule(n,gx,gw)
      do panel=1,panels
        aa=real(panel-1,qp)/panels;bb=real(panel,qp)/panels
        do j=1,n
          x=(aa+bb)/2+(bb-aa)*gx(j)/2
          if(old_max)then
            ! Resolve T_partial~elapsed^(3/2) at the current-frame begin.
            u=cut*(1-(1-x)**4);jacobian=4*cut*(1-x)**3
          else
            u=cut*x;jacobian=cut
          endif
          amount(pass)=amount(pass)+(bb-aa)*gw(j)/2*max(G(u),0.0_qp)*jacobian
        enddo
      enddo
    enddo
    amount=amount*speed
    if(trim(trace)=='trace')write(*,*)'YOUNG_RESOLUTION',panels,work,amount,abs(amount(1)-amount(2))
    if(.not.old_max.or.abs(amount(1)-amount(2))<=1e-24_qp)exit
    panels=panels*2
    if(panels>256)error stop 'independent young-source quadrature cap'
  enddo
  endif
  if(abs(amount(1)-amount(2))>1e-24_qp)error stop 'independent age quadrature unresolved'
  darcy=Dcoef*wet*(flow(2)-flow(1)-wet/2);rate=darcy+old_excess+amount(2)
  mr=flow(7)-flow(8)-flow(10)-flow(12)*rate;wr=flow(6)-flow(9)-flow(11)+flow(12)*rate
  write(*,'(2I8,8ES45.34E4)')work,iteration,current_T,cut,darcy,amount,rate,mr,wr
  if(old_max)write(*,'(A,ES45.34E4)')'OLD_MAX_ORACLE ',old_excess
contains
  function old_H(f) result(value)
    real(qp),intent(in)::f
    real(qp)::value,birth,seed
    birth=begin(old_index)+f*(finish(old_index)-begin(old_index))
    seed=clock(birth)
    value=A*(deficit+current_T-seed)**alpha/(2*sqrt(now-birth))- &
      Dcoef*(flow(2)-flow(1)-old_left-old_width*f)
  end function old_H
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
