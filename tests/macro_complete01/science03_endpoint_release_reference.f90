! Direct real128 original max-law endpoint integral with nonlinear birth clock.
program endpoint_release_reference
  use iso_fortran_env,only:real128
  use science03_reference_gauss,only:gauss_rule
  implicit none
  integer,parameter::qp=real128
  real(qp)::tau,d,z0,gamma,smax,alpha,normal,factor,a,ab,E0,z1,sx(64),sw(64),ax(64),aw(64)
  real(qp)::Aphi,K,power,q,H,E,B,Jd,Phi,top,width,oldexcess,newexcess,lo,hi,mid,cut,u,v
  integer::ns,na,i,iteration,work
  character(2048)::filename
  call get_command_argument(1,filename)
  open(10,file=trim(filename),status='old',action='read')
  read(10,*)tau,d,z0,gamma,smax,alpha,normal,factor,a,ab,E0,z1
  read(10,*)ns,na
  if(ns<1.or.ns>64.or.na<2.or.na>64.or.min(tau,d)<=0)error stop 'Endpoint reference domain'
  do i=1,ns
    read(10,*)sx(i),sw(i)
  enddo
  close(10)
  call gauss_rule(na,ax,aw);work=0;Aphi=gamma*smax/normal**alpha;power=alpha+1.5_qp;q=z1-z0;K=0
  do i=1,ns
    call tick();v=(sx(i)+1)/2;K=K+sw(i)*v*v*(1-v*v)**alpha
  enddo
  K=K*Aphi/.95_qp*q*sqrt(tau)*d**alpha
  H=d/(ab+a*d);E=E0*(1-(1-factor)*(d/normal)**alpha);B=.001_qp*(-.5_qp+H)
  Jd=E*(z1*z1/2+H*z1);Phi=Aphi*(d+K)**alpha/(2*sqrt(tau));top=Phi-E*(H+q)
  width=min(z0,max(0._qp,top/E));oldexcess=top*width-E*width*width/2
  lo=0;hi=1
  if(difference(hi)>0)then
    cut=1
  else
    do iteration=1,64
      mid=(lo+hi)/2
      if(difference(mid)>0)then
        lo=mid
      else
        hi=mid
      endif
    enddo
    cut=(lo+hi)/2
  endif
  newexcess=0
  do i=1,na
    u=cut*(ax(i)+1)/2;newexcess=newexcess+cut*aw(i)/2*max(difference(u),0._qp)
  enddo
  newexcess=newexcess*q/sqrt(tau)
  write(*,'(*(ES45.34E4,1X))')B,Jd+oldexcess+newexcess,K,oldexcess,newexcess,Jd,-H,real(work,qp),cut
contains
  subroutine tick()
    work=work+1
    if(work>20000)error stop 'Endpoint reference work budget'
  end subroutine
  function difference(uu) result(value)
    real(qp),intent(in)::uu
    real(qp)::value,born,gap
    call tick();born=1-uu*uu;gap=d+K*(1-born**power)
    value=Aphi*gap**alpha-2*sqrt(tau)*uu*E*(H+q*uu*uu)
  end function
end program
