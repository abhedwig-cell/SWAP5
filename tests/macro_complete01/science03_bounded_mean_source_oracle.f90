! Independent real128 literal chronological reference and positive age rule.
program bounded_mean_source_oracle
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
  real(qp)::plan_coefficient(0:65),plan_rho,plan_target,plan_rate_bound,plan_prefactor
  real(qp)::maximum_mean_bound=0,maximum_rate_bound=0
  integer::plan_degree=-1,plan_queries=0,plan_terms=0,work_cap=20000,plan_work=0
  logical::plan_ready=.false.
  character(32)::budget_argument
  integer::old_index,past_it,created_boxes
  real(real64)::input(12),pair(2),quad(4)
  integer::nd,nf,nq,nt,nflux,i,j,k,work,it,n,pass,panels,panel
  character(2048)::path
  character(32)::mode
  call get_command_argument(1,path);call get_command_argument(2,mode)
  call get_command_argument(3,budget_argument)
  if(len_trim(budget_argument)>0)read(budget_argument,*)work_cap
  if(work_cap<1.or.work_cap>20000)error stop 'independent declared work cap'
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
    call prepare_mean_plan()
    call integrate_young_adaptive()
  endif
  small_age=dt/2.0_qp**40;mean_small=stable_mean(small_age)
  rate=Dcoef*newwet**2/2+oldextra+past_extra+young(2)
  write(*,*)'PLAN_USAGE ',plan_work,plan_queries,plan_terms,maximum_mean_bound,maximum_rate_bound,plan_rate_bound
  write(*,'(3I8,14ES45.34E4)')work,it,created_boxes,Tnow,oldextra,young,rate,cut,mean_small,p1,pe,p2,Mmin,cutmargin,bminus,past_extra
