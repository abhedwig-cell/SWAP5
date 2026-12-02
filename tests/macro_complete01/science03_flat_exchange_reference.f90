! Independent real128 contact enclosures from raw material history.
! Phi = P/sqrt(age), d <= actual gap <= d+T_end, P=A*gap**alpha/2.
! If D>=Dmin>0 and P<=Pmax then excess has support age<=a*=(Pmax/Dmin)**2.
! Integral over all past ages and future times of positive(P/sqrt(s+t)-D)
! is P**4/(6 D**3). The same number bounds the startup omission when the
! new-birth infinite-age excess P**2/D is integrated from t=0.
! These analytic bounds retain the actual common nonlinear birth clock;
! no supplied published counter or proposed flux enters this assessor.
program flat_exchange_reference
  use iso_fortran_env,only:real128
  use science03_reference_gauss,only:gauss_rule
  implicit none
  integer,parameter::qp=real128
  real(qp)::gamma,smax,alpha,normal,factor,a,ab,E0,F,C,ts,g,bh,Aphi
  real(qp)::frames(6,64),sx(64),sw(64),tx(32),tw(32)
  real(qp)::tau,d0,d1,z0,z1,q,speed,dmin,dmax,Hmin,Emin,darcy_floor,Pmax,amax,Tend
  real(qp)::duration,width,v,age,deficit,coefficient,monotone_margin,margin,prune_margin
  real(qp)::B(2),bulk(2),newlo(2),newhi(2),oldbound,missing,low,high
  real(qp)::ff,dd,HH,EE,zz,weight,Plo,Phi,extraD,previous_speed,activation_age
  integer::n,ns,i,j,k,ord,work
  character(2048)::filename
  call get_command_argument(1,filename)
  open(10,file=trim(filename),status='old',action='read')
  read(10,*)gamma,smax,alpha,normal,factor,a,ab,E0,F,C,ts,g,bh
  read(10,*)n,ns
  if(n<2.or.n>64.or.ns<1.or.ns>64)error stop 'Flat reference sizes'
  do i=1,n
    read(10,*)frames(:,i)
  enddo
  do i=1,ns
    read(10,*)sx(i),sw(i)
  enddo
  close(10)
  work=0;Tend=0;monotone_margin=huge(1._qp)
  if(frames(3,1)/=ts)error stop 'Zero inherited absorption activation required'
  do i=2,n
    if(frames(1,i)/=frames(2,i-1).or.frames(3,i)/=frames(4,i-1).or. &
        frames(5,i)/=frames(6,i-1))error stop 'Raw chronological material continuity'
  enddo
  ! Reconstruct the common endpoint source from all physical material.
  ! Completed sources increase with time. For a partially born frame,
  ! T_current(f)=const*f**1.5*sum(w v**2*(d0+delta*f*(1-v**2))**alpha).
  ! Its derivative is positive when 1.5-alpha*abs(delta)/min(d)>0;
  ! the first frame starts at zero deficit and increases, hence also monotone.
  do i=1,n
    duration=frames(2,i)-frames(1,i);width=frames(6,i)-frames(5,i)
    d0=ts-frames(3,i);d1=ts-frames(4,i)
    if(duration<=0.or.width<=0.or.min(d0,d1)<0)error stop 'Raw material domain'
    if(d1>=d0)then
      margin=1.5_qp
    else
      if(d1<=0)error stop 'Positive declining deficit required'
      margin=1.5_qp-alpha*(d0-d1)/d1
    endif
    monotone_margin=min(monotone_margin,margin)
    if(margin<=0)error stop 'Raw common clock monotonicity unresolved'
    do j=1,ns
      call tick();v=(sx(j)+1)/2
      if(v<=0.or.v>=1.or.sw(j)<=0)error stop 'Positive physical source rule'
      deficit=d0+(d1-d0)*(1-v*v)
      coefficient=width*sw(j)*v*gamma*smax*(deficit/normal)**alpha/F
      age=frames(2,n)-frames(2,i)+duration*v*v
      Tend=Tend+coefficient*sqrt(age)
    enddo
  enddo
  tau=frames(2,n)-frames(1,n);d0=ts-frames(3,n);d1=ts-frames(4,n)
  z0=frames(5,n);z1=frames(6,n);q=z1-z0;speed=q/tau
  dmin=min(d0,d1);dmax=max(d0,d1)
  if(dmin<=0.or.min(a,ab,E0,alpha,normal,F)<=0.or.alpha>=1)error stop 'Continued constitutive domain'
  Aphi=gamma*smax/normal**alpha
  Hmin=dmin/(ab+a*dmin);Emin=E0*(1-(1-factor)*(dmax/normal)**alpha)
  darcy_floor=Emin*Hmin;Pmax=Aphi*(dmax+Tend)**alpha/2
  if(darcy_floor<=0)error stop 'Positive Darcy floor required'
  amax=(Pmax/darcy_floor)**2
  activation_age=frames(1,n)-frames(1,1)
  prune_margin=darcy_floor-Pmax/sqrt(activation_age)
  if(prune_margin<=0)error stop 'Inherited material not wholly Darcy'
  do i=1,n-2
    call tick();age=frames(1,n)-frames(2,i)
    margin=darcy_floor-Pmax/sqrt(age);prune_margin=min(prune_margin,margin)
    if(margin<=0)error stop 'Older material not wholly Darcy'
  enddo
  previous_speed=(frames(6,n-1)-frames(5,n-1))/(frames(2,n-1)-frames(1,n-1))
  oldbound=previous_speed*Pmax**4/(6*darcy_floor**3)
  missing=speed*Pmax**4/(6*darcy_floor**3)
  do k=1,2
    ord=8+8*k;call gauss_rule(ord,tx,tw)
    B(k)=0;bulk(k)=0;newlo(k)=0;newhi(k)=0
    do j=1,ord
      call tick();ff=(tx(j)+1)/2;weight=tau*tw(j)/2
      dd=d0+(d1-d0)*ff;HH=dd/(ab+a*dd);EE=E0*(1-(1-factor)*(dd/normal)**alpha)
      zz=z0+q*ff
      B(k)=B(k)+weight*g*(bh+HH)
      bulk(k)=bulk(k)+weight*EE*(zz*zz/2+HH*zz)
      Plo=Aphi*dd**alpha/2;Phi=Aphi*(dd+Tend)**alpha/2
      extraD=EE*(HH+speed*amax)
      newlo(k)=newlo(k)+weight*speed*Plo*Plo/extraD
      newhi(k)=newhi(k)+weight*speed*Phi*Phi/(EE*HH)
    enddo
  enddo
  low=bulk(2)+max(0._qp,newlo(2)-missing)
  high=bulk(2)+newhi(2)+oldbound
  write(*,'(*(ES45.34E4,1X))')B,bulk,newlo,newhi,oldbound,missing,Tend,low,high, &
    monotone_margin,prune_margin,real(work,qp),amax
contains
  subroutine tick()
    work=work+1
    if(work>20000)error stop 'Independent raw contact assessment work cap'
  end subroutine
end program
