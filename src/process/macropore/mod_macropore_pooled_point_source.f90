module mod_macropore_pooled_point_source
  use,intrinsic::iso_fortran_env,only:int64,real64,real128
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_continuation_state
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_pooled_reference
  use mod_macropore_material_exchange
  use mod_macropore_material_point_bounds
  use mod_macropore_root_age_density
  use mod_macropore_reference_disc
  use mod_macropore_current_reference_curve
  use mod_macropore_reversal_prefix
  implicit none
  private
  type::window_observation_t
    real(real128)::query_day,query_radius,error
    real(real64)::value
  end type
  type,public::pooled_point_source_owner_t
    private
    logical::valid=.false.,window_enabled=.false.,birth_window_enabled=.false.,root_cache_enabled=.false.
    logical::curve_enabled=.false.
    logical::validated_crossings=.false.
    type(current_reference_curve_t)::curve
    real(real128)::curve_tolerance=2.e-20_real128
    integer::used=0,limit=0
    type(macropore_continuation_state_t)::candidate
    type(macropore_history_reference_config_t)::config
    type(macropore_material_exchange_request_t)::physical
    type(pooled_reference_context_t),allocatable::contexts(:)
    type(pooled_reference_enclosure_report_t),allocatable::current(:)
    type(pooled_birth_chart_t),allocatable::birth_charts(:,:)
    logical,allocatable::birth_chart_ready(:,:)
    type(window_observation_t),allocatable::window_observations(:,:)
    integer,allocatable::window_observation_count(:)
  contains
    procedure::ready=>owner_ready
    procedure::work_used=>owner_work
  end type
  type,public::pooled_point_source_report_t
    logical::available=.false.
    integer::status=0,work_used=0
    character(32)::stage='input-contract'
    real(real64)::reference_now=0,reference_birth=0
    real(real128)::now_error=0,birth_error=0,activation_day=0,activation_error=0
    type(macropore_material_point_law_t)::law
    type(material_point_error_t)::law_errors
    type(material_point_bound_t)::point
    logical::increment_available=.false.
    real(real64)::reference_increment=0
    real(real128)::increment_error=0
    integer::birth_chart_work=0,generic_window_work=0,curve_work=0
  end type
  type,public::pooled_root_source_report_t
    logical::available=.false.,reference_cache_used=.false.
    integer::cache_work=0
    integer::curve_work=0
    real(real128)::wide_increment=0,wide_increment_error=0
    integer::status=0,work_used=0,birth_chart_work=0,generic_window_work=0
    character(32)::stage='input-contract'
    type(pooled_birth_coordinate_t)::coordinate
    real(real64)::reference_increment=0,coordinate_phi=0,coordinate_darcy=0,coordinate_rate=0
    real(real128)::increment_error=0,phi_error=0,darcy_error=0,rate_error=0
    type(root_age_density_input_t)::law
    type(root_age_density_error_t)::law_errors
    type(root_age_density_result_t)::weighted_point
  end type
  public::evaluate_owned_pooled_root
  public::prepare_pooled_point_source_owner,prepare_pooled_window_point_source_owner,evaluate_owned_pooled_point
  public::prepare_pooled_birth_point_source_owner,prepare_pooled_cached_root_source_owner
  public::prepare_pooled_curve_source_owner
  public::prepare_pooled_potential_source_owner
  type,public::pooled_potential_region_t
    integer::domain=0,depth=0,kind=0
    real(real128)::left=0,right=0,root_left=0,root_right=0,root_radius=0
    real(real128)::phi_lower=0,phi_upper=0,darcy_lower=0,darcy_upper=0,excess_bound=0
  end type
  type,public::pooled_potential_partition_report_t
    logical::available=.false.
    integer::status=0,work_used=0,attempts=0
    integer::curve_calls=0,curve_work=0,cache_probes=0,cache_hits=0,active_scans=0
    logical::validated_crossings=.false.
    integer::derivative_intervals=0,contractions(2)=0
    real(real128)::derivative_lower(2)=0,root_bracket(2,2)=0
    character(32)::stage='input-contract'
    real(real128)::unresolved_bound(2)=0
    type(pooled_potential_region_t),allocatable::regions(:)
  end type
  public::partition_owned_pooled_potential
  type,public::pooled_potential_report_t
    logical::available=.false.
    integer::status=0,work_used=0,regions=0,panels=0,panel_attempts=0,curve_work=0
    character(32)::stage='input-contract'
    real(real128)::value_cm_per_day(2)=0,error_cm_per_day(2)=0
    real(real64)::current_reference(2)=0,current_reference_error(2)=0
    logical::validated_crossings=.false.
    integer::derivative_intervals=0,contractions(2)=0
    real(real128)::derivative_lower(2)=0,root_bracket(2,2)=0
  end type
  public::evaluate_owned_pooled_potential
  interface
    module subroutine evaluate_owned_pooled_potential(owner,candidate,config,physical,node,flux_tolerance,result)
      type(pooled_point_source_owner_t),intent(inout)::owner
      type(macropore_continuation_state_t),intent(in)::candidate
      type(macropore_history_reference_config_t),intent(in)::config
      type(macropore_material_exchange_request_t),intent(in)::physical
      integer,intent(in)::node
      real(real128),intent(in)::flux_tolerance
      type(pooled_potential_report_t),intent(out)::result
    end subroutine
    module subroutine partition_owned_pooled_potential(owner,candidate,config,physical,node,excess_tolerance,result)
      type(pooled_point_source_owner_t),intent(inout)::owner
      type(macropore_continuation_state_t),intent(in)::candidate
      type(macropore_history_reference_config_t),intent(in)::config
      type(macropore_material_exchange_request_t),intent(in)::physical
      integer,intent(in)::node
      real(real128),intent(in)::excess_tolerance
      type(pooled_potential_partition_report_t),intent(out)::result
    end subroutine
  end interface
