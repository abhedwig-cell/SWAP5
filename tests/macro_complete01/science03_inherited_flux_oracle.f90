program inherited_flux_oracle
  use,intrinsic::iso_fortran_env,only:real64,real128
  use science03_reference_gauss,only:gauss_rule
  implicit none
  integer,parameter::qp=real128
  real(qp),allocatable::x(:),w(:)
  real(real64)::pair(2),data(7)
  real(qp)::dt,h,theta,k,w0,width,wet,ts,tr,smax,alpha,P,C,F,diam,shape,parallel
  real(qp)::gamma,A,Dcoef,d,M,T,phi,ycut,old_max,old_darcy,old_excess,old_excess2,darcy
  real(qp)::lo,hi,u,cut,gx(16),gw(16),amount(2),gval,total,base,hp
  integer::nq,nflux,ncases,i,j,icase,pass,n,iteration,work,panels,panel
  character(2048)::path,mode
  call get_command_argument(1,path)
  call get_command_argument(2,mode)
  open(10,file=trim(path),status='old',action='read')
  read(10,*)nq;allocate(x(nq),w(nq))
  do i=1,nq
    read(10,*)pair;x(i)=real(pair(1),qp);w(i)=real(pair(2),qp)
  enddo
  read(10,*)nflux
  do i=1,nflux
    read(10,*)pair
  enddo
  ts=real(.405d0,qp);tr=real(.055d0,qp);smax=real(2.129973435840454d0,qp)
  alpha=real(.7873493975544719d0,qp);P=1;C=real(.05d0,qp);F=real(.95d0,qp)
  diam=10;shape=real(1.5d0,qp);parallel=real(.33d0,qp)
  read(10,*)ncases
  do icase=1,ncases
    if(trim(mode)=='generic')then
      read(10,*)data
    else
      read(10,*)data(:6)
      data(7)=data(5)+data(6)
    endif
    dt=real(data(1),qp);h=real(data(2),qp);theta=real(data(3),qp)
    k=real(data(4),qp);w0=real(data(5),qp);width=real(data(6),qp);wet=w0+width
    hp=real(data(7),qp)
    d=ts-theta;gamma=4*P/diam*sqrt(1-C);A=gamma*smax/(ts-tr)**alpha
    Dcoef=8*shape*P*k/diam**2*(1-(1-parallel)*(d/(ts-tr))**alpha)
    work=0;M=0
    do j=1,nq
      call tick()
      u=(x(j)+1)/2;M=M+w(j)*u*u*(1-u*u)**alpha
    enddo
    T=gamma/F*width*smax*(d/(ts-tr))**alpha*sqrt(dt)*M
    phi=A*(d+T)**alpha/(2*sqrt(dt));base=hp-h-wet
    ! Independent spatial breakpoint: integrate Darcy then constant Phi,
    ! rather than copying the production squared-positive excess formula.
    ycut=min(w0,max(0.0_qp,hp-h-phi/Dcoef))
    old_max=Dcoef*((hp-h)*ycut-ycut*ycut/2)+phi*(w0-ycut)
    old_darcy=Dcoef*((hp-h)*w0-w0*w0/2);old_excess=old_max-old_darcy
    ! Independent direct two-point positive Gauss on the Phi-winning segment.
    old_excess2=0
    call gauss_rule(2,gx,gw)
    do j=1,2
      call tick()
      u=ycut+(w0-ycut)*(gx(j)+1)/2
      old_excess2=old_excess2+(w0-ycut)*gw(j)/2*max(phi-Dcoef*(hp-h-u),0.0_qp)
    enddo
    if(abs(old_excess-old_excess2)>1e-32_qp)error stop 'independent old integral discrepancy'
    amount=0;cut=0;iteration=0
    if(width>0)then
      lo=0;hi=sqrt(dt)
      if(G(hi)>=0)then
        cut=hi
      else
        do iteration=1,64
          u=(lo+hi)/2;gval=G(u)
          if(gval>0)then
            lo=u
          else
            hi=u
          endif
          if(hi-lo<1e-28_qp)exit
        enddo
        cut=(lo+hi)/2
      endif
      panels=1
      do
        amount=0
        do pass=1,2
          n=4*2**pass;call gauss_rule(n,gx,gw)
          do panel=1,panels
            do j=1,n
              u=cut*((panel-1)+(gx(j)+1)/2)/panels
              amount(pass)=amount(pass)+cut*gw(j)/(2*panels)*max(G(u),0.0_qp)*width/dt
            enddo
          enddo
        enddo
        if(abs(amount(1)-amount(2))<=1e-24_qp)exit
        if(panels==256)error stop 'young quadrature unresolved'
        panels=2*panels
      enddo
    endif
    darcy=Dcoef*wet*(hp-h-wet/2);total=darcy+old_excess2+amount(2)
    write(*,'(A,3I8,7ES45.34E4)')'INHERITED_ORACLE ',icase,work,min(iteration,64), &
      T,darcy,old_excess2,amount,cut,total
  enddo
contains
  subroutine tick()
    work=work+1
    if(work>20000)error stop 'independent inherited work cap'
  end subroutine
  function G(root_age) result(value)
    real(qp),intent(in)::root_age
    real(qp)::value,birth_fraction,gap
    call tick()
    birth_fraction=max(0.0_qp,min(1.0_qp,1-root_age*root_age/dt))
    gap=d+T*(1-birth_fraction**(alpha+1.5_qp))
    value=A*gap**alpha-2*root_age*Dcoef*(base+width/dt*root_age*root_age)
  end function
end program
