! Independently evaluate the selected retained-source functional in real128.
program reference_history_reference
  use iso_fortran_env,only:real128
  implicit none
  integer,parameter::q=real128
  real(q)::origin,initial,factor,gamma,smax,alpha,range,t,amount,x,f,born,theta,s0
  real(q)::b(14,32),future(6,32),nodes(8),weights(8),lo,hi,u,dx,speed,dt,age
  integer::nb,nf,nt,i,j,k,work
  character(2048)::path
  call get_command_argument(1,path)
  open(10,file=trim(path),status='old')
  read(10,*)origin,initial,factor,gamma,smax,alpha,range
  read(10,*)nb,nf,nt
  if(nb<1.or.nb>32.or.nf<1.or.nf>32.or.nt<1.or.nt>64)error stop 'Reference sizes'
  do i=1,8
    read(10,*)nodes(i),weights(i)
  enddo
  do i=1,nb
    read(10,*)b(:,i)
  enddo
  do i=1,nf
    read(10,*)future(:,i)
  enddo
  work=0
  do k=1,nt
    read(10,*)t
    if(t<origin)error stop 'Reference clock'
    amount=0
    if(t>origin)then
      do i=1,nb
        do j=1,8
          call tick()
          x=(b(13,i)+b(14,i))/2+(b(14,i)-b(13,i))*nodes(j)/2
          f=(b(7,i)-x*b(9,i))/(x*b(10,i)-b(8,i))
          born=b(1,i)+(b(2,i)-b(1,i))*f
          theta=b(3,i)+(b(4,i)-b(3,i))*f
          s0=smax*((.405_q-theta)/range)**alpha
          amount=amount+weights(j)*(b(14,i)-b(13,i))/2*gamma*s0*(sqrt(t-born)-sqrt(origin-born))
        enddo
      enddo
      do i=1,nf
        if(future(1,i)>=t)cycle
        dt=future(2,i)-future(1,i)
        lo=sqrt(max(0._q,t-future(2,i)));hi=sqrt(t-future(1,i))
        speed=(future(6,i)-future(5,i))/dt
        do j=1,8
          call tick()
          u=(lo+hi)/2+(hi-lo)*nodes(j)/2
          born=t-u*u
          theta=future(3,i)+(future(4,i)-future(3,i))*(born-future(1,i))/dt
          s0=smax*((.405_q-theta)/range)**alpha
          dx=(hi-lo)*weights(j)*u*speed
          amount=amount+dx*gamma*s0*u
        enddo
      enddo
    endif
    write(*,'(2(es45.34e4,1x),i0)')t,initial+amount/factor,work
  enddo
  close(10)
contains
  subroutine tick()
    work=work+1
    if(work>20000)error stop 'Reference work cap'
  end subroutine
end program
