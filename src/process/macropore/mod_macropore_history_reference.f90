module mod_macropore_history_reference
  use,intrinsic::iso_fortran_env,only:int64,real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_continuation_state,only:macropore_material_history_t,macropore_continuation_state_t,macropore_material_frame_t
  use mod_macropore_material_reference,only:macropore_wall_geometry_epoch_t, &
    macropore_material_reference_increment_t,evaluate_material_reference_increment
  implicit none
  private
  type,public::macropore_history_reference_config_t
    integer(int64)::physics_identity=0,source_rule_identity=0
    real(real64),allocatable::theta_s(:),theta_r(:),sorptivity_max(:),sorptivity_alpha(:)
    real(real64),allocatable::height_cm(:),diameter_cm(:),nominal_wall_fraction(:,:)
    real(real64),allocatable::source_nodes(:),source_weights(:)
  end type
  type,public::macropore_history_reference_result_t
    logical::valid=.false.,constant_geometry=.false.,prefix_bound=.false.
    real(real64)::old_clock_slope=0,old_youngest_day=0
    integer::reused_source_queries=0
    integer::status=0,work_used=0,source_queries=0,geometry_queries=0
    real(real64)::reference=0,error_allowance=0
  end type
  type,public::history_reference_prefix_t
    private
    logical::valid=.false.
    integer::node=0,nodes=0,domains=0,total_frames=0,schema=0
    integer(int64)::physics=0,source=0,lineage=0,revision=0,epoch=0
    real(real64)::begin_day=0,end_day=0,activation_day=0,matrix_volume=0,capacity=0
    type(macropore_history_reference_config_t)::config
    type(macropore_material_frame_t),allocatable::frames(:)
    integer,allocatable::indices(:)
    logical::end_ready=.false.
    integer::old_atoms=0,old_source_calls=0,nblocks=0,block_first(32)=0,block_last(32)=0
    real(real64)::block_value(2,32)=0,zero_value(2)=0,old_slope=0,old_youngest=0
  contains
    procedure::ready=>prefix_ready
    procedure::prepared=>prefix_prepared
    procedure::past_count=>prefix_past_count
    procedure::past_begin=>prefix_past_begin
    procedure::past_grew=>prefix_past_grew
  end type
  type,public::history_prefix_report_t
    logical::valid=.false.
    integer::status=3,work_used=0
  end type
  public::prepare_history_reference_prefix,bind_history_reference_prefix,prepare_history_reference_atoms
  public::evaluate_history_reference
