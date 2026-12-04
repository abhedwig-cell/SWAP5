submodule(mod_macropore_pooled_reference) pooled_reference_birth_window
  use mod_macropore_reference_disc
  use mod_macropore_reference_hyperbolic
  implicit none
  real(real128),parameter::gx(14)=[ &
    -0.986283808696812338841597266704052801676091407239_real128, &
    -0.92843488366357351733639113937787426447703921041_real128, &
    -0.827201315069764993189794742650394961039701101475_real128, &
    -0.687292904811685470148019803019334137538401212747_real128, &
    -0.515248636358154091965290718551188662308885282569_real128, &
    -0.319112368927889760435671824168475466834261203534_real128, &
    -0.108054948707343662066244650219834747611951605474_real128, &
    0.108054948707343662066244650219834747611951605474_real128, &
    0.319112368927889760435671824168475466834261203534_real128, &
    0.515248636358154091965290718551188662308885282569_real128, &
    0.687292904811685470148019803019334137538401212747_real128, &
    0.827201315069764993189794742650394961039701101475_real128, &
    0.92843488366357351733639113937787426447703921041_real128, &
    0.986283808696812338841597266704052801676091407239_real128]
  real(real128),parameter::gw(14)=[ &
    0.0351194603317518630318328761381917806197056092771_real128, &
    0.0801580871597602098056332770628543095836977853946_real128, &
    0.12151857068790318468941480907247662595666934569_real128, &
    0.157203167158193534569601938623842156605668037337_real128, &
    0.185538397477937813741716590125157036248922602937_real128, &
    0.205198463721295603965924065661218055710339061309_real128, &
    0.215263853463157790195876443316260035274997558054_real128, &
    0.215263853463157790195876443316260035274997558054_real128, &
    0.205198463721295603965924065661218055710339061309_real128, &
    0.185538397477937813741716590125157036248922602937_real128, &
    0.157203167158193534569601938623842156605668037337_real128, &
    0.12151857068790318468941480907247662595666934569_real128, &
    0.0801580871597602098056332770628543095836977853946_real128, &
    0.0351194603317518630318328761381917806197056092771_real128]