contains
  pure logical function owner_ready(self)
    class(pooled_point_source_owner_t),intent(in)::self
    owner_ready=self%valid.and.self%used<=self%limit
  end function
  pure integer function owner_work(self)
    class(pooled_point_source_owner_t),intent(in)::self
    owner_work=self%used
  end function
  subroutine prepare_pooled_point_source_owner(candidate,config,physical,owner,report,work_limit)
    type(macropore_continuation_state_t),intent(in)::candidate
    type(macropore_history_reference_config_t),intent(in)::config
    type(macropore_material_exchange_request_t),intent(in)::physical
    type(pooled_point_source_owner_t),intent(out)::owner
    type(pooled_point_source_report_t),intent(out)::report
    integer,intent(in)::work_limit
    call prepare_owner_impl(candidate,config,physical,owner,report,work_limit,.false.)
  end subroutine
  subroutine prepare_pooled_window_point_source_owner(candidate,config,physical,owner,report,work_limit)
    type(macropore_continuation_state_t),intent(in)::candidate
    type(macropore_history_reference_config_t),intent(in)::config
    type(macropore_material_exchange_request_t),intent(in)::physical
    type(pooled_point_source_owner_t),intent(out)::owner
    type(pooled_point_source_report_t),intent(out)::report
    integer,intent(in)::work_limit
    call prepare_owner_impl(candidate,config,physical,owner,report,work_limit,.true.)
  end subroutine
  subroutine prepare_pooled_birth_point_source_owner(candidate,config,physical,owner,report,work_limit)
    type(macropore_continuation_state_t),intent(in)::candidate
    type(macropore_history_reference_config_t),intent(in)::config
    type(macropore_material_exchange_request_t),intent(in)::physical
    type(pooled_point_source_owner_t),intent(out)::owner
    type(pooled_point_source_report_t),intent(out)::report
    integer,intent(in)::work_limit
    call prepare_owner_impl(candidate,config,physical,owner,report,work_limit,.true.,.true.)
  end subroutine
  subroutine prepare_pooled_cached_root_source_owner(candidate,config,physical,owner,report,work_limit)
    type(macropore_continuation_state_t),intent(in)::candidate
    type(macropore_history_reference_config_t),intent(in)::config
    type(macropore_material_exchange_request_t),intent(in)::physical
    type(pooled_point_source_owner_t),intent(out)::owner
    type(pooled_point_source_report_t),intent(out)::report
    integer,intent(in)::work_limit
    integer::allocation_status,i
    call prepare_owner_impl(candidate,config,physical,owner,report,work_limit,.true.,.true.)
    if(.not.report%available)return
    if(.not.charge(owner,1))then
      report%available=.false.;report%status=2;report%stage='cache-init-budget';report%work_used=owner%used;return
    endif
    allocate(owner%window_observations(256,candidate%num_nodes),owner%window_observation_count(candidate%num_nodes),stat=allocation_status)
    if(allocation_status/=0)then
      owner%valid=.false.;report%available=.false.;report%status=4;report%stage='cache-allocation'
      report%work_used=owner%used;return
    endif
    do i=1,candidate%num_nodes
      if(.not.charge(owner,1))then
        owner%valid=.false.;report%available=.false.;report%status=2;report%stage='cache-init-budget'
        report%work_used=owner%used;return
      endif
      owner%window_observation_count(i)=0
    enddo
    owner%root_cache_enabled=.true.
    report%work_used=owner%used;report%stage='prepared-cached'
  end subroutine
  subroutine prepare_pooled_curve_source_owner(candidate,config,physical,owner,report,work_limit)
    type(macropore_continuation_state_t),intent(in)::candidate
    type(macropore_history_reference_config_t),intent(in)::config
    type(macropore_material_exchange_request_t),intent(in)::physical
    type(pooled_point_source_owner_t),intent(out)::owner
    type(pooled_point_source_report_t),intent(out)::report
    integer,intent(in)::work_limit
    call prepare_owner_impl(candidate,config,physical,owner,report,work_limit,.true.,.true.,.true.)
  end subroutine
  subroutine prepare_pooled_potential_source_owner(candidate,config,physical,owner,report,work_limit,validated_crossings)
    type(macropore_continuation_state_t),intent(in)::candidate
    type(macropore_history_reference_config_t),intent(in)::config
    type(macropore_material_exchange_request_t),intent(in)::physical
    type(pooled_point_source_owner_t),intent(out)::owner
    type(pooled_point_source_report_t),intent(out)::report
    integer,intent(in)::work_limit
    logical,intent(in),optional::validated_crossings
    call prepare_owner_impl(candidate,config,physical,owner,report,work_limit,.true.,.true.,.true.,2.e-17_real128)
    if(present(validated_crossings))owner%validated_crossings=validated_crossings
  end subroutine
  subroutine prepare_owner_impl(candidate,config,physical,owner,report,work_limit,window_enabled,birth_window_enabled,curve_enabled,curve_tolerance)
    type(macropore_continuation_state_t),intent(in)::candidate
    type(macropore_history_reference_config_t),intent(in)::config
    type(macropore_material_exchange_request_t),intent(in)::physical
    type(pooled_point_source_owner_t),intent(out)::owner
    type(pooled_point_source_report_t),intent(out)::report
    integer,intent(in)::work_limit
    logical,intent(in)::window_enabled
    logical,intent(in),optional::birth_window_enabled
    logical,intent(in),optional::curve_enabled
    real(real128),intent(in),optional::curve_tolerance
    type(pooled_reference_report_t)::prep
    type(pooled_reference_enclosure_report_t)::curve_clock
    integer::i,n,fee
    real(real128)::distance,sigma
    owner=pooled_point_source_owner_t();report=pooled_point_source_report_t();owner%limit=work_limit;owner%window_enabled=window_enabled
    if(present(birth_window_enabled))owner%birth_window_enabled=birth_window_enabled
    if(present(curve_enabled))owner%curve_enabled=curve_enabled
    if(present(curve_tolerance))owner%curve_tolerance=curve_tolerance
    if(work_limit<1.or.work_limit>20000.or..not.candidate%ready())return
    if(.not.allocated(candidate%material_history))return
    if(candidate%material_history%schema/=3)return
    if(allocated(config%source_nodes).or.allocated(config%source_weights))return
    if(.not.physical_matches(candidate,config,physical))return
    n=candidate%num_nodes
    associate(h=>candidate%material_history)
      fee=3+n+size(h%frames)+size(h%patches)+size(h%closed_epochs)+n*candidate%num_domains
    end associate
    if(.not.charge(owner,fee))then
      report%status=2;report%work_used=owner%used;report%stage='snapshot-budget';return
    endif
    owner%candidate=candidate;owner%config=config;owner%physical=physical
    if(allocated(owner%physical%points))deallocate(owner%physical%points)
    if(allocated(owner%physical%common_reference))deallocate(owner%physical%common_reference)
    allocate(owner%contexts(n),owner%current(n))
    do i=1,n
      if(.not.room(owner))then
        report%status=2;report%stage='reference-prepare';exit
      endif
      call prepare_pooled_reference(candidate,config,i,owner%contexts(i),prep,owner%limit-owner%used,.true.)
      owner%used=owner%used+prep%work_used
      if(.not.prep%available)then
        report%status=prep%status;report%stage='reference-prepare';exit
      endif
      if(.not.room(owner))then
        report%status=2;report%stage='reference-now';exit
      endif
      if(owner%curve_enabled)then
        call prepare_curve_clock(owner,i,curve_clock)
        owner%current(i)=curve_clock
      else
        call evaluate_pooled_reference_factored(owner%contexts(i),real(candidate%material_history%accepted_day,real128), &
          2d-15,owner%current(i),owner%limit-owner%used)
        owner%used=owner%used+owner%current(i)%work_used
      endif
      if(.not.owner%current(i)%available)then
        report%status=owner%current(i)%status;report%stage='reference-now';exit
      endif
      distance=max(0._real128,real(candidate%material_history%common_reference(i),real128)- &
        real(owner%current(i)%reference,real128))
      sigma=real(owner%current(i)%error_allowance,real128)+distance
      if(sigma>real(2d-15,real128))then
        report%status=4;report%stage='reference-monotonicity';exit
      endif
      if(distance>0)then
        owner%current(i)%reference=candidate%material_history%common_reference(i)
        owner%current(i)%error_allowance=nearest(real(sigma,real64),1._real64)
        if(owner%current(i)%error_allowance>2d-15)then
          report%status=4;report%stage='reference-monotonicity';exit
        endif
      endif
    enddo
    report%work_used=owner%used
    if(i<=n)return
    owner%valid=.true.;report%available=.true.;report%status=1;report%stage='prepared'
  end subroutine
  subroutine prepare_curve_clock(owner,node,result)
    type(pooled_point_source_owner_t),intent(inout)::owner
    integer,intent(in)::node
    type(pooled_reference_enclosure_report_t),intent(out)::result
    type(reversal_prefix_report_t)::prefix
    type(current_reference_curve_report_t)::part
    type(pooled_reference_enclosure_report_t)::window
    real(real128)::value,sigma,w,we
    result=pooled_reference_enclosure_report_t()
    call evaluate_reversal_prefix(owner%candidate,owner%config,node,prefix,max(0,owner%limit-owner%used),256)
    owner%used=owner%used+prefix%work_used
    if(.not.prefix%available)then
      result%status=prefix%status;return
    endif
    if(node==1)then
      if(.not.room(owner))then
        result%status=2;return
      endif
      if(owner%curve_tolerance==2.e-20_real128)then
        call prepare_current_reference_curve(owner%candidate,owner%config,node,owner%curve,part,max(0,owner%limit-owner%used),.true.)
      else
        call prepare_current_reference_curve(owner%candidate,owner%config,node,owner%curve,part,max(0,owner%limit-owner%used), &
          .true.,owner%curve_tolerance)
      endif
      owner%used=owner%used+part%work_used
      if(part%available)then
        if(.not.room(owner))then
          result%status=2;return
        endif
        call evaluate_current_reference_delta(owner%curve,1._real128,part,max(0,owner%limit-owner%used))
        owner%used=owner%used+part%work_used
      endif
      if(.not.part%available)then
        result%status=part%status;return
      endif
      w=part%value;we=part%error_allowance
    else
      if(.not.room(owner))then
        result%status=2;return
      endif
      call evaluate_pooled_reference_window(owner%contexts(node),3._real128,4._real128,2d-15,window,max(0,owner%limit-owner%used),256)
      owner%used=owner%used+window%work_used
      if(.not.window%available)then
        result%status=window%status;return
      endif
      w=real(window%reference,real128);we=real(window%error_allowance,real128)
    endif
    if(.not.charge(owner,3))then
      result%status=2;return
    endif
    value=prefix%value+w
    sigma=prefix%error_allowance+we+128*epsilon(1._real128)*(abs(prefix%value)+abs(w))
    call rounded_curve_reference(value,sigma,result)
  end subroutine
  subroutine rounded_curve_reference(value,error,result)
    real(real128),intent(in)::value,error
    type(pooled_reference_enclosure_report_t),intent(out)::result
    real(real128)::sigma
    result=pooled_reference_enclosure_report_t();result%status=4
    if(.not.all(ieee_is_finite([value,error])).or.error<0.or.value<0.or.value>real(huge(1d0),real128))return
    result%reference=real(value,real64)
    sigma=error+abs(value-real(result%reference,real128))
    sigma=sigma*(1+128*epsilon(1._real128))
    if(sigma>real(2d-15,real128))return
    result%error_allowance=nearest(real(sigma,real64),1._real64)
    if(result%error_allowance>2d-15)return
    result%available=.true.;result%spatial_error_bound_available=.true.;result%status=1
  end subroutine
  subroutine evaluate_owned_pooled_point(owner,candidate,config,physical,node,domain,height,height_error,result)
    type(pooled_point_source_owner_t),intent(inout)::owner
    type(macropore_continuation_state_t),intent(in)::candidate
    type(macropore_history_reference_config_t),intent(in)::config
    type(macropore_material_exchange_request_t),intent(in)::physical
    integer,intent(in)::node,domain
    real(real128),intent(in)::height,height_error
    type(pooled_point_source_report_t),intent(out)::result
    type(pooled_point_clock_report_t)::clock
    type(pooled_reference_time_bound_t)::time_bound
    type(pooled_reference_enclosure_report_t)::birth,increment
    type(current_reference_curve_report_t)::curve_result
    type(pooled_point_source_report_t)::local
    type(reference_disc_t)::theta,range,gap,age,wall,head,Csum
    real(real128)::radius,shift,qday,sigma,delta,increment_sigma,birth_centre
    real(real64)::total,theta64,ts64,tr64,h64
    integer::before,fee,d
    result=pooled_point_source_report_t();local=pooled_point_source_report_t();before=owner%used
    if(.not.owner%valid)return
    associate(h=>owner%candidate%material_history)
      fee=3+h%num_nodes+size(h%frames)+size(h%patches)+size(h%closed_epochs)+h%num_nodes*h%num_domains
    end associate
    if(.not.charge(owner,fee))then
      result%status=2;result%stage='owner-check-budget';goto 900
    endif
    if(.not.owner%candidate%same_values(candidate))then
      result%stage='candidate-owner';goto 900
    endif
    if(.not.same_config(owner%config,config).or..not.same_physical(owner%physical,physical))then
      result%stage='physical-owner';goto 900
    endif
    if(node<1.or.node>candidate%num_nodes.or.domain<1.or.domain>candidate%num_domains)goto 900
    qday=real(candidate%material_history%accepted_day,real128)
    if(.not.room(owner))then
      result%status=2;result%stage='point-clock';goto 900
    endif
    call evaluate_pooled_point_clock(owner%contexts(node),domain,height,qday,clock,owner%limit-owner%used,height_error)
    owner%used=owner%used+clock%work_used
    if(.not.clock%available.or..not.clock%active)then
      result%status=clock%status;result%stage='point-clock';goto 900
    endif
    if(.not.room(owner))then
      result%status=2;result%stage='birth-time-bound';goto 900
    endif
    call bound_pooled_reference_query_time(owner%contexts(node),clock%birth_day,clock%birth_error,time_bound,owner%limit-owner%used)
    owner%used=owner%used+time_bound%work_used
    if(.not.time_bound%available)then
      result%status=time_bound%status;result%stage='birth-time-bound';goto 900
    endif
    if(owner%window_enabled)then
      if(clock%birth_day==real(candidate%material_history%activation_begin_day(node),real128).and.clock%birth_error==0)then
        increment=owner%current(node);increment%work_used=0
        increment_sigma=real(increment%error_allowance,real128)
        birth=pooled_reference_enclosure_report_t();birth%available=.true.;birth%spatial_error_bound_available=.true.
        birth%status=1;sigma=0
      else
        if(.not.room(owner))then
          result%status=2;result%stage='reference-window';goto 900
        endif
        if(owner%curve_enabled.and.node==1.and.clock%birth_day>=3)then
          call evaluate_current_reference_delta(owner%curve,qday-clock%birth_day,curve_result, &
            owner%limit-owner%used,clock%birth_error+128*epsilon(1._real128)*abs(qday-clock%birth_day))
          owner%used=owner%used+curve_result%work_used;local%curve_work=curve_result%work_used
          if(.not.curve_result%available)then
            result%status=curve_result%status;result%stage='point-reference-curve';goto 900
          endif
          if(.not.charge(owner,2))then
            result%status=2;result%stage='point-curve-conversion';goto 900
          endif
          call rounded_curve_reference(curve_result%value,curve_result%error_allowance,increment)
        else if(owner%birth_window_enabled)then
          call evaluate_pooled_reference_birth_window(owner%contexts(node),clock%birth_day,qday,2d-15,increment,owner%limit-owner%used)
          local%birth_chart_work=increment%work_used
          owner%used=owner%used+increment%work_used
          ! Unsupported chart families may use the established generic route.
          ! All attempted work remains charged to this same source proposal.
          ! Numerical precision/panel/work refusal never grants a second try.
          if(.not.increment%available.and.increment%status==POOLED_REFERENCE_UNSUPPORTED)then
            if(.not.room(owner))then
              result%status=2;result%stage='reference-window';goto 900
            endif
            call evaluate_pooled_reference_window(owner%contexts(node),clock%birth_day,qday,2d-15,increment,owner%limit-owner%used)
            local%generic_window_work=increment%work_used
          else
            increment%work_used=0
          endif
        else
          call evaluate_pooled_reference_window(owner%contexts(node),clock%birth_day,qday,2d-15,increment,owner%limit-owner%used)
        endif
        owner%used=owner%used+increment%work_used
        if(.not.increment%available)then
          result%status=increment%status;result%stage='reference-window';goto 900
        endif
        increment_sigma=real(increment%error_allowance,real128)+time_bound%error_allowance
        if(increment%reference<0)then
          increment_sigma=increment_sigma+abs(real(increment%reference,real128));increment%reference=0
        endif
        birth_centre=real(owner%current(node)%reference,real128)-real(increment%reference,real128)
        birth=pooled_reference_enclosure_report_t();birth%reference=max(0d0,real(birth_centre,real64))
        sigma=real(owner%current(node)%error_allowance,real128)+increment_sigma+ &
          abs(real(birth%reference,real128)-birth_centre)+4096*epsilon(1._real128)* &
          max(abs(real(owner%current(node)%reference,real128)),abs(real(increment%reference,real128)))
      endif
      local%increment_available=.true.;local%reference_increment=increment%reference;local%increment_error=increment_sigma
    else
      if(.not.room(owner))then
        result%status=2;result%stage='reference-birth';goto 900
      endif
      call evaluate_pooled_reference_factored(owner%contexts(node),clock%birth_day,2d-15,birth,owner%limit-owner%used)
      owner%used=owner%used+birth%work_used
      if(.not.birth%available)then
        result%status=birth%status;result%stage='reference-birth';goto 900
      endif
      sigma=real(birth%error_allowance,real128)+time_bound%error_allowance
    endif
    delta=max(0._real128,real(birth%reference,real128)-real(owner%current(node)%reference,real128))
    sigma=sigma+delta
    if(delta>0)birth%reference=owner%current(node)%reference
    if(sigma>real(2d-15,real128))then
      result%status=4;result%stage='birth-reference-error';goto 900
    endif
    if(.not.charge(owner,candidate%num_domains))then
      result%status=2;result%stage='point-geometry-budget';goto 900
    endif
    theta64=physical%theta(node);ts64=physical%theta_s(node);tr64=physical%theta_r(node)
    theta=reference_disc(real(ts64,real128))-real(theta64,real128)
    range=reference_disc(real(ts64,real128))-real(tr64,real128)
    gap=theta+reference_disc(real(owner%current(node)%reference,real128),real(owner%current(node)%error_allowance,real128))- &
      reference_disc(real(birth%reference,real128),sigma)
    if(owner%window_enabled)gap=theta+reference_disc(real(increment%reference,real128),increment_sigma)
    age=reference_disc(qday)-reference_disc(clock%birth_day,clock%birth_error)
    Csum=reference_disc(0._real128)
    do d=1,candidate%num_domains
      Csum=Csum+real(candidate%volume_domain_cp(d,node),real128)
    enddo
    wall=reference_disc(4._real128)*real(physical%nominal_wall_fraction(domain,node),real128)/ &
      real(physical%diameter_cm(node),real128)*reference_disc_power(1._real128-Csum/real(physical%height_cm(node),real128),.5_real128)
    head=reference_disc(real(physical%macro_head_bottom_cm(domain,node),real128))- &
      reference_disc(height,height_error)-real(physical%matrix_head_cm(node),real128)
    total=sum(candidate%volume_domain_cp(:,node));h64=real(height,real64)
    local%law%wall=4*physical%nominal_wall_fraction(domain,node)/physical%diameter_cm(node)*sqrt(1-total/physical%height_cm(node))
    local%law%smax=physical%sorptivity_max(node);local%law%alpha=physical%sorptivity_alpha(node)
    local%law%theta_deficit=ts64-theta64;local%law%moisture_range=ts64-tr64
    ! Preserve the positive age before converting to the incumbent leaf's
    ! scalar kind; rounding the absolute birth day first can erase a newborn.
    local%law%age=real(age%c,real64)
    local%law%gap=ts64-theta64+owner%current(node)%reference-birth%reference
    if(owner%window_enabled)local%law%gap=ts64-theta64+increment%reference
    local%law%parallel=physical%parallel_factor(node);local%law%shape=physical%shape_factor(node)
    local%law%nominal=physical%nominal_wall_fraction(domain,node);local%law%conductivity=physical%conductivity_cm_per_day(node)
    local%law%diameter=physical%diameter_cm(node)
    local%law%head_difference=physical%macro_head_bottom_cm(domain,node)-h64-physical%matrix_head_cm(node)
    local%law_errors%wall=cover(local%law%wall,wall);local%law_errors%theta_deficit=cover(local%law%theta_deficit,theta)
    local%law_errors%moisture_range=cover(local%law%moisture_range,range);local%law_errors%age=cover(local%law%age,age)
    local%law_errors%gap=cover(local%law%gap,gap);local%law_errors%head_difference=cover(local%law%head_difference,head)
    call evaluate_bounded_material_point(local%law,local%law_errors,local%point,max(0,owner%limit-owner%used))
    owner%used=owner%used+local%point%work_used
    if(.not.local%point%available)then
      result%status=local%point%status;result%stage='point-law';goto 900
    endif
    local%reference_now=owner%current(node)%reference;local%reference_birth=birth%reference
    local%now_error=real(owner%current(node)%error_allowance,real128);local%birth_error=sigma
    local%activation_day=clock%birth_day;local%activation_error=clock%birth_error
    local%available=.true.;local%status=1;local%stage='complete';result=local
