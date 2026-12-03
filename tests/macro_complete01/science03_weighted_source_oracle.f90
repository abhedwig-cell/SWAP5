! Independent real128 literal chronological reference and positive age rule.
program weighted_source_oracle
  use,intrinsic::iso_fortran_env,only:real64,real128
  use science03_reference_gauss,only:gauss_rule
  implicit none
  integer,parameter::qp=real128
  real(qp),allocatable::begin(:),finish(:),t0(:),t1(:),left(:),right(:),nodes(:),weights(:)
  real(qp)::head(11),flow(12),P,C,matrix_volume,gamma,A,Dcoef,alpha,normal,now,dt,speed,oldwet,newwet,Tnow
  real(qp)::phi,breakpoint,oldmax,oldDarcy,oldextra,young(2),cut,lo,hi,mid,fr,fl,Tprime,cold,B,p1,p2,pe,eta
  real(qp)::u,v,q,y,seed,gx(16),gw(16),aa,bb,x,z,rate,mean_small,small_age,initial,dtold,Mmin,bminus,cutmargin
  real(qp)::past_extra,past_left,past_width,fcut,past_amount(2),fraction,jacobian
  real(qp)::prefix_prime,prefix_curvature,cb,cohort_birth,span_old,def_old
  real(qp)::root_fa,root_fb,root_fm,root_point,root_fp,root_rad
  real(qp)::jx(16,2),jw(16,2)
  integer::old_index,past_it,created_boxes
  real(real64)::input(12),pair(2),quad(4)
  integer::nd,nf,nq,nt,nflux,i,j,k,work,it,n,pass,panels,panel
  character(2048)::path
  character(32)::mode
  call get_command_argument(1,path);call get_command_argument(2,mode)
  open(10,file=trim(path),status='old',action='read')
  read(10,*)nd,nf,nq,nt;read(10,*)input(:11);head=real(input(:11),qp)
  if(nd/=1.or.nf<3.or.nt/=0)error stop 'independent actual grown-prefix context'
  read(10,*)input(1);P=real(input(1),qp)
  allocate(begin(nf),finish(nf),t0(nf),t1(nf),left(nf),right(nf),nodes(nq),weights(nq))
  do i=1,nq
    read(10,*)pair;nodes(i)=real(pair(1),qp);weights(i)=real(pair(2),qp)
  enddo
  do i=1,nf
    read(10,*)quad;begin(i)=real(quad(1),qp);finish(i)=real(quad(2),qp)
    t0(i)=real(quad(3),qp);t1(i)=real(quad(4),qp)
    read(10,*)quad
    if(i==1)C=real(quad(1),qp)
    if(any(real(quad(:2),qp)/=C))error stop 'independent fixed geometry'
    left(i)=real(quad(3),qp);right(i)=real(quad(4),qp)
  enddo
  read(10,*)input;flow=real(input,qp);read(10,*)nflux
  do i=1,nflux
    read(10,*)pair
  enddo
  close(10)
  if(left(1)/=right(1).or.t0(1)/=t1(1))error stop 'independent static origin'
  do i=2,nf
    if(right(i-1)/=left(i).or.t1(i-1)/=t0(i).or.finish(i-1)/=begin(i)) &
      error stop 'independent chronological affine continuity'
  enddo
  if(t1(nf)/=head(7).or.flow(1)/=0)error stop 'independent actual saturation limit'
  if(trim(mode)=='no-growth')then
    right(2)=left(2);flow(2)=right(2)
  endif
  work=0;created_boxes=0;now=head(1);alpha=head(10);normal=head(7)-head(8);matrix_volume=head(6)
  gamma=4*P/head(5)*sqrt(1-C/head(4));A=gamma*head(9)/normal**alpha
  Dcoef=8*flow(4)*P*flow(3)/head(5)**2
  dt=finish(nf)-begin(nf);oldwet=left(nf);newwet=right(nf);speed=(newwet-oldwet)/dt
  initial=head(9)*((head(7)-t0(1))/normal)**alpha;cold=gamma*initial*left(1)/matrix_volume
  B=gamma*head(9)*speed*((head(7)-t0(nf))/normal)**alpha/matrix_volume
  call jacobi_rule(8,2*alpha,jx(:8,1),jw(:8,1))
  call jacobi_rule(16,2*alpha,jx(:,2),jw(:,2))
  Tnow=clock(now);phi=A*Tnow**alpha/(2*sqrt(now-head(2)))
  breakpoint=flow(2)-phi/Dcoef
  if(breakpoint<=0)then
    oldmax=phi*left(1)
  else if(breakpoint>=left(1))then
    oldmax=Dcoef*(flow(2)*left(1)-left(1)**2/2)
  else
    oldmax=Dcoef*(flow(2)*breakpoint-breakpoint*breakpoint/2)+phi*(left(1)-breakpoint)
  endif
  oldDarcy=Dcoef*(flow(2)*left(1)-left(1)**2/2);oldextra=oldmax-oldDarcy
  past_extra=0
  do old_index=1,nf-1
    past_left=left(old_index);past_width=right(old_index)-past_left
    if(past_width==0)cycle
    if(past_value(1.0_qp)<=0)cycle
    fcut=0
    if(past_value(0.0_qp)<0)then
      aa=0;bb=1;root_fa=past_value(aa);root_fb=past_value(bb)
      do past_it=1,64
        if(bb-aa<=2.0_qp**(-64))exit
        mid=(aa+bb)/2;root_fm=past_value(mid)
        root_rad=sqrt(root_fm*root_fm-root_fa*root_fb)
        root_point=mid
        if(root_rad>0)root_point=mid+(mid-aa)*sign(1.0_qp,root_fa-root_fb)*root_fm/root_rad
        if(root_point<=aa.or.root_point>=bb.or.root_point==mid)then
          if(root_fm>0)then
            bb=mid;root_fb=root_fm
          else
            aa=mid;root_fa=root_fm
          endif
        else
          root_fp=past_value(root_point)
          if(root_fm*root_fp<0)then
            if(mid<root_point)then
              aa=mid;root_fa=root_fm;bb=root_point;root_fb=root_fp
            else
              aa=root_point;root_fa=root_fp;bb=mid;root_fb=root_fm
            endif
          else if(root_fa*root_fp<0)then
            bb=root_point;root_fb=root_fp
          else
            aa=root_point;root_fa=root_fp
          endif
        endif
      enddo
      if(bb-aa>2.0_qp**(-64).or.root_fa>0.or.root_fb<0) &
        error stop 'independent old support bracket unresolved'
      write(*,*)'PAST_ACTUAL_BRACKET ',old_index,past_it,work,aa,bb,root_fa,root_fb
      fcut=(aa+bb)/2
    endif
    call integrate_past_adaptive()
    write(*,*)'PAST_ORACLE_ACCEPTED ',old_index,panels,work,past_amount
    past_extra=past_extra+past_amount(2)
  enddo
  p1=0;p2=0;pe=0;eta=.05_qp
  do j=1,nq
    v=(nodes(j)+1)/2;q=1-v*v;y=v*v;seed=weights(j)*v*v
    p1=p1+seed*(1.5_qp*y**alpha-alpha*q*y**(alpha-1))
    p2=p2+seed*(.75_qp*y**alpha-3*alpha*q*y**(alpha-1)+alpha*(alpha-1)*q*q*y**(alpha-2))
    y=1-eta*q
    pe=pe+seed*(.75_qp*y**alpha-3*alpha*eta*q*y**(alpha-1)+alpha*(alpha-1)*eta*eta*q*q*y**(alpha-2))
  enddo
  if(p1<=0.or.pe<=0)error stop 'independent current-clock derivative proof'
  dtold=begin(nf)-head(2)
  prefix_prime=cold/(2*sqrt(now-head(2)))
  prefix_curvature=cold/(4*dtold**1.5_qp)
  do k=1,nf-1
    span_old=finish(k)-begin(k)
    if(right(k)==left(k))cycle
    do j=1,nq
      v=(nodes(j)+1)/2
      cohort_birth=finish(k)-span_old*v*v
      def_old=(head(7)-t0(k))+(t0(k)-t1(k))*(1-v*v)
      cb=gamma/matrix_volume*(right(k)-left(k))*weights(j)*v*head(9)*(def_old/normal)**alpha
      prefix_prime=prefix_prime+cb/(2*sqrt(now-cohort_birth))
      prefix_curvature=prefix_curvature+cb/(4*(begin(nf)-cohort_birth)**1.5_qp)
    enddo
  enddo
  Mmin=prefix_prime+(2.0_qp/3)*B*sqrt(dt)*p1
  bminus=prefix_curvature+B*max(0.0_qp,-p2)/sqrt(eta*dt)
  cutmargin=2*Dcoef*speed*(3-2*alpha)-A*alpha*bminus*Mmin**(alpha-1)*dt**(alpha-.5_qp)
  Tprime=prefix_prime+B*sqrt(dt)*p1
  cut=0;young=0;it=0;panels=0
  if(speed>0)then
    lo=0;hi=sqrt(dt);fl=H(lo);fr=H(hi)
    if(fr>=0)then
      if(cutmargin<=0.and.A*Mmin**alpha-2*Dcoef*speed*dt**((3-2*alpha)/2)<0) &
        error stop 'independent whole-Phi enclosure'
      cut=hi
    else
      if(cutmargin<=0)error stop 'independent weighted-cut derivative bound'
      do it=1,64
        mid=(lo+hi)/2
        if(H(mid)>0)then
          lo=mid
        else
          hi=mid
        endif
      enddo
      it=64
      cut=(lo+hi)/2
    endif
    call integrate_young_adaptive()
  endif
  small_age=dt/2.0_qp**40;mean_small=(Tnow-clock(now-small_age))/small_age
  rate=Dcoef*newwet**2/2+oldextra+past_extra+young(2)
  write(*,'(3I8,14ES45.34E4)')work,it,created_boxes,Tnow,oldextra,young,rate,cut,mean_small,p1,pe,p2,Mmin,cutmargin,bminus,past_extra