contains
  ! Explicit selected chart family, never automatic replacement of the
  ! generic history route: current affine group, growing unsaturated front,
  ! births on both sides of b, and exactly proved uniform old support.
  module procedure evaluate_pooled_reference_birth_window
    type chart_t
      integer::domain=0,kind=0
      type(reference_disc_t)::lo,hi
    end type
    type panel_t
      integer::chart=0,depth=0
      real(real128)::left=0,right=0,value=0,error=0
      logical::range=.true.
    end type
    type(chart_t),allocatable::charts(:)
    type(panel_t)::panels(256),lc,rc
    type(reference_disc_t),allocatable::coef(:,:),kappa(:)
    type(reference_disc_t)::width,entry,temp,root,Sold,u0,u1,delta_disc,delta_root
    type(pooled_contact_report_t)::path_report
    real(real128)::t0,span,delta,slope,raw(4),raw_error,w0,w1,c0,c1,wp,cp
    real(real128)::total,error,old,old_error,value,bound,mid,v,physical_upper
    integer::limit,max_panels,g,d,j,k,nc,np,worst,depth
    logical::ok
    result=pooled_reference_enclosure_report_t();limit=work_limit;max_panels=256
    if(present(panel_limit))max_panels=panel_limit
    if(limit<1.or.limit>20000.or..not.context%valid)return
    if(max_panels<1.or.max_panels>256)return
    if(.not.all(ieee_is_finite([window_begin,query_day,real(absolute_tolerance,real128)])))return
    if(absolute_tolerance<=0.or.window_begin<context%begin_day.or.window_begin>query_day)return
    if(query_day/=context%end_day)return
    if(.not.allocated(context%front_supported))then
      result%status=POOLED_REFERENCE_UNSUPPORTED;return
    endif
    if(window_begin==query_day.or.context%smax==0.or.all(context%wall==0))then
      if(.not.pay())return
      result%available=.true.;result%spatial_error_bound_available=.true.;result%status=POOLED_REFERENCE_AVAILABLE;return
    endif
    g=context%groups;t0=context%day0(g);span=context%day1(g)-t0;delta=query_day-window_begin
    if(window_begin<=t0)then
      result%status=POOLED_REFERENCE_UNSUPPORTED;return
    endif
    if(context%height-max(context%volume0(g),context%volume1(g))<= &
      (8192._real128+128*context%domains)*epsilon(1._real128)*context%height)then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    slope=(context%volume1(g)-context%volume0(g))/span
    delta_disc=reference_disc(delta,1024*epsilon(1._real128)*query_day)
    delta_root=reference_disc_power(delta_disc,.5_real128)
    if(.not.delta_root%valid)then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    allocate(coef(4,context%domains),kappa(context%domains),charts(2*context%domains))
    nc=0;np=0;old=0;old_error=0
    do d=1,context%domains
      if(context%wall(d)==0)cycle
      if(.not.pay())return
      w0=real(context%front_water(d,1,g),real128);w1=real(context%front_water(d,2,g),real128)
      c0=real(context%front_capacity(d,1,g),real128);c1=real(context%front_capacity(d,2,g),real128)
      if(w0==0.and.w1==0)cycle
      if(min(c0,c1)<=0.or..not.context%front_supported(d,2,g))then
        result%status=POOLED_REFERENCE_UNSUPPORTED;return
      endif
      if(.not.room())return
      call pooled_contact_affine_point_coefficients(context%paths(d,g),context%node,raw,raw_error,path_report, &
        limit-result%work_used)
      result%work_used=result%work_used+path_report%work_used
      if(.not.path_report%valid)then
        if(path_report%status==CONTACT_PATH_WORK_LIMIT)then
          result%status=POOLED_REFERENCE_WORK_LIMIT
        else
          result%status=POOLED_REFERENCE_UNSUPPORTED
        endif
        return
      endif
      coef(1,d)=reference_disc(raw(1),raw_error);coef(2,d)=reference_disc(raw(2),raw_error)
      coef(3,d)=reference_disc(raw(3));coef(4,d)=reference_disc(raw(4),128*epsilon(1._real128)*max(abs(raw(3)),abs(raw(4))))
      kappa(d)=coef(2,d)*coef(3,d)-coef(1,d)*coef(4,d)
      if(.not.kappa(d)%valid)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      if(kappa(d)%c<=kappa(d)%r)then
        result%status=POOLED_REFERENCE_UNSUPPORTED;return
      endif
      ! At this endpoint the paid column provenance proves F(q)=W/C
      ! without clamping; W<=C proves the newborn chart exits at q.
      if(w0>0)then
        ! Every factor is an ORIGINAL binary64 converted exactly to real128.
        ! Each product has <=106 significant bits; direct order is exact.
        ! Valid pooled affine gaps then prove old support stayed continuously
        ! wet. A rounded quotient/equal-centre test never grants chronology.
        do j=1,context%groups
          do k=1,2
            if(.not.pay())return
            wp=real(context%front_water(d,k,j),real128);cp=real(context%front_capacity(d,k,j),real128)
            if(cp<=0.or.wp*c0<w0*cp)then
              result%status=POOLED_REFERENCE_UNSUPPORTED;return
            endif
          enddo
        enddo
        width=reference_disc(w0)/reference_disc(c0)
        Sold=reference_disc_power(reference_disc((context%theta_s-context%theta0(1))/(context%theta_s-context%theta_r), &
          1024*epsilon(1._real128)),context%alpha)*context%smax
        u0=reference_disc_power(reference_disc(window_begin-context%begin_day,1024*epsilon(1._real128)*query_day),.5_real128)
        u1=reference_disc_power(reference_disc(query_day-context%begin_day,1024*epsilon(1._real128)*query_day),.5_real128)
        call increment(d,reference_disc(context%begin_day),u0,u1,Sold,value,bound,ok)
        if(.not.ok)then
          if(result%status/=POOLED_REFERENCE_WORK_LIMIT)result%status=POOLED_REFERENCE_PRECISION
          return
        endif
        old=old+width%c*value;old_error=old_error+reference_disc_upper(width)*bound+width%r*abs(value)
      endif
      if(w0>0.or.(context%front_supported(d,1,g).and.w0==0))then
        entry=reference_disc(t0)
      else
        entry=t0-span*coef(1,d)/coef(2,d)
      endif
      if(.not.entry%valid)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      temp=window_begin-entry
      if(.not.temp%valid)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      if(temp%c>temp%r)then
        root=reference_disc_power(temp,.5_real128)
        if(.not.root%valid)then
          result%status=POOLED_REFERENCE_PRECISION;return
        endif
        root=reference_hyperbolic_asinh(root/delta_root)
        if(.not.root%valid)then
          result%status=POOLED_REFERENCE_PRECISION;return
        endif
        nc=nc+1;charts(nc)=chart_t(d,1,reference_disc(0._real128),root)
        temp=reference_disc(delta,1024*epsilon(1._real128)*query_day)
      else if(temp%c<(-temp%r))then
        ! This domain was still dry at the production-window begin. Its
        ! births all occur AFTER that time: retain their actual birth/S0
        ! and integrate only the positive q-r**2 chart from entry to q.
        temp=query_day-entry
      else
        ! Overlapping uncertain boundaries do not establish an identity.
        result%status=POOLED_REFERENCE_UNSUPPORTED;return
      endif
      root=reference_disc_power(temp,.5_real128)
      if(.not.root%valid)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      nc=nc+1;charts(nc)=chart_t(d,2,reference_disc(0._real128),root)
    enddo
    do j=1,nc
      if(np==max_panels)then
        result%status=POOLED_REFERENCE_PANEL_LIMIT;result%panels=np;return
      endif
      np=np+1;call panel(j,0._real128,1._real128,0,panels(np),ok)
      if(.not.ok)return
    enddo
    do
      total=old+sum(panels(:np)%value);error=old_error+sum(panels(:np)%error)
      error=error+8192*epsilon(1._real128)*(abs(total)+error)
      result%panels=np;result%range_panels=count(panels(:np)%range)
      result%maximum_depth=0;if(np>0)result%maximum_depth=maxval(panels(:np)%depth)
      if(error<=real(absolute_tolerance,real128))exit
      if(np==max_panels)then
        result%status=POOLED_REFERENCE_PANEL_LIMIT;return
      endif
      worst=maxloc(panels(:np)%error,dim=1);depth=panels(worst)%depth+1
      if(depth>64)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      mid=(panels(worst)%left+panels(worst)%right)/2
      call panel(panels(worst)%chart,panels(worst)%left,mid,depth,lc,ok)
      if(.not.ok)return
      call panel(panels(worst)%chart,mid,panels(worst)%right,depth,rc,ok)
      if(.not.ok)return
      panels(worst)=lc;np=np+1;panels(np)=rc
    enddo
    if(.not.all(ieee_is_finite([total,error])).or.abs(total)>real(huge(1d0),real128))then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    v=real(real(total,real64),real128);error=error+abs(total-v)
    if(error>real(absolute_tolerance,real128))then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    physical_upper=real(ieee_next_after(real(error,real64),huge(1d0)),real128)
    if(physical_upper>real(absolute_tolerance,real128))then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    result%reference=real(v,real64);result%error_allowance=real(physical_upper,real64)
    result%available=.true.;result%spatial_error_bound_available=.true.;result%status=POOLED_REFERENCE_AVAILABLE
  contains
    logical function pay()
      result%work_used=result%work_used+1;pay=result%work_used<=limit
      if(.not.pay)result%status=POOLED_REFERENCE_WORK_LIMIT
    end function
    logical function room()
      room=result%work_used<limit
      if(.not.room)then
        result%work_used=limit+1;result%status=POOLED_REFERENCE_WORK_LIMIT
      endif
    end function
    subroutine fields(ci,U,born,a0,a1,S,J,du,ok)
      integer,intent(in)::ci
      type(reference_disc_t),intent(in)::U
      type(reference_disc_t),intent(out)::born,a0,a1,S,J,du
      logical,intent(out)::ok
      type(reference_disc_t)::R,capacity,theta,density,sh,ch,jac
      integer::domain
      domain=charts(ci)%domain
      R=charts(ci)%lo+(charts(ci)%hi-charts(ci)%lo)*U
      if(charts(ci)%kind==1)then
        sh=reference_hyperbolic_sinh(R);ch=reference_hyperbolic_cosh(R)
        born=window_begin-delta_disc*sh*sh;a0=delta_root*sh;a1=delta_root*ch
        du=delta_root*reference_hyperbolic_exp(-R);jac=2._real128*delta_disc*sh*ch
      else
        born=query_day-R*R;a0=reference_disc(0._real128);a1=R;du=R;jac=2._real128*R
      endif
      capacity=coef(3,domain)+(born-t0)/span*coef(4,domain)
      density=kappa(domain)/(span*capacity*capacity)
      theta=context%theta0(g)+(born-t0)/span*(context%theta1(g)-context%theta0(g))
      S=reference_disc_power((context%theta_s-theta)/(context%theta_s-context%theta_r),context%alpha)*context%smax
      J=jac*density*(charts(ci)%hi-charts(ci)%lo)
      ok=born%valid.and.a0%valid.and.a1%valid.and.S%valid.and.J%valid.and.du%valid
    end subroutine
    subroutine geometry(born,a0,a1,V0,V1,uncertainty,ok)
      type(reference_disc_t),intent(in)::born,a0,a1
      real(real128),intent(out)::V0,V1,uncertainty
      logical,intent(out)::ok
      real(real128)::um,ur
      um=max(abs(a0%c),abs(a1%c));ur=max(a0%r,a1%r)
      V0=context%volume0(g)+slope*(born%c+a0%c*a0%c-t0)
      V1=context%volume0(g)+slope*(born%c+a1%c*a1%c-t0)
      uncertainty=abs(slope)*(born%r+2*um*ur+ur*ur)+ &
        (8192._real128+128*context%domains)*epsilon(1._real128)*max(context%height,abs(V0),abs(V1))
      ok=context%height-max(V0,V1)>uncertainty
    end subroutine
    subroutine modulus(ci,U,norm,ok)
      integer,intent(in)::ci
      type(reference_disc_t),intent(in)::U
      real(real128),intent(out)::norm
      logical,intent(out)::ok
      type(reference_disc_t)::born,a0,a1,S,J,du
      real(real128)::V0,V1,uncertainty
      ok=.false.;norm=0
      if(.not.pay())return
      call fields(ci,U,born,a0,a1,S,J,du,ok)
      if(.not.ok)return
      call geometry(born,a0,a1,V0,V1,uncertainty,ok)
      if(.not.ok)return
      ! Same exact root pair: cosh(v)-sinh(v)=exp(-v).
      ok=du%valid;if(.not.ok)return
      norm=reference_disc_upper(S)*reference_disc_upper(J)* &
        (4*context%wall(charts(ci)%domain)/context%diameter*context%height/context%matrix_volume)* &
        reference_disc_upper(du)*sqrt(1-min(V0,V1)/context%height+uncertainty/context%height)* &
        (1+8192*epsilon(1._real128))
      ok=ieee_is_finite(norm)
    end subroutine
    subroutine increment(domain,born,a0,a1,S,value,error,ok)
      integer,intent(in)::domain
      type(reference_disc_t),intent(in)::born,a0,a1,S
      real(real128),intent(out)::value,error
      logical,intent(out)::ok
      type(pooled_geometry_increment_t)::part
      real(real128)::V0,V1,uncertainty,root_error,duration,geom_error,base
      value=0;error=0;ok=.false.
      if(.not.born%valid.or..not.a0%valid.or..not.a1%valid.or..not.S%valid)return
      if(a0%c<0.or.a1%c<=a0%c)return
      call geometry(born,a0,a1,V0,V1,uncertainty,ok)
      if(.not.ok)return
      ok=.false.
      if(.not.room())return
      call evaluate_pooled_geometry_increment(a0%c*a0%c,a1%c*a1%c,V0,V1,context%height,context%diameter, &
        context%wall(domain),context%matrix_volume,S%c,real(absolute_tolerance,real128)/1024,part,limit-result%work_used)
      result%work_used=result%work_used+part%work_used
      if(.not.part%available)then
        if(part%status==2)result%status=POOLED_REFERENCE_WORK_LIMIT
        return
      endif
      root_error=a0%r+a1%r+4096*epsilon(1._real128)*max(abs(a0%c),abs(a1%c))
      duration=a1%c-a0%c
      geom_error=uncertainty/context%height/(2*sqrt(1-max(V0,V1)/context%height-uncertainty/context%height))
      base=4*context%wall(domain)/context%diameter*context%height/context%matrix_volume
      value=part%value
      error=part%error_allowance+base*(reference_disc_upper(S)*(root_error+geom_error*(duration+root_error))+ &
        S%r*(duration+root_error))
      error=error+8192*epsilon(1._real128)*(abs(value)+error)
      ok=all(ieee_is_finite([value,error]))
    end subroutine
    subroutine point(ci,U,value,error,ok)
      integer,intent(in)::ci
      type(reference_disc_t),intent(in)::U
      real(real128),intent(out)::value,error
      logical,intent(out)::ok
      type(reference_disc_t)::born,a0,a1,S,J,du
      real(real128)::v,e
      value=0;error=0;ok=.false.
      if(.not.pay())return
      call fields(ci,U,born,a0,a1,S,J,du,ok)
      if(.not.ok)return
      call increment(charts(ci)%domain,born,a0,a1,S,v,e,ok)
      if(.not.ok)return
      value=J%c*v;error=reference_disc_upper(J)*e+abs(v)*J%r
      error=error+8192*epsilon(1._real128)*(abs(value)+error)
    end subroutine
    subroutine panel(ci,a,b,depth,p,ok)
      integer,intent(in)::ci,depth
      real(real128),intent(in)::a,b
      type(panel_t),intent(out)::p
      logical,intent(out)::ok
      type(reference_disc_t)::U,range_jac,sh,ch
      real(real128)::width,mid,upper,norm,spatial,sampled,inner,value,error,Cmin
      integer::k,domain
      logical::supported
      p=panel_t();p%chart=ci;p%depth=depth;p%left=a;p%right=b;ok=.false.
      if(.not.pay())return
      domain=charts(ci)%domain;width=b-a;mid=(a+b)/2
      Cmin=min(real(context%front_capacity(domain,1,g),real128),real(context%front_capacity(domain,2,g),real128))
      if(charts(ci)%kind==1)then
        sh=reference_hyperbolic_sinh(charts(ci)%hi);ch=reference_hyperbolic_cosh(charts(ci)%hi)
        range_jac=2._real128*delta_disc*sh*ch*(charts(ci)%hi-charts(ci)%lo)
      else
        range_jac=2._real128*charts(ci)%hi*(charts(ci)%hi-charts(ci)%lo)
      endif
      if(.not.range_jac%valid)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      upper=reference_disc_upper(range_jac)*reference_disc_upper(kappa(domain))/(span*Cmin*Cmin)*context%smax* &
        (4*context%wall(domain)/context%diameter*context%height/context%matrix_volume)*sqrt(delta)* &
        (1+8192*epsilon(1._real128))
      p%value=upper*width/2;p%error=p%value
      U=reference_disc(mid,width*4.25_real128/4)
      call modulus(ci,U,norm,supported)
      if(result%status==POOLED_REFERENCE_WORK_LIMIT)return
      if(supported)then
        spatial=4*width*norm*4._real128**(-28)/.75_real128;sampled=0;inner=0
        do k=1,14
          U=reference_disc(mid+width*gx(k)/2,1024*epsilon(1._real128)*max(abs(mid),width))
          call point(ci,U,value,error,supported)
          if(result%status==POOLED_REFERENCE_WORK_LIMIT)return
          if(.not.supported)exit
          sampled=sampled+width*gw(k)/2*value;inner=inner+width*gw(k)/2*error
        enddo
        if(supported)then
          inner=inner+8192*14*epsilon(1._real128)*width*(norm+abs(sampled))
          if(spatial+inner<p%error)then
            p%value=sampled;p%error=spatial+inner;p%range=.false.
          endif
        endif
      endif
      ok=.true.
    end subroutine
  end procedure
end submodule