900 continue
    result%work_used=owner%used-before
  end subroutine
  subroutine evaluate_owned_pooled_root(owner,candidate,config,physical,node,domain,coordinate,coordinate_error,result)
    type(pooled_point_source_owner_t),intent(inout)::owner
    type(macropore_continuation_state_t),intent(in)::candidate
    type(macropore_history_reference_config_t),intent(in)::config
    type(macropore_material_exchange_request_t),intent(in)::physical
    integer,intent(in)::node,domain
    real(real128),intent(in)::coordinate,coordinate_error
    type(pooled_root_source_report_t),intent(out)::result
    type(pooled_root_source_report_t)::local
    type(pooled_reference_report_t)::prepared
    type(pooled_birth_coordinate_t)::mapped
    type(pooled_reference_time_bound_t)::time_bound
    type(pooled_reference_enclosure_report_t)::increment
    type(current_reference_curve_report_t)::curve_result
    type(reference_disc_t)::theta,range,gap,wall,head,Csum
    real(real128)::sigma,qday,pv,dv,scale,error,delta,delta_error,wide,wide_error
    real(real64)::ts64,tr64,theta64,total,h64
    integer::before,fee,d,cache_position,cache_status,cache_before
    logical::cache_hit,cache_stored
    result=pooled_root_source_report_t();local=pooled_root_source_report_t();before=owner%used
    if(.not.owner%valid)return
    associate(h=>owner%candidate%material_history)
      fee=3+h%num_nodes+size(h%frames)+size(h%patches)+size(h%closed_epochs)+h%num_nodes*h%num_domains
    end associate
    if(.not.charge(owner,fee))then
      result%status=2;result%stage='owner-check-budget';goto 900
    endif
    if(.not.owner%candidate%same_values(candidate))then
      result%stage='candidate-owner';goto 900
    endif
    if(.not.same_config(owner%config,config).or..not.same_physical(owner%physical,physical))then
      result%stage='physical-owner';goto 900
    endif
    if(.not.owner%birth_window_enabled)then
      result%status=3;result%stage='root-policy';goto 900
    endif
    if(node<1.or.node>candidate%num_nodes.or.domain<1.or.domain>candidate%num_domains)goto 900
    if(.not.allocated(owner%birth_charts))then
      allocate(owner%birth_charts(candidate%num_domains,candidate%num_nodes), &
        owner%birth_chart_ready(candidate%num_domains,candidate%num_nodes));owner%birth_chart_ready=.false.
    endif
    if(.not.owner%birth_chart_ready(domain,node))then
      if(.not.room(owner))then
        result%status=2;result%stage='root-chart-prepare';goto 900
      endif
      call prepare_pooled_birth_chart(owner%contexts(node),domain,owner%birth_charts(domain,node),prepared,owner%limit-owner%used)
      owner%used=owner%used+prepared%work_used
      if(.not.prepared%available)then
        result%status=prepared%status;result%stage='root-chart-prepare';goto 900
      endif
      owner%birth_chart_ready(domain,node)=.true.
    endif
    call map_pooled_birth_chart(owner%birth_charts(domain,node),coordinate,coordinate_error,mapped,max(0,owner%limit-owner%used))
    owner%used=owner%used+mapped%work_used
    if(.not.mapped%available)then
      result%status=mapped%status;result%stage='root-coordinate';goto 900
    endif
    qday=real(candidate%material_history%accepted_day,real128);cache_hit=.false.;cache_position=1
    wide=0;wide_error=0
    if(coordinate==0.and.coordinate_error==0)then
      ! Exact certified endpoint; no rounded absolute-time subtraction and no
      ! source call at an artificial positive age.
      increment=pooled_reference_enclosure_report_t();increment%available=.true.;increment%status=1;sigma=0
    else if(owner%curve_enabled.and.node==1)then
      ! Root age is retained independently of the rounded absolute birth.
      ! The group-start identity is certified by an exact chart entry only.
      if(.not.room(owner))then
        result%status=2;result%stage='root-reference-curve';goto 900
      endif
      delta=mapped%root_age**2
      delta_error=2*abs(mapped%root_age)*mapped%root_error+mapped%root_error**2+ &
        128*epsilon(1._real128)*delta
      if(coordinate==1.and.coordinate_error==0.and.mapped%birth_day==3.and.mapped%birth_error==0)then
        delta=1;delta_error=0
      endif
      call evaluate_current_reference_delta(owner%curve,delta,curve_result,max(0,owner%limit-owner%used),delta_error)
      owner%used=owner%used+curve_result%work_used;local%curve_work=curve_result%work_used
      if(.not.curve_result%available)then
        result%status=curve_result%status;result%stage='root-reference-curve';goto 900
      endif
      wide=curve_result%value;wide_error=curve_result%error_allowance
      if(.not.charge(owner,2))then
        result%status=2;result%stage='root-curve-conversion';goto 900
      endif
      call rounded_curve_reference(wide,wide_error,increment)
      if(.not.increment%available)then
        result%status=increment%status;result%stage='root-reference-error';goto 900
      endif
      sigma=real(increment%error_allowance,real128)
    else
      if(owner%root_cache_enabled)then
        cache_before=owner%used
        call lookup_root_observation(owner,node,mapped,increment,sigma,cache_hit,cache_position,cache_status)
        local%cache_work=local%cache_work+owner%used-cache_before
        if(cache_status/=0)then
          result%status=cache_status;result%stage='root-cache-lookup';goto 900
        endif
      endif
      if(.not.cache_hit)then
        if(.not.room(owner))then
          result%status=2;result%stage='root-time-bound';goto 900
        endif
        call bound_pooled_reference_query_time(owner%contexts(node),mapped%birth_day,mapped%birth_error,time_bound,owner%limit-owner%used)
        owner%used=owner%used+time_bound%work_used
        if(.not.time_bound%available)then
          result%status=time_bound%status;result%stage='root-time-bound';goto 900
        endif
        if(.not.room(owner))then
          result%status=2;result%stage='root-reference-window';goto 900
        endif
        call evaluate_pooled_reference_birth_window(owner%contexts(node),mapped%birth_day,qday,2d-15,increment,owner%limit-owner%used)
        owner%used=owner%used+increment%work_used;local%birth_chart_work=increment%work_used
        if(.not.increment%available.and.increment%status==POOLED_REFERENCE_UNSUPPORTED)then
          if(.not.room(owner))then
            result%status=2;result%stage='root-reference-window';goto 900
          endif
          call evaluate_pooled_reference_window(owner%contexts(node),mapped%birth_day,qday,2d-15,increment,owner%limit-owner%used)
          owner%used=owner%used+increment%work_used;local%generic_window_work=increment%work_used
        endif
        if(.not.increment%available)then
          result%status=increment%status;result%stage='root-reference-window';goto 900
        endif
        sigma=real(increment%error_allowance,real128)+time_bound%error_allowance
        if(increment%reference<0)then
          sigma=sigma+abs(real(increment%reference,real128));increment%reference=0
        endif
        if(sigma>real(2d-15,real128))then
          result%status=4;result%stage='root-reference-error';goto 900
        endif
        if(owner%root_cache_enabled)then
          cache_before=owner%used
          call store_root_observation(owner,node,mapped,increment%reference,sigma,cache_position,cache_stored)
          local%cache_work=local%cache_work+owner%used-cache_before
          if(.not.cache_stored)then
            result%status=2;result%stage='root-cache-store';goto 900
          endif
        endif
      endif
      local%reference_cache_used=cache_hit
      wide=real(increment%reference,real128);wide_error=sigma
    endif
    if(.not.charge(owner,candidate%num_domains))then
      result%status=2;result%stage='root-geometry-budget';goto 900
    endif
    theta64=physical%theta(node);ts64=physical%theta_s(node);tr64=physical%theta_r(node)
    theta=reference_disc(real(ts64,real128))-real(theta64,real128)
    range=reference_disc(real(ts64,real128))-real(tr64,real128)
    gap=theta+reference_disc(wide,wide_error)
    Csum=reference_disc(0._real128)
    do d=1,candidate%num_domains
      Csum=Csum+real(candidate%volume_domain_cp(d,node),real128)
    enddo
    wall=reference_disc(4._real128)*real(physical%nominal_wall_fraction(domain,node),real128)/ &
      real(physical%diameter_cm(node),real128)*reference_disc_power(1._real128-Csum/real(physical%height_cm(node),real128),.5_real128)
    head=reference_disc(real(physical%macro_head_bottom_cm(domain,node),real128))- &
      reference_disc(mapped%height,mapped%height_error)-real(physical%matrix_head_cm(node),real128)
    total=sum(candidate%volume_domain_cp(:,node));h64=real(mapped%height,real64)
    local%law%wall=4*physical%nominal_wall_fraction(domain,node)/physical%diameter_cm(node)*sqrt(1-total/physical%height_cm(node))
    local%law%smax=physical%sorptivity_max(node);local%law%alpha=physical%sorptivity_alpha(node)
    local%law%theta_deficit=ts64-theta64;local%law%moisture_range=ts64-tr64;local%law%gap=ts64-theta64+increment%reference
    local%law%parallel=physical%parallel_factor(node);local%law%shape=physical%shape_factor(node)
    local%law%nominal=physical%nominal_wall_fraction(domain,node);local%law%conductivity=physical%conductivity_cm_per_day(node)
    local%law%diameter=physical%diameter_cm(node);local%law%head_difference=physical%macro_head_bottom_cm(domain,node)-h64-physical%matrix_head_cm(node)
    local%law%root_age=mapped%root_age;local%law%front_derivative=mapped%front_derivative
    local%law_errors%wall=cover(local%law%wall,wall);local%law_errors%theta_deficit=cover(local%law%theta_deficit,theta)
    local%law_errors%moisture_range=cover(local%law%moisture_range,range);local%law_errors%gap=cover(local%law%gap,gap)
    local%law_errors%head_difference=cover(local%law%head_difference,head)
    local%law_errors%root_age=mapped%root_error;local%law_errors%front_derivative=mapped%derivative_error
    call evaluate_root_age_density(local%law,local%law_errors,local%weighted_point,max(0,owner%limit-owner%used))
    owner%used=owner%used+local%weighted_point%work_used
    if(.not.local%weighted_point%available)then
      result%status=local%weighted_point%status;result%stage='root-point-law';goto 900
    endif
    scale=mapped%root_scale
    pv=real(local%weighted_point%phi,real128)*scale;dv=real(local%weighted_point%darcy,real128)*scale
    if(.not.all(ieee_is_finite([pv,dv])).or.max(abs(pv),abs(dv))>real(huge(1d0),real128))then
      result%status=4;result%stage='root-coordinate-scale';goto 900
    endif
    local%coordinate_phi=real(pv,real64);local%coordinate_darcy=real(dv,real64)
    local%phi_error=abs(pv-real(local%coordinate_phi,real128))+ &
      local%weighted_point%phi_error*(abs(scale)+mapped%scale_error)+abs(real(local%weighted_point%phi,real128))*mapped%scale_error
    local%darcy_error=abs(dv-real(local%coordinate_darcy,real128))+ &
      local%weighted_point%darcy_error*(abs(scale)+mapped%scale_error)+abs(real(local%weighted_point%darcy,real128))*mapped%scale_error
    error=8192*epsilon(1._real128)*max(abs(pv),abs(dv),local%phi_error,local%darcy_error)
    local%phi_error=local%phi_error+error;local%darcy_error=local%darcy_error+error
    local%coordinate_rate=max(local%coordinate_phi,local%coordinate_darcy)
    local%rate_error=max(local%phi_error,local%darcy_error)*(1+4096*epsilon(1._real128))
    local%coordinate=mapped;local%reference_increment=increment%reference;local%increment_error=sigma
    local%wide_increment=wide;local%wide_increment_error=wide_error
    local%available=.true.;local%status=1;local%stage='complete';result=local
