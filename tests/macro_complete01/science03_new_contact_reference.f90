! Independent real128 raw-history counter and adaptive Simpson new-wall excess.
program new_contact_reference
  use iso_fortran_env,only:real128
  implicit none
  integer,parameter::q=real128
  real(q)::oldtime,origin,gamma,Fmat,ts,smax,alpha,range,tau,f,h,E,width,d0,tolerance
  real(q)::b(14,32),future(6,32),sn(64),sw(64),nn(32),nw(32)
  real(q)::ages(4096),coeff(4096),lo,hi,u,frac,theta,speed,dx,Af,value,error,umax
  integer::nb,nf,ns,ng,nsource,i,j,work,evaluations,accepted
  character(2048)::path,option
  call get_command_argument(1,path);call get_command_argument(2,option);read(option,*)tolerance
  open(10,file=trim(path),status='old')
  read(10,*)oldtime,origin,gamma,Fmat,ts,smax,alpha,range
  read(10,*)tau,f,h,E,width,d0
  read(10,*)nb,nf,ns,ng
  if(nb<1.or.nb>32.or.nf<1.or.nf>32.or.ns>64.or.ng>32)error stop 'Sizes'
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
  close(10);work=0;nsource=0;evaluations=0;accepted=0
  do i=1,nb
    lo=sqrt(origin-b(1,i)-(b(2,i)-b(1,i))*b(12,i))
    hi=sqrt(origin-b(1,i)-(b(2,i)-b(1,i))*b(11,i))
    do j=1,ns
      call tick();nsource=nsource+1;u=(lo+hi)/2+(hi-lo)*sn(j)/2
      frac=(origin-b(1,i)-u*u)/(b(2,i)-b(1,i));theta=b(3,i)+(b(4,i)-b(3,i))*frac
      speed=(b(8,i)*b(9,i)-b(7,i)*b(10,i))/((b(2,i)-b(1,i))*(b(9,i)+b(10,i)*frac)**2)
      dx=(hi-lo)*sw(j)*u*speed
      ages(nsource)=oldtime-origin+u*u
      coeff(nsource)=gamma/Fmat*dx*smax*((ts-theta)/range)**alpha
    enddo
  enddo
  do i=1,nf
    speed=(future(6,i)-future(5,i))/(future(2,i)-future(1,i));hi=sqrt(future(2,i)-future(1,i))
    do j=1,ng
      call tick();nsource=nsource+1;u=hi*(nn(j)+1)/2
      frac=(future(2,i)-future(1,i)-u*u)/(future(2,i)-future(1,i))
      theta=future(3,i)+(future(4,i)-future(3,i))*frac
      dx=hi*nw(j)*u*speed
      ages(nsource)=oldtime-future(2,i)+u*u
      coeff(nsource)=gamma/Fmat*dx*smax*((ts-theta)/range)**alpha
    enddo
  enddo
  if(tau<=0.or.f<=0.or.f>=1.or.width<=0.or.h>=0)error stop 'Selected unsaturated contact point'
  Af=shape(f);umax=sqrt(tau*f)
  call integrate(0._q,umax,tolerance,value,error)
  write(*,'(3(es45.34e4,1x),3(i0,1x))')value,error,tolerance,work,evaluations,accepted
contains
  subroutine tick()
    work=work+1
    if(work>20000)error stop 'Independent source work cap'
  end subroutine
  function shape(x)result(y)
    real(q),intent(in)::x
    real(q)::y,v,deficit
    integer::k
    y=0
    if(x<=0)return
    do k=1,ng
      call tick();v=(nn(k)+1)/2;deficit=d0*(1-x*(1-v*v))
      y=y+nw(k)*v*v*smax*(deficit/range)**alpha
    enddo
    y=y*x**1.5_q
  end function
  function integrand(x)result(y)
    real(q),intent(in)::x
    real(q)::y,birth,difference,gap,scaled
    integer::k
    evaluations=evaluations+1
    if(x==0)then
      gap=d0*(1-f)
    else
      birth=max(0._q,f-x*x/tau);difference=0
      do k=1,nsource
        call tick();difference=difference+coeff(k)*x*x/(sqrt(ages(k)+tau*f)+sqrt(ages(k)+tau*birth))
      enddo
      difference=difference+gamma/Fmat*width*sqrt(tau)*(Af-shape(birth))
      gap=d0*(1-f)+difference
    endif
    scaled=gamma*smax*(gap/range)**alpha/2-x*E*(-h+width/tau*x*x)
    y=2*width/tau*max(scaled,0._q)
  end function
  subroutine integrate(a,z,tol,total,err)
    real(q),intent(in)::a,z,tol
    real(q),intent(out)::total,err
    real(q)::fa,fm,fz,S
    fa=integrand(a);fm=integrand((a+z)/2);fz=integrand(z)
    S=(z-a)*(fa+4*fm+fz)/6
    call refine(a,z,fa,fm,fz,S,tol,0,total,err)
  end subroutine
  recursive subroutine refine(a,z,fa,fm,fz,S,tol,depth,total,err)
    real(q),intent(in)::a,z,fa,fm,fz,S,tol
    integer,intent(in)::depth
    real(q),intent(out)::total,err
    real(q)::m,fl,fr,Sl,Sr,delta,vl,vr,el,er
    if(depth>64)error stop 'Independent adaptive depth cap'
    m=(a+z)/2;fl=integrand((a+m)/2);fr=integrand((m+z)/2)
    Sl=(m-a)*(fa+4*fl+fm)/6;Sr=(z-m)*(fm+4*fr+fz)/6;delta=Sl+Sr-S
    if(abs(delta)<=15*tol)then
      total=Sl+Sr+delta/15;err=abs(delta)/15;accepted=accepted+1
    else
      call refine(a,m,fa,fl,fm,Sl,tol/2,depth+1,vl,el)
      call refine(m,z,fm,fr,fz,Sr,tol/2,depth+1,vr,er)
      total=vl+vr;err=el+er
    endif
  end subroutine
end program
