program history_reference_oracle
  use,intrinsic::iso_fortran_env,only:real64,real128
  use science03_reference_gauss,only:gauss_rule
  implicit none
  integer,parameter::qp=real128
  real(qp),allocatable::front0(:,:),front1(:,:),C0(:),C1(:),begin(:),finish(:),theta0(:),theta1(:),x(:),w(:),P(:)
  real(qp)::head(11),gx(64),gw(64),query,answer(2),S0,L,elapsed,duration,v,bf,deficit,normal
  real(real64)::input_header(11),input_frame(4),input_point(2),input_query
  real(real64),allocatable::input_geometry(:),input_P(:)
  integer::nd,nf,nq,nt,i,j,id,q,pass,n,used,work
  logical::constant
  character(2048)::filename
  call get_command_argument(1,filename)
  open(10,file=trim(filename),status='old',action='read')
  read(10,*)nd,nf,nq,nt;read(10,*)input_header;head=real(input_header,qp)
  allocate(front0(nd,nf),front1(nd,nf),C0(nf),C1(nf),begin(nf),finish(nf),theta0(nf),theta1(nf),x(nq),w(nq),P(nd))
  allocate(input_geometry(4*nd),input_P(nd));read(10,*)input_P;P=real(input_P,qp)
  do i=1,nq
    read(10,*)input_point;x(i)=real(input_point(1),qp);w(i)=real(input_point(2),qp)
  enddo
  do i=1,nf
    read(10,*)input_frame
    begin(i)=real(input_frame(1),qp);finish(i)=real(input_frame(2),qp)
    theta0(i)=real(input_frame(3),qp);theta1(i)=real(input_frame(4),qp)
    read(10,*)input_geometry
    C0(i)=sum(real(input_geometry(:nd),qp));C1(i)=sum(real(input_geometry(nd+1:2*nd),qp))
    front0(:,i)=real(input_geometry(2*nd+1:3*nd),qp);front1(:,i)=real(input_geometry(3*nd+1:4*nd),qp)
  enddo
  constant=all(C0==C0(1)).and.all(C1==C0(1));normal=head(7)-head(8);used=0
  do q=1,nt
    read(10,*)input_query;query=real(input_query,qp);answer=0
    do pass=1,2
      if(pass==2.and.constant)then
        answer(2)=answer(1);cycle
      endif
      n=16*2**pass;call gauss_rule(n,gx,gw);work=0
      S0=head(9)*((head(7)-theta0(1))/normal)**head(10)
      do id=1,nd
        if(front0(id,1)==0)cycle
        answer(pass)=answer(pass)+cohort(id,head(2),0.0_qp,S0,front0(id,1),n)
      enddo
      do i=1,nf
        if(query<=begin(i))exit
        elapsed=min(query,finish(i))-begin(i);duration=finish(i)-begin(i)
        do id=1,nd
          L=(front1(id,i)-front0(id,i))*elapsed/duration
          if(L==0)cycle
          do j=1,nq
            v=(x(j)+1)/2;bf=elapsed/duration*(1-v*v)
            deficit=(head(7)-theta0(i))+((head(7)-theta1(i))-(head(7)-theta0(i)))*bf
            S0=head(9)*(deficit/normal)**head(10)
            answer(pass)=answer(pass)+cohort(id,min(query,finish(i)),elapsed*v*v,S0,L*w(j)*v,n)
          enddo
        enddo
      enddo
      used=used+work
      if(used>20000)error stop 'independent assessor work cap'
    enddo
    if(abs(answer(1)-answer(2))>1e-27_qp)error stop 'independent geometry quadrature unresolved'
    write(*,'(I8,2ES45.34E4,I8)')q,answer,used
  enddo
  close(10)
contains
  function cohort(domain,anchor,anchor_age,seed,length,order) result(amount)
    integer,intent(in)::domain,order
    real(qp),intent(in)::anchor,anchor_age,seed,length
    real(qp)::amount,a0,a1,u0,u1,du,age,fraction,volume,factor,u
    integer::k,m
    amount=0;work=work+1
    if(seed==0.or.length==0.or.P(domain)==0)return
    factor=seed*length*(4/head(5))*P(domain)/head(6)
    if(constant)then
      amount=factor*sqrt(1-C0(1)/head(4))*sqrt(query-anchor+anchor_age);return
    endif
    do k=1,nf
      if(begin(k)>=query)exit
      a0=begin(k)-anchor+anchor_age;a1=min(query,finish(k))-anchor+anchor_age
      if(a1<=0)cycle
      u0=sqrt(max(0.0_qp,a0));u1=sqrt(a1);du=(a1-max(0.0_qp,a0))/(u0+u1)
      do m=1,order
        work=work+1;u=u0+du*(gx(m)+1)/2;age=u*u
        fraction=(age-a0)/(finish(k)-begin(k));volume=C0(k)+(C1(k)-C0(k))*fraction
        amount=amount+factor*du*gw(m)/2*sqrt(1-volume/head(4))
      enddo
    enddo
  end function cohort
end program
