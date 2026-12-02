! Independent real128 elementary primitive plus positive Gauss32/64 checks.
program material_reference_oracle
  use,intrinsic::iso_fortran_env,only:real128
  use science03_reference_gauss,only:gauss_rule
  implicit none
  integer,parameter::qp=real128
  real(qp)::t0,t1,C0,C1,height,diam,P,F,birth,S0,length,first,last,tolerance
  real(qp)::x(64),w(64),a,k,u0,u1,du,scale,v,time,volume,q(2),answer
  integer::limit,j,n,pass,work
  character(2048)::filename
  call get_command_argument(1,filename)
  open(10,file=trim(filename),status='old',action='read')
  read(10,*)t0,t1,C0,C1,height,diam,P,F
  read(10,*)birth,S0,length,first,last,tolerance,limit
  close(10)
  if(first<max(t0,birth).or.last>t1.or.last<first)error stop 'Oracle interval'
  u0=sqrt(first-birth);u1=sqrt(last-birth);du=(last-first)/(u0+u1)
  scale=S0*(4/diam)*P*length/(height*F)
  k=(C0-C1)/(height*(t1-t0));a=1-C0/height+k*(birth-t0)
  if(k==0)then
    answer=scale*sqrt(a)*du
  else if(a==0)then
    answer=scale*sqrt(k)*(last-first)/2
  else
    answer=scale*(primitive(u1)-primitive(u0))
  endif
  work=0
  do pass=1,2
    n=16*2**pass;call gauss_rule(n,x,w);q(pass)=0
    do j=1,n
      work=work+1
      if(work>20000)error stop 'Oracle work cap'
      v=du*(x(j)+1)/2;time=first+v*(2*u0+v)
      volume=C0+(C1-C0)*(time-t0)/(t1-t0)
      q(pass)=q(pass)+scale*du*w(j)/2*sqrt(1-volume/height)
    enddo
  enddo
  write(*,'(*(ES45.34E4,1X))')answer,q,a,k,real(work,qp)
contains
  function primitive(u) result(value)
    real(qp),intent(in)::u
    real(qp)::value,radical
    radical=sqrt(a+k*u*u)
    if(k<0)then
      value=(u*radical+a/sqrt(-k)*asin(u*sqrt(-k/a)))/2
    else if(a>0)then
      value=(u*radical+a/sqrt(k)*asinh(u*sqrt(k/a)))/2
    else
      value=(u*radical+a/sqrt(k)*acosh(u*sqrt(k/(-a))))/2
    endif
  end function
end program
