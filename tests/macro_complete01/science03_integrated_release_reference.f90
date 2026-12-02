! Independent real128 quadratures and bisection for the selected release law.
program integrated_release_reference
  use iso_fortran_env,only:real128
  use science03_reference_gauss,only:gauss_rule
  implicit none
  integer,parameter::qp=real128
  real(qp)::tau,d,z0,gamma,smax,alpha,normal,factor,a,ab,E0,Aphi,power
  real(qp)::sx(32),sw(32),tx(64),tw(64),ax(64),aw(64),bx(32),bw(32)
  real(qp)::Bmean,q,K,kappa,B,bulk,old_excess,new_excess,f,v,weight,H,E,z,fc,left,right,u,z1
  real(qp)::endpoints(5),lower,upper,mid,res,old_rate,new_rate
  integer::nsource,ntime,nage,work,i,j,iteration,npanel,panel,source_visits
  character(2048)::filename
  call get_command_argument(1,filename)
  open(10,file=trim(filename),status='old',action='read')
  read(10,*)tau,d,z0,gamma,smax,alpha,normal,factor,a,ab,E0,z1
  read(10,*)nsource,ntime,nage
  if(nsource<1.or.nsource>32.or.ntime<2.or.ntime>64.or.nage<2.or.nage>64)error stop 'Reference sizes'
  do i=1,nsource
    read(10,*)sx(i),sw(i)
  enddo
  close(10)
  work=0;source_visits=0
  call gauss_rule(32,bx,bw);call gauss_rule(ntime,tx,tw);call gauss_rule(nage,ax,aw)
  Bmean=0
  do i=1,32
    call tick();f=(bx(i)+1)/2
    Bmean=Bmean+bw(i)/2*.001_qp*(-.5_qp+d*f/(ab+a*d*f))
  enddo
  B=tau*Bmean;q=z1-z0
  Aphi=gamma*smax/normal**alpha;power=alpha+1.5_qp
  kappa=(1-factor)*(d/normal)**alpha;K=0
  do i=1,nsource
    call tick();source_visits=source_visits+1;v=(sx(i)+1)/2
    K=K+sw(i)*v*v*(1-v*v)**alpha
  enddo
  K=K*Aphi/.95_qp*q*sqrt(tau)*d**alpha
  ! Full Darcy is integrated independently in physical time; no moment
  ! expansion or Python bulk value enters this calculation.
  bulk=0
  do i=1,ntime
    call tick();v=(tx(i)+1)/2;f=v**8;weight=tau*tw(i)/2*8*v**7
    H=d*f/(ab+a*d*f);E=E0*(1-kappa*f**alpha);z=z0+q*f
    bulk=bulk+weight*E*(z*z/2+H*z)
  enddo
  lower=1.e-24_qp;upper=1
  if(log_ratio(lower)<=0.or.log_ratio(upper)>=0)error stop 'Outer contact bracket'
  do iteration=1,64
    mid=(lower+upper)/2
    if(log_ratio(mid)>0)then
      lower=mid
    else
      upper=mid
    endif
  enddo
  fc=(lower+upper)/2
  old_excess=0;new_excess=0
  do i=1,ntime
    v=(tx(i)+1)/2;f=fc*v**4;weight=tau*tw(i)/2*4*fc*v**3
    call rates(f,old_rate,new_rate)
    old_excess=old_excess+weight*old_rate;new_excess=new_excess+weight*new_rate
  enddo
  endpoints(1)=sqrt(fc);npanel=1
  if(endpoints(1)<.1_qp)then
    npanel=npanel+1;endpoints(npanel)=.1_qp
  endif
  if(endpoints(1)<.3_qp)then
    npanel=npanel+1;endpoints(npanel)=.3_qp
  endif
  npanel=npanel+1;endpoints(npanel)=1
  do panel=1,npanel-1
    left=endpoints(panel);right=endpoints(panel+1)
    do i=1,ntime
      u=(left+right)/2+(right-left)*tx(i)/2;f=u*u;weight=tau*(right-left)*tw(i)*u
      call rates(f,old_rate,new_rate)
      old_excess=old_excess+weight*old_rate;new_excess=new_excess+weight*new_rate
    enddo
  enddo
  write(*,'(*(ES45.34E4,1X))')B,bulk,old_excess,new_excess,bulk+old_excess+new_excess,K,q,fc, &
    -d/(ab+a*d),real(work,qp),real(source_visits,qp)
contains
  subroutine tick()
    work=work+1
    if(work>20000)error stop 'Independent release work cap'
  end subroutine
  function log_ratio(ff) result(value)
    real(qp),intent(in)::ff
    real(qp)::value
    call tick()
    value=log(Aphi/(2*sqrt(tau)))+(alpha-1.5_qp)*log(ff)+alpha*log(d+K*ff**(power-1)) &
      -log(E0*(1-kappa*ff**alpha))-log(q+d/(ab+a*d*ff))
  end function
  function difference(uu,ff,HH,EE) result(value)
    real(qp),intent(in)::uu,ff,HH,EE
    real(qp)::value,born,gap
    call tick();born=max(0._qp,ff-uu*uu)
    gap=d*ff+K*(ff**power-born**power)
    value=Aphi*gap**alpha-2*sqrt(tau)*uu*EE*(HH+q*uu*uu)
  end function
  subroutine rates(ff,old_value,new_value)
    real(qp),intent(in)::ff
    real(qp),intent(out)::old_value,new_value
    real(qp)::HH,EE,Phi,top,width,lo,hi,mm,cut,uu
    integer::m,it
    call tick();HH=d*ff/(ab+a*d*ff);EE=E0*(1-kappa*ff**alpha)
    Phi=Aphi*(d*ff+K*ff**power)**alpha/(2*sqrt(tau*ff))
    top=Phi-EE*(q*ff+HH);width=min(z0,max(0._qp,top/EE))
    old_value=top*width-EE*width*width/2
    hi=sqrt(ff)
    if(difference(hi,ff,HH,EE)>0)then
      cut=hi
    else
      lo=0
      do it=1,64
        mm=(lo+hi)/2
        if(difference(mm,ff,HH,EE)>0)then
          lo=mm
        else
          hi=mm
        endif
      enddo
      cut=(lo+hi)/2
    endif
    new_value=0
    do m=1,nage
      uu=cut*(ax(m)+1)/2
      new_value=new_value+cut*aw(m)/2*max(0._qp,difference(uu,ff,HH,EE))
    enddo
    new_value=new_value*q/sqrt(tau)
  end subroutine
end program