contains
  pure logical function prefix_ready(self) result(ok)
    class(history_reference_prefix_t),intent(in)::self
    ok=self%valid
  end function
  pure logical function prefix_prepared(self) result(ok)
    class(history_reference_prefix_t),intent(in)::self
    ok=self%valid.and.self%end_ready
  end function
  pure integer function prefix_past_count(self) result(n)
    class(history_reference_prefix_t),intent(in)::self
    n=0
    if(allocated(self%indices))n=size(self%indices)
  end function
  pure real(real64) function prefix_past_begin(self,j) result(day)
    class(history_reference_prefix_t),intent(in)::self
    integer,intent(in)::j
    day=0
    if(j<1.or.j>self%past_count())return
    day=self%frames(j)%begin_day
  end function
  pure logical function prefix_past_grew(self,j) result(grew)
    class(history_reference_prefix_t),intent(in)::self
    integer,intent(in)::j
    grew=.false.
    if(j<1.or.j>self%past_count())return
    grew=any(self%frames(j)%wet_upper_end_cm>self%frames(j)%wet_upper_begin_cm)
  end function
  subroutine prepare_history_reference_prefix(accepted,config,node,end_day,indices,cache,report,work_limit)
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node,indices(:)
    real(real64),intent(in)::end_day
    type(history_reference_prefix_t),intent(out)::cache
    type(history_prefix_report_t),intent(out)::report
    integer,intent(in)::work_limit
    type(history_reference_prefix_t)::local
    type(macropore_history_reference_result_t)::checked
    integer::j,idx,previous
    real(real64)::capacity
    report=history_prefix_report_t();cache=history_reference_prefix_t()
    if(work_limit<1.or.work_limit>20000)return
    if(.not.prefix_pay(report,work_limit))return
    if(.not.accepted%ready())return
    if(.not.allocated(accepted%material_history))return
    if(node<1.or.node>accepted%num_nodes.or.accepted%num_domains/=1)return
    associate(h=>accepted%material_history)
      if(h%activation_epoch(node)<=0.or.h%revision==huge(h%revision))return
      if(.not.ieee_is_finite(end_day).or.end_day<=h%accepted_day.or.size(indices)<1)return
      ! The zero-age original query validates the complete source configuration;
      ! it supplies no cached past value and never replaces an actual query.
      if(report%work_used==work_limit)then
        if(.not.prefix_pay(report,work_limit))return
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
        if(.not.prefix_pay(report,work_limit))return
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
      if(.not.prefix_pay(report,work_limit))return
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
      local%valid=.true.;cache=local;report%valid=.true.;report%status=1
    end associate
  end subroutine
  subroutine bind_history_reference_prefix(cache,h,config,node,indices,report,work_limit)
    type(history_reference_prefix_t),intent(in)::cache
    type(macropore_material_history_t),intent(in)::h
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node,indices(:),work_limit
    type(history_prefix_report_t),intent(out)::report
    integer::j,idx,last,nold
    report=history_prefix_report_t()
    if(work_limit<1.or.work_limit>20000)return
    if(.not.prefix_pay(report,work_limit))return
    if(.not.cache%valid.or.node/=cache%node)return
    if(.not.h%ready())return
    if(h%num_nodes/=cache%nodes.or.h%num_domains/=cache%domains)return
    if(.not.prefix_pay(report,work_limit))return
    if(.not.same_config(config,cache%config))return
    if(.not.prefix_pay(report,work_limit))return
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
        if(.not.prefix_pay(report,work_limit))return
        idx=indices(j)
        if(idx<1.or.idx>size(h%frames))return
        if(.not.same_frame(h%frames(idx),cache%frames(j)))return
      enddo
      if(.not.prefix_pay(report,work_limit))return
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
    report%valid=.true.;report%status=1
  end subroutine
  logical function prefix_pay(report,limit) result(ok)
    type(history_prefix_report_t),intent(inout)::report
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
  subroutine prepare_history_reference_atoms(context,report,work_limit)
    type(history_reference_prefix_t),intent(inout)::context
    type(history_prefix_report_t),intent(out)::report
    integer,intent(in)::work_limit
    type(history_reference_prefix_t)::local
    real(real64),allocatable::values(:),errors(:)
    real(real64)::normal,alpha,smax,height,diam,C,gamma,seed,width,raw_width,duration,u,deficit,age,coefficient
    integer::i,j,nq,np,first,last
    report=history_prefix_report_t()
    if(work_limit==0)then
      report%work_used=1;report%status=2;return
    endif
    if(work_limit<1.or.work_limit>20000)return
    if(.not.prefix_pay(report,work_limit))return
    if(.not.context%valid)return
    local=context;local%end_ready=.false.;local%old_atoms=0;local%old_source_calls=0;local%nblocks=0
    local%old_slope=0;local%old_youngest=local%activation_day
    allocate(values(work_limit),errors(work_limit));np=0;nq=size(local%config%source_nodes)
    normal=local%config%theta_s(local%node)-local%config%theta_r(local%node)
    alpha=local%config%sorptivity_alpha(local%node);smax=local%config%sorptivity_max(local%node)
    height=local%config%height_cm(local%node);diam=local%config%diameter_cm(local%node);C=local%capacity
    gamma=(4*local%config%nominal_wall_fraction(1,local%node)/diam)*sqrt(1-C/height)
    seed=smax*((local%config%theta_s(local%node)-local%frames(1)%theta_begin)/normal)**alpha
    width=local%frames(1)%wet_upper_begin_cm(1)
    if(width>0)then
      call old_part(local%activation_day,0d0,seed,width)
      if(report%status==2)return
    endif
    if(.not.prefix_pay(report,work_limit))return
    if(seed>0.and.width>0)then
      age=local%begin_day-local%activation_day
      if(age<=0)return
      local%old_slope=local%old_slope+gamma*seed*width/(2*local%matrix_volume*sqrt(age))
    endif
    do i=1,size(local%frames)
      associate(f=>local%frames(i))
        duration=f%end_day-f%begin_day
        width=f%wet_upper_end_cm(1)-f%wet_upper_begin_cm(1)
        raw_width=width*duration/duration
        if(width==0)cycle
        local%old_youngest=max(local%old_youngest,f%end_day)
        do j=1,nq
          u=(local%config%source_nodes(j)+1)/2
          deficit=(local%config%theta_s(local%node)-f%theta_begin)+ &
            ((local%config%theta_s(local%node)-f%theta_end)-(local%config%theta_s(local%node)-f%theta_begin))*(1-u*u)
          seed=smax*(deficit/normal)**alpha
          call old_part(f%end_day,duration*u*u,seed,raw_width*local%config%source_weights(j)*u)
          if(report%status==2)return
          if(.not.prefix_pay(report,work_limit))return
          age=local%begin_day-f%end_day+duration*u*u
          if(age<=0)return
          coefficient=width*local%config%source_weights(j)*u*(4*local%config%nominal_wall_fraction(1,local%node)/diam)* &
            sqrt(1-C/height)*seed/local%matrix_volume
          local%old_slope=local%old_slope+coefficient/(2*sqrt(age))
        enddo
      end associate
    enddo
    local%old_atoms=np
    if(.not.prefix_pay(report,work_limit))return
    local%zero_value=[positive_pair_sum(values,1,np),positive_pair_sum(errors,1,np)]
    call collect(1,np+nq)
    if(report%status==2.or.local%nblocks>32)return
    if(.not.all(ieee_is_finite([local%old_slope,local%zero_value])))return
    if(.not.prefix_pay(report,work_limit))return
    local%end_ready=.true.;context=local;report%valid=.true.;report%status=1
  contains
    subroutine old_part(anchor,birth_age,seed,length)
      real(real64),intent(in)::anchor,birth_age,seed,length
      real(real64)::amount,age1
      if(.not.prefix_pay(report,work_limit))return
      local%old_source_calls=local%old_source_calls+1
      if(seed==0.or.length==0.or.local%config%nominal_wall_fraction(1,local%node)==0)return
      age1=(local%end_day-anchor)+birth_age
      amount=gamma*seed*length/local%matrix_volume*sqrt(age1)
      np=np+1;values(np)=amount;errors(np)=32*epsilon(1d0)*abs(amount)
    end subroutine
    recursive subroutine collect(first,last)
      integer,intent(in)::first,last
      integer::middle,k
      if(report%status==2.or.local%nblocks>32)return
      if(.not.prefix_pay(report,work_limit))return
      if(first>np.or.last<first)return
      if(last<=np)then
        local%nblocks=local%nblocks+1;k=local%nblocks
        if(k>32)return
        local%block_first(k)=first;local%block_last(k)=last
        local%block_value(:,k)=[positive_pair_sum(values,first,last),positive_pair_sum(errors,first,last)]
      else
        middle=first+(last-first)/2
        call collect(first,middle);call collect(middle+1,last)
      endif
    end subroutine
  end subroutine
  recursive subroutine evaluate_history_reference(history,config,node,query_day,absolute_tolerance,result,work_limit,frame_indices,prefix)
    type(macropore_material_history_t),intent(in)::history
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node
    real(real64),intent(in)::query_day,absolute_tolerance
    type(macropore_history_reference_result_t),intent(out)::result
    integer,intent(in),optional::work_limit
    integer,intent(in),optional::frame_indices(:)
    type(history_reference_prefix_t),intent(in),optional::prefix
    type(history_prefix_report_t)::bound
    type(macropore_history_reference_result_t)::fallback
    integer::new_count,retained_work,retained_queries
    real(real64)::combined(2)
    logical::use_prefix,tree_valid
    integer,allocatable::frames(:)
    real(real64),allocatable::parts(:),part_errors(:)
    integer::n,nd,nq,nf,i,j,id,index,previous,limit,source_count,npieces,depth,span,scan,scan_count
    real(real64)::height,normal,Cfixed,t,elapsed,duration,width,u,age_at_anchor,birth_fraction,deficit,S0
    real(real64)::accumulated,errors,source_tolerance,initial_theta
    logical::constant,available
    result=macropore_history_reference_result_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000)return
    if(.not.history%ready())return
    ! Schema3 owns pooled actual-stock paths. The old affine-height rule
    ! cannot consume it, even when its numerical source identity matches.
    if(history%schema==3)then
      result%status=3;return
    endif
    n=history%num_nodes;nd=history%num_domains
    if(node<1.or.node>n)return
    if(history%activation_epoch(node)==0)then
      result%status=3;return
    endif
    if(config%physics_identity/=history%physics_identity.or.config%source_rule_identity/=history%source_rule_identity)return
    if(.not.all(ieee_is_finite([query_day,absolute_tolerance])))return
    if(query_day<history%activation_begin_day(node).or.query_day>history%accepted_day.or.absolute_tolerance<=0)return
    if(.not.allocated(config%theta_s).or..not.allocated(config%theta_r).or. &
       .not.allocated(config%sorptivity_max).or..not.allocated(config%sorptivity_alpha).or. &
       .not.allocated(config%height_cm).or..not.allocated(config%diameter_cm).or. &
       .not.allocated(config%nominal_wall_fraction).or..not.allocated(config%source_nodes).or. &
       .not.allocated(config%source_weights))return
    if(size(config%theta_s)/=n.or.size(config%theta_r)/=n.or.size(config%sorptivity_max)/=n.or. &
       size(config%sorptivity_alpha)/=n.or.size(config%height_cm)/=n.or.size(config%diameter_cm)/=n)return
    if(any(shape(config%nominal_wall_fraction)/=[nd,n]))return
    nq=size(config%source_nodes)
    if(nq<1.or.nq>64.or.size(config%source_weights)/=nq)return
    if(.not.all(ieee_is_finite(config%theta_s)).or..not.all(ieee_is_finite(config%theta_r)).or. &
       .not.all(ieee_is_finite(config%sorptivity_max)).or..not.all(ieee_is_finite(config%sorptivity_alpha)).or. &
       .not.all(ieee_is_finite(config%height_cm)).or..not.all(ieee_is_finite(config%diameter_cm)).or. &
       .not.all(ieee_is_finite(config%nominal_wall_fraction)).or..not.all(ieee_is_finite(config%source_nodes)).or. &
       .not.all(ieee_is_finite(config%source_weights)))return
    if(any(config%theta_s<=config%theta_r).or.any(config%theta_r<0).or.any(config%theta_s>1).or. &
       any(config%sorptivity_max<0).or.any(config%sorptivity_alpha<=0).or.any(config%height_cm<=0).or. &
       any(config%diameter_cm<=0).or.any(config%nominal_wall_fraction<0).or.any(config%nominal_wall_fraction>1))return
    if(any(abs(config%source_nodes)>=1).or.any(config%source_weights<=0))return
    if(abs(sum(config%source_weights)-2)>32*nq*epsilon(1d0))return
    do i=2,nq
      if(config%source_nodes(i)<=config%source_nodes(i-1))return
    enddo
    height=config%height_cm(node);normal=config%theta_s(node)-config%theta_r(node)
    if(sum(config%nominal_wall_fraction(:,node))>1+4*epsilon(1d0))return
    if(history%matrix_reference_volume_cm(node)>height)return
    if(query_day==history%activation_begin_day(node))then
      result%valid=.true.;result%status=1;return
    endif
    allocate(frames(size(history%frames)));nf=0;previous=0;constant=.true.;source_count=0
    t=history%activation_begin_day(node)
    scan_count=size(history%frames)
    if(present(frame_indices))scan_count=size(frame_indices)
    do scan=1,scan_count
      if(.not.tick())return
      i=scan
      if(present(frame_indices))i=frame_indices(scan)
      if(i<1.or.i>size(history%frames))return
      associate(f=>history%frames(i))
        if(f%node/=node.or.f%activation_epoch/=history%activation_epoch(node))then
          if(present(frame_indices))return
          cycle
        endif
        if(f%begin_day/=t)return
        if(min(f%theta_begin,f%theta_end)<config%theta_r(node).or. &
           max(f%theta_begin,f%theta_end)>config%theta_s(node))return
        if(any(f%wet_lower_begin_cm/=0).or.any(f%wet_lower_end_cm/=0).or. &
           any(f%wet_upper_begin_cm>height).or.any(f%wet_upper_end_cm>height))return
        ! This source recipe is the already-qualified growing, surviving
        ! contact representation. Drying/death/saturation need event epochs;
        ! they are refused here rather than silently treated as growth.
        if(any(f%wet_upper_end_cm<f%wet_upper_begin_cm))return
        if(max(sum(f%capacity_begin_cm),sum(f%capacity_end_cm))>=height)return
        if(previous==0)then
          Cfixed=sum(f%capacity_begin_cm);initial_theta=f%theta_begin
          source_count=count(f%wet_upper_begin_cm>0)
        else
          if(f%theta_begin/=history%frames(previous)%theta_end)return
          if(any(f%wet_upper_begin_cm/=history%frames(previous)%wet_upper_end_cm))return
          if(any(f%capacity_begin_cm/=history%frames(previous)%capacity_end_cm))return
        endif
        constant=constant.and.sum(f%capacity_begin_cm)==Cfixed.and.sum(f%capacity_end_cm)==Cfixed
        nf=nf+1;frames(nf)=i;previous=i;t=f%end_day
        if(f%begin_day<query_day)source_count=source_count+nq*count(f%wet_upper_end_cm>f%wet_upper_begin_cm)
      end associate
    enddo
    if(nf==0.or.t/=history%accepted_day)return
    result%constant_geometry=constant
    if(source_count==0)then
      result%valid=.true.;result%status=1;return
    endif
    use_prefix=.false.
    if(present(prefix).and.present(frame_indices))then
      if(prefix%prepared().and.query_day==prefix%end_day)then
        if(result%work_used==limit)then
          if(.not.tick())return
        endif
        call bind_history_reference_prefix(prefix,history,config,node,frame_indices,bound,limit-result%work_used)
        result%work_used=result%work_used+bound%work_used
        if(bound%status==2)then
          result%status=2;return
        endif
        use_prefix=bound%valid.and.constant
      endif
    endif
    source_tolerance=absolute_tolerance/(real(source_count,real64)*max(1,nf))
    allocate(parts(limit),part_errors(limit));npieces=0
    accumulated=0;errors=0
    ! Inherited contact starts absorption at activation, preserving physical
    ! wet births in the separate owned patch records. It is not a new wetting.
    S0=config%sorptivity_max(node)*((config%theta_s(node)-initial_theta)/normal)**config%sorptivity_alpha(node)
    if(.not.use_prefix)then
    do id=1,nd
      width=history%frames(frames(1))%wet_upper_begin_cm(id)
      if(width==0)cycle
      call contribution(id,history%activation_begin_day(node),0d0,S0,width,available)
      if(.not.available)return
    enddo
    endif
    do index=1,nf
      if(use_prefix.and.index<nf)cycle
      i=frames(index)
      associate(f=>history%frames(i))
        if(query_day<=f%begin_day)exit
        duration=f%end_day-f%begin_day;elapsed=min(query_day,f%end_day)-f%begin_day
        do id=1,nd
          width=(f%wet_upper_end_cm(id)-f%wet_upper_begin_cm(id))*elapsed/duration
          if(width==0)cycle
          do j=1,nq
            u=(config%source_nodes(j)+1)/2
            age_at_anchor=elapsed*u*u;birth_fraction=(elapsed/duration)*(1-u*u)
            deficit=(config%theta_s(node)-f%theta_begin)+ &
              ((config%theta_s(node)-f%theta_end)-(config%theta_s(node)-f%theta_begin))*birth_fraction
            S0=config%sorptivity_max(node)*(deficit/normal)**config%sorptivity_alpha(node)
            call contribution(id,min(query_day,f%end_day),age_at_anchor,S0, &
              width*config%source_weights(j)*u,available)
            if(.not.available)return
          enddo
        enddo
      end associate
    enddo
    if(use_prefix)then
      new_count=npieces
      if(new_count/=0.and.new_count/=nq)then
        ! Unsupported zero-seed/partial stencil: original complete fresh query,
        ! with all context/new-tail work retained in the same budget.
        retained_work=result%work_used;retained_queries=result%source_queries
        if(retained_work==limit)then
          if(.not.tick())return
        endif
        call evaluate_history_reference(history,config,node,query_day,absolute_tolerance,fallback, &
          limit-retained_work,frame_indices)
        result=fallback;result%work_used=result%work_used+retained_work
        result%source_queries=result%source_queries+retained_queries;return
      endif
      if(new_count==0)then
        if(.not.tick())return
        combined=prefix%zero_value
      else
        tree_valid=.true.;combined=prepared_pair(1,prefix%old_atoms+new_count)
        if(.not.tree_valid)return
      endif
      accumulated=combined(1);errors=combined(2);npieces=prefix%old_atoms+new_count
      result%prefix_bound=.true.;result%old_clock_slope=prefix%old_slope;result%old_youngest_day=prefix%old_youngest
      result%reused_source_queries=prefix%old_source_calls
    else
    accumulated=positive_pair_sum(parts,1,npieces);errors=positive_pair_sum(part_errors,1,npieces)
    endif
    if(.not.all(ieee_is_finite([accumulated,errors])))return
    depth=0;span=1
    do while(span<npieces)
      span=2*span;depth=depth+1
    enddo
    errors=errors+(32d0+4d0*depth)*epsilon(1d0)*abs(accumulated)
    result%error_allowance=errors
    if(errors>absolute_tolerance)then
      result%status=4;return
    endif
    result%reference=accumulated;result%valid=.true.;result%status=1
  contains
    logical function tick() result(yes)
      result%work_used=result%work_used+1;yes=result%work_used<=limit
      if(.not.yes)result%status=2
    end function
    recursive function prepared_pair(first,last) result(values)
      integer,intent(in)::first,last
      real(real64)::values(2),left_values(2),right_values(2)
      integer::middle,k
      values=0
      if(.not.tree_valid)return
      if(last<=prefix%old_atoms)then
        do k=1,prefix%nblocks
          if(first/=prefix%block_first(k).or.last/=prefix%block_last(k))cycle
          if(.not.tick())then
            tree_valid=.false.;return
          endif
          values=prefix%block_value(:,k);return
        enddo
        tree_valid=.false.;return
      endif
      if(first==last)then
        k=first-prefix%old_atoms;values=[parts(k),part_errors(k)]
      else
        middle=first+(last-first)/2
        left_values=prepared_pair(first,middle);right_values=prepared_pair(middle+1,last)
        values=left_values+right_values
      endif
    end function
    subroutine contribution(domain,anchor,birth_age_at_anchor,seed,length,ok)
      integer,intent(in)::domain
      real(real64),intent(in)::anchor,birth_age_at_anchor,seed,length
      logical,intent(out)::ok
      type(macropore_wall_geometry_epoch_t)::epoch
      type(macropore_material_reference_increment_t)::r
      real(real64)::age0,age1,a0,first_fraction,last_fraction,C0,C1,piece_end,amount
      integer::q,k,remaining
      ok=.false.
      if(.not.tick())return
      result%source_queries=result%source_queries+1
      if(seed==0.or.length==0.or.config%nominal_wall_fraction(domain,node)==0)then
        ok=.true.;return
      endif
      if(constant)then
        age1=(query_day-anchor)+birth_age_at_anchor
        if(age1<0)return
        amount=(4*config%nominal_wall_fraction(domain,node)/config%diameter_cm(node))*sqrt(1-Cfixed/height)* &
          seed*length/history%matrix_reference_volume_cm(node)*sqrt(age1)
        npieces=npieces+1;parts(npieces)=amount;part_errors(npieces)=32*epsilon(1d0)*abs(amount)
        ok=.true.;return
      endif
      do q=1,nf
        k=frames(q)
        associate(g=>history%frames(k))
          if(g%begin_day>=query_day)exit
          if(.not.tick())return
          result%geometry_queries=result%geometry_queries+1
          piece_end=min(query_day,g%end_day)
          age0=(g%begin_day-anchor)+birth_age_at_anchor
          age1=(piece_end-anchor)+birth_age_at_anchor
          if(age1<=0)cycle
          a0=max(0d0,age0)
          first_fraction=max(0d0,-age0)/(g%end_day-g%begin_day)
          last_fraction=(piece_end-g%begin_day)/(g%end_day-g%begin_day)
          C0=sum(g%capacity_begin_cm);C1=sum(g%capacity_end_cm)
          ! Shift this affine geometry piece into cohort-age coordinates.
          ! No rounded absolute birth date is formed, even for young material.
          epoch%begin_day=a0;epoch%end_day=age1
          epoch%volume_begin_cm=(1-first_fraction)*C0+first_fraction*C1
          epoch%volume_end_cm=(1-last_fraction)*C0+last_fraction*C1
          epoch%height_cm=height;epoch%diameter_cm=config%diameter_cm(node)
          epoch%nominal_wall_fraction=config%nominal_wall_fraction(domain,node)
          epoch%matrix_reference_fraction=history%matrix_reference_volume_cm(node)/height
          remaining=limit-result%work_used
          if(remaining==0)then
            result%work_used=result%work_used+1;result%status=2;return
          endif
          call evaluate_material_reference_increment(epoch,0d0,seed,length,a0,age1,source_tolerance,r,remaining)
          result%work_used=result%work_used+r%work_used
          if(.not.r%valid)then
            result%status=r%status;return
          endif
          npieces=npieces+1;parts(npieces)=r%increment;part_errors(npieces)=r%analytic_remainder+r%roundoff_allowance
        end associate
      enddo
      ok=.true.
    end subroutine contribution
  end subroutine evaluate_history_reference

  recursive pure function positive_pair_sum(values,first,last) result(total)
    real(real64),intent(in)::values(:)
    integer,intent(in)::first,last
    real(real64)::total
    integer::middle
    if(last<first)then
      total=0
    else if(first==last)then
      total=values(first)
    else
      middle=first+(last-first)/2
      total=positive_pair_sum(values,first,middle)+positive_pair_sum(values,middle+1,last)
    endif
  end function positive_pair_sum
end module mod_macropore_history_reference
