submodule(mod_macropore_pooled_reference) pooled_reference_enclosure
  use mod_macropore_reference_disc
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
  module procedure evaluate_pooled_reference_enclosed
    type template_t
      integer,allocatable::first(:),last(:),birth(:)
    end type
    type panel_t
      integer::domain=0,template=0,depth=0
      real(real128)::left=0,right=0,value=0,error=0
      logical::range=.true.
    end type
    type(reference_disc_t),allocatable::coef(:,:,:)
    type(template_t)::templates(256)
    type(panel_t)::panels(256),left_child,right_child
    type(pooled_contact_report_t)::path_report
    real(real128)::raw(4),raw_error,knots(258),front_error,upper,day,fraction,z,c,w,lo,hi,mid,v,total,error
    type(reference_disc_t)::front,Fd
    integer::limit,max_panels,d,g,j,k,nknots,unique,nt,np,worst,depth
    logical::ok
    result=pooled_reference_enclosure_report_t();limit=work_limit;front_error=0;nt=0;np=0
    max_panels=256;if(present(panel_limit))max_panels=panel_limit
    if(limit<1.or.limit>20000.or..not.context%valid)return
    if(max_panels<1.or.max_panels>256)return
    if(.not.ieee_is_finite(query_day).or..not.ieee_is_finite(absolute_tolerance))return
    if(query_day<context%begin_day.or.query_day>context%end_day.or.absolute_tolerance<=0)return
    if(minval(context%volume0)<0.or.minval(context%volume1)<0.or. &
      max(maxval(context%volume0),maxval(context%volume1))>=context%height)then
      result%status=POOLED_REFERENCE_UNSUPPORTED;return
    endif
    if(context%height-max(maxval(context%volume0),maxval(context%volume1))<= &
      (128._real128+128*context%domains)*epsilon(1._real128)*context%height)then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    if(context%smax==0.or.all(context%wall==0).or.query_day==context%begin_day)then
      if(.not.pay())return
      result%available=.true.;result%spatial_error_bound_available=.true.;result%status=POOLED_REFERENCE_AVAILABLE
      return
    endif
    allocate(coef(4,context%domains,context%groups))
    if(.not.pay())return
    do d=1,context%domains
      if(context%wall(d)==0)cycle
      do g=1,context%groups
        if(.not.room())return
        call pooled_contact_affine_point_coefficients(context%paths(d,g),context%node,raw,raw_error,path_report, &
          limit-result%work_used)
        result%work_used=result%work_used+path_report%work_used
        if(.not.path_report%valid)then
          result%status=POOLED_REFERENCE_UNSUPPORTED;return
        endif
        coef(1,d,g)=reference_disc(raw(1),raw_error);coef(2,d,g)=reference_disc(raw(2),raw_error)
        ! The first capacity is the exact converted binary64 endpoint. Its
        ! change only needs a local subtraction guard, not a whole-column one.
        coef(3,d,g)=reference_disc(raw(3))
        coef(4,d,g)=reference_disc(raw(4),128*epsilon(1._real128)*max(abs(raw(3)),abs(raw(4))))
      enddo
    enddo
    do d=1,context%domains
      if(context%wall(d)==0)cycle
      upper=range_upper(d);nknots=2;knots(1)=0;knots(2)=context%height
      do g=1,context%groups
        if(context%day0(g)>=query_day)exit
        do j=0,1
          if(.not.pay())return
          Fd=reference_disc(0._real128)
          if(j==1)Fd=(reference_disc(min(query_day,context%day1(g)))-context%day0(g))/ &
            (context%day1(g)-context%day0(g))
          if(coef(3,d,g)%c==0)cycle
          front=(coef(1,d,g)+Fd*coef(2,d,g))/(coef(3,d,g)+Fd*coef(4,d,g))*context%height
          if(.not.front%valid)then
            result%status=POOLED_REFERENCE_PRECISION;return
          endif
          z=min(context%height,max(0._real128,front%c))
          lo=min(context%height,max(0._real128,front%c-front%r))
          hi=min(context%height,max(0._real128,front%c+front%r))
          ! Covers physical/template disagreement within uncertain front bands.
          front_error=front_error+4*upper/context%height*max(z-lo,hi-z)
          if(nknots==258)then
            result%status=POOLED_REFERENCE_PANEL_LIMIT;return
          endif
          nknots=nknots+1;knots(nknots)=z
        enddo
      enddo
      do j=2,nknots
        v=knots(j);k=j-1
        do while(k>=1)
          if(.not.pay())return
          if(knots(k)<=v)exit
          knots(k+1)=knots(k);k=k-1
        enddo
        knots(k+1)=v
      enddo
      unique=1
      do j=2,nknots
        if(knots(j)/=knots(unique))then
          unique=unique+1;knots(unique)=knots(j)
        endif
      enddo
      do j=1,unique-1
        if(nt==256.or.np==max_panels)then
          result%status=POOLED_REFERENCE_PANEL_LIMIT;return
        endif
        nt=nt+1
        call prepare_template(d,(knots(j)+knots(j+1))/2,templates(nt),ok)
        if(.not.ok)return
        np=np+1
        call evaluate_panel(d,nt,knots(j),knots(j+1),0,panels(np),ok)
        if(.not.ok)return
      enddo
    enddo
    if(front_error>=real(absolute_tolerance,real128))then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    do
      total=sum(panels(:np)%value);error=sum(panels(:np)%error)+front_error
      error=error+4096*epsilon(1._real128)*(abs(total)+error)
      result%panels=np;result%range_panels=count(panels(:np)%range);result%maximum_depth=maxval(panels(:np)%depth)
      if(error<=real(absolute_tolerance,real128))exit
      if(np==max_panels)then
        result%status=POOLED_REFERENCE_PANEL_LIMIT;return
      endif
      worst=maxloc(panels(:np)%error,dim=1);depth=panels(worst)%depth+1
      if(depth>64)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      mid=(panels(worst)%left+panels(worst)%right)/2
      call evaluate_panel(panels(worst)%domain,panels(worst)%template,panels(worst)%left,mid,depth,left_child,ok)
      if(.not.ok)return
      call evaluate_panel(panels(worst)%domain,panels(worst)%template,mid,panels(worst)%right,depth,right_child,ok)
      if(.not.ok)return
      panels(worst)=left_child;np=np+1;panels(np)=right_child
    enddo
    if(.not.ieee_is_finite(total).or.abs(total)>real(huge(1d0),real128))then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    v=real(real(total,real64),real128);error=error+abs(total-v)
    if(error>real(absolute_tolerance,real128))then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    result%reference=real(v,real64);result%error_allowance=ieee_next_after(real(error,real64),huge(1d0))
    if(result%error_allowance>absolute_tolerance)then
      result%reference=0;result%error_allowance=0;result%status=POOLED_REFERENCE_PRECISION;return
    endif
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
    real(real128) function range_upper(domain)
      integer,intent(in)::domain
      range_upper=context%groups*context%smax*4*context%wall(domain)/context%diameter*context%height/ &
        context%matrix_volume*sqrt(max(0._real128,query_day-context%begin_day))
      range_upper=range_upper*(1+4096*epsilon(1._real128))
    end function
    function at_time(domain,group,kind,Z,last) result(t)
      integer,intent(in)::domain,group,kind
      type(reference_disc_t),intent(in)::Z
      logical,intent(in)::last
      type(reference_disc_t)::t,u
      if(kind==1)then
        if(last)then
          t=reference_disc(min(query_day,context%day1(group)))
        else
          t=reference_disc(context%day0(group))
        endif
      else
        u=-(coef(1,domain,group)-Z/context%height*coef(3,domain,group))/ &
          (coef(2,domain,group)-Z/context%height*coef(4,domain,group))
        t=context%day0(group)+(context%day1(group)-context%day0(group))*u
      endif
    end function
    subroutine prepare_template(domain,height,t,available)
      integer,intent(in)::domain
      real(real128),intent(in)::height
      type(template_t),intent(out)::t
      logical,intent(out)::available
      type(reference_disc_t)::g0,g1,change,Z,s,e
      integer::g,birth
      real(real128)::f,last_end
      available=.false.;allocate(t%first(context%groups),t%last(context%groups),t%birth(context%groups))
      t%first=0;t%last=0;t%birth=0;birth=0;last_end=-1;Z=reference_disc(height)
      do g=1,context%groups
        if(context%day0(g)>=query_day)exit
        if(.not.pay())return
        if(coef(3,domain,g)%c==0)cycle
        f=(min(query_day,context%day1(g))-context%day0(g))/(context%day1(g)-context%day0(g))
        g0=coef(1,domain,g)-Z/context%height*coef(3,domain,g)
        change=coef(2,domain,g)-Z/context%height*coef(4,domain,g);g1=g0+f*change
        if(.not.g0%valid.or..not.g1%valid)exit
        if(max(g0%c+g0%r,g1%c+g1%r)<=0)cycle
        if(abs(g0%c)<=g0%r.or.abs(g1%c)<=g1%r)exit
        t%first(g)=1;if(g0%c<0)t%first(g)=2
        t%last(g)=1;if(g1%c<0)t%last(g)=2
        s=at_time(domain,g,t%first(g),Z,.false.);e=at_time(domain,g,t%last(g),Z,.true.)
        if(.not.s%valid.or..not.e%valid)exit
        if(e%c<=s%c)exit
        if(s%c/=last_end)birth=g
        t%birth(g)=birth;last_end=e%c
      enddo
      if(g<=context%groups)then
        if(context%day0(g)<query_day)then
          result%status=POOLED_REFERENCE_PRECISION;return
        endif
      endif
      available=.true.
    end subroutine
    subroutine modulus(domain,tindex,height,radius,bound,available)
      integer,intent(in)::domain,tindex
      real(real128),intent(in)::height,radius
      real(real128),intent(out)::bound
      logical,intent(out)::available
      type(reference_disc_t)::Z,b,s,e,theta,S0,u0,u1,delta_u,term,sum_bound
      real(real128)::slope,ur,um,v0,v1,uncertainty,norm_gamma
      integer::g,bg
      available=.false.;bound=0;Z=reference_disc(height,radius);sum_bound=reference_disc(0._real128)
      do g=1,context%groups
        if(templates(tindex)%first(g)==0)cycle
        if(.not.pay())return
        bg=templates(tindex)%birth(g)
        b=at_time(domain,bg,templates(tindex)%first(bg),Z,.false.)
        s=at_time(domain,g,templates(tindex)%first(g),Z,.false.)
        e=at_time(domain,g,templates(tindex)%last(g),Z,.true.)
        theta=context%theta0(bg)+(b-context%day0(bg))/(context%day1(bg)-context%day0(bg))* &
          (context%theta1(bg)-context%theta0(bg))
        S0=reference_disc_power((context%theta_s-theta)/(context%theta_s-context%theta_r),context%alpha)*context%smax
        u0=reference_disc(0._real128)
        if(bg/=g)u0=reference_disc_power(s-b,.5_real128)
        u1=reference_disc_power(e-b,.5_real128)
        if(.not.S0%valid.or..not.u0%valid.or..not.u1%valid)return
        if(u0%c>u1%c)return
        slope=(context%volume1(g)-context%volume0(g))/(context%day1(g)-context%day0(g))
        ur=max(u0%r,u1%r);um=max(abs(u0%c),abs(u1%c))
        v0=1-(context%volume0(g)+slope*(b%c+u0%c*u0%c-context%day0(g)))/context%height
        v1=1-(context%volume0(g)+slope*(b%c+u1%c*u1%c-context%day0(g)))/context%height
        uncertainty=abs(slope)/context%height*(b%r+2*um*ur+ur*ur)+ &
          (8192._real128+128*context%domains)*epsilon(1._real128)*(1+abs(v0)+abs(v1))
        if(min(v0,v1)<=uncertainty)return
        norm_gamma=sqrt(max(v0,v1)+uncertainty);delta_u=u1-u0
        if(.not.delta_u%valid)return
        term=reference_disc(reference_disc_upper(S0))* &
          (4*context%wall(domain)/context%diameter*context%height/context%matrix_volume)* &
          reference_disc_upper(delta_u)*norm_gamma
        sum_bound=sum_bound+term
        if(.not.sum_bound%valid)return
      enddo
      bound=reference_disc_upper(sum_bound)*(1+8192*epsilon(1._real128));available=ieee_is_finite(bound)
    end subroutine
    subroutine point(domain,tindex,height,value,error,available)
      integer,intent(in)::domain,tindex
      real(real128),intent(in)::height
      real(real128),intent(out)::value,error
      logical,intent(out)::available
      type(reference_disc_t)::Z,b,s,e,theta,S0,age0,age1
      type(pooled_geometry_increment_t)::increment
      real(real128)::span,slope,V0,V1,pad0,pad1,root_error,base,duration,minvoid,volume_error,geometry_error
      integer::g,bg
      value=0;error=0;available=.false.;Z=reference_disc(height)
      do g=1,context%groups
        if(templates(tindex)%first(g)==0)cycle
        bg=templates(tindex)%birth(g)
        if(bg==g)then
          if(.not.pay())return
          b=at_time(domain,bg,templates(tindex)%first(bg),Z,.false.)
          theta=context%theta0(bg)+(b-context%day0(bg))/(context%day1(bg)-context%day0(bg))* &
            (context%theta1(bg)-context%theta0(bg))
          S0=reference_disc_power((context%theta_s-theta)/(context%theta_s-context%theta_r),context%alpha)*context%smax
          if(.not.S0%valid)return
        endif
        s=at_time(domain,g,templates(tindex)%first(g),Z,.false.)
        e=at_time(domain,g,templates(tindex)%last(g),Z,.true.)
        age0=reference_disc(0._real128);if(bg/=g)age0=s-b
        age1=e-b
        if(.not.age0%valid.or..not.age1%valid)return
        if(age0%c<0.or.age1%c<=age0%c)return
        span=context%day1(g)-context%day0(g);slope=(context%volume1(g)-context%volume0(g))/span
        V0=context%volume0(g)+slope*(s%c-context%day0(g));V1=context%volume0(g)+slope*(e%c-context%day0(g))
        if(.not.room())return
        call evaluate_pooled_geometry_increment(age0%c,age1%c,V0,V1,context%height,context%diameter, &
          context%wall(domain),context%matrix_volume,S0%c,real(absolute_tolerance,real128)/ &
          (64*max(1,context%groups)),increment,limit-result%work_used)
        result%work_used=result%work_used+increment%work_used
        if(.not.increment%available)then
          if(increment%status==2)result%status=POOLED_REFERENCE_WORK_LIMIT
          return
        endif
        pad0=age0%r;pad1=age1%r
        root_error=pad1/(sqrt(age1%c)+sqrt(max(0._real128,age1%c-pad1)))
        if(age0%c>0)root_error=root_error+pad0/(sqrt(age0%c)+sqrt(max(0._real128,age0%c-pad0)))
        duration=(age1%c-age0%c)/(sqrt(age1%c)+sqrt(age0%c))
        base=4*context%wall(domain)/context%diameter*context%height/context%matrix_volume
        minvoid=1-max(V0,V1)/context%height
        volume_error=abs(slope)*(b%r+max(s%r,e%r))+(8192._real128+128*context%domains)*epsilon(1._real128)* &
          max(context%height,abs(V0),abs(V1))
        if(minvoid<=volume_error/context%height)return
        geometry_error=volume_error/context%height/(2*sqrt(minvoid-volume_error/context%height))
        value=value+increment%value
        error=error+increment%error_allowance+base*(reference_disc_upper(S0)* &
          (root_error+geometry_error*(duration+root_error))+S0%r*(duration+root_error))
      enddo
      error=error+8192*epsilon(1._real128)*(abs(value)+error)
      available=all(ieee_is_finite([value,error]))
    end subroutine
    subroutine evaluate_panel(domain,tindex,a,b,depth,p,available)
      integer,intent(in)::domain,tindex,depth
      real(real128),intent(in)::a,b
      type(panel_t),intent(out)::p
      logical,intent(out)::available
      real(real128)::width,mid,norm,spatial,sampled,inner,value,error,weight
      logical::supported
      integer::k
      available=.false.;p=panel_t();p%domain=domain;p%template=tindex;p%left=a;p%right=b;p%depth=depth
      if(.not.pay())return
      width=b-a;mid=(a+b)/2
      p%value=range_upper(domain)*width/(2*context%height);p%error=p%value
      call modulus(domain,tindex,mid,width*4.25_real128/4,norm,supported)
      if(result%status==POOLED_REFERENCE_WORK_LIMIT)return
      if(supported)then
        spatial=4*width/context%height*norm*4._real128**(-28)/.75_real128
        sampled=0;inner=0
        do k=1,14
          call point(domain,tindex,mid+width*gx(k)/2,value,error,supported)
          if(result%status==POOLED_REFERENCE_WORK_LIMIT)return
          if(.not.supported)exit
          weight=width*gw(k)/(2*context%height);sampled=sampled+weight*value;inner=inner+weight*error
        enddo
        if(supported)then
          inner=inner+8192*14*epsilon(1._real128)*width/context%height*(norm+abs(sampled))
          if(spatial+inner<p%error)then
            p%value=sampled;p%error=spatial+inner;p%range=.false.
          endif
        endif
      endif
      available=.true.
    end subroutine
  end procedure
end submodule
