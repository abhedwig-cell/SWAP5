! Independent endpoint contact bounds and optional direct actual nonlinear clock.
program endpoint_history_reference
  use iso_fortran_env,only:real128
  use science03_reference_gauss,only:gauss_rule
  implicit none
  integer,parameter::qp=real128
  real(qp)::gamma,smax,alpha,normal,factor,a,ab,E0,F,C,ts,g,bh,Aphi
  real(qp)::frames(6,64),sx(64),sw(64),coefficient(64,64),age_end(64,64),ax(48),aw(48)
  real(qp)::Tend,Lolder,Lnew,Lmax,M2,M2b,margin,clock_margin,dt,width,d0,d1,v,dd,age
  real(qp)::tau,H,E,speed,q,z1,Dbase,Pmax,amax,Plo,Pyoung,newlo,newhi,Jd,old_margin,B
  real(qp)::lower,upper,mid,cut,amount,direct,ddmin,ddmax,clock,ff,elapsed,weight
  integer::n,ns,direct_flag,i,j,k,work,iteration
  character(2048)::filename
  call get_command_argument(1,filename)
  open(10,file=trim(filename),status='old',action='read')
  read(10,*)gamma,smax,alpha,normal,factor,a,ab,E0,F,C,ts,g,bh
  read(10,*)n,ns,direct_flag
  if(n<2.or.n>64.or.ns<1.or.ns>64.or.direct_flag<0.or.direct_flag>1)error stop 'Endpoint history sizes'
  do i=1,n
    read(10,*)frames(:,i)
  enddo
  do i=1,ns
    read(10,*)sx(i),sw(i)
  enddo
  close(10)
  work=0;Tend=0;Lolder=0;M2=0;M2b=0;clock_margin=huge(1._qp)
  if(frames(3,1)/=ts)error stop 'Zero inherited absorption activation required'
  do i=2,n
    if(frames(1,i)/=frames(2,i-1).or.frames(3,i)/=frames(4,i-1).or. &
        frames(5,i)/=frames(6,i-1))error stop 'Raw chronological material continuity'
  enddo
  do i=1,n
    dt=frames(2,i)-frames(1,i);width=frames(6,i)-frames(5,i);d0=ts-frames(3,i);d1=ts-frames(4,i)
    if(dt<=0.or.width<=0.or.min(d0,d1)<0)error stop 'Positive raw material domain'
    margin=1.5_qp
    if(d1<d0)then
      if(d1<=0)error stop 'Declining raw deficit domain'
      margin=margin-alpha*(d0-d1)/d1
    endif
    clock_margin=min(clock_margin,margin)
    if(margin<=0)error stop 'Raw partial common clock monotonicity unresolved'
    do j=1,ns
      call tick();v=(sx(j)+1)/2
      dd=d0+(d1-d0)*(1-v*v);age_end(j,i)=dt*v*v
      coefficient(j,i)=width*sw(j)*v*gamma*smax*(dd/normal)**alpha/F
      age=frames(2,n)-frames(2,i)+age_end(j,i)
      Tend=Tend+coefficient(j,i)*sqrt(age)
      if(i<n)then
        age=frames(1,n)-frames(2,i)+age_end(j,i)
        Lolder=Lolder+coefficient(j,i)/(2*sqrt(age))
      endif
    enddo
  enddo
  tau=frames(2,n)-frames(1,n);d0=ts-frames(3,n);d1=ts-frames(4,n)
  q=frames(6,n)-frames(5,n);speed=q/tau;z1=frames(6,n)
  ddmin=min(d0,d1);ddmax=max(d0,d1)
  if(ddmin<=0)error stop 'Positive continued source deficit required'
  do j=1,ns
    call tick();v=(sx(j)+1)/2;M2=M2+sw(j)*v*v;M2b=M2b+sw(j)*v*v*(1-v*v)
  enddo
  Lnew=gamma/F*q/sqrt(tau)*(1.5_qp*smax*(ddmax/normal)**alpha*M2 &
    +alpha*abs(d1-d0)*smax/normal**alpha*ddmin**(alpha-1)*M2b)
  Lmax=Lolder+Lnew;Aphi=gamma*smax/normal**alpha
  H=d1/(ab+a*d1);E=E0*(1-(1-factor)*(d1/normal)**alpha);Dbase=E*H
  if(Dbase<=0)error stop 'Positive endpoint Darcy floor required'
  Pmax=Aphi*(d1+Tend)**alpha/2;amax=(Pmax/Dbase)**2
  old_margin=Dbase-Pmax/sqrt(tau)
  if(old_margin<=0.or.amax>=tau)error stop 'Endpoint previous material not wholly Darcy'
  Plo=Aphi*d1**alpha/2;Pyoung=Aphi*(d1+Lmax*amax)**alpha/2
  newlo=speed*Plo*Plo/(E*(H+speed*amax));newhi=speed*Pyoung*Pyoung/Dbase
  Jd=E*(z1*z1/2+H*z1);B=g*(bh+H);direct=-1
  if(direct_flag==1)then
    lower=0;upper=1
    if(difference(upper)>0)error stop 'Independent endpoint direct cut bracket'
    do iteration=1,64
      mid=(lower+upper)/2
      if(difference(mid)>0)then
        lower=mid
      else
        upper=mid
      endif
    enddo
    cut=(lower+upper)/2;amount=0;call gauss_rule(48,ax,aw)
    do j=1,48
      amount=amount+cut*aw(j)/2*max(difference(cut*(ax(j)+1)/2),0._qp)
    enddo
    direct=Jd+q/sqrt(tau)*amount
    if(direct<Jd+newlo.or.direct>Jd+newhi)error stop 'Actual nonlinear endpoint outside analytical bounds'
  endif
  write(*,'(*(ES45.34E4,1X))')B,Jd+newlo,Jd+newhi,Tend,Jd,newlo,newhi,Lmax,old_margin,amax,clock_margin,real(work,qp),direct
contains
  subroutine tick()
    work=work+1
    if(work>20000)error stop 'Independent endpoint raw history work cap'
  end subroutine
  function current_clock(fraction) result(value)
    real(qp),intent(in)::fraction
    real(qp)::value,born_deficit,elapsed,v
    integer::ii,jj
    value=0;elapsed=tau*fraction
    do ii=1,n-1
      do jj=1,ns
        call tick();age=frames(1,n)-frames(2,ii)+age_end(jj,ii)+elapsed
        value=value+coefficient(jj,ii)*sqrt(age)
      enddo
    enddo
    do jj=1,ns
      call tick();v=(sx(jj)+1)/2;born_deficit=d0+(d1-d0)*fraction*(1-v*v)
      value=value+q*fraction*sw(jj)*v*gamma*smax*(born_deficit/normal)**alpha/F*sqrt(elapsed*v*v)
    enddo
  end function
  function difference(u) result(value)
    real(qp),intent(in)::u
    real(qp)::value,gap
    call tick();gap=d1+Tend-current_clock(1-u*u)
    value=Aphi*gap**alpha-2*sqrt(tau)*u*E*(H+q*u*u)
  end function
end program
