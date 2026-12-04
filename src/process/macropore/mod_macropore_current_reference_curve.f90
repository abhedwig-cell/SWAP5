module mod_macropore_current_reference_curve
  use,intrinsic::iso_fortran_env,only:real128
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_reversal_history
  use mod_macropore_reversal_kernel,only:reversal_kernel_report_t
  use mod_macropore_reference_disc
  implicit none
  private
  integer,parameter::max_order=40
  type::domain_t
    integer::order=0
    type(reference_disc_t)::Lq,K,p(0:max_order),now,a,c,g
    real(real128)::tail_rate=0
  end type
  type,public::current_reference_curve_t
    private
    logical::valid=.false.
    type(domain_t)::new(2)
    type(reference_disc_t)::old_prefactor,height,capacity0,capacity_slope
    real(real128)::q=4,span=1,rate_bound=0,alpha=0
  end type
  type,public::current_reference_curve_report_t
    logical::available=.false.
    integer::status=0,work_used=0,orders(2)=0
    real(real128)::value=0,error_allowance=0
  end type
  public::prepare_current_reference_curve,evaluate_current_reference_delta,bound_current_reference_rate
  public::bound_current_reference_real_rate
  real(real128),parameter::gx(14)=[ &
    -.986283808696812338841597266704052801676091407239_real128, &
    -.928434883663573517336391139377874264477039210410_real128, &
    -.827201315069764993189794742650394961039701101475_real128, &
    -.687292904811685470148019803019334137538401212747_real128, &
    -.515248636358154091965290718551188662308885282569_real128, &
    -.319112368927889760435671824168475466834261203534_real128, &
    -.108054948707343662066244650219834747611951605474_real128, &
     .108054948707343662066244650219834747611951605474_real128, &
     .319112368927889760435671824168475466834261203534_real128, &
     .515248636358154091965290718551188662308885282569_real128, &
     .687292904811685470148019803019334137538401212747_real128, &
     .827201315069764993189794742650394961039701101475_real128, &
     .928434883663573517336391139377874264477039210410_real128, &
     .986283808696812338841597266704052801676091407239_real128]
  real(real128),parameter::gw(14)=[ &
    .0351194603317518630318328761381917806197056092771_real128, &
    .0801580871597602098056332770628543095836977853946_real128, &
    .121518570687903184689414809072476625956669345690_real128, &
    .157203167158193534569601938623842156605668037337_real128, &
    .185538397477937813741716590125157036248922602937_real128, &
    .205198463721295603965924065661218055710339061309_real128, &
    .215263853463157790195876443316260035274997558054_real128, &
    .215263853463157790195876443316260035274997558054_real128, &
    .205198463721295603965924065661218055710339061309_real128, &
    .185538397477937813741716590125157036248922602937_real128, &
    .157203167158193534569601938623842156605668037337_real128, &
    .121518570687903184689414809072476625956669345690_real128, &
    .0801580871597602098056332770628543095836977853946_real128, &
    .0351194603317518630318328761381917806197056092771_real128]
