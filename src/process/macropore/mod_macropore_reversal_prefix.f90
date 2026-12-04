module mod_macropore_reversal_prefix
  use,intrinsic::iso_fortran_env,only:real64,real128
  use,intrinsic::ieee_arithmetic,only:ieee_next_after,ieee_is_finite
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_reversal_history
  use mod_macropore_reversal_kernel,only:reversal_kernel_report_t
  use mod_macropore_reference_disc
  implicit none
  private
  type,public::reversal_prefix_report_t
    logical::available=.false.
    integer::status=0,work_used=0,panels=0
    real(real128)::query_day=0,value=0,error_allowance=0
    real(real64)::reference=0,reference_error=0
  end type
  public::evaluate_reversal_prefix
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
  subroutine evaluate_reversal_prefix(state,config,node,result,work_limit,panel_limit)
    type(macropore_continuation_state_t),intent(in)::state
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node,work_limit,panel_limit
    type(reversal_prefix_report_t),intent(out)::result
    type(reversal_history_t)::history
    type(reversal_kernel_report_t)::part
    type(reference_disc_t)::a(2),b(2),c(2),dc(2),kappa(2),root(2),old(2),wall(2)
    type(reference_disc_t)::h,m,diam,ts,tr,sm,theta_peak,theta_slope,alpha_disc
    type(reference_disc_t)::cv0,cv1,gamma,beta,ca,cb,water0,water1,below0,below1
    type(reference_disc_t)::prefactor,s0,integral,q,Rd,born,capacity,fd,cohort,total
    type(reference_disc_t)::contour,theta,norm_gamma,zero,deficit,cut,full,peak_gap
    real(real128)::alpha,lo,hi,width,mid,rr,rounderr,remainder,modulus,kernel_norm,u,g0,g1
    real(real128)::norms(2),rho,old_remainder,referr
    integer::d,i,g,chart,n,first,last
    logical::ok
    result=reversal_prefix_report_t();rho=4
    if(work_limit<0.or.work_limit>20000.or.panel_limit<0.or.panel_limit>256)return
    call prepare_reversal_history(state,config,node,history,part,work_limit)
    result%work_used=part%work_used;result%status=part%status
    if(.not.part%available)return
    result%status=3
    if(panel_limit<4)then
      result%status=5;return
    endif
    zero=reference_disc(0._real128)
    associate(hist=>state%material_history)
      if(.not.pay(10))return
      n=hist%num_nodes
      h=reference_disc(real(config%height_cm(node),real128))
      m=reference_disc(real(hist%matrix_reference_volume_cm(node),real128))
      diam=reference_disc(real(config%diameter_cm(node),real128))
      ts=reference_disc(real(config%theta_s(node),real128));tr=reference_disc(real(config%theta_r(node),real128))
      sm=reference_disc(real(config%sorptivity_max(node),real128));alpha=real(config%sorptivity_alpha(node),real128)
      theta_peak=reference_disc(real(hist%frames(n+node)%theta_end,real128))
      theta_slope=theta_peak-real(hist%frames(n+node)%theta_begin,real128)
      cv0=zero;cv1=zero
      do d=1,2
        if(.not.pay(2))return
        cv0=cv0+real(hist%frames(n+node)%capacity_begin_cm(d),real128)
        cv1=cv1+real(hist%frames(n+node)%capacity_end_cm(d),real128)
        wall(d)=4._real128*reference_disc(real(config%nominal_wall_fraction(d,node),real128))/diam*h/m
        water0=zero;water1=zero;below0=zero;below1=zero
        do i=1,n
          if(.not.pay(2))return
          water0=water0+real(hist%frames(n+i)%water_begin_cm(d),real128)
          water1=water1+real(hist%frames(n+i)%water_end_cm(d),real128)
          if(i>node)then
            below0=below0+real(hist%frames(n+i)%capacity_begin_cm(d),real128)
            below1=below1+real(hist%frames(n+i)%capacity_end_cm(d),real128)
            ! At peak the pooled front is the actual local ratio. This
            ! proves an unclipped peak without an uncertain sum equality.
            if(hist%frames(n+i)%water_end_cm(d)/=hist%frames(n+i)%capacity_end_cm(d))return
          else if(i<node)then
            if(node==1.and.hist%frames(n+i)%water_end_cm(d)/=0)return
          endif
        enddo
        a(d)=water0-below0;b(d)=(water1-below1)-a(d)
        c(d)=reference_disc(real(hist%frames(n+node)%capacity_begin_cm(d),real128))
        dc(d)=reference_disc(real(hist%frames(n+node)%capacity_end_cm(d),real128))-c(d)
        kappa(d)=b(d)*c(d)-a(d)*dc(d)
        if(.not.kappa(d)%valid)return
        if(kappa(d)%c<=kappa(d)%r)return
        if(a(d)%c>a(d)%r)then
          if(node==2.and.a(d)%c-a(d)%r>c(d)%c+c(d)%r)then
            old(d)=reference_disc(1._real128);root(d)=zero
          else
            old(d)=a(d)/c(d);root(d)=reference_disc(1._real128)
            if(.not.old(d)%valid.or.reference_disc_upper(old(d))>=1)return
          endif
        else if(a(d)%c< -a(d)%r)then
          old(d)=zero
          root(d)=reference_disc_power(1._real128+a(d)/b(d),.5_real128)
          if(.not.root(d)%valid)return
          if(root(d)%c<=root(d)%r.or.reference_disc_upper(root(d))>=1)return
        else
          return
        endif
      enddo
      if(node==1)then
        if(root(1)%c/=1.or.root(1)%r/=0.or.root(2)%c+root(2)%r>=1)return
        cut=root(2)
      else
        if(.not.pay(5))return
        if(old(1)%c/=1.or.old(1)%r/=0.or.root(1)%c/=0)return
        if(root(2)%c/=1.or.root(2)%r/=0.or.old(2)%c<=old(2)%r)return
        peak_gap=a(2)+b(2)-c(2)-dc(2)
        if(.not.peak_gap%valid.or.peak_gap%c<=peak_gap%r)return
        full=(c(2)-a(2))/(b(2)-dc(2));cut=reference_disc_power(1._real128-full,.5_real128)
        if(.not.cut%valid)return
        if(cut%c<=cut%r.or.reference_disc_upper(cut)>=1)return
      endif
      gamma=1._real128-cv1/h;beta=(cv0-cv1)/h
      if(.not.gamma%valid.or..not.beta%valid)return
      if(gamma%c<=gamma%r.or.beta%c<=beta%r)return
      ! A constant original first group and the proved exact geometry
      ! reversal make the old support continuous from true birth0 to3.
      if(.not.pay(4))return
      theta=reference_disc(real(hist%frames(node)%theta_begin,real128))
      s0=sm*reference_disc_power((ts-theta)/(ts-tr),alpha)
      prefactor=(wall(1)*old(1)+wall(2)*old(2))*s0
      integral=reference_disc_power(1._real128-cv0/h,.5_real128)
      if(.not.integral%valid.or..not.prefactor%valid)return
      old_remainder=0
      do g=1,2
        if(.not.pay(1))return
        ca=zero;cb=zero
        do d=1,2
          if(.not.pay(2))return
          ca=ca+real(hist%frames(g*n+node)%capacity_begin_cm(d),real128)
          cb=cb+real(hist%frames(g*n+node)%capacity_end_cm(d),real128)
        enddo
        lo=sqrt(real(g,real128));hi=sqrt(real(g+1,real128));width=hi-lo;mid=(lo+hi)/2
        contour=reference_disc(mid,width*(rho+1/rho)/4+1.e-30_real128)
        norm_gamma=reference_disc_power(1._real128-(ca+(cb-ca)*(contour*contour-real(g,real128)))/h,.5_real128)
        if(.not.norm_gamma%valid)return
        old_remainder=old_remainder+4*width*reference_disc_upper(norm_gamma)*rho**(-28)/(1-1/rho)
        q=zero
        do i=1,14
          if(.not.pay(1))return
          u=mid+width*gx(i)/2
          Rd=reference_disc(u,1.e-30_real128)
          q=q+gw(i)*reference_disc_power(1._real128-(ca+(cb-ca)*(Rd*Rd-real(g,real128)))/h,.5_real128)*width/2._real128
        enddo
        if(.not.q%valid)return
        integral=integral+q
      enddo
      total=prefactor*integral
      remainder=old_remainder*reference_disc_upper(prefactor)
      do chart=1,2
        if(node==2)then
          ! Clip the actual inverse pooled front at physical height H.
          ! Two fixed halves keep the complex capacity disc admissible.
          first=2;last=2
          if(chart==1)then
            lo=cut%c;hi=(1+cut%c)/2
          else
            lo=(1+cut%c)/2;hi=1
          endif
        else if(chart==1)then
          lo=0;hi=cut%c;first=1;last=2
        else
          lo=cut%c;hi=1;first=1;last=1
        endif
        if(.not.pay(1))return
        width=hi-lo;mid=(hi+lo)/2
        contour=reference_disc(mid,width*(rho+1/rho)/4+2*cut%r+1.e-30_real128)
        modulus=density_bound(contour,first,last,ok)
        if(.not.ok)return
        norms(chart)=modulus
        remainder=remainder+4*width*modulus*rho**(-28)/(1-1/rho)
        q=zero
        do i=1,14
          if(.not.pay(1))return
          rr=mid+width*gx(i)/2;rounderr=1.e-30_real128
          call evaluate_reversal_cohort(history,rr,rounderr,part,work_limit-result%work_used)
          result%work_used=result%work_used+part%work_used;result%status=part%status
          if(.not.part%available)return
          result%status=3
          cohort=reference_disc(part%value,part%error_allowance)
          Rd=reference_disc(rr,rounderr);born=2._real128-Rd*Rd
          deficit=zero
          do d=first,last
            if(.not.pay(1))return
            capacity=c(d)+(born-1._real128)*dc(d)
            ! Successive division avoids a spurious complex product pole.
            fd=kappa(d)/capacity/capacity
            deficit=deficit+wall(d)*2._real128*Rd*fd
          enddo
          q=q+gw(i)*deficit*cohort*width/2._real128
        enddo
        if(.not.q%valid)return
        total=total+q
      enddo
    end associate
    ! Guard both sides of the uncertain shared chart boundary. The inflated
    ! contour norms above also bound the small real boundary slabs.
    remainder=remainder+2*cut%r*sum(norms)+total%r+1.e-28_real128*(1+abs(total%c))
    if(.not.total%valid.or..not.ieee_is_finite(remainder))return
    if(.not.pay(3))return
    if(abs(total%c)>real(huge(1d0),real128))return
    referr=remainder+abs(total%c-real(real(total%c,real64),real128))
    if(referr>2.e-15_real128)then
      result%status=4;return
    endif
    result%query_day=3;result%value=total%c;result%error_allowance=remainder
    result%reference=real(total%c,real64)
    result%reference_error=ieee_next_after(real(referr,real64),huge(1d0))
    result%panels=4;result%status=1;result%available=.true.
  contains
    logical function pay(fee)
      integer,intent(in)::fee
      pay=.false.
      if(result%work_used+fee>work_limit)then
        result%work_used=work_limit+1;result%status=2
      else
        result%work_used=result%work_used+fee;pay=.true.
      endif
    end function
    real(real128) function density_bound(r,first,last,valid) result(bound)
      type(reference_disc_t),intent(in)::r
      integer,intent(in)::first,last
      logical,intent(out)::valid
      type(reference_disc_t)::birth,s,cap,f
      real(real128)::ru
      integer::id
      bound=0;valid=.false.;ru=reference_disc_upper(r)
      if(reference_disc_upper(beta)*ru*ru>=gamma%c-gamma%r)return
      birth=2._real128-r*r
      s=sm*reference_disc_power((ts-theta_peak+theta_slope*r*r)/(ts-tr),alpha)
      if(.not.s%valid)return
      kernel_norm=ru*sqrt(2._real128)*sqrt(reference_disc_upper(gamma)+reference_disc_upper(beta)*ru*ru)
      do id=first,last
        if(.not.pay(1))return
        cap=c(id)+(birth-1._real128)*dc(id);f=kappa(id)/cap/cap
        if(.not.f%valid)return
        bound=bound+reference_disc_upper(wall(id))*2*ru*reference_disc_upper(f)*reference_disc_upper(s)*kernel_norm
      enddo
      valid=ieee_is_finite(bound)
    end function
  end subroutine
end module
