program prefix_cache_oracle
  use,intrinsic::iso_fortran_env,only:real64,real128
  implicit none
  integer,parameter::qp=real128
  real(qp),allocatable::begin(:),finish(:),theta0(:),theta1(:),left(:),right(:),nodes(:),weights(:)
  real(qp)::head(11),P,C,gamma,normal,alpha,time,T,K,initial,age,v,d,coefficient
  real(real64)::input_header(11),input_frame(4),input_geometry(4),input_point(2),discard
  integer::nd,nf,nq,nt,nquery,i,j,q,work
  character(2048)::path,query_file
  call get_command_argument(1,path);call get_command_argument(2,query_file)
  open(10,file=trim(path),status='old',action='read')
  read(10,*)nd,nf,nq,nt;read(10,*)input_header;head=real(input_header,qp)
  if(nd/=1.or.nf<2)error stop 'independent declared prefix dimensions'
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
  close(10)
  gamma=4*P/head(5)*sqrt(1-C/head(4));normal=head(7)-head(8);alpha=head(10)
  initial=head(9)*((head(7)-theta0(1))/normal)**alpha;work=0
  open(20,file=trim(query_file),status='old',action='read');read(20,*)nquery
  do q=1,nquery
    read(20,*)discard;time=real(discard,qp);T=0;K=0
    if(time<finish(nf-1).or.time>finish(nf))error stop 'independent prefix horizon'
    if(initial>0)then
      work=work+1;age=time-head(2);coefficient=gamma*initial*left(1)/head(6)
      T=T+coefficient*sqrt(age);K=K+coefficient/(2*sqrt(age))
    endif
    do i=1,nf-1
      do j=1,nq
        work=work+1
        if(work>20000)error stop 'independent joint source query cap'
        v=(nodes(j)+1)/2;age=time-finish(i)+(finish(i)-begin(i))*v*v
        d=(head(7)-theta0(i))+((head(7)-theta1(i))-(head(7)-theta0(i)))*(1-v*v)
        coefficient=gamma*(right(i)-left(i))*weights(j)*v*head(9)*(d/normal)**alpha/head(6)
        T=T+coefficient*sqrt(age);K=K+coefficient/(2*sqrt(age))
      enddo
    enddo
    write(*,'(2I8,2ES45.34E4)')q,work,T,K
  enddo
  close(20)
end program