contains
  subroutine integrate_past_adaptive()
    real(qp)::lower(256),upper(256),q8(256),q16(256),err(256),middle
    integer::leaves,boxes,worst
    leaves=1;boxes=1;lower(1)=0;upper(1)=1
    call charge_boxes(1)
    call past_panel(lower(1),upper(1),q8(1),q16(1));err(1)=abs(q16(1)-q8(1))
    do
      write(*,*)'PAST_ADAPTIVE_RESOLUTION ',old_index,leaves,boxes,work,sum(err(:leaves))
      if(sum(err(:leaves))<=1e-24_qp)exit
      call charge_boxes(2)
      worst=maxloc(err(:leaves),dim=1);middle=(lower(worst)+upper(worst))/2
      leaves=leaves+1;lower(leaves)=middle;upper(leaves)=upper(worst);upper(worst)=middle
      call past_panel(lower(worst),upper(worst),q8(worst),q16(worst))
      call past_panel(lower(leaves),upper(leaves),q8(leaves),q16(leaves))
      err(worst)=abs(q16(worst)-q8(worst));err(leaves)=abs(q16(leaves)-q8(leaves));boxes=boxes+2
    enddo
    past_amount=[sum(q8(:leaves)),sum(q16(:leaves))];panels=boxes
  end subroutine
  subroutine past_panel(lower,upper,coarse,fine)
    real(qp),intent(in)::lower,upper
    real(qp),intent(out)::coarse,fine
    real(qp)::points(16),rule(16),values(2),xx,uu,ff,born,root_lo,root_hi,span
    integer::pass,jj,nrule
    values=0;span=finish(old_index)-begin(old_index)
    root_lo=sqrt(now-finish(old_index));root_hi=sqrt(now-(begin(old_index)+fcut*span))
    do pass=1,2
      nrule=4*2**pass;call gauss_rule(nrule,points,rule)
      do jj=1,nrule
        xx=(lower+upper)/2+(upper-lower)*points(jj)/2
        uu=root_lo+(root_hi-root_lo)*xx;born=now-uu*uu
        ff=(born-begin(old_index))/span
        values(pass)=values(pass)+(upper-lower)*rule(jj)/2*(root_hi-root_lo)*past_width/span* &
          max(A*(Tnow-clock(born))**alpha-2*uu*Dcoef*(newwet-past_left-past_width*ff),0.0_qp)
      enddo
    enddo
    coarse=values(1);fine=values(2)
  end subroutine
  subroutine charge_boxes(amount)
    integer,intent(in)::amount
    created_boxes=created_boxes+amount
    if(created_boxes>256)error stop 'independent positive source subdivision cap'
  end subroutine
  subroutine integrate_young_adaptive()
    real(qp)::lower(256),upper(256),q8(256),q16(256),err(256),middle
    integer::leaves,boxes,worst
    leaves=1;boxes=1;lower(1)=0;upper(1)=1
    call charge_boxes(1)
    call young_panel(lower(1),upper(1),q8(1),q16(1));err(1)=abs(q16(1)-q8(1))
    do
      write(*,*)'YOUNG_ADAPTIVE_RESOLUTION ',leaves,boxes,work,sum(err(:leaves))
      if(sum(err(:leaves))<=1e-24_qp)exit
      call charge_boxes(2)
      worst=maxloc(err(:leaves),dim=1);middle=(lower(worst)+upper(worst))/2
      leaves=leaves+1;lower(leaves)=middle;upper(leaves)=upper(worst);upper(worst)=middle
      call young_panel(lower(worst),upper(worst),q8(worst),q16(worst))
      call young_panel(lower(leaves),upper(leaves),q8(leaves),q16(leaves))
      err(worst)=abs(q16(worst)-q8(worst));err(leaves)=abs(q16(leaves)-q8(leaves));boxes=boxes+2
    enddo
    young=[sum(q8(:leaves)),sum(q16(:leaves))]-Dcoef*speed**2*cut**4/2;panels=boxes
    if(minval(young)<0)error stop 'independent signed young amount'
  end subroutine
  ! The physical root-age excess is
  ! speed*A*u^(2*alpha)*[(Tnow-T(now-u^2))/u^2]^alpha -2*D*speed^2*u^3.
  ! Integrate the Darcy polynomial exactly. Jacobi weight x^(2*alpha)
  ! removes only the proven zero-age factor on the first positive panel;
  ! subsequent panels retain ordinary8/16 positive Legendre rules.
  subroutine young_panel(lower,upper,coarse,fine)
    real(qp),intent(in)::lower,upper
    real(qp),intent(out)::coarse,fine
    real(qp)::points(16),rule(16),values(2),xx,uu,mean,weight
    integer::pass,jj,nrule
    values=0
    do pass=1,2
      nrule=4*2**pass
      if(lower/=0)call gauss_rule(nrule,points,rule)
      do jj=1,nrule
        if(lower==0)then
          xx=upper*jx(jj,pass);weight=upper**(2*alpha+1)*jw(jj,pass)
        else
          xx=(lower+upper)/2+(upper-lower)*points(jj)/2
          weight=(upper-lower)*rule(jj)/2*xx**(2*alpha)
        endif
        uu=cut*xx;mean=(Tnow-clock(now-uu*uu))/(uu*uu)
        if(mean<=0)error stop 'independent positive chronological mean'
        values(pass)=values(pass)+weight*speed*A*cut**(2*alpha+1)*mean**alpha
      enddo
    enddo
    coarse=values(1);fine=values(2)
  end subroutine
  subroutine jacobi_rule(n,beta,points,weights)
    integer,intent(in)::n
    real(qp),intent(in)::beta
    real(qp),intent(out)::points(n),weights(n)
    real(qp)::mat(n,n),vec(n,n),ak,tau,rotation,cs,sn,apq,ap,aq,tmp,err,maximum
    integer::j,k,p,q,sweep,m
    ! Orthonormal Jacobi recurrence, a=0,b=beta on[-1,1].
    ! NIST DLMF18.9.2,18.3.1. Eigenvector first-component squares
    ! yield positive weights; normalize directly on[0,1] by1/(beta+1).
    mat=0;vec=0
    do j=1,n
      ak=real(j-1,qp);mat(j,j)=beta**2/((2*ak+beta)*(2*ak+beta+2));vec(j,j)=1
      if(j==1)cycle
      ak=real(j-1,qp)
      tmp=2/(2*ak+beta)*sqrt(ak**2*(ak+beta)**2/((2*ak+beta-1)*(2*ak+beta+1)))
      mat(j-1,j)=tmp;mat(j,j-1)=tmp
    enddo
    do sweep=1,64
      maximum=0
      do p=1,n-1
        do q=p+1,n
          apq=mat(p,q);maximum=max(maximum,abs(apq))
          if(abs(apq)<1e-32_qp)cycle
          tau=(mat(q,q)-mat(p,p))/(2*apq)
          rotation=sign(1.0_qp,tau)/(abs(tau)+sqrt(1+tau*tau))
          cs=1/sqrt(1+rotation**2);sn=rotation*cs
          mat(p,p)=mat(p,p)-rotation*apq;mat(q,q)=mat(q,q)+rotation*apq
          mat(p,q)=0;mat(q,p)=0
          do k=1,n
            if(k/=p.and.k/=q)then
              ap=mat(k,p);aq=mat(k,q);mat(k,p)=cs*ap-sn*aq;mat(p,k)=mat(k,p)
              mat(k,q)=sn*ap+cs*aq;mat(q,k)=mat(k,q)
            endif
            ap=vec(k,p);aq=vec(k,q);vec(k,p)=cs*ap-sn*aq;vec(k,q)=sn*ap+cs*aq
          enddo
        enddo
      enddo
      if(maximum<1e-32_qp)exit
    enddo
    if(sweep>64)error stop 'independent Jacobi eigensweep cap'
    do j=1,n
      points(j)=(mat(j,j)+1)/2;weights(j)=vec(1,j)**2/(beta+1)
    enddo
    if(minval(points)<=0.or.maxval(points)>=1.or.minval(weights)<=0)error stop 'independent Jacobi positivity'
    err=0
    do m=0,2*n-1
      err=max(err,abs(sum(weights*points**m)-1/(beta+real(m,qp)+1)))
    enddo
    if(err>5e-30_qp)error stop 'independent Jacobi moment failure'
    write(*,*)'JACOBI_MOMENTS ',n,sweep,err
  end subroutine
  function past_value(f) result(value)
    real(qp),intent(in)::f
    real(qp)::value,born
    born=begin(old_index)+f*(finish(old_index)-begin(old_index))
    value=A*(Tnow-clock(born))**alpha/(2*sqrt(now-born))-Dcoef*(newwet-past_left-past_width*f)
  end function
  function clock(time) result(value)
    real(qp),intent(in)::time
    real(qp)::value,span,elapsed,width,vv,f,d
    integer::kk,m
    work=work+1
    if(work>20000)error stop 'independent source-work cap'
    value=cold*sqrt(time-head(2))
    do kk=1,nf
      if(time<=begin(kk))exit
      span=finish(kk)-begin(kk);elapsed=min(time,finish(kk))-begin(kk)
      width=(right(kk)-left(kk))*elapsed/span
      if(width==0)cycle
      do m=1,nq
        work=work+1
        if(work>20000)error stop 'independent source-work cap'
        vv=(nodes(m)+1)/2;f=elapsed/span*(1-vv*vv)
        d=(head(7)-t0(kk))+((head(7)-t1(kk))-(head(7)-t0(kk)))*f
        value=value+gamma/matrix_volume*width*weights(m)*vv*head(9)*(d/normal)**alpha* &
          sqrt(time-min(time,finish(kk))+elapsed*vv*vv)
      enddo
    enddo
  end function
  function H(root_age) result(value)
    real(qp),intent(in)::root_age
    real(qp)::value,mean
    if(root_age==0)then
      mean=Tprime
    else
      mean=(Tnow-clock(now-root_age*root_age))/(root_age*root_age)
    endif
    value=A*mean**alpha-2*Dcoef*speed*root_age**(3-2*alpha)
  end function
end program
