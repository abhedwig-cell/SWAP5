submodule(mod_macropore_pooled_reference) pooled_reference_factored
  use mod_macropore_reference_endpoint_root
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
  module procedure evaluate_pooled_reference_factored
    call evaluate_window_impl(context,context%begin_day,query_day,absolute_tolerance,result,work_limit,panel_limit,factor_uses)
  end procedure
  module procedure evaluate_pooled_reference_window
    call evaluate_window_impl(context,window_begin,query_day,absolute_tolerance,result,work_limit,panel_limit,factor_uses)
  end procedure
  subroutine evaluate_window_impl(context,window_begin,query_day,absolute_tolerance,result,work_limit,panel_limit,factor_uses)
    type(pooled_reference_context_t),intent(in)::context
    real(real128),intent(in)::window_begin,query_day
    real(real64),intent(in)::absolute_tolerance
    type(pooled_reference_enclosure_report_t),intent(out)::result
    integer,intent(in)::work_limit
    integer,intent(in),optional::panel_limit
    integer,intent(out),optional::factor_uses
    type boundary_t
      type(reference_disc_t)::x
      logical,allocatable::alias(:,:)
    end type
    type template_t
      integer,allocatable::first(:),last(:),birth(:),factor(:,:),production_first(:)
      type(boundary_t)::lo,hi
      logical::uniform=.false.
    end type
    type panel_t
      integer::domain=0,template=0,depth=0
      real(real128)::left=0,right=0,value=0,error=0
      logical::range=.true.
    end type
    type(reference_disc_t),allocatable::coef(:,:,:)
    type(boundary_t)::knots(258),moving
    type(template_t)::templates(256)
    type(panel_t)::panels(256),left_child,right_child
    type(pooled_contact_report_t)::path_report
    real(real128)::raw(4),raw_error,v,total,error,mid
    integer::limit,max_panels,d,g,j,k,nknots,nt,np,worst,depth,uses
    logical::ok
    result=pooled_reference_enclosure_report_t();limit=work_limit;nt=0;np=0;uses=0
    if(present(factor_uses))factor_uses=0
    max_panels=256;if(present(panel_limit))max_panels=panel_limit
    if(limit<1.or.limit>20000.or..not.context%valid)return
    if(max_panels<1.or.max_panels>256)return
    if(.not.ieee_is_finite(query_day).or..not.ieee_is_finite(absolute_tolerance))return
    if(query_day<context%begin_day.or.query_day>context%end_day.or.absolute_tolerance<=0)return
    if(.not.ieee_is_finite(window_begin))return
    if(window_begin<context%begin_day.or.window_begin>query_day)return
    if(.not.allocated(context%front_supported))then
      result%status=POOLED_REFERENCE_UNSUPPORTED;return
    endif
    if(context%height-max(maxval(context%volume0),maxval(context%volume1))<= &
      (128._real128+128*context%domains)*epsilon(1._real128)*context%height)then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    if(context%smax==0.or.all(context%wall==0).or.query_day==context%begin_day.or.query_day==window_begin)then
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
        coef(3,d,g)=reference_disc(raw(3))
        coef(4,d,g)=reference_disc(raw(4),128*epsilon(1._real128)*max(abs(raw(3)),abs(raw(4))))
      enddo
    enddo
    do d=1,context%domains
      if(context%wall(d)==0)cycle
      do j=1,2
        knots(j)%x=reference_disc(real(j-1,real128))
        if(allocated(knots(j)%alias))deallocate(knots(j)%alias)
        allocate(knots(j)%alias(context%groups,4));knots(j)%alias=.false.
      enddo
      nknots=2
      do g=1,context%groups
        if(context%day0(g)>=query_day)exit
        do j=1,2
          k=j;if(j==2.and.query_day<context%day1(g))k=3
          call add_boundary(d,g,k,ok)
          if(.not.ok)return
        enddo
        if(context%day0(g)<window_begin.and.window_begin<min(query_day,context%day1(g)))then
          call add_boundary(d,g,4,ok)
          if(.not.ok)return
        endif
      enddo
      do j=2,nknots
        moving=knots(j);k=j-1
        do while(k>=1)
          if(.not.pay())return
          if(knots(k)%x%c<=moving%x%c)exit
          knots(k+1)=knots(k);k=k-1
        enddo
        knots(k+1)=moving
      enddo
      do j=1,nknots-1
        ! Distinct uncertain boundaries need a proved order. Numerically
        ! close/equal centres never join provenance or grant a factor.
        if(knots(j+1)%x%c-knots(j+1)%x%r<=knots(j)%x%c+knots(j)%x%r)then
          result%status=POOLED_REFERENCE_PRECISION;return
        endif
        if(nt==256.or.np==max_panels)then
          result%status=POOLED_REFERENCE_PANEL_LIMIT;return
        endif
        nt=nt+1
        call prepare_template(d,knots(j),knots(j+1),templates(nt),ok)
        if(.not.ok)return
        np=np+1;call evaluate_panel(d,nt,0._real128,1._real128,0,panels(np),ok)
        if(.not.ok)return
      enddo
    enddo
    do
      total=sum(panels(:np)%value);error=sum(panels(:np)%error)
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
    if(present(factor_uses))factor_uses=uses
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
        context%matrix_volume*sqrt(max(0._real128,query_day-context%begin_day))*(1+4096*epsilon(1._real128))
      if(window_begin>context%begin_day)range_upper= &
        count(context%day0<query_day.and.context%day1>window_begin)*context%smax*4*context%wall(domain)/ &
        context%diameter*context%height/context%matrix_volume*sqrt(query_day-window_begin)*(1+4096*epsilon(1._real128))
    end function
    real(real128) function tag_day(group,side)
      integer,intent(in)::group,side
      tag_day=query_day
      if(side==1)tag_day=context%day0(group)
      if(side==2)tag_day=context%day1(group)
      if(side==4)tag_day=window_begin
    end function
    subroutine add_boundary(domain,group,side,available)
      integer,intent(in)::domain,group,side
      logical,intent(out)::available
      type(reference_disc_t)::front,Fd
      real(real64)::w,c
      integer::i,h,s
      logical::same
      available=.false.
      if(.not.pay())return
      if(coef(3,domain,group)%c==0)then
        available=.true.;return
      endif
      Fd=(reference_disc(tag_day(group,side))-context%day0(group))/(context%day1(group)-context%day0(group))
      front=(coef(1,domain,group)+Fd*coef(2,domain,group))/(coef(3,domain,group)+Fd*coef(4,domain,group))
      if(side<=2)then
        if(context%front_supported(domain,side,group))then
          w=context%front_water(domain,side,group);c=context%front_capacity(domain,side,group)
          if(c>0)then
            front=reference_disc(real(w,real128))/real(c,real128)
            if(w==0)front=reference_disc(0._real128)
            if(w==c)front=reference_disc(1._real128)
          endif
        endif
      endif
      if(.not.front%valid)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      if(front%c+front%r<0.or.front%c-front%r>1)then
        available=.true.;return
      endif
      if(front%c-front%r<0.or.front%c+front%r>1)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      do i=1,nknots
        if(.not.pay())return
        same=front%r==0.and.knots(i)%x%r==0.and.front%c==knots(i)%x%c
        if(side<=2)then
          if(context%front_supported(domain,side,group))then
            do h=1,context%groups
              do s=1,2
                if(.not.knots(i)%alias(h,s))cycle
                if(.not.pay())return
                if(.not.context%front_supported(domain,s,h))cycle
                same=same.or.(context%front_water(domain,side,group)==context%front_water(domain,s,h).and. &
                  context%front_capacity(domain,side,group)==context%front_capacity(domain,s,h))
              enddo
            enddo
          endif
        endif
        if(same)then
          knots(i)%alias(group,side)=.true.;available=.true.;return
        endif
      enddo
      if(nknots==258)then
        result%status=POOLED_REFERENCE_PANEL_LIMIT;return
      endif
      nknots=nknots+1;knots(nknots)%x=front
      if(allocated(knots(nknots)%alias))deallocate(knots(nknots)%alias)
      allocate(knots(nknots)%alias(context%groups,4));knots(nknots)%alias=.false.
      knots(nknots)%alias(group,side)=.true.;available=.true.
    end subroutine
    function at_time(domain,group,kind,X,last) result(t)
      integer,intent(in)::domain,group,kind
      type(reference_disc_t),intent(in)::X
      logical,intent(in)::last
      type(reference_disc_t)::t,u
      if(kind==3)then
        t=reference_disc(window_begin)
      else if(kind==1)then
        t=reference_disc(context%day0(group))
        if(last)t=reference_disc(min(query_day,context%day1(group)))
      else
        u=-(coef(1,domain,group)-X*coef(3,domain,group))/(coef(2,domain,group)-X*coef(4,domain,group))
        t=context%day0(group)+(context%day1(group)-context%day0(group))*u
      endif
    end function
    subroutine time_coefficients(domain,group,kind,last,N,Dn)
      integer,intent(in)::domain,group,kind
      logical,intent(in)::last
      type(reference_disc_t),intent(out)::N(2),Dn(2)
      real(real128)::span
      if(kind==1.or.kind==3)then
        N(1)=reference_disc(context%day0(group));if(last)N(1)=reference_disc(min(query_day,context%day1(group)))
        if(kind==3)N(1)=reference_disc(window_begin)
        N(2)=reference_disc(0._real128);Dn(1)=reference_disc(1._real128);Dn(2)=reference_disc(0._real128)
      else
        span=context%day1(group)-context%day0(group)
        N(1)=context%day0(group)*coef(2,domain,group)-span*coef(1,domain,group)
        N(2)=span*coef(3,domain,group)-context%day0(group)*coef(4,domain,group)
        Dn(1)=coef(2,domain,group);Dn(2)=-coef(4,domain,group)
      endif
    end subroutine
    subroutine endpoint_time(group,kind,last,boundary,time,available)
      integer,intent(in)::group,kind
      logical,intent(in)::last
      type(boundary_t),intent(in)::boundary
      real(real128),intent(out)::time
      logical,intent(out)::available
      integer::s
      available=.true.;time=context%day0(group)
      if(kind==1.or.kind==3)then
        if(last)time=min(query_day,context%day1(group))
        if(kind==3)time=window_begin
        return
      endif
      available=.false.
      do s=1,4
        if(.not.boundary%alias(group,s))cycle
        if(available)then
          if(time/=tag_day(group,s))then
            available=.false.;return
          endif
        endif
        time=tag_day(group,s);available=.true.
      enddo
    end subroutine
    subroutine prepare_template(domain,lo,hi,t,available)
      integer,intent(in)::domain
      type(boundary_t),intent(in)::lo,hi
      type(template_t),intent(out)::t
      logical,intent(out)::available
      type(reference_disc_t)::g0,g1,change,X,s,e,den,N(2),Dn(2),Nb(2),Db(2)
      type(boundary_t)::boundary
      integer::g,birth,a,k,kind
      real(real128)::f,last_end,td,bd
      logical::ta,ba
      available=.false.;t%lo=lo;t%hi=hi
      allocate(t%first(context%groups),t%last(context%groups),t%birth(context%groups),t%factor(2,context%groups),t%production_first(context%groups))
      t%first=0;t%last=0;t%birth=0;t%factor=0;birth=0;last_end=-1;X=(lo%x+hi%x)/2._real128
      do g=1,context%groups
        if(context%day0(g)>=query_day)exit
        if(.not.pay())return
        if(coef(3,domain,g)%c==0)cycle
        f=(min(query_day,context%day1(g))-context%day0(g))/(context%day1(g)-context%day0(g))
        g0=coef(1,domain,g)-X*coef(3,domain,g)
        change=coef(2,domain,g)-X*coef(4,domain,g);g1=g0+f*change
        if(.not.g0%valid.or..not.g1%valid)exit
        if(max(g0%c+g0%r,g1%c+g1%r)<=0)cycle
        if(abs(g0%c)<=g0%r.or.abs(g1%c)<=g1%r)exit
        t%first(g)=1;if(g0%c<0)t%first(g)=2
        t%last(g)=1;if(g1%c<0)t%last(g)=2
        s=at_time(domain,g,t%first(g),X,.false.);e=at_time(domain,g,t%last(g),X,.true.)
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
      t%production_first=t%first
      if(window_begin>context%begin_day)then
        do g=1,context%groups
          if(t%first(g)==0)cycle
          if(.not.pay())return
          if(context%day1(g)<=window_begin)then
            t%production_first(g)=0;cycle
          endif
          s=at_time(domain,g,t%first(g),X,.false.);e=at_time(domain,g,t%last(g),X,.true.)
          if(e%c+e%r<=window_begin)then
            t%production_first(g)=0;cycle
          endif
          if(e%c-e%r<=window_begin)then
            result%status=POOLED_REFERENCE_PRECISION;return
          endif
          if(s%c+s%r<window_begin)then
            t%production_first(g)=3
          else if(s%c-s%r<window_begin)then
            result%status=POOLED_REFERENCE_PRECISION;return
          endif
        enddo
      endif
      t%uniform=.true.
      do g=1,context%groups
        if(t%production_first(g)==0)cycle
        if(t%production_first(g)==2.or.t%last(g)==2.or.t%first(t%birth(g))==2)t%uniform=.false.
      enddo
      do g=1,context%groups
        if(t%production_first(g)==0)cycle
        birth=t%birth(g)
        call time_coefficients(domain,birth,t%first(birth),.false.,Nb,Db)
        do a=1,2
          if(a==1.and.birth==g.and.t%production_first(g)==t%first(g))cycle
          kind=t%production_first(g);if(a==2)kind=t%last(g)
          call time_coefficients(domain,g,kind,a==2,N,Dn)
          do k=1,2
            if(.not.pay())return
            boundary=lo;if(k==2)boundary=hi
            call endpoint_time(g,kind,a==2,boundary,td,ta)
            call endpoint_time(birth,t%first(birth),.false.,boundary,bd,ba)
            if(.not.ta.or..not.ba)cycle
            if(td/=bd)cycle
            den=Dn(1)+Dn(2)*boundary%x
            if(.not.den%valid)cycle
            if(abs(den%c)<=den%r)cycle
            den=Db(1)+Db(2)*boundary%x
            if(.not.den%valid)cycle
            if(abs(den%c)<=den%r)cycle
            t%factor(a,g)=k;exit
          enddo
        enddo
      enddo
      available=.true.
    end subroutine
    function smooth(U) result(S)
      type(reference_disc_t),intent(in)::U
      type(reference_disc_t)::S
      S=U*U*U*U*(35._real128+U*(-84._real128+U*(70._real128-20._real128*U)))
    end function
    function mapped(tindex,U) result(X)
      integer,intent(in)::tindex
      type(reference_disc_t),intent(in)::U
      type(reference_disc_t)::X,width
      width=templates(tindex)%hi%x-templates(tindex)%lo%x
      if(U%c<=.5_real128)then
        X=templates(tindex)%lo%x+width*smooth(U)
      else
        X=templates(tindex)%hi%x-width*smooth(1._real128-U)
      endif
    end function
    function jacobian(tindex,U) result(J)
      integer,intent(in)::tindex
      type(reference_disc_t),intent(in)::U
      type(reference_disc_t)::J,V
      V=1._real128-U
      J=(templates(tindex)%hi%x-templates(tindex)%lo%x)*140._real128*U*U*U*V*V*V
    end function
    function mass(tindex,a,b) result(M)
      integer,intent(in)::tindex
      real(real128),intent(in)::a,b
      type(reference_disc_t)::M,Fd
      if(b<=.5_real128)then
        Fd=smooth(reference_disc(b))-smooth(reference_disc(a))
      else if(a>=.5_real128)then
        Fd=smooth(reference_disc(1-a))-smooth(reference_disc(1-b))
      else
        Fd=1._real128-smooth(reference_disc(a))-smooth(reference_disc(1-b))
      endif
      M=(templates(tindex)%hi%x-templates(tindex)%lo%x)*Fd
    end function
    logical function same_birth_start(tindex,g)
      integer,intent(in)::tindex,g
      same_birth_start=templates(tindex)%birth(g)==g.and. &
        templates(tindex)%production_first(g)==templates(tindex)%first(g)
    end function
    function root_age(domain,tindex,g,a,U,X) result(root)
      integer,intent(in)::domain,tindex,g,a
      type(reference_disc_t),intent(in)::U,X
      type(reference_disc_t)::root,N(2),Dn(2),Nb(2),Db(2),p1,p2,quotient(2),denominator(2,2),endpoint
      integer::bg,kind,side
      bg=templates(tindex)%birth(g)
      if(a==1.and.same_birth_start(tindex,g))then
        root=reference_disc(0._real128);return
      endif
      kind=templates(tindex)%production_first(g);if(a==2)kind=templates(tindex)%last(g)
      side=templates(tindex)%factor(a,g)
      if(side==0)then
        root=reference_disc_power(at_time(domain,g,kind,X,a==2)- &
          at_time(domain,bg,templates(tindex)%first(bg),X,.false.),.5_real128)
        return
      endif
      call time_coefficients(domain,g,kind,a==2,N,Dn)
      call time_coefficients(domain,bg,templates(tindex)%first(bg),.false.,Nb,Db)
      p1=N(1)*Db(2)+N(2)*Db(1)-Nb(1)*Dn(2)-Nb(2)*Dn(1)
      p2=N(2)*Db(2)-Nb(2)*Dn(2)
      endpoint=templates(tindex)%lo%x;if(side==2)endpoint=templates(tindex)%hi%x
      quotient(1)=p1+p2*endpoint;quotient(2)=p2;denominator(:,1)=Dn;denominator(:,2)=Db
      root=reference_disc_endpoint_root(U,X,templates(tindex)%hi%x-templates(tindex)%lo%x,quotient,denominator,side==2,1)
      uses=uses+1
    end function
    subroutine modulus(domain,tindex,U,bound,available)
      integer,intent(in)::domain,tindex
      type(reference_disc_t),intent(in)::U
      real(real128),intent(out)::bound
      logical,intent(out)::available
      type(reference_disc_t)::X,b,theta,S0,u0,u1,delta_u,term,sum_bound
      real(real128)::slope,ur,um,v0,v1,uncertainty,norm_gamma
      integer::g,bg
      available=.false.;bound=0;X=mapped(tindex,U);sum_bound=reference_disc(0._real128)
      do g=1,context%groups
        if(templates(tindex)%production_first(g)==0)cycle
        if(.not.pay())return
        bg=templates(tindex)%birth(g)
        b=at_time(domain,bg,templates(tindex)%first(bg),X,.false.)
        theta=context%theta0(bg)+(b-context%day0(bg))/(context%day1(bg)-context%day0(bg))* &
          (context%theta1(bg)-context%theta0(bg))
        S0=reference_disc_power((context%theta_s-theta)/(context%theta_s-context%theta_r),context%alpha)*context%smax
        u0=root_age(domain,tindex,g,1,U,X);u1=root_age(domain,tindex,g,2,U,X)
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
    subroutine point(domain,tindex,X,value,error,available)
      integer,intent(in)::domain,tindex
      type(reference_disc_t),intent(in)::X
      real(real128),intent(out)::value,error
      logical,intent(out)::available
      type(reference_disc_t)::b,s,e,theta,S0,age0,age1
      type(pooled_geometry_increment_t)::increment
      real(real128)::span,slope,V0,V1,pad0,pad1,root_error,base,duration,minvoid,volume_error,geometry_error
      integer::g,bg,cached_birth
      value=0;error=0;available=.false.;cached_birth=0
      do g=1,context%groups
        if(templates(tindex)%production_first(g)==0)cycle
        bg=templates(tindex)%birth(g)
        if(bg/=cached_birth)then
          if(.not.pay())return
          cached_birth=bg
          b=at_time(domain,bg,templates(tindex)%first(bg),X,.false.)
          theta=context%theta0(bg)+(b-context%day0(bg))/(context%day1(bg)-context%day0(bg))* &
            (context%theta1(bg)-context%theta0(bg))
          S0=reference_disc_power((context%theta_s-theta)/(context%theta_s-context%theta_r),context%alpha)*context%smax
          if(.not.S0%valid)return
        endif
        s=at_time(domain,g,templates(tindex)%production_first(g),X,.false.)
        e=at_time(domain,g,templates(tindex)%last(g),X,.true.)
        age0=reference_disc(0._real128);if(.not.same_birth_start(tindex,g))age0=s-b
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
      type(reference_disc_t)::U,X,J,weight,material
      real(real128)::width,mid,norm,spatial,sampled,inner,value,error,upper
      logical::supported
      integer::k
      available=.false.;p=panel_t();p%domain=domain;p%template=tindex;p%left=a;p%right=b;p%depth=depth
      if(.not.pay())return
      width=b-a;mid=(a+b)/2;material=mass(tindex,a,b);upper=range_upper(domain)
      if(.not.material%valid)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      if(material%c<material%r)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      p%value=upper*material%c/2;p%error=upper*(material%c/2+material%r)
      if(templates(tindex)%uniform)then
        X=(templates(tindex)%lo%x+templates(tindex)%hi%x)/2._real128
        call point(domain,tindex,X,value,error,supported)
        if(result%status==POOLED_REFERENCE_WORK_LIMIT)return
        if(supported)then
          p%value=value*material%c;p%error=error*reference_disc_upper(material)+abs(value)*material%r
          p%error=p%error+8192*epsilon(1._real128)*(abs(p%value)+p%error);p%range=.false.
        endif
      else
        U=reference_disc(mid,width*4.25_real128/4)
        call modulus(domain,tindex,U,norm,supported)
        if(result%status==POOLED_REFERENCE_WORK_LIMIT)return
        if(supported)then
          J=jacobian(tindex,U);norm=norm*reference_disc_upper(J)
          spatial=4*width*norm*4._real128**(-28)/.75_real128
          sampled=0;inner=0
          do k=1,14
            U=reference_disc(mid+width*gx(k)/2,1024*epsilon(1._real128)*max(abs(mid),width))
            X=mapped(tindex,U);J=jacobian(tindex,U)
            call point(domain,tindex,X,value,error,supported)
            if(result%status==POOLED_REFERENCE_WORK_LIMIT)return
            if(.not.supported)exit
            weight=J*(width*gw(k)/2)
            if(.not.weight%valid)then
              supported=.false.;exit
            endif
            sampled=sampled+weight%c*value
            inner=inner+reference_disc_upper(weight)*error+abs(value)*weight%r
          enddo
          if(supported)then
            inner=inner+8192*14*epsilon(1._real128)*width*(norm+abs(sampled))
            if(spatial+inner<p%error)then
              p%value=sampled;p%error=spatial+inner;p%range=.false.
            endif
          endif
        endif
      endif
      available=.true.
    end subroutine
  end subroutine
end submodule
