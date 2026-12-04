module mod_macropore_pooled_reference
  use,intrinsic::iso_fortran_env,only:int64,real64,real128
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite,ieee_next_after
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_pooled_contact_path
  use mod_macropore_pooled_geometry_integral
  implicit none
  private
  integer,parameter,public::POOLED_REFERENCE_INVALID=0,POOLED_REFERENCE_AVAILABLE=1
  integer,parameter,public::POOLED_REFERENCE_WORK_LIMIT=2,POOLED_REFERENCE_UNSUPPORTED=3
  integer,parameter,public::POOLED_REFERENCE_PRECISION=4,POOLED_REFERENCE_PANEL_LIMIT=5
  integer,parameter,public::POOLED_REFERENCE_FIXED_RULE_ONLY=6
  type,public::pooled_reference_report_t
    logical::available=.false.,spatial_error_bound_available=.false.,active_at_query=.false.
    integer::status=0,work_used=0,events=0,pieces=0,panels=0
    real(real64)::reference=0,inner_error_allowance=0
    real(real128)::last_activation_day=0
  end type
  type,public::pooled_reference_context_t
    private
    logical::valid=.false.
    integer::node=0,domains=0,groups=0
    real(real128)::begin_day=0,end_day=0,height=0,matrix_volume=0,diameter=0
    real(real128)::theta_s=0,theta_r=0,smax=0,alpha=0
    real(real128),allocatable::day0(:),day1(:),theta0(:),theta1(:),volume0(:),volume1(:),wall(:)
    type(pooled_contact_path_t),allocatable::paths(:,:)
    ! Optional, paid numerical provenance for the explicit factored route.
    ! Exact local endpoint ratios are usable only when the whole column has
    ! zero water above and full capacities below this cell. Never serialized.
    real(real64),allocatable::front_water(:,:,:),front_capacity(:,:,:)
    logical,allocatable::front_supported(:,:,:)
  contains
    procedure::ready=>context_ready
  end type
  type,public::pooled_birth_chart_t
    private
    logical::valid=.false.,entry_at_start=.false.,end_full=.false.,start_zero=.false.
    real(real128)::coefficients(4)=0,coefficient_errors(4)=0
    real(real128)::begin_day=0,end_day=0,height=0,entry_day=0,entry_error=0,root_max=0,root_error=0
    real(real128)::end_fraction=0,end_error=0,start_fraction=0,start_error=0
  end type
  type,public::pooled_birth_coordinate_t
    logical::available=.false.
    integer::status=0,work_used=0
    real(real128)::height=0,height_error=0,birth_day=0,birth_error=0,root_age=0,root_error=0
    real(real128)::front_derivative=0,derivative_error=0,root_scale=0,scale_error=0
  end type
  type,public::pooled_reference_enclosure_report_t
    logical::available=.false.,spatial_error_bound_available=.false.
    integer::status=0,work_used=0,panels=0,range_panels=0,maximum_depth=0
    real(real64)::reference=0,error_allowance=0
  end type
  type,public::pooled_reference_publication_report_t
    logical::valid=.false.,reference_published=.false.
    character(32)::failure_stage='input-contract'
    integer::status=0,work_used=0,source_work=0,reconstructed_nodes=0
    real(real64)::maximum_reference_error=0
    type(pooled_reference_enclosure_report_t),allocatable::clocks(:)
  end type
  type,public::pooled_point_clock_report_t
    logical::available=.false.,active=.false.
    integer::status=0,work_used=0,events=0
    real(real128)::birth_day=0,birth_error=0
  end type
  type,public::pooled_reference_time_bound_t
    logical::available=.false.
    integer::status=0,work_used=0
    real(real128)::slope_bound=0,error_allowance=0
  end type
  public::prepare_pooled_reference,evaluate_pooled_reference_point,evaluate_pooled_reference_rule
  public::evaluate_pooled_reference_enclosed
  public::evaluate_pooled_reference_factored
  public::evaluate_pooled_reference_window
  public::evaluate_pooled_reference_birth_window
  public::complete_pooled_reference_candidate
  public::evaluate_pooled_point_clock,bound_pooled_reference_query_time
  public::prepare_pooled_birth_chart,map_pooled_birth_chart
  interface
    module subroutine prepare_pooled_birth_chart(context,domain,chart,result,work_limit)
      type(pooled_reference_context_t),intent(in)::context
      integer,intent(in)::domain,work_limit
      type(pooled_birth_chart_t),intent(out)::chart
      type(pooled_reference_report_t),intent(out)::result
    end subroutine
    module subroutine map_pooled_birth_chart(chart,coordinate,coordinate_error,result,work_limit)
      type(pooled_birth_chart_t),intent(in)::chart
      real(real128),intent(in)::coordinate,coordinate_error
      type(pooled_birth_coordinate_t),intent(out)::result
      integer,intent(in)::work_limit
    end subroutine
    module subroutine evaluate_pooled_reference_birth_window(context,window_begin,query_day,absolute_tolerance,result,work_limit,panel_limit)
      type(pooled_reference_context_t),intent(in)::context
      real(real128),intent(in)::window_begin,query_day
      real(real64),intent(in)::absolute_tolerance
      type(pooled_reference_enclosure_report_t),intent(out)::result
      integer,intent(in)::work_limit
      integer,intent(in),optional::panel_limit
    end subroutine
    module subroutine evaluate_pooled_reference_window(context,window_begin,query_day,absolute_tolerance,result,work_limit,panel_limit,factor_uses)
      type(pooled_reference_context_t),intent(in)::context
      real(real128),intent(in)::window_begin,query_day
      real(real64),intent(in)::absolute_tolerance
      type(pooled_reference_enclosure_report_t),intent(out)::result
      integer,intent(in)::work_limit
      integer,intent(in),optional::panel_limit
      integer,intent(out),optional::factor_uses
    end subroutine
    module subroutine evaluate_pooled_point_clock(context,domain,height,query_day,result,work_limit,height_error)
      type(pooled_reference_context_t),intent(in)::context
      integer,intent(in)::domain
      real(real128),intent(in)::height,query_day
      type(pooled_point_clock_report_t),intent(out)::result
      integer,intent(in)::work_limit
      real(real128),intent(in),optional::height_error
    end subroutine
    module subroutine bound_pooled_reference_query_time(context,query_day,time_radius,result,work_limit)
      type(pooled_reference_context_t),intent(in)::context
      real(real128),intent(in)::query_day,time_radius
      type(pooled_reference_time_bound_t),intent(out)::result
      integer,intent(in)::work_limit
    end subroutine
    module subroutine evaluate_pooled_reference_factored(context,query_day,absolute_tolerance,result,work_limit,panel_limit,factor_uses)
      type(pooled_reference_context_t),intent(in)::context
      real(real128),intent(in)::query_day
      real(real64),intent(in)::absolute_tolerance
      type(pooled_reference_enclosure_report_t),intent(out)::result
      integer,intent(in)::work_limit
      integer,intent(in),optional::panel_limit
      integer,intent(out),optional::factor_uses
    end subroutine
    module subroutine evaluate_pooled_reference_enclosed(context,query_day,absolute_tolerance,result,work_limit,panel_limit)
      type(pooled_reference_context_t),intent(in)::context
      real(real128),intent(in)::query_day
      real(real64),intent(in)::absolute_tolerance
      type(pooled_reference_enclosure_report_t),intent(out)::result
      integer,intent(in)::work_limit
      integer,intent(in),optional::panel_limit
    end subroutine
    module subroutine complete_pooled_reference_candidate(candidate,config,expected_day,expected_theta,result,work_limit)
      type(macropore_continuation_state_t),intent(inout)::candidate
      type(macropore_history_reference_config_t),intent(in)::config
      real(real64),intent(in)::expected_day,expected_theta(:)
      type(pooled_reference_publication_report_t),intent(out)::result
      integer,intent(in)::work_limit
    end subroutine
  end interface