900 continue
    result%work_used=owner%used-before
  end subroutine
  subroutine lookup_root_observation(owner,node,mapped,increment,sigma,hit,position,status)
    type(pooled_point_source_owner_t),intent(inout)::owner
    integer,intent(in)::node
    type(pooled_birth_coordinate_t),intent(in)::mapped
    type(pooled_reference_enclosure_report_t),intent(out)::increment
    real(real128),intent(out)::sigma
    logical,intent(out)::hit
    integer,intent(out)::position,status
    type(pooled_reference_time_bound_t)::bound
    type(window_observation_t)::sample,chosen
    real(real128)::distance,best_distance,radius
    real(real64)::rounded_error
    integer::lo,hi,mid,n,j,best
    increment=pooled_reference_enclosure_report_t();sigma=0;hit=.false.;status=0;position=1
    n=owner%window_observation_count(node);lo=1;hi=n
    do while(lo<=hi)
      if(.not.charge(owner,1))then
        status=2;return
      endif
      mid=lo+(hi-lo)/2
      if(owner%window_observations(mid,node)%query_day<mapped%birth_day)then
        lo=mid+1
      else
        hi=mid-1
      endif
    enddo
    position=lo;best=0;best_distance=huge(1._real128)
    do j=max(1,lo-1),min(n,lo)
      if(.not.charge(owner,1))then
        status=2;return
      endif
      sample=owner%window_observations(j,node)
      distance=abs(sample%query_day-mapped%birth_day)
      if(distance<best_distance)then
        best=j;best_distance=distance;chosen=sample
      endif
    enddo
    if(best==0)return
    ! Overlap only selects a potentially useful observation. It never grants
    ! equality of physical births, clocks or pure-function arguments.
    if(best_distance>mapped%birth_error+chosen%query_radius)return
    radius=best_distance+mapped%birth_error
    if(radius>0)radius=radius+8192*epsilon(1._real128)* &
      max(abs(mapped%birth_day),abs(chosen%query_day),radius)
    if(.not.room(owner))then
      status=2;return
    endif
    call bound_pooled_reference_query_time(owner%contexts(node),chosen%query_day, &
      radius,bound,owner%limit-owner%used)
    owner%used=owner%used+bound%work_used
    if(.not.bound%available)then
      if(bound%status==POOLED_REFERENCE_WORK_LIMIT)status=2
      return
    endif
    sigma=chosen%error+bound%error_allowance
    sigma=sigma+8192*epsilon(1._real128)*sigma
    if(.not.ieee_is_finite(sigma).or.sigma>real(2d-15,real128))return
    rounded_error=real(sigma,real64)
    if(real(rounded_error,real128)<sigma)rounded_error=nearest(rounded_error,1._real64)
    if(rounded_error>2d-15)return
    sigma=real(rounded_error,real128)
    increment%error_allowance=rounded_error
    increment%reference=chosen%value
    increment%available=.true.;increment%spatial_error_bound_available=.true.;increment%status=POOLED_REFERENCE_AVAILABLE
    hit=.true.
  end subroutine
  subroutine store_root_observation(owner,node,mapped,value,error,position,ok)
    type(pooled_point_source_owner_t),intent(inout)::owner
    integer,intent(in)::node,position
    type(pooled_birth_coordinate_t),intent(in)::mapped
    real(real64),intent(in)::value
    real(real128),intent(in)::error
    logical,intent(out)::ok
    integer::n,j
    ok=.false.;n=owner%window_observation_count(node)
    if(n==size(owner%window_observations,1))then
      ok=.true.;return
    endif
    if(.not.charge(owner,1))return
    do j=n,position,-1
      if(.not.charge(owner,1))return
      owner%window_observations(j+1,node)=owner%window_observations(j,node)
    enddo
    owner%window_observations(position,node)=window_observation_t(mapped%birth_day,mapped%birth_error,error,value)
    owner%window_observation_count(node)=n+1;ok=.true.
  end subroutine
  real(real128) function cover(centre,disc) result(radius)
    real(real64),intent(in)::centre
    type(reference_disc_t),intent(in)::disc
    radius=huge(1._real128)
    if(disc%valid)radius=(abs(real(centre,real128)-disc%c)+disc%r)+ &
      4096*epsilon(1._real128)*max(abs(real(centre,real128)),reference_disc_upper(disc))
  end function
  logical function charge(owner,fee)
    type(pooled_point_source_owner_t),intent(inout)::owner
    integer,intent(in)::fee
    owner%used=min(owner%limit+1,owner%used+fee);charge=owner%used<=owner%limit
  end function
  logical function room(owner)
    type(pooled_point_source_owner_t),intent(inout)::owner
    room=owner%used<owner%limit
    if(.not.room)owner%used=owner%limit+1
  end function
  logical function physical_matches(candidate,config,q) result(ok)
    type(macropore_continuation_state_t),intent(in)::candidate
    type(macropore_history_reference_config_t),intent(in)::config
    type(macropore_material_exchange_request_t),intent(in)::q
    integer::n,nd,i,nf
    real(real64)::wet
    ok=.false.;n=candidate%num_nodes;nd=candidate%num_domains
    if(q%num_nodes/=n.or.q%num_domains/=nd)return
    if(.not.physical_arrays(q,n,nd))return
    if(.not.config_arrays(config,n,nd))return
    associate(h=>candidate%material_history)
      if(q%physics_identity/=h%physics_identity.or.q%source_rule_identity/=h%source_rule_identity)return
      if(q%candidate_day/=h%accepted_day.or.any(q%current_epoch/=h%activation_epoch).or.any(q%current_epoch<=0))return
      if(any(q%capacity_cm/=candidate%volume_domain_cp).or.any(q%water_cm/=candidate%water_domain_cp))return
      if(config%physics_identity/=h%physics_identity.or.config%source_rule_identity/=h%source_rule_identity)return
      if(any(q%height_cm/=config%height_cm).or.any(q%diameter_cm/=config%diameter_cm).or. &
        any(q%theta_s/=config%theta_s).or.any(q%theta_r/=config%theta_r).or.any(q%sorptivity_max/=config%sorptivity_max).or. &
        any(q%sorptivity_alpha/=config%sorptivity_alpha).or.any(q%nominal_wall_fraction/=config%nominal_wall_fraction))return
      nf=size(h%frames)
      do i=1,n
        if(q%theta(i)/=h%frames(nf-n+i)%theta_end)return
      enddo
    end associate
    if(any(q%theta<q%theta_r).or.any(q%theta>=q%theta_s).or.any(q%conductivity_cm_per_day<0).or. &
      any(q%shape_factor<0).or.any(q%parallel_factor<0).or.any(q%parallel_factor>1))return
    do i=1,n
      if(q%height_cm(i)<=0.or.q%diameter_cm(i)<=0)return
      if(sum(q%capacity_cm(:,i))>=q%height_cm(i))return
      if(any(abs(q%water_cm(:,i)-q%capacity_cm(:,i)*min(q%height_cm(i),max(0d0,q%macro_head_bottom_cm(:,i)))/ &
        q%height_cm(i))>2d-14))return
    enddo
    ok=.true.
  end function
  logical function config_arrays(c,n,nd) result(ok)
    type(macropore_history_reference_config_t),intent(in)::c
    integer,intent(in)::n,nd
    ok=.false.
    if(.not.allocated(c%theta_s).or..not.allocated(c%theta_r).or..not.allocated(c%sorptivity_max).or. &
      .not.allocated(c%sorptivity_alpha).or..not.allocated(c%height_cm).or..not.allocated(c%diameter_cm).or. &
      .not.allocated(c%nominal_wall_fraction))return
    if(size(c%theta_s)/=n.or.size(c%theta_r)/=n.or.size(c%sorptivity_max)/=n.or.size(c%sorptivity_alpha)/=n.or. &
      size(c%height_cm)/=n.or.size(c%diameter_cm)/=n.or.any(shape(c%nominal_wall_fraction)/=[nd,n]))return
    ok=.true.
  end function
  logical function physical_arrays(q,n,nd) result(ok)
    type(macropore_material_exchange_request_t),intent(in)::q
    integer,intent(in)::n,nd
    ok=.false.
    if(.not.allocated(q%height_cm).or..not.allocated(q%diameter_cm).or..not.allocated(q%theta).or. &
      .not.allocated(q%theta_s).or..not.allocated(q%theta_r).or..not.allocated(q%sorptivity_max).or. &
      .not.allocated(q%sorptivity_alpha).or..not.allocated(q%parallel_factor).or..not.allocated(q%matrix_head_cm).or. &
      .not.allocated(q%conductivity_cm_per_day).or..not.allocated(q%shape_factor).or..not.allocated(q%current_epoch).or. &
      .not.allocated(q%nominal_wall_fraction).or..not.allocated(q%capacity_cm).or..not.allocated(q%water_cm).or. &
      .not.allocated(q%macro_head_bottom_cm))return
    if(size(q%height_cm)/=n.or.size(q%diameter_cm)/=n.or.size(q%theta)/=n.or.size(q%theta_s)/=n.or. &
      size(q%theta_r)/=n.or.size(q%sorptivity_max)/=n.or.size(q%sorptivity_alpha)/=n.or.size(q%parallel_factor)/=n.or. &
      size(q%matrix_head_cm)/=n.or.size(q%conductivity_cm_per_day)/=n.or.size(q%shape_factor)/=n.or.size(q%current_epoch)/=n)return
    if(any(shape(q%nominal_wall_fraction)/=[nd,n]).or.any(shape(q%capacity_cm)/=[nd,n]).or. &
      any(shape(q%water_cm)/=[nd,n]).or.any(shape(q%macro_head_bottom_cm)/=[nd,n]))return
    if(.not.all(ieee_is_finite([q%candidate_day,q%height_cm,q%diameter_cm,q%theta,q%theta_s,q%theta_r, &
      q%sorptivity_max,q%sorptivity_alpha,q%parallel_factor,q%matrix_head_cm,q%conductivity_cm_per_day,q%shape_factor])))return
    if(.not.all(ieee_is_finite(q%nominal_wall_fraction)).or..not.all(ieee_is_finite(q%capacity_cm)).or. &
      .not.all(ieee_is_finite(q%water_cm)).or..not.all(ieee_is_finite(q%macro_head_bottom_cm)))return
    ok=.true.
  end function
  logical function same_config(a,b) result(ok)
    type(macropore_history_reference_config_t),intent(in)::a,b
    ok=.false.
    if(.not.config_arrays(b,size(a%theta_s),size(a%nominal_wall_fraction,1)))return
    if(allocated(b%source_nodes).or.allocated(b%source_weights))return
    ok=a%physics_identity==b%physics_identity.and.a%source_rule_identity==b%source_rule_identity.and. &
      all(a%theta_s==b%theta_s).and.all(a%theta_r==b%theta_r).and.all(a%sorptivity_max==b%sorptivity_max).and. &
      all(a%sorptivity_alpha==b%sorptivity_alpha).and.all(a%height_cm==b%height_cm).and.all(a%diameter_cm==b%diameter_cm).and. &
      all(a%nominal_wall_fraction==b%nominal_wall_fraction)
  end function
  logical function same_physical(a,b) result(ok)
    type(macropore_material_exchange_request_t),intent(in)::a,b
    ok=.false.
    if(a%num_nodes/=b%num_nodes.or.a%num_domains/=b%num_domains)return
    if(.not.physical_arrays(b,a%num_nodes,a%num_domains))return
    ok=a%physics_identity==b%physics_identity.and.a%source_rule_identity==b%source_rule_identity.and. &
      a%candidate_day==b%candidate_day.and.all(a%current_epoch==b%current_epoch).and.all(a%height_cm==b%height_cm).and. &
      all(a%diameter_cm==b%diameter_cm).and.all(a%theta==b%theta).and.all(a%theta_s==b%theta_s).and.all(a%theta_r==b%theta_r).and. &
      all(a%sorptivity_max==b%sorptivity_max).and.all(a%sorptivity_alpha==b%sorptivity_alpha).and. &
      all(a%parallel_factor==b%parallel_factor).and.all(a%matrix_head_cm==b%matrix_head_cm).and. &
      all(a%conductivity_cm_per_day==b%conductivity_cm_per_day).and.all(a%shape_factor==b%shape_factor).and. &
      all(a%nominal_wall_fraction==b%nominal_wall_fraction).and.all(a%capacity_cm==b%capacity_cm).and. &
      all(a%water_cm==b%water_cm).and.all(a%macro_head_bottom_cm==b%macro_head_bottom_cm)
  end function
end module
