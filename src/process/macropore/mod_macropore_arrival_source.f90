! One-sided theta_s source preparation for the first static-prefix arrival.
! This module does not publish an event, close history, or replace HeadCalc.
module mod_macropore_arrival_source
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::iso_c_binding,only:c_double
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t, &
    macropore_history_reference_result_t,evaluate_history_reference
  implicit none
  private
  type,public::arrival_source_result_t
    logical::valid=.false.,whole_young_phi=.false.,no_growth=.false.
    integer::status=3,work_used=0,cut_iterations=0
    character(40)::stage='input-contract'
    real(real64)::reference=0,rate=0,darcy=0,old_excess=0,young_excess=0,cut=0
    real(real64)::p1_end=0,p2_eta=0,p2_end=0,mean_lower=0,negative_curvature=0,cut_margin=0
    real(real64)::mean_at_fraction=0
  end type
  public::evaluate_arrival_front_source
  interface
    function c_log1p(x) bind(C,name='log1p') result(y)
      import::c_double
      real(c_double),value::x
      real(c_double)::y
    end function
    function c_expm1(x) bind(C,name='expm1') result(y)
      import::c_double
      real(c_double),value::x
      real(c_double)::y
    end function
  end interface
contains
  subroutine evaluate_arrival_front_source(accepted,config,node,end_day,new_wet,kh,shape,flux_nodes,flux_weights, &
      result,work_limit,mean_fraction)
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node
    real(real64),intent(in)::end_day,new_wet,kh,shape,flux_nodes(:),flux_weights(:)
    type(arrival_source_result_t),intent(out)::result
    integer,intent(in),optional::work_limit
    real(real64),intent(in),optional::mean_fraction
    type(macropore_history_reference_result_t)::reference
    integer::limit,i,j,first,count,nq,it
    real(real64)::dt,age0,age,old_wet,C,matrix_volume,height,diam,normal,alpha,smax,gamma,A,Dcoef,d0,coefficient,B,speed
    real(real64)::p0,p1,p2,eta,p2eta,round1,round2,mean_min,bminus,margin,phi,edge0,edge1,old_extra
    real(real64)::x,y,q,u,seed,lo,hi,fl,fh,mid,fm,square,trial,ft,cut,amount,total_T,all_phi_lower
    real(real64)::last_mean
    real(real64)::map_denominator,map_derivative
    logical::alive
    result=arrival_source_result_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or..not.accepted%ready())return
    if(present(mean_fraction))then
      if(.not.ieee_is_finite(mean_fraction))return
      if(mean_fraction<0.or.mean_fraction>1)return
    endif
    if(.not.allocated(accepted%material_history).or.accepted%num_domains/=1)return
    if(node<1.or.node>accepted%num_nodes)return
    if(any(.not.ieee_is_finite([end_day,new_wet,kh,shape])).or.kh<=0.or.shape<=0)return
    nq=size(flux_nodes)
    if(nq<1.or.nq>64.or.size(flux_weights)/=nq)return
    if(any(.not.ieee_is_finite(flux_nodes)).or.any(.not.ieee_is_finite(flux_weights)))return
    if(any(abs(flux_nodes)>=1).or.any(flux_weights<=0).or.abs(sum(flux_weights)-2)>32*nq*epsilon(1d0))return
    associate(h=>accepted%material_history)
      if(h%activation_epoch(node)==0.or.end_day<=h%accepted_day)return
      result%stage='accepted-reference'
      call evaluate_history_reference(h,config,node,h%accepted_day,2d-15,reference,limit)
      result%work_used=reference%work_used
      if(.not.reference%valid)then
        result%status=reference%status;return
      endif
      if(size(config%source_nodes)>64)return
      if(.not.reference%constant_geometry)return
      if(abs(reference%reference-h%common_reference(node))>max(reference%error_allowance, &
          16*epsilon(1d0)*abs(reference%reference)))return
      first=0;count=0
      do i=1,size(h%frames)
        if(.not.tick())return
        if(h%frames(i)%node/=node.or.h%frames(i)%activation_epoch/=h%activation_epoch(node))cycle
        first=i;count=count+1
      enddo
      result%stage='static-prefix-contract'
      if(count/=1)return
      associate(f=>h%frames(first))
        if(f%begin_day/=h%activation_begin_day(node).or.f%end_day/=h%accepted_day)return
        if(f%theta_begin/=f%theta_end.or.any(f%capacity_begin_cm/=f%capacity_end_cm))return
        if(any(f%wet_lower_begin_cm/=0).or.any(f%wet_lower_end_cm/=0))return
        if(any(f%wet_upper_begin_cm/=f%wet_upper_end_cm))return
        if(any(f%capacity_end_cm/=accepted%volume_domain_cp(:,node)))return
        old_wet=f%wet_upper_end_cm(1);height=config%height_cm(node);C=sum(f%capacity_end_cm)
        if(C<=0.or.C>=height.or.old_wet<=0.or.new_wet<old_wet.or.new_wet>height)return
        if(abs(accepted%water_domain_cp(1,node)-C*old_wet/height)>2d-14)return
        matrix_volume=h%matrix_reference_volume_cm(node);diam=config%diameter_cm(node)
        normal=config%theta_s(node)-config%theta_r(node);alpha=config%sorptivity_alpha(node)
        smax=config%sorptivity_max(node);d0=config%theta_s(node)-f%theta_end
        if(alpha<=.5d0.or.alpha>=1.or.d0<=0.or.matrix_volume<=0.or.diam<=0.or.normal<=0)return
        gamma=4*config%nominal_wall_fraction(1,node)/diam*sqrt(1-C/height)
        if(gamma<=0)return
        A=gamma*smax/normal**alpha;Dcoef=8*shape*config%nominal_wall_fraction(1,node)*kh/diam**2
        coefficient=gamma*smax*(d0/normal)**alpha*old_wet/matrix_volume
        age0=h%accepted_day-h%activation_begin_day(node);age=end_day-h%activation_begin_day(node)
        dt=end_day-h%accepted_day
        if(age0<=0.or.age<=age0.or.dt<=0)return
        speed=(new_wet-old_wet)/dt;B=gamma*smax*speed*d0**alpha/(matrix_volume*normal**alpha)
      end associate
    end associate
    if(.not.all(ieee_is_finite([A,Dcoef,coefficient,B,speed])))return
    p0=0;p1=0;p2=0;p2eta=0;round1=0;round2=0;eta=.05d0
    do j=1,size(config%source_nodes)
      if(.not.tick())return
      x=(config%source_nodes(j)+1)/2;q=1-x*x;seed=config%source_weights(j)*x*x
      p0=p0+seed*(x*x)**alpha
      y=x*x
      u=seed*(1.5d0*y**alpha-alpha*q*y**(alpha-1));p1=p1+u;round1=round1+abs(u)
      u=seed*(.75d0*y**alpha-3*alpha*q*y**(alpha-1)+alpha*(alpha-1)*q*q*y**(alpha-2))
      p2=p2+u;round2=round2+abs(u)
      y=1-eta*q
      p2eta=p2eta+seed*(.75d0*y**alpha-3*alpha*eta*q*y**(alpha-1)+ &
        alpha*(alpha-1)*eta*eta*q*q*y**(alpha-2))
    enddo
    result%stage='clock-derivative-bound'
    if(p1<=64*epsilon(1d0)*round1.or.p2eta<=128*epsilon(1d0))return
    mean_min=(coefficient/(2*sqrt(age))+(2d0/3)*B*sqrt(dt)*(p1-64*epsilon(1d0)*round1))* &
      (1-128*epsilon(1d0))
    bminus=(coefficient/(4*age0**1.5d0)+B*max(0d0,-p2+64*epsilon(1d0)*round2)/sqrt(eta*dt))* &
      (1+128*epsilon(1d0))
    if(mean_min<=0.or..not.all(ieee_is_finite([mean_min,bminus])))return
    total_T=coefficient*sqrt(age)+B*dt**1.5d0*p0
    phi=A*total_T**alpha/(2*sqrt(age));edge1=phi-Dcoef*(new_wet-old_wet);edge0=edge1-Dcoef*old_wet
    old_extra=0
    if(edge0>=0)then
      old_extra=old_wet*(edge0+edge1)/2
    else if(edge1>0)then
      old_extra=edge1*edge1/(2*Dcoef)
    endif
    cut=0;amount=0;alive=.true.
    margin=2*Dcoef*speed*(3-2*alpha)-A*alpha*bminus*mean_min**(alpha-1)*dt**(alpha-.5d0)
    all_phi_lower=A*mean_min**alpha-2*Dcoef*speed*dt**((3-2*alpha)/2)
    if(speed>0)then
      result%stage='weighted-cut-bound'
      if(all_phi_lower>=0)then
        cut=sqrt(dt);result%whole_young_phi=.true.
      else
        if(margin<=0)return
        lo=0;hi=sqrt(dt);fl=H(lo);fh=H(hi)
        if(.not.alive.or.fl<=0)return
        if(fh>=0)then
          cut=hi;result%whole_young_phi=.true.
        else
          do it=1,64
            result%cut_iterations=it
            mid=(lo+hi)/2;fm=H(mid)
            if(.not.alive)return
            if(abs(fm)<=2d-20.or.hi-lo<=8*spacing(mid))then
              cut=mid;exit
            endif
            square=fm*fm-fl*fh
            if(square<=0)return
            trial=mid+(mid-lo)*fm/sqrt(square)
            if(trial<=lo.or.trial>=hi)then
              if(fm>0)then
                lo=mid;fl=fm
              else
                hi=mid;fh=fm
              endif
              cycle
            endif
            ft=H(trial)
            if(.not.alive)return
            if(abs(ft)<=2d-20)then
              cut=trial;exit
            endif
            if(fm*ft<0)then
              if(mid<trial)then
                lo=mid;fl=fm;hi=trial;fh=ft
              else
                lo=trial;fl=ft;hi=mid;fh=fm
              endif
            else if(fl*ft<0)then
              hi=trial;fh=ft
            else
              lo=trial;fl=ft
            endif
          enddo
          if(cut==0)return
        endif
      endif
      result%stage='positive-young-quadrature'
      do j=1,nq
        x=(flux_nodes(j)+1)/2
        if(result%whole_young_phi)then
          ! Both endpoints need regularization when the positive interval
          ! reaches the frame begin: Tpartial has a 3/2 power there.
          map_denominator=x*x+(1-x)**2
          u=cut*x*x/map_denominator
          map_derivative=2*x*(1-x)/map_denominator**2
        else
          u=cut*x*x
        endif
        y=H(u)
        if(.not.alive)return
        if(result%whole_young_phi)then
          amount=amount+cut*flux_weights(j)*map_derivative/2*u**(2*alpha)*max(y,0d0)
        else
          amount=amount+cut*flux_weights(j)*x*u**(2*alpha)*max(y,0d0)
        endif
      enddo
    else
      result%no_growth=.true.
    endif
    if(present(mean_fraction))then
      y=H(sqrt(dt*mean_fraction))
      if(.not.alive)return
      result%mean_at_fraction=last_mean
    endif
    result%reference=total_T;result%darcy=Dcoef*new_wet*new_wet/2
    result%old_excess=old_extra;result%young_excess=speed*amount
    result%rate=result%darcy+old_extra+speed*amount
    result%cut=cut;result%p1_end=p1;result%p2_eta=p2eta;result%p2_end=p2
    result%mean_lower=mean_min;result%negative_curvature=bminus;result%cut_margin=margin
    if(.not.all(ieee_is_finite([result%reference,result%rate,result%cut])))return
    result%valid=.true.;result%status=1;result%stage='none'
  contains
    logical function tick() result(ok)
      result%work_used=result%work_used+1;ok=result%work_used<=limit
      if(.not.ok)result%status=2
    end function
    function H(root_age) result(value)
      real(real64),intent(in)::root_age
      real(real64)::value,s,r,v,qj,seedj,ratio,mean,part
      integer::k
      value=0
      if(.not.tick())then
        alive=.false.;return
      endif
      s=root_age*root_age/dt
      if(root_age==sqrt(dt))s=1
      if(s<0.or.s>1)then
        alive=.false.;return
      endif
      mean=coefficient/(sqrt(age)+sqrt(age-root_age*root_age));part=0
      do k=1,size(config%source_nodes)
        if(.not.tick())then
          alive=.false.;return
        endif
        v=(config%source_nodes(k)+1)/2;qj=1-v*v
        seedj=config%source_weights(k)*v**(2+2*alpha)
        if(s==0)then
          ratio=1.5d0-alpha*qj/(v*v)
        else if(s==1)then
          ratio=1
        else
          r=1.5d0*c_log1p(-s)+alpha*c_log1p(s*qj/(v*v))
          ratio=-c_expm1(r)/s
        endif
        part=part+seedj*ratio
      enddo
      mean=mean+B*sqrt(dt)*part
      if(.not.ieee_is_finite(mean).or.mean<=0)then
        alive=.false.;return
      endif
      last_mean=mean
      value=A*mean**alpha-2*Dcoef*speed*root_age**(3-2*alpha)
    end function
  end subroutine
end module mod_macropore_arrival_source
