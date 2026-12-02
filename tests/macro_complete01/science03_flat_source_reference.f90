! Direct raw-history reference; no endpoint counter or birth reference input.
program flat_source_reference
  use iso_fortran_env,only:real128
  implicit none
  integer,parameter::q=real128
  real(q)::gamma,smax,alpha,normal,F,theta_s,b(6,64),x(64),w(64),time,value,duration,elapsed,width,v,age,fraction,deficit,present_age
  integer::nframe,nsource,nquery,work,i,j,k
  character(2048)::filename
  call get_command_argument(1,filename)
  open(10,file=trim(filename),status='old',action='read')
  read(10,*)gamma,smax,alpha,normal,F,theta_s
  read(10,*)nframe,nsource,nquery
  if(nframe<1.or.nframe>64.or.nsource<1.or.nsource>64.or.nquery<1.or.nquery>1024)error stop 'Raw source reference sizes'
  do i=1,nframe
    read(10,*)b(:,i)
  enddo
  do i=1,nsource
    read(10,*)x(i),w(i)
  enddo
  work=0
  do k=1,nquery
    read(10,*)time
    value=0
    do i=1,nframe
      if(time<=b(1,i))exit
      duration=b(2,i)-b(1,i);elapsed=min(duration,time-b(1,i))
      width=(b(6,i)-b(5,i))*elapsed/duration
      do j=1,nsource
        work=work+1
        if(work>20000)error stop 'Raw source reference work cap'
        v=(x(j)+1)/2;age=elapsed*v*v
        fraction=(elapsed-age)/duration
        deficit=(theta_s-b(3,i))+(b(3,i)-b(4,i))*fraction
        present_age=max(0._q,time-b(2,i))+age
        value=value+width*w(j)*v*gamma*smax*(deficit/normal)**alpha/F*sqrt(present_age)
      enddo
    enddo
    write(*,'(2(ES45.34E4,1X))')time,value
  enddo
  close(10)
  write(*,'(I10,1X,I10)')work,nquery
end program