contains
  subroutine prepare_mean_plan()
    real(qp),allocatable::terms(:),ratios(:)
    real(qp)::width,span,vv,yy,qq,deficit,coefficient,aage
    integer::kk,m,count,index,degree,before_work
    before_work=work
    call paid();call paid();call paid()
    count=0
    do kk=1,nf-2
      if(right(kk)>left(kk))count=count+nq
    enddo
    if(count==0)error stop 'independent absent frozen roots'
    allocate(terms(count),ratios(count));index=0
    do kk=1,nf-2
      width=right(kk)-left(kk);span=finish(kk)-begin(kk)
      if(width==0)cycle
      if(width<0)error stop 'independent receding frozen root'
      do m=1,nq
        call paid();index=index+1
        vv=(nodes(m)+1)/2;yy=vv*vv;qq=1-yy
        deficit=(head(7)-t0(kk))+(t0(kk)-t1(kk))*qq
        coefficient=gamma/matrix_volume*width*weights(m)*vv*head(9)*(deficit/normal)**alpha
        aage=(now-finish(kk))+span*yy
        if(coefficient<=0.or.aage<=dt)error stop 'independent positive frozen mean root'
        terms(index)=coefficient/(2*sqrt(aage));ratios(index)=dt/aage
      enddo
    enddo
    plan_rho=maxval(ratios);plan_coefficient=0;plan_coefficient(0)=sum(terms)
    plan_rate_bound=1e-26_qp
    plan_prefactor=speed*A*dt**((2*alpha+1)/2)/(2*alpha+1)
    if(alpha<=0.or.alpha>=1.or.plan_prefactor<=0)error stop 'independent Holder source domain'
    plan_target=(plan_rate_bound/plan_prefactor)**(1/alpha)
    do degree=0,64
      do m=1,count
        call paid()
        terms(m)=terms(m)*(real(degree,qp)+.5_qp)/(degree+2)*ratios(m)
      enddo
      plan_coefficient(degree+1)=sum(terms)
      if(plan_coefficient(degree+1)/(1-plan_rho)*(1+4096*epsilon(1.0_qp))<=plan_target/4)exit
    enddo
    if(degree>64)error stop 'independent frozen mean degree cap'
    plan_degree=degree;plan_ready=.true.;plan_work=work-before_work
    write(*,*)'PLAN_READY ',count,degree,plan_work,plan_rho,plan_target,plan_prefactor
    do degree=0,plan_degree+1
      write(*,*)'PLAN_COEFFICIENT ',degree,plan_coefficient(degree)
    enddo
  end subroutine
  function bounded_mean(age) result(value)
    real(qp),intent(in)::age
    real(qp)::value,coefficient,span,width,vv,qq,yy,deficit,aage,delta,ell,contribution
    real(qp)::poly,term_power,tail,rounding
    integer::kk,m,degree
    call paid()
    if(age<0.or.age>dt)error stop 'independent lag domain'
    value=cold/(sqrt(now-head(2))+sqrt(now-head(2)-age))
    if(.not.plan_ready)error stop 'independent absent mean plan'
    delta=age/dt;poly=0;term_power=1
    do degree=0,plan_degree
      call paid();plan_terms=plan_terms+1
      poly=poly+plan_coefficient(degree)*term_power;term_power=term_power*delta
      tail=plan_coefficient(degree+1)*term_power/(1-plan_rho*delta)
      rounding=4096*epsilon(1.0_qp)*(abs(poly)+abs(tail))
      if(tail+rounding<=plan_target/2)exit
    enddo
    if(degree>plan_degree)error stop 'independent mean tail unresolved'
    maximum_mean_bound=max(maximum_mean_bound,tail+rounding)
    maximum_rate_bound=max(maximum_rate_bound,plan_prefactor*(tail+rounding)**alpha)
    if(maximum_rate_bound>plan_rate_bound)error stop 'independent mean source enclosure'
    plan_queries=plan_queries+1;value=value+poly

    do kk=nf-1,nf-1
      width=right(kk)-left(kk);span=finish(kk)-begin(kk)
      if(width==0)cycle
      do m=1,nq
        call paid()
        vv=(nodes(m)+1)/2;yy=vv*vv;qq=1-yy
        deficit=(head(7)-t0(kk))+(t0(kk)-t1(kk))*qq
        coefficient=gamma/matrix_volume*width*weights(m)*vv*head(9)*(deficit/normal)**alpha
        aage=(now-finish(kk))+span*yy
        if(aage-age<=0)error stop 'independent completed-root lag'
        value=value+coefficient/(sqrt(aage)+sqrt(aage-age))
      enddo
    enddo
    delta=age/dt;span=finish(nf)-begin(nf);width=right(nf)-left(nf)
    if(t1(nf)/=head(7).or.span/=dt)error stop 'independent endpoint deficit contract'
    do m=1,nq
      call paid()
      vv=(nodes(m)+1)/2;yy=vv*vv;qq=1-yy
      coefficient=gamma/matrix_volume*width*weights(m)*yy*head(9)*((head(7)-t0(nf))/normal)**alpha*sqrt(dt)*yy**alpha
      if(delta==0)then
        contribution=(1.5_qp-alpha*qq/yy)/dt
      else if(delta==1)then
        contribution=1/dt
      else
        ell=1.5_qp*log_one_plus(-delta)+alpha*log_one_plus(delta*qq/yy)
        contribution=-exp_minus_one(ell)/age
      endif
      value=value+coefficient*contribution
    enddo
    if(value<=0)error stop 'independent positive bounded mean'
  end function
  function stable_mean(age) result(value)
    real(qp),intent(in)::age
    real(qp)::value,coefficient,span,width,vv,qq,yy,deficit,aage,delta,ell,contribution
    integer::kk,m
    call paid()
    if(age<0.or.age>dt)error stop 'independent lag domain'
    value=cold/(sqrt(now-head(2))+sqrt(now-head(2)-age))
    do kk=1,nf-1
      width=right(kk)-left(kk);span=finish(kk)-begin(kk)
      if(width==0)cycle
      do m=1,nq
        call paid()
        vv=(nodes(m)+1)/2;yy=vv*vv;qq=1-yy
        deficit=(head(7)-t0(kk))+(t0(kk)-t1(kk))*qq
        coefficient=gamma/matrix_volume*width*weights(m)*vv*head(9)*(deficit/normal)**alpha
        aage=(now-finish(kk))+span*yy
        if(aage-age<=0)error stop 'independent completed-root lag'
        value=value+coefficient/(sqrt(aage)+sqrt(aage-age))
      enddo
    enddo
    delta=age/dt;span=finish(nf)-begin(nf);width=right(nf)-left(nf)
    if(t1(nf)/=head(7).or.span/=dt)error stop 'independent endpoint deficit contract'
    do m=1,nq
      call paid()
      vv=(nodes(m)+1)/2;yy=vv*vv;qq=1-yy
      coefficient=gamma/matrix_volume*width*weights(m)*yy*head(9)*((head(7)-t0(nf))/normal)**alpha*sqrt(dt)*yy**alpha
      if(delta==0)then
        contribution=(1.5_qp-alpha*qq/yy)/dt
      else if(delta==1)then
        contribution=1/dt
      else
        ell=1.5_qp*log_one_plus(-delta)+alpha*log_one_plus(delta*qq/yy)
        contribution=-exp_minus_one(ell)/age
      endif
      value=value+coefficient*contribution
    enddo
  end function
  function log_one_plus(value) result(answer)
    real(qp),intent(in)::value
    real(qp)::answer,term,increment
    integer::k
    if(value<=-1)error stop 'independent log1p domain'
    if(abs(value)>.125_qp)then
      answer=log(1+value);return
    endif
    term=value;answer=term
    do k=2,64
      term=-term*value;increment=term/real(k,qp);answer=answer+increment
      if(abs(increment)<=epsilon(answer)*abs(answer))return
    enddo
    error stop 'independent log1p series cap'
  end function
  function exp_minus_one(value) result(answer)
    real(qp),intent(in)::value
    real(qp)::answer,term
    integer::k
    if(abs(value)>.125_qp)then
      answer=exp(value)-1;return
    endif
    answer=value;term=value
    do k=2,64
      term=term*value/real(k,qp);answer=answer+term
      if(abs(term)<=epsilon(answer)*abs(answer))return
    enddo
    error stop 'independent expm1 series cap'
  end function
  subroutine paid()
    work=work+1
    if(work>work_cap)error stop 'independent source-work cap'
  end subroutine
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
      if(sum(err(:leaves))+plan_rate_bound<=1e-24_qp)exit
      call charge_boxes(2)
      worst=maxloc(err(:leaves),dim=1);middle=(lower(worst)+upper(worst))/2
      leaves=leaves+1;lower(leaves)=middle;upper(leaves)=upper(worst);upper(worst)=middle
      call young_panel(lower(worst),upper(worst),q8(worst),q16(worst))
      call young_panel(lower(leaves),upper(leaves),q8(leaves),q16(leaves))
      err(worst)=abs(q16(worst)-q8(worst));err(leaves)=abs(q16(leaves)-q8(leaves));boxes=boxes+2
    enddo
    young=[sum(q8(:leaves)),sum(q16(:leaves))];panels=boxes
  end subroutine
  subroutine young_panel(lower,upper,coarse,fine)
    real(qp),intent(in)::lower,upper
    real(qp),intent(out)::coarse,fine
    real(qp)::points(16),rule(16),values(2),xx,uu,ff,jac,zz
    integer::pass,jj,nrule
    values=0
    do pass=1,2
      nrule=4*2**pass;call gauss_rule(nrule,points,rule)
      do jj=1,nrule
        xx=(lower+upper)/2+(upper-lower)*points(jj)/2
        ! F=5*x^4-4*x^5: positive derivative, order4 at0 and order2 at1.
        ! It flattens both physical endpoint singularities without rational poles.
        ff=xx**4*(5-4*xx);jac=20*xx**3*(1-xx)
        uu=cut*ff;zz=A*(uu*uu*bounded_mean(uu*uu))**alpha-2*Dcoef*speed*uu**3
        values(pass)=values(pass)+(upper-lower)*rule(jj)/2*cut*jac*max(zz,0.0_qp)*speed
      enddo
    enddo
    coarse=values(1);fine=values(2)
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
    if(work>work_cap)error stop 'independent source-work cap'
    value=cold*sqrt(time-head(2))
    do kk=1,nf
      if(time<=begin(kk))exit
      span=finish(kk)-begin(kk);elapsed=min(time,finish(kk))-begin(kk)
      width=(right(kk)-left(kk))*elapsed/span
      if(width==0)cycle
      do m=1,nq
        work=work+1
        if(work>work_cap)error stop 'independent source-work cap'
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
      mean=stable_mean(root_age*root_age)
    endif
    value=A*mean**alpha-2*Dcoef*speed*root_age**(3-2*alpha)
  end function
end program