contains
  logical function pay(r,limit,fee)
    type(current_reference_curve_report_t),intent(inout)::r
    integer,intent(in)::limit,fee
    pay=fee<=limit-r%work_used
    if(pay)then
      r%work_used=r%work_used+fee
    else
      r%work_used=limit+1;r%status=2
    endif
  end function

  subroutine prepare_current_reference_curve(state,config,node,curve,result,work_limit,geometry_only,primitive_tolerance)
    type(macropore_continuation_state_t),intent(in)::state
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node,work_limit
    type(current_reference_curve_t),intent(out)::curve
    type(current_reference_curve_report_t),intent(out)::result
    logical,intent(in),optional::geometry_only
    real(real128),intent(in),optional::primitive_tolerance
    type(current_reference_curve_t)::local
    type(reversal_history_t)::history
    type(reversal_kernel_report_t)::bound
    type(reference_disc_t)::ts,tr,sm,diam,M,theta0,theta_slope,theta_initial,wall(2),S0,old
    type(reference_disc_t)::A,B,C,D,Ag,Bg,Cg,Dg,kappa,entry,CE,thetaE,Gamma2,aa,cc,gg,SE,FE
    type(reference_disc_t)::zero,capacity1
    real(real128)::alpha,rho,z,norm,tail,power,Lmax,amplitude,goal
    integer::id,i,n
    logical::ok,guard_only
    guard_only=.false.;if(present(geometry_only))guard_only=geometry_only
    curve=current_reference_curve_t();result=current_reference_curve_report_t()
    if(work_limit<0.or.work_limit>20000)return
    goal=2.e-20_real128
    if(present(primitive_tolerance))then
      if(.not.pay(result,work_limit,1))return
      if(.not.ieee_is_finite(primitive_tolerance))return
      if(primitive_tolerance<=0.or.primitive_tolerance>2.e-17_real128)return
      goal=primitive_tolerance
    endif
    if(.not.pay(result,work_limit,1))return
    result%status=3
    if(node/=1)return
    if(allocated(config%source_nodes).or.allocated(config%source_weights))return
    if(guard_only)then
      call validate_reversal_source_family(state,config,node,bound,work_limit-result%work_used)
    else
      call prepare_reversal_history(state,config,node,history,bound,work_limit-result%work_used)
    endif
    result%work_used=result%work_used+bound%work_used
    if(.not.bound%available)then
      result%status=bound%status;return
    endif
    if(.not.pay(result,work_limit,12))return
    zero=reference_disc(0._real128)
    local%height=reference_disc(real(config%height_cm(node),real128))
    M=reference_disc(real(state%material_history%matrix_reference_volume_cm(node),real128))
    diam=reference_disc(real(config%diameter_cm(node),real128))
    ts=reference_disc(real(config%theta_s(node),real128));tr=reference_disc(real(config%theta_r(node),real128))
    sm=reference_disc(real(config%sorptivity_max(node),real128));alpha=real(config%sorptivity_alpha(node),real128)
    local%alpha=alpha
    theta0=reference_disc(real(state%material_history%frames(7)%theta_begin,real128))
    theta_slope=reference_disc(real(state%material_history%frames(7)%theta_end,real128))-theta0
    theta_initial=reference_disc(real(state%material_history%frames(1)%theta_begin,real128))
    if(theta_slope%c<=theta_slope%r)return
    local%capacity0=zero;capacity1=zero;local%old_prefactor=zero
    do id=1,2
      if(.not.pay(result,work_limit,3))return
      local%capacity0=local%capacity0+real(state%material_history%frames(7)%capacity_begin_cm(id),real128)
      capacity1=capacity1+real(state%material_history%frames(7)%capacity_end_cm(id),real128)
      wall(id)=4._real128*reference_disc(real(config%nominal_wall_fraction(id,node),real128))/diam*local%height/M
    enddo
    local%capacity_slope=capacity1-local%capacity0
    if(local%capacity_slope%c>= -local%capacity_slope%r)return
    do id=1,2
      call raw(3,id,A,B,C,D,ok);if(.not.ok)return
      call raw(1,id,Ag,Bg,Cg,Dg,ok);if(.not.ok)return
      kappa=Bg*Cg-Ag*Dg
      if(.not.kappa%valid.or.kappa%c<=kappa%r)return
      ! Initial old support is birth0: the original constant first group,
      ! proved reversal and this positive growth derivative keep it wet.
      if(A%c>A%r)then
        old=A/C;entry=reference_disc(0._real128)
        local%new(id)%Lq=reference_disc(1._real128)
        if(.not.old%valid.or.reference_disc_upper(old)>=1)return
      else if(A%c< -A%r)then
        old=zero;entry=-A/B
        local%new(id)%Lq=1._real128-entry
      else
        return
      endif
      ! Original local endpoint plus full lower stock proves no clipping.
      if(.not.pay(result,work_limit,2))return
      if(state%material_history%frames(8)%water_end_cm(id)/=state%material_history%frames(8)%capacity_end_cm(id))return
      kappa=B*C-A*D
      if(.not.kappa%valid.or.kappa%c<=kappa%r)return
      if(.not.pay(result,work_limit,10))return
      S0=sm*reference_disc_power((ts-theta_initial)/(ts-tr),alpha)
      local%old_prefactor=local%old_prefactor+wall(id)*old*S0
      CE=C+entry*D;thetaE=theta0+entry*theta_slope
      Gamma2=1._real128-(local%capacity0+local%capacity_slope*entry)/local%height
      aa=theta_slope/(ts-thetaE);cc=-D/CE;gg=-local%capacity_slope/local%height/Gamma2
      if(.not.all([aa%valid,cc%valid,gg%valid,Gamma2%valid,local%new(id)%Lq%valid]))return
      if(min(aa%c-aa%r,cc%c-cc%r,gg%c-gg%r,Gamma2%c-Gamma2%r,local%new(id)%Lq%c-local%new(id)%Lq%r)<=0)return
      if(.not.pay(result,work_limit,3))return
      local%new(id)%a=aa;local%new(id)%c=cc;local%new(id)%g=gg
      SE=sm*reference_disc_power((ts-thetaE)/(ts-tr),alpha)
      FE=kappa/CE/CE
      local%new(id)%K=wall(id)*reference_disc_power(Gamma2,.5_real128)*SE*FE
      if(.not.local%new(id)%K%valid)return
      rho=.95_real128/max(reference_disc_upper(aa),reference_disc_upper(cc),reference_disc_upper(gg))
      Lmax=reference_disc_upper(local%new(id)%Lq);z=Lmax/rho
      if(.not.ieee_is_finite(z).or.z<=0.or.z>=1)return
      norm=sqrt(1+reference_disc_upper(gg)*rho)*(1+reference_disc_upper(aa)*rho)**alpha/ &
        (1-reference_disc_upper(cc)*rho)**2*(1+1.e-28_real128)
      amplitude=reference_disc_upper(local%new(id)%K)*sqrt(Lmax)*norm
      power=z
      do n=0,max_order
        if(.not.pay(result,work_limit,1))return
        tail=Lmax*amplitude*power/((1-z)*(real(n,real128)+2.5_real128))
        if(tail<=goal)exit
        power=power*z
      enddo
      if(n>max_order)then
        result%status=4;return
      endif
      local%new(id)%order=n;local%new(id)%tail_rate=amplitude*power/(1-z)
      call coefficients(aa,cc,gg,alpha,local%new(id),result,work_limit,ok);if(.not.ok)return
      call primitive(local%new(id),local%new(id)%Lq,local%new(id)%now,result,work_limit,ok);if(.not.ok)return
      ! A paid real global rate bound propagates uncertain query deltas.
      amplitude=0;power=1
      do i=0,n
        if(.not.pay(result,work_limit,1))return
        amplitude=amplitude+reference_disc_upper(local%new(id)%p(i))*power;power=power*Lmax
      enddo
      local%rate_bound=local%rate_bound+reference_disc_upper(local%new(id)%K)*sqrt(Lmax)*amplitude+local%new(id)%tail_rate
    enddo
    if(.not.local%old_prefactor%valid)return
    local%rate_bound=(local%rate_bound+reference_disc_upper(local%old_prefactor)/(2*sqrt(3._real128)))*(1+1.e-28_real128)
    if(.not.ieee_is_finite(local%rate_bound))return
    local%valid=.true.;curve=local
    result%orders=[local%new(1)%order,local%new(2)%order];result%available=.true.;result%status=1
  contains
    subroutine raw(group,domain,A,B,C,D,valid)
      integer,intent(in)::group,domain
      type(reference_disc_t),intent(out)::A,B,C,D
      logical,intent(out)::valid
      type(reference_disc_t)::W0,W1,below0,below1
      integer::j,k
      valid=.false.;W0=zero;W1=zero;below0=zero;below1=zero
      do j=1,2
        k=2*group+j
        if(.not.pay(result,work_limit,2))return
        W0=W0+real(state%material_history%frames(k)%water_begin_cm(domain),real128)
        W1=W1+real(state%material_history%frames(k)%water_end_cm(domain),real128)
        if(j>node)then
          if(.not.pay(result,work_limit,2))return
          below0=below0+real(state%material_history%frames(k)%capacity_begin_cm(domain),real128)
          below1=below1+real(state%material_history%frames(k)%capacity_end_cm(domain),real128)
        endif
      enddo
      if(.not.pay(result,work_limit,2))return
      C=reference_disc(real(state%material_history%frames(2*group+node)%capacity_begin_cm(domain),real128))
      D=reference_disc(real(state%material_history%frames(2*group+node)%capacity_end_cm(domain),real128))-C
      A=W0-below0;B=(W1-below1)-A
      valid=all([A%valid,B%valid,C%valid,D%valid])
    end subroutine
  end subroutine

  subroutine coefficients(a,c,g,alpha,d,r,limit,ok)
    type(reference_disc_t),intent(in)::a,c,g
    real(real128),intent(in)::alpha
    type(domain_t),intent(inout)::d
    type(current_reference_curve_report_t),intent(inout)::r
    integer,intent(in)::limit
    logical,intent(out)::ok
    type(reference_disc_t)::AP(0:2),BP(0:2),CP(0:2),Q2(0:2),GQ(0:2),GP(0:2),u,rhs,value
    type(reference_disc_t)::At(0:4),Bt(0:4),Ct(0:4),tmp(0:4),tmp2(0:4)
    integer::n,j
    ok=.false.
    if(.not.pay(r,limit,12))return
    u=2._real128*c-alpha*a
    AP=[reference_disc(1._real128),-(a+c),a*c]
    BP=[reference_disc(0._real128),-((a+c)/2._real128+u),-a*c*(alpha-3._real128)]
    CP=[reference_disc(-.25_real128),-u/2._real128,-a*c*(alpha-2._real128)]
    Q2=[reference_disc(1._real128),2._real128*g,g*g]
    GQ=[reference_disc(0._real128),g,g*g];GP=[reference_disc(0._real128),-2._real128*g,g*g]
    call product(Q2,AP,At);if(r%status==2)return
    call scale(At,4._real128);if(r%status==2)return
    call product(Q2,BP,Bt);if(r%status==2)return
    call scale(Bt,4._real128);if(r%status==2)return
    call product(AP,GQ,tmp);if(r%status==2)return
    call scale(tmp,-4._real128);if(r%status==2)return
    call add(Bt,tmp);if(r%status==2)return
    call product(Q2,CP,Ct);if(r%status==2)return
    call scale(Ct,4._real128);if(r%status==2)return
    call product(BP,GQ,tmp);if(r%status==2)return
    call scale(tmp,-2._real128);if(r%status==2)return
    call add(Ct,tmp);if(r%status==2)return
    call product(AP,GP,tmp2);if(r%status==2)return
    call add(Ct,tmp2);if(r%status==2)return
    rhs=reference_disc(1._real128)
    do n=0,d%order
      if(n>0)then
        if(.not.pay(r,limit,2))return
        rhs=rhs*g*(3.5_real128-real(n,real128))/real(n,real128)
      endif
      if(.not.pay(r,limit,1))return
      value=-rhs
      do j=1,min(4,n)
        if(.not.pay(r,limit,5))return
        value=value-(At(j)*real((n-j)**2,real128)+Bt(j)*real(n-j,real128)+Ct(j))*d%p(n-j)
      enddo
      if(.not.pay(r,limit,1))return
      d%p(n)=value/real(4*n*n-1,real128)
      if(.not.d%p(n)%valid)then
        r%status=4;return
      endif
    enddo
    ok=.true.
  contains
    subroutine product(x,y,z)
      type(reference_disc_t),intent(in)::x(0:2),y(0:2)
      type(reference_disc_t),intent(out)::z(0:4)
      integer::i,j
      z=reference_disc(0._real128)
      do i=0,2
        do j=0,2
          if(.not.pay(r,limit,3))return
          z(i+j)=z(i+j)+x(i)*y(j)
        enddo
      enddo
    end subroutine
    subroutine scale(x,f)
      type(reference_disc_t),intent(inout)::x(0:4)
      real(real128),intent(in)::f
      integer::i
      do i=0,4
        if(.not.pay(r,limit,2))return
        x(i)=x(i)*f
      enddo
    end subroutine
    subroutine add(x,y)
      type(reference_disc_t),intent(inout)::x(0:4)
      type(reference_disc_t),intent(in)::y(0:4)
      integer::i
      do i=0,4
        if(.not.pay(r,limit,3))return
        x(i)=x(i)+y(i)
      enddo
    end subroutine
  end subroutine

  subroutine primitive(d,L,value,r,limit,ok)
    type(domain_t),intent(in)::d
    type(reference_disc_t),intent(in)::L
    type(reference_disc_t),intent(out)::value
    type(current_reference_curve_report_t),intent(inout)::r
    integer,intent(in)::limit
    logical,intent(out)::ok
    type(reference_disc_t)::p,x
    real(real128)::upper,bound,power
    integer::n
    ok=.false.;value=reference_disc(0._real128)
    if(.not.L%valid)return
    if(L%c+L%r<=0)then
      ok=.true.;return
    endif
    if(L%c<=L%r)then
      ! Only a tiny uncertain entry sliver is possible; enclose the
      ! positive primitive rather than invent a rounded entry identity.
      upper=max(0._real128,L%c+L%r);bound=0;power=1
      do n=0,d%order
        if(.not.pay(r,limit,1))return
        bound=bound+reference_disc_upper(d%p(n))*power/(real(n,real128)+1.5_real128);power=power*upper
      enddo
      bound=reference_disc_upper(d%K)*upper*sqrt(upper)*bound+upper*d%tail_rate/(real(d%order,real128)+2.5_real128)
      value=reference_disc(0._real128,bound*(1+1.e-28_real128));ok=value%valid;return
    endif
    p=reference_disc(0._real128)
    do n=d%order,0,-1
      if(.not.pay(r,limit,1))return
      p=p*L+d%p(n)/(real(n,real128)+1.5_real128)
    enddo
    x=d%K*L*reference_disc_power(L,.5_real128)*p
    if(.not.x%valid)then
      r%status=4;return
    endif
    value=reference_disc(x%c,x%r+reference_disc_upper(L)*d%tail_rate/(real(d%order,real128)+2.5_real128))
    ok=value%valid
  end subroutine

  subroutine evaluate_current_reference_delta(curve,delta,result,work_limit,delta_error)
    type(current_reference_curve_t),intent(in)::curve
    real(real128),intent(in)::delta
    type(current_reference_curve_report_t),intent(out)::result
    integer,intent(in)::work_limit
    real(real128),intent(in),optional::delta_error
    type(reference_disc_t)::answer,before,p,factor,z,term,dd,t,gamma,old,box
    real(real128)::de,relative,k,mid,radius,norm,error,Lmax,power
    integer::id,n,i
    logical::ok
    result=current_reference_curve_report_t()
    if(work_limit<0.or.work_limit>20000)return
    if(.not.pay(result,work_limit,1))return
    if(.not.curve%valid)return
    de=0;if(present(delta_error))de=delta_error
    if(.not.all(ieee_is_finite([delta,de])))return
    if(de<0.or.delta-de<0.or.delta+de>curve%span)return
    result%orders=[curve%new(1)%order,curve%new(2)%order];result%status=3
    if(delta>0.and.delta<2._real128**(-2000))return
    if(delta==0.and.de==0)then
      result%available=.true.;result%status=1;return
    endif
    answer=reference_disc(0._real128);dd=reference_disc(delta)
    do id=1,2
      if(.not.pay(result,work_limit,2))return
      relative=delta/(curve%new(id)%Lq%c-curve%new(id)%Lq%r)
      if(relative<=2._real128**(-64))then
        z=dd/curve%new(id)%Lq;p=reference_disc(0._real128);term=reference_disc(1._real128)
        do n=0,curve%new(id)%order
          if(.not.pay(result,work_limit,2))return
          k=real(n,real128)+1.5_real128
          factor=1._real128-(k-1)*z/2._real128
          factor%r=factor%r+2000*reference_disc_upper(z)**2
          p=p+curve%new(id)%p(n)*term*factor;term=term*curve%new(id)%Lq
        enddo
        term=curve%new(id)%K*dd*reference_disc_power(curve%new(id)%Lq,.5_real128)*p
        term%r=term%r+delta*curve%new(id)%tail_rate
        answer=answer+term
      else
        if(curve%new(id)%Lq%r==0.and.delta==curve%new(id)%Lq%c)then
          ! Certified exact group-start entry, not equal rounded births.
          before=reference_disc(0._real128)
        else
          call primitive(curve%new(id),curve%new(id)%Lq-delta,before,result,work_limit,ok)
          if(.not.ok)return
        endif
        answer=answer+curve%new(id)%now-before
      endif
    enddo
    if(.not.pay(result,work_limit,1))return
    mid=curve%q-delta/2;radius=delta*(4._real128+.25_real128)/4
    box=reference_disc(mid,radius+256*epsilon(1._real128)*curve%q)
    if(box%c<=box%r)return
    gamma=reference_disc_power(1._real128-(curve%capacity0+curve%capacity_slope*(box-3._real128))/curve%height,.5_real128)
    if(.not.gamma%valid)return
    norm=reference_disc_upper(gamma)/(2*sqrt(box%c-box%r))*(1+1.e-28_real128)
    error=4*delta*reference_disc_upper(curve%old_prefactor)*norm*4._real128**(-28)/.75_real128
    old=reference_disc(0._real128)
    do i=1,14
      if(.not.pay(result,work_limit,1))return
      t=reference_disc(curve%q-delta*(gx(i)+1)/2,256*epsilon(1._real128)*curve%q)
      gamma=reference_disc_power(1._real128-(curve%capacity0+curve%capacity_slope*(t-3._real128))/curve%height,.5_real128)
      old=old+gw(i)*gamma/(2._real128*reference_disc_power(t,.5_real128))
    enddo
    answer=answer+old*curve%old_prefactor*dd/2._real128
    if(.not.answer%valid)then
      result%status=4;return
    endif
    error=error+answer%r+delta*1.e-28_real128*(1+abs(answer%c))+de*curve%rate_bound
    if(answer%c<0)then
      error=error+abs(answer%c);answer%c=0
    endif
    if(.not.ieee_is_finite(error).or.error>2.e-15_real128)then
      result%status=4;return
    endif
    result%value=answer%c;result%error_allowance=error;result%available=.true.;result%status=1
  end subroutine

  subroutine bound_current_reference_real_rate(curve,result,work_limit)
    type(current_reference_curve_t),intent(in)::curve
    type(current_reference_curve_report_t),intent(out)::result
    integer,intent(in)::work_limit
    result=current_reference_curve_report_t()
    if(work_limit<0.or.work_limit>20000)return
    if(.not.pay(result,work_limit,1))return
    result%status=3
    if(.not.curve%valid)return
    ! Prepared untruncated real production majorant, including both actual
    ! newborn domains, Cauchy tails and old birth0support on t=3..4.
    result%value=curve%rate_bound;result%available=.true.;result%status=1
  end subroutine
  subroutine bound_current_reference_rate(curve,delta_centre,delta_radius,result,work_limit)
    type(current_reference_curve_t),intent(in)::curve
    real(real128),intent(in)::delta_centre,delta_radius
    type(current_reference_curve_report_t),intent(out)::result
    integer,intent(in)::work_limit
    type(reference_disc_t)::delta,L,t,gamma
    real(real128)::upper,aa,cc,gg,bound
    integer::id
    result=current_reference_curve_report_t()
    if(work_limit<0.or.work_limit>20000)return
    if(.not.pay(result,work_limit,1))return
    result%status=3
    if(.not.curve%valid.or..not.all(ieee_is_finite([delta_centre,delta_radius])))return
    if(delta_radius<0)return
    delta=reference_disc(delta_centre,delta_radius);bound=0
    do id=1,2
      if(.not.pay(result,work_limit,6))return
      L=curve%new(id)%Lq-delta
      if(.not.L%valid.or.L%c<=L%r)return
      upper=reference_disc_upper(L)
      aa=reference_disc_upper(curve%new(id)%a);cc=reference_disc_upper(curve%new(id)%c);gg=reference_disc_upper(curve%new(id)%g)
      if(max(aa,cc,gg)*upper>=1)return
      ! Bound the original untruncated Abel production integral directly.
      ! Its normalized birth integrand has |1-aL(1-u²)|^alpha and
      ! |1-cL(1-u²)|^-2, u in[0,1]. No finite-series error is omitted.
      bound=bound+reference_disc_upper(curve%new(id)%K)*sqrt(upper)*sqrt(1+gg*upper)* &
        (1+aa*upper)**curve%alpha/(1-cc*upper)**2
    enddo
    if(.not.pay(result,work_limit,5))return
    t=curve%q-delta
    if(.not.t%valid.or.t%c<=t%r)return
    gamma=reference_disc_power(1._real128-(curve%capacity0+curve%capacity_slope*(t-3._real128))/curve%height,.5_real128)
    if(.not.gamma%valid)return
    bound=(bound+reference_disc_upper(curve%old_prefactor)*reference_disc_upper(gamma)/(2*sqrt(t%c-t%r)))*(1+1.e-28_real128)
    if(.not.ieee_is_finite(bound))return
    result%value=bound;result%available=.true.;result%status=1
  end subroutine
end module
