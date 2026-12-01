! Independent real128 anchor-age and fixed end-age material-source history.
program committed_reference
  use iso_fortran_env,only:real128
  implicit none
  integer,parameter::q=real128
  real(q)::origin,initial,F,gamma,smax,alpha,range,ts,t,value,amount,u,frac,theta,dx,speed,lo,hi,horizon
  real(q)::b(14,32),future(6,32),sn(64),sw(64),nn(32),nw(32),ages(2048),weights(2048),S0(2048)
  integer::nb,nf,ns,ng,nt,nsource,i,j,k,work
  character(2048)::path
  call get_command_argument(1,path)
  open(10,file=trim(path),status='old')
  read(10,*)origin,initial,F,gamma,smax,alpha,range,ts
  read(10,*)nb,nf,ns,ng,nt
  if(nb<1.or.nb>32.or.nf<1.or.nf>32.or.ns<1.or.ns>64.or.ng<1.or.ng>32.or.nt<1.or.nt>128)error stop 'Sizes'
  do i=1,nb
    read(10,*)b(:,i)
  enddo
  do i=1,nf
    read(10,*)future(:,i)
  enddo
  do i=1,ns
    read(10,*)sn(i),sw(i)
  enddo
  do i=1,ng
    read(10,*)nn(i),nw(i)
  enddo
  work=0;nsource=0
  do i=1,nb
    lo=sqrt(origin-b(1,i)-(b(2,i)-b(1,i))*b(12,i))
    hi=sqrt(origin-b(1,i)-(b(2,i)-b(1,i))*b(11,i))
    do j=1,ns
      call tick();nsource=nsource+1;u=(lo+hi)/2+(hi-lo)*sn(j)/2
      frac=(origin-b(1,i)-u*u)/(b(2,i)-b(1,i));theta=b(3,i)+(b(4,i)-b(3,i))*frac
      speed=(b(8,i)*b(9,i)-b(7,i)*b(10,i))/((b(2,i)-b(1,i))*(b(9,i)+b(10,i)*frac)**2)
      ages(nsource)=u*u;weights(nsource)=(hi-lo)*sw(j)*u*speed
      S0(nsource)=smax*((ts-theta)/range)**alpha
    enddo
  enddo
  do k=1,nt
    read(10,*)t
    if(t<origin)error stop 'Clock'
    amount=0
    do i=1,nsource
      call tick();amount=amount+weights(i)*gamma*S0(i)*(sqrt(t-origin+ages(i))-sqrt(ages(i)))
    enddo
    do i=1,nf
      if(future(1,i)>=t)cycle
      horizon=min(t,future(2,i));hi=sqrt(horizon-future(1,i))
      speed=(future(6,i)-future(5,i))/(future(2,i)-future(1,i))
      do j=1,ng
        call tick();u=hi*(nn(j)+1)/2
        frac=(horizon-future(1,i)-u*u)/(future(2,i)-future(1,i))
        theta=future(3,i)+(future(4,i)-future(3,i))*frac
        dx=hi*nw(j)*u*speed
        amount=amount+dx*gamma*smax*((ts-theta)/range)**alpha*sqrt(t-horizon+u*u)
      enddo
    enddo
    value=initial+amount/F
    write(*,'(2(es45.34e4,1x),i0)')t,value,work
  enddo
  close(10)
contains
  subroutine tick()
    work=work+1
    if(work>20000)error stop 'Reference work cap'
  end subroutine
end program