contains
  pure logical function context_ready(self)
    class(pooled_reference_context_t),intent(in)::self
    context_ready=self%valid
  end function

  subroutine prepare_pooled_reference(state,config,node,context,report,work_limit,capture_front_provenance)
    type(macropore_continuation_state_t),intent(in)::state
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node
    type(pooled_reference_context_t),intent(out)::context
    type(pooled_reference_report_t),intent(out)::report
    integer,intent(in),optional::work_limit
    logical,intent(in),optional::capture_front_provenance
    type(pooled_reference_context_t)::local
    type(pooled_contact_report_t)::part
    real(real64),allocatable::c0(:,:),c1(:,:),w0(:,:),w1(:,:)
    integer::limit,n,nd,nf,g,i,j,k,d,ng,first
    logical::capture
    report=pooled_reference_report_t();context=pooled_reference_context_t();limit=20000
    if(present(work_limit))limit=work_limit
    capture=.false.;if(present(capture_front_provenance))capture=capture_front_provenance
    if(limit<1.or.limit>20000.or..not.state%ready())return
    if(.not.allocated(state%material_history))return
    n=state%num_nodes;nd=state%num_domains
    if(node<1.or.node>n)return
    associate(h=>state%material_history)
      if(h%schema/=3.or.h%activation_epoch(node)<=0)then
        report%status=POOLED_REFERENCE_UNSUPPORTED;return
      endif
      if(config%physics_identity/=h%physics_identity.or.config%source_rule_identity/=h%source_rule_identity)return
      if(.not.allocated(config%theta_s).or..not.allocated(config%theta_r).or..not.allocated(config%sorptivity_max).or. &
         .not.allocated(config%sorptivity_alpha).or..not.allocated(config%height_cm).or..not.allocated(config%diameter_cm).or. &
         .not.allocated(config%nominal_wall_fraction))return
      if(size(config%theta_s)/=n.or.size(config%theta_r)/=n.or.size(config%sorptivity_max)/=n.or. &
         size(config%sorptivity_alpha)/=n.or.size(config%height_cm)/=n.or.size(config%diameter_cm)/=n)return
      if(any(shape(config%nominal_wall_fraction)/=[nd,n]))return
      if(.not.all(ieee_is_finite(config%height_cm)))return
      if(.not.all(ieee_is_finite([config%theta_s(node),config%theta_r(node),config%sorptivity_max(node), &
         config%sorptivity_alpha(node),config%height_cm(node),config%diameter_cm(node)])))return
      if(.not.all(ieee_is_finite(config%nominal_wall_fraction(:,node))))return
      if(config%theta_r(node)<0.or.config%theta_s(node)>1.or.config%theta_s(node)<=config%theta_r(node).or. &
         config%sorptivity_max(node)<0.or.config%sorptivity_alpha(node)<=0.or.config%sorptivity_alpha(node)>1.or. &
         config%diameter_cm(node)<=0.or.any(config%height_cm/=h%contact_height_cm))return
      if(any(config%nominal_wall_fraction(:,node)<0).or.sum(config%nominal_wall_fraction(:,node))>1+4*epsilon(1d0))return
      if(h%matrix_reference_volume_cm(node)>config%height_cm(node))return
      nf=size(h%frames);first=0;ng=0
      do g=1,nf,n
        report%work_used=report%work_used+1
        if(report%work_used>limit)then
          report%status=POOLED_REFERENCE_WORK_LIMIT;return
        endif
        if(h%frames(g+node-1)%activation_epoch/=h%activation_epoch(node))cycle
        if(first==0)first=g
        ng=ng+1
      enddo
      if(first==0.or.ng<1)return
      if(h%frames(first+node-1)%begin_day/=h%activation_begin_day(node))return
      local%node=node;local%domains=nd;local%groups=ng
      local%begin_day=real(h%activation_begin_day(node),real128);local%end_day=real(h%accepted_day,real128)
      local%height=real(config%height_cm(node),real128);local%matrix_volume=real(h%matrix_reference_volume_cm(node),real128)
      local%diameter=real(config%diameter_cm(node),real128);local%theta_s=real(config%theta_s(node),real128)
      local%theta_r=real(config%theta_r(node),real128);local%smax=real(config%sorptivity_max(node),real128)
      local%alpha=real(config%sorptivity_alpha(node),real128);local%wall=real(config%nominal_wall_fraction(:,node),real128)
      allocate(local%day0(ng),local%day1(ng),local%theta0(ng),local%theta1(ng),local%volume0(ng),local%volume1(ng), &
        local%paths(nd,ng),c0(nd,n),c1(nd,n),w0(nd,n),w1(nd,n))
      if(capture)then
        allocate(local%front_water(nd,2,ng),local%front_capacity(nd,2,ng),local%front_supported(nd,2,ng))
        local%front_supported=.true.
      endif
      k=0
      do g=first,nf,n
        k=k+1
        if(k>ng.or.h%frames(g+node-1)%activation_epoch/=h%activation_epoch(node))return
        do i=1,n
          report%work_used=report%work_used+1
          if(report%work_used>limit)then
            report%status=POOLED_REFERENCE_WORK_LIMIT;return
          endif
          j=g+i-1;c0(:,i)=h%frames(j)%capacity_begin_cm;c1(:,i)=h%frames(j)%capacity_end_cm
          w0(:,i)=h%frames(j)%water_begin_cm;w1(:,i)=h%frames(j)%water_end_cm
        enddo
        if(capture)then
          local%front_water(:,1,k)=w0(:,node);local%front_water(:,2,k)=w1(:,node)
          local%front_capacity(:,1,k)=c0(:,node);local%front_capacity(:,2,k)=c1(:,node)
          do d=1,nd
            do i=1,n
              ! Both original endpoints are inspected; every column-node,
              ! domain, endpoint visit stays in this proposal's source cap.
              report%work_used=report%work_used+2
              if(report%work_used>limit)then
                report%work_used=limit+1;report%status=POOLED_REFERENCE_WORK_LIMIT;return
              endif
              if(i<node)then
                local%front_supported(d,1,k)=local%front_supported(d,1,k).and.w0(d,i)==0
                local%front_supported(d,2,k)=local%front_supported(d,2,k).and.w1(d,i)==0
              else if(i>node)then
                local%front_supported(d,1,k)=local%front_supported(d,1,k).and.w0(d,i)==c0(d,i)
                local%front_supported(d,2,k)=local%front_supported(d,2,k).and.w1(d,i)==c1(d,i)
              endif
            enddo
          enddo
        endif
        associate(f=>h%frames(g+node-1))
          local%day0(k)=real(f%begin_day,real128);local%day1(k)=real(f%end_day,real128)
          local%theta0(k)=real(f%theta_begin,real128);local%theta1(k)=real(f%theta_end,real128)
          if(min(local%theta0(k),local%theta1(k))<local%theta_r.or.max(local%theta0(k),local%theta1(k))>local%theta_s)return
          local%volume0(k)=sum(real(c0(:,node),real128));local%volume1(k)=sum(real(c1(:,node),real128))
          do d=1,nd
            if(report%work_used==limit)then
              report%work_used=limit+1;report%status=POOLED_REFERENCE_WORK_LIMIT;return
            endif
            call build_pooled_contact_path(f%begin_day,f%end_day,config%height_cm,c0(d,:),c1(d,:),w0(d,:),w1(d,:), &
              local%paths(d,k),part,limit-report%work_used)
            report%work_used=report%work_used+part%work_used
            if(.not.part%valid)then
              report%status=part%status;return
            endif
          enddo
        end associate
      enddo
    end associate
    local%valid=.true.;context=local;report%available=.true.;report%status=POOLED_REFERENCE_AVAILABLE
  end subroutine

  subroutine evaluate_pooled_reference_point(context,domain,height,query_day,absolute_tolerance,result,work_limit)
    type(pooled_reference_context_t),intent(in)::context
    integer,intent(in)::domain
    real(real128),intent(in)::height,query_day
    real(real64),intent(in)::absolute_tolerance
    type(pooled_reference_report_t),intent(out)::result
    integer,intent(in),optional::work_limit
    type(pooled_contact_report_t)::part
    type(pooled_geometry_increment_t)::increment
    real(real128)::a,b,za,zb,frac,day,start,stop,last,birth,s0,theta,qend,span,volume0,volume1
    real(real128)::age0,age1,base,time_error
    real(real128)::total,error,period_end,c,w,birth_fraction,deficit,time_pad,root_time_error,fraction_error,birth_error,s0_error
    real(real64)::tol
    integer::limit,g,index,direction,possible
    logical::active,is_wet
    result=pooled_reference_report_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or..not.context%valid)return
    if(domain<1.or.domain>context%domains.or..not.all(ieee_is_finite([height,query_day])))return
    if(.not.ieee_is_finite(absolute_tolerance))return
    if(height<0.or.height>=context%height.or.query_day<context%begin_day.or.query_day>context%end_day.or.absolute_tolerance<=0)return
    total=0;error=0;active=.false.;last=-1;birth=0;s0=0;birth_error=0;s0_error=0
    possible=sum([(context%paths(domain,g)%interval_count(),g=1,context%groups)])
    tol=absolute_tolerance/real(max(1,possible),real64)
    do g=1,context%groups
      if(context%day0(g)>=query_day)exit
      span=context%day1(g)-context%day0(g);period_end=min(query_day,context%day1(g))
      b=(period_end-context%day0(g))/span
      if(.not.room())return
      call pooled_contact_point_window(context%paths(domain,g),context%node,height,b,a,frac,is_wet,part, &
        limit-result%work_used,fraction_error)
      result%work_used=result%work_used+part%work_used
      if(.not.part%valid)then
        result%status=POOLED_REFERENCE_UNSUPPORTED
        if(part%status==CONTACT_PATH_ROUNDOFF_REQUIRED)result%status=POOLED_REFERENCE_PRECISION
        if(part%status==CONTACT_PATH_WORK_LIMIT)result%status=POOLED_REFERENCE_WORK_LIMIT
        return
      endif
      if(.not.is_wet)cycle
      start=context%day0(g)+span*a;stop=context%day0(g)+span*frac;qend=period_end
        if(stop<=start)cycle
        if(.not.active.or.start/=last)then
          birth=start;birth_fraction=(birth-context%day0(g))/span
          if(birth_fraction<0.or.birth_fraction>1)return
          deficit=(1-birth_fraction)*(context%theta_s-context%theta0(g))+ &
            birth_fraction*(context%theta_s-context%theta1(g))
          s0=context%smax*(deficit/(context%theta_s-context%theta_r))**context%alpha
          birth_error=span*fraction_error
          if(a==0)birth_error=0
          ! For0<alpha<=1, |x**alpha-y**alpha|<=|x-y|**alpha.
          ! A nearly flat front can strongly amplify the birth-time error.
          s0_error=context%smax*(abs(context%theta1(g)-context%theta0(g))* &
            birth_error/span/(context%theta_s-context%theta_r))**context%alpha
          result%events=result%events+1
        endif
        active=stop==qend;last=stop;result%last_activation_day=birth
        result%active_at_query=active.and.stop==query_day
        if(s0==0.or.context%wall(domain)==0)cycle
        result%work_used=result%work_used+1
        if(result%work_used>limit)then
          result%status=POOLED_REFERENCE_WORK_LIMIT;return
        endif
        age0=start-birth;age1=stop-birth
        volume0=context%volume0(g)+(context%volume1(g)-context%volume0(g))*(start-context%day0(g))/span
        volume1=context%volume0(g)+(context%volume1(g)-context%volume0(g))*(stop-context%day0(g))/span
        base=s0*4*context%wall(domain)/context%diameter*context%height/context%matrix_volume
        if(.not.room())return
        call evaluate_pooled_geometry_increment(age0,age1,volume0,volume1,context%height,context%diameter, &
          context%wall(domain),context%matrix_volume,s0,real(tol,real128),increment,limit-result%work_used)
        result%work_used=result%work_used+increment%work_used;result%pieces=result%pieces+1
        if(.not.increment%available)then
          select case(increment%status)
          case(2)
            result%status=POOLED_REFERENCE_WORK_LIMIT
          case(3)
            result%status=POOLED_REFERENCE_PANEL_LIMIT
          case(4)
            result%status=POOLED_REFERENCE_PRECISION
          case default
            result%status=POOLED_REFERENCE_UNSUPPORTED
          end select
          return
        endif
        ! Conditional real128 event-time guard. Positive ages use the stable
        ! root modulus; the true age0=0 birth endpoint is correlated exactly.
        time_pad=64*epsilon(1._real128)*max(1._real128,abs(start),abs(stop),abs(birth))+ &
          span*fraction_error+birth_error
        root_time_error=time_pad/(sqrt(age1)+sqrt(max(0._real128,age1-time_pad)))
        if(age0>0)root_time_error=root_time_error+time_pad/(sqrt(age0)+sqrt(max(0._real128,age0-time_pad)))
        time_error=base*root_time_error+s0_error*4*context%wall(domain)/context%diameter* &
          context%height/context%matrix_volume*(sqrt(age1)-sqrt(age0)+root_time_error)
        total=total+increment%value
        error=error+increment%error_allowance+time_error
    enddo
    do g=1,context%groups
      if(query_day<context%day0(g).or.query_day>context%day1(g))cycle
      frac=(query_day-context%day0(g))/(context%day1(g)-context%day0(g))
      if(.not.room())return
      call evaluate_pooled_contact_path(context%paths(domain,g),context%node,frac,c,w,za,part,limit-result%work_used)
      result%work_used=result%work_used+part%work_used
      if(.not.part%valid)then
        result%status=part%status;return
      endif
      result%active_at_query=height<za
      exit
    enddo
    if(abs(total)>real(huge(1d0),real128))then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    result%reference=real(total,real64)
    error=error+abs(total-real(result%reference,real128))+128*epsilon(1._real128)*abs(total)
    result%inner_error_allowance=ieee_next_after(real(error,real64),huge(1d0))
    if(result%inner_error_allowance>absolute_tolerance)then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    result%available=.true.;result%status=POOLED_REFERENCE_AVAILABLE
  contains
    logical function room()
      room=result%work_used<limit
      if(.not.room)then
        result%work_used=limit+1;result%status=POOLED_REFERENCE_WORK_LIMIT
      endif
    end function
  end subroutine

  subroutine evaluate_pooled_reference_rule(context,query_day,nodes,weights,absolute_tolerance,result,work_limit)
    ! A fixed positive material rule, with an explicit unbounded outer error.
    ! Availability never asserts a certified continuum spatial error.
    type(pooled_reference_context_t),intent(in)::context
    real(real128),intent(in)::query_day
    real(real64),intent(in)::nodes(:),weights(:),absolute_tolerance
    type(pooled_reference_report_t),intent(out)::result
    integer,intent(in),optional::work_limit
    type(pooled_contact_report_t)::part
    type(pooled_reference_report_t)::point
    real(real128)::knots(258),a,b,za,zb,c,w,f,u,s,jac,z,weight,total,error,lo,hi,width,v,minimum_wet
    integer::limit,d,g,index,direction,count,i,j,k,nq,unique
    result=pooled_reference_report_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or..not.context%valid)return
    if(.not.ieee_is_finite(query_day).or..not.ieee_is_finite(absolute_tolerance))return
    if(query_day<context%begin_day.or.query_day>context%end_day.or.absolute_tolerance<=0)return
    nq=size(nodes)
    if(nq<1.or.nq>64.or.size(weights)/=nq)return
    if(.not.all(ieee_is_finite(nodes)).or..not.all(ieee_is_finite(weights)))return
    if(any(abs(nodes)>=1).or.any(weights<=0).or.abs(sum(weights)-2)>32*nq*epsilon(1d0))return
    total=0;error=0
    do d=1,context%domains
      count=2;knots(1)=0;knots(2)=context%height;minimum_wet=context%height
      do g=1,context%groups
        if(context%day0(g)>=query_day)exit
        if(.not.room())return
        call evaluate_pooled_contact_path(context%paths(d,g),context%node,0._real128,c,w,za,part,limit-result%work_used)
        result%work_used=result%work_used+part%work_used
        if(.not.part%valid)then
          result%status=part%status;return
        endif
        f=min(1._real128,(query_day-context%day0(g))/(context%day1(g)-context%day0(g)))
        if(.not.room())return
        call evaluate_pooled_contact_path(context%paths(d,g),context%node,f,c,w,zb,part,limit-result%work_used)
        result%work_used=result%work_used+part%work_used
        if(.not.part%valid)then
          result%status=part%status;return
        endif
        if(.not.add_knot(za))return
        if(.not.add_knot(zb))return
        minimum_wet=min(minimum_wet,za,zb)
      enddo
      do i=2,count
        v=knots(i);j=i-1
        do while(j>=1)
          result%work_used=result%work_used+1
          if(result%work_used>limit)then
            result%status=POOLED_REFERENCE_WORK_LIMIT;return
          endif
          if(knots(j)<=v)exit
          knots(j+1)=knots(j);j=j-1
        enddo
        knots(j+1)=v
      enddo
      unique=1
      do i=2,count
        if(knots(i)/=knots(unique))then
          unique=unique+1;knots(unique)=knots(i)
        endif
      enddo
      result%panels=result%panels+unique-1
      if(result%panels>256)then
        result%status=POOLED_REFERENCE_PANEL_LIMIT;return
      endif
      do i=1,unique-1
        lo=knots(i);hi=knots(i+1);width=hi-lo
        if(hi<=minimum_wet)then
          ! This complete strip stays wet throughout the active epoch. Its
          ! initial activation/S0 and geometric integral are height-independent.
          if(.not.room())return
          call evaluate_pooled_reference_point(context,d,(lo+hi)/2,query_day, &
            absolute_tolerance/real(context%domains,real64),point,limit-result%work_used)
          result%work_used=result%work_used+point%work_used
          if(.not.point%available)then
            result%status=point%status;return
          endif
          total=total+width/context%height*real(point%reference,real128)
          error=error+width/context%height*real(point%inner_error_allowance,real128)
          cycle
        endif
        do k=1,nq
          ! Symmetric beta(4,4) CDF removes the square-root front endpoint
          ! and softens fractional birth-deficit powers. Positive Jacobian.
          u=(real(nodes(k),real128)+1)/2;v=min(u,1-u)
          s=35*v**4-84*v**5+70*v**6-20*v**7
          if(u<=.5_real128)then
            z=lo+width*s
          else
            z=hi-width*s
          endif
          jac=140*u**3*(1-u)**3
          weight=width*real(weights(k),real128)*jac/(2*context%height)
          if(.not.room())return
          call evaluate_pooled_reference_point(context,d,z,query_day,absolute_tolerance/real(context%domains,real64),point,limit-result%work_used)
          result%work_used=result%work_used+point%work_used
          if(.not.point%available)then
            result%status=point%status;return
          endif
          total=total+weight*real(point%reference,real128)
          error=error+weight*real(point%inner_error_allowance,real128)
        enddo
      enddo
    enddo
    if(abs(total)>real(huge(1d0),real128))then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    result%reference=real(total,real64)
    error=error+abs(total-real(result%reference,real128))+256*epsilon(1._real128)*abs(total)
    result%inner_error_allowance=ieee_next_after(real(error,real64),huge(1d0))
    if(result%inner_error_allowance>absolute_tolerance)then
      result%status=POOLED_REFERENCE_PRECISION;return
    endif
    result%available=.true.;result%status=POOLED_REFERENCE_FIXED_RULE_ONLY
  contains
    logical function room()
      room=result%work_used<limit
      if(.not.room)then
        result%work_used=limit+1;result%status=POOLED_REFERENCE_WORK_LIMIT
      endif
    end function
    logical function add_knot(value) result(ok)
      real(real128),intent(in)::value
      integer::q
      ok=.false.
      do q=1,count
        result%work_used=result%work_used+1
        if(result%work_used>limit)then
          result%status=POOLED_REFERENCE_WORK_LIMIT;return
        endif
        if(value==knots(q))then
          ok=.true.;return
        endif
      enddo
      if(count==size(knots))then
        result%status=POOLED_REFERENCE_PANEL_LIMIT;return
      endif
      count=count+1;knots(count)=value;ok=.true.
    end function
  end subroutine
end module mod_macropore_pooled_reference
