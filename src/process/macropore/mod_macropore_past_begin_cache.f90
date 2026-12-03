module mod_macropore_past_begin_cache
  use,intrinsic::iso_fortran_env,only:int64,real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_continuation_state,only:macropore_continuation_state_t,macropore_material_frame_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t, &
    macropore_history_reference_result_t,evaluate_history_reference
  implicit none
  private
  type,public::past_begin_cache_t
    private
    logical::valid=.false.
    integer::node=0,nodes=0,domains=0,total_frames=0,schema=0
    integer(int64)::physics=0,source=0,lineage=0,revision=0,epoch=0
    real(real64)::begin_day=0,end_day=0,activation_day=0,matrix_volume=0,capacity=0
    type(macropore_history_reference_config_t)::config
    type(macropore_material_frame_t),allocatable::frames(:)
    integer,allocatable::indices(:)
    logical,allocatable::stored(:)
    real(real64),allocatable::reference(:),error(:)
  contains
    procedure::ready=>past_cache_ready
  end type
  type,public::past_begin_report_t
    logical::valid=.false.
    integer::status=3,work_used=0,hits=0,misses=0
    real(real64),allocatable::reference(:),error(:)
  end type
  public::prepare_past_begin_cache,evaluate_cached_past_begins
contains
  pure logical function past_cache_ready(self) result(ok)
    class(past_begin_cache_t),intent(in)::self
    ok=self%valid
  end function
  subroutine prepare_past_begin_cache(accepted,config,node,end_day,indices,cache,report,work_limit)
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node,indices(:)
    real(real64),intent(in)::end_day
    type(past_begin_cache_t),intent(out)::cache
    type(past_begin_report_t),intent(out)::report
    integer,intent(in)::work_limit
    type(past_begin_cache_t)::local
    type(macropore_history_reference_result_t)::checked
    integer::j,idx,previous
    real(real64)::capacity
    report=past_begin_report_t();cache=past_begin_cache_t()
    if(work_limit<1.or.work_limit>20000)return
    if(.not.pay(report,work_limit))return
    if(.not.accepted%ready())return
    if(.not.allocated(accepted%material_history))return
    if(node<1.or.node>accepted%num_nodes.or.accepted%num_domains/=1)return
    associate(h=>accepted%material_history)
      if(h%activation_epoch(node)<=0.or.h%revision==huge(h%revision))return
      if(.not.ieee_is_finite(end_day).or.end_day<=h%accepted_day.or.size(indices)<1)return
      ! The zero-age original query validates the complete source configuration;
      ! it supplies no cached past value and never replaces an actual query.
      if(report%work_used==work_limit)then
        if(.not.pay(report,work_limit))return
      endif
      call evaluate_history_reference(h,config,node,h%activation_begin_day(node),2d-15,checked, &
        work_limit-report%work_used,indices)
      report%work_used=report%work_used+checked%work_used
      if(.not.checked%valid)then
        if(checked%status==2)report%status=2
        return
      endif
      previous=0;capacity=0
      do j=1,size(indices)
        if(.not.pay(report,work_limit))return
        idx=indices(j)
        if(idx<1.or.idx>size(h%frames).or.idx<=previous)return
        associate(f=>h%frames(idx))
          if(f%node/=node.or.f%activation_epoch/=h%activation_epoch(node))return
          if(j==1)then
            if(f%begin_day/=h%activation_begin_day(node))return
            capacity=sum(f%capacity_begin_cm)
            if(capacity>=config%height_cm(node))return
          else
            if(f%begin_day/=h%frames(previous)%end_day.or.f%theta_begin/=h%frames(previous)%theta_end)return
            if(any(f%capacity_begin_cm/=h%frames(previous)%capacity_end_cm))return
            if(any(f%wet_upper_begin_cm/=h%frames(previous)%wet_upper_end_cm))return
          endif
          if(sum(f%capacity_begin_cm)/=capacity.or.sum(f%capacity_end_cm)/=capacity)return
          if(any(f%wet_lower_begin_cm/=0).or.any(f%wet_lower_end_cm/=0))return
          if(any(f%wet_upper_end_cm<f%wet_upper_begin_cm).or.any(f%wet_upper_end_cm>config%height_cm(node)))return
          if(min(f%theta_begin,f%theta_end)<config%theta_r(node).or. &
             max(f%theta_begin,f%theta_end)>config%theta_s(node))return
        end associate
        previous=idx
      enddo
      if(h%frames(previous)%end_day/=h%accepted_day)return
      if(.not.pay(report,work_limit))return
      local%node=node;local%nodes=accepted%num_nodes;local%domains=accepted%num_domains
      local%total_frames=size(h%frames);local%schema=h%schema
      local%physics=h%physics_identity;local%source=h%source_rule_identity;local%lineage=h%lineage_id
      local%revision=h%revision;local%epoch=h%activation_epoch(node)
      local%begin_day=h%accepted_day;local%end_day=end_day;local%activation_day=h%activation_begin_day(node)
      local%matrix_volume=h%matrix_reference_volume_cm(node);local%capacity=capacity;local%config=config
      local%indices=indices;allocate(local%frames(size(indices)))
      do j=1,size(indices)
        local%frames(j)=h%frames(indices(j))
      enddo
      allocate(local%stored(size(indices)),local%reference(size(indices)),local%error(size(indices)))
      local%stored=.false.;local%reference=0;local%error=0
      local%valid=.true.;cache=local;report%valid=.true.;report%status=1
    end associate
  end subroutine
  subroutine evaluate_cached_past_begins(cache,candidate,config,node,indices,report,work_limit)
    type(past_begin_cache_t),intent(inout)::cache
    type(macropore_continuation_state_t),intent(in)::candidate
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node,indices(:),work_limit
    type(past_begin_report_t),intent(out)::report
    type(macropore_history_reference_result_t)::fresh
    integer::j,idx,last,nold
    report=past_begin_report_t()
    if(work_limit<1.or.work_limit>20000)return
    if(.not.pay(report,work_limit))return
    if(.not.cache%valid.or.node/=cache%node)return
    if(.not.candidate%ready())return
    if(.not.allocated(candidate%material_history))return
    if(candidate%num_nodes/=cache%nodes.or.candidate%num_domains/=cache%domains)return
    if(.not.pay(report,work_limit))return
    if(.not.same_config(config,cache%config))return
    if(.not.pay(report,work_limit))return
    associate(h=>candidate%material_history)
      if(h%schema/=cache%schema.or.h%physics_identity/=cache%physics.or.h%source_rule_identity/=cache%source.or. &
         h%lineage_id/=cache%lineage.or.h%revision/=cache%revision+1)return
      if(h%activation_epoch(node)/=cache%epoch)return
      if(.not.same_words([h%accepted_day,h%activation_begin_day(node),h%matrix_reference_volume_cm(node)], &
        [cache%end_day,cache%activation_day,cache%matrix_volume]))return
      if(size(h%frames)/=cache%total_frames+cache%nodes)return
      nold=size(cache%indices)
      if(size(indices)/=nold+1)return
      if(any(indices(:nold)/=cache%indices))return
      do j=1,nold
        if(.not.pay(report,work_limit))return
        idx=indices(j)
        if(idx<1.or.idx>size(h%frames))return
        if(.not.same_frame(h%frames(idx),cache%frames(j)))return
      enddo
      if(.not.pay(report,work_limit))return
      last=indices(nold+1)
      if(last/=cache%total_frames+node)return
      associate(f=>h%frames(last),p=>cache%frames(nold))
        if(f%node/=node.or.f%activation_epoch/=cache%epoch)return
        if(.not.same_words([f%begin_day,f%end_day,f%theta_begin],[cache%begin_day,cache%end_day,p%theta_end]))return
        if(.not.same_words(f%capacity_begin_cm,p%capacity_end_cm))return
        if(sum(f%capacity_end_cm)/=cache%capacity)return
        if(.not.same_words(f%wet_upper_begin_cm,p%wet_upper_end_cm))return
        if(any(f%wet_lower_begin_cm/=0).or.any(f%wet_lower_end_cm/=0))return
        if(any(f%wet_upper_end_cm<f%wet_upper_begin_cm).or.any(f%wet_upper_end_cm>config%height_cm(node)))return
        if(min(f%theta_begin,f%theta_end)<config%theta_r(node).or. &
           max(f%theta_begin,f%theta_end)>config%theta_s(node))return
      end associate
      allocate(report%reference(nold+1),report%error(nold+1));report%reference=0;report%error=0
      ! One call owns this binding and all lookups. The intent(in) candidate
      ! cannot change between validation and a miss/fresh historical query.
      do j=1,nold
        if(.not.any(cache%frames(j)%wet_upper_end_cm>cache%frames(j)%wet_upper_begin_cm))cycle
        if(.not.pay(report,work_limit))return
        if(cache%stored(j))then
          report%hits=report%hits+1
        else
          if(report%work_used==work_limit)then
            if(.not.pay(report,work_limit))return
          endif
          call evaluate_history_reference(h,config,node,cache%frames(j)%begin_day,2d-15,fresh, &
            work_limit-report%work_used,indices)
          report%work_used=report%work_used+fresh%work_used
          if(.not.fresh%valid)then
            report%status=fresh%status;return
          endif
          report%reference(j)=fresh%reference;report%error(j)=fresh%error_allowance
          report%misses=report%misses+1
        endif
        if(cache%stored(j))then
          report%reference(j)=cache%reference(j);report%error(j)=cache%error(j)
        endif
      enddo
      ! Publish scratch memo values only after the entire batch succeeds.
      if(.not.pay(report,work_limit))return
      do j=1,nold
        if(.not.any(cache%frames(j)%wet_upper_end_cm>cache%frames(j)%wet_upper_begin_cm))cycle
        cache%reference(j)=report%reference(j);cache%error(j)=report%error(j);cache%stored(j)=.true.
      enddo
    end associate
    report%valid=.true.;report%status=1
  end subroutine
  logical function pay(report,limit) result(ok)
    type(past_begin_report_t),intent(inout)::report
    integer,intent(in)::limit
    report%work_used=report%work_used+1;ok=report%work_used<=limit
    if(.not.ok)report%status=2
  end function
  pure logical function same_words(a,b) result(ok)
    real(real64),intent(in)::a(:),b(:)
    ok=.false.
    if(size(a)/=size(b))return
    ok=all(transfer(a,[0_int64],size(a))==transfer(b,[0_int64],size(b)))
  end function
  pure logical function same_frame(a,b) result(ok)
    type(macropore_material_frame_t),intent(in)::a,b
    ok=.false.
    if(a%node/=b%node.or.a%frame_id/=b%frame_id.or.a%activation_epoch/=b%activation_epoch)return
    if(.not.same_words([a%begin_day,a%end_day,a%theta_begin,a%theta_end], &
      [b%begin_day,b%end_day,b%theta_begin,b%theta_end]))return
    if(.not.same_words(a%capacity_begin_cm,b%capacity_begin_cm).or..not.same_words(a%capacity_end_cm,b%capacity_end_cm))return
    if(.not.same_words(a%wet_lower_begin_cm,b%wet_lower_begin_cm).or..not.same_words(a%wet_lower_end_cm,b%wet_lower_end_cm))return
    if(.not.same_words(a%wet_upper_begin_cm,b%wet_upper_begin_cm).or..not.same_words(a%wet_upper_end_cm,b%wet_upper_end_cm))return
    ok=.true.
  end function
  pure logical function same_config(a,b) result(ok)
    type(macropore_history_reference_config_t),intent(in)::a,b
    ok=.false.
    if(a%physics_identity/=b%physics_identity.or.a%source_rule_identity/=b%source_rule_identity)return
    if(.not.(allocated(a%theta_s).and.allocated(a%theta_r).and.allocated(a%sorptivity_max).and. &
      allocated(a%sorptivity_alpha).and.allocated(a%height_cm).and.allocated(a%diameter_cm).and. &
      allocated(a%nominal_wall_fraction).and.allocated(a%source_nodes).and.allocated(a%source_weights)))return
    if(.not.(allocated(b%theta_s).and.allocated(b%theta_r).and.allocated(b%sorptivity_max).and. &
      allocated(b%sorptivity_alpha).and.allocated(b%height_cm).and.allocated(b%diameter_cm).and. &
      allocated(b%nominal_wall_fraction).and.allocated(b%source_nodes).and.allocated(b%source_weights)))return
    if(any(shape(a%nominal_wall_fraction)/=shape(b%nominal_wall_fraction)))return
    if(.not.same_words(a%theta_s,b%theta_s).or..not.same_words(a%theta_r,b%theta_r))return
    if(.not.same_words(a%sorptivity_max,b%sorptivity_max).or..not.same_words(a%sorptivity_alpha,b%sorptivity_alpha))return
    if(.not.same_words(a%height_cm,b%height_cm).or..not.same_words(a%diameter_cm,b%diameter_cm))return
    if(.not.same_words(reshape(a%nominal_wall_fraction,[size(a%nominal_wall_fraction)]), &
      reshape(b%nominal_wall_fraction,[size(b%nominal_wall_fraction)])))return
    if(.not.same_words(a%source_nodes,b%source_nodes).or..not.same_words(a%source_weights,b%source_weights))return
    ok=.true.
  end function
end module
