module mod_macropore_current_reference_receipt
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_continuation_state,only:macropore_material_history_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t, &
    macropore_history_reference_result_t,evaluate_history_reference
  use mod_macropore_past_begin_cache,only:past_begin_cache_t
  implicit none
  private
  type,public::current_reference_indices_t
    integer,allocatable::frames(:)
  end type
  type,public::current_reference_receipt_t
    private
    logical::valid=.false.
    integer::paid_prefix=0
    type(macropore_material_history_t)::history
    type(macropore_history_reference_config_t)::config
    type(current_reference_indices_t),allocatable::indices(:)
    type(macropore_history_reference_result_t),allocatable::clocks(:)
    logical,allocatable::used(:)
  contains
    procedure::ready=>receipt_ready
  end type
  type,public::current_reference_receipt_report_t
    logical::valid=.false.
    integer::status=3,work_used=0,source_work=0
    real(real64)::maximum_reference_error=0
  end type
  public::build_current_reference_receipt,consume_current_reference_receipt,advance_current_reference_receipt
contains
  pure logical function receipt_ready(self) result(ok)
    class(current_reference_receipt_t),intent(in)::self
    ok=self%valid
  end function
  subroutine build_current_reference_receipt(history,config,indices,paid_prefix,receipt,report,work_limit,prefixes)
    type(macropore_material_history_t),intent(inout)::history
    type(macropore_history_reference_config_t),intent(in)::config
    type(current_reference_indices_t),intent(in)::indices(:)
    integer,intent(in)::paid_prefix,work_limit
    type(past_begin_cache_t),intent(in),optional::prefixes(:)
    logical::use_prefixes
    type(current_reference_receipt_t),intent(out)::receipt
    type(current_reference_receipt_report_t),intent(out)::report
    type(current_reference_receipt_t)::local
    type(macropore_history_reference_result_t)::clock
    type(macropore_material_history_t)::trial
    integer::node,n,remaining,cost
    receipt=current_reference_receipt_t();report=current_reference_receipt_report_t()
    if(work_limit==0)then
      report%work_used=1;report%status=2;return
    endif
    if(work_limit<1.or.work_limit>20000.or.paid_prefix<0.or.paid_prefix>20000-work_limit)return
    if(.not.pay(report,work_limit,1))return
    if(.not.history%ready().or.history%num_domains/=1)return
    n=history%num_nodes
    if(size(indices)/=n)return
    use_prefixes=.false.
    if(present(prefixes))use_prefixes=size(prefixes)==n
    trial=history
    allocate(local%clocks(n),local%used(n));local%used=.true.
    do node=1,n
      if(.not.pay(report,work_limit,1))return
      if(.not.allocated(indices(node)%frames))return
      if(trial%activation_epoch(node)==0)cycle
      remaining=work_limit-report%work_used
      if(remaining==0)then
        if(.not.pay(report,work_limit,1))return
      endif
      if(use_prefixes)then
        call prefixes(node)%evaluate_current_reference(trial,config,node,indices(node)%frames,clock,remaining)
      else
      call evaluate_history_reference(trial,config,node,trial%accepted_day,2d-15,clock,remaining,indices(node)%frames)
      endif
      report%work_used=report%work_used+clock%work_used;report%source_work=report%source_work+clock%work_used
      if(.not.clock%valid)then
        report%status=clock%status;return
      endif
      report%maximum_reference_error=max(report%maximum_reference_error,clock%error_allowance)
      if(.not.clock%constant_geometry)return
      trial%common_reference(node)=clock%reference
      local%clocks(node)=clock;local%used(node)=.false.
    enddo
    ! One complete history snapshot per candidate batch, never per node.
    cost=3+n+size(trial%frames)+size(trial%patches)+size(trial%closed_epochs)
    if(.not.pay(report,work_limit,cost))return
    if(.not.trial%ready())return
    local%history=trial;local%config=config;local%indices=indices
    local%paid_prefix=paid_prefix+report%work_used;local%valid=.true.
    ! Both publication and receipt creation are atomic on a failed source/budget.
    history=trial;receipt=local;report%valid=.true.;report%status=1
  end subroutine
  subroutine consume_current_reference_receipt(receipt,history,config,node,indices,query_day,tolerance, &
      paid_prefix,result,work_limit)
    type(current_reference_receipt_t),intent(inout)::receipt
    type(macropore_material_history_t),intent(in)::history
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node,indices(:),paid_prefix,work_limit
    real(real64),intent(in)::query_day,tolerance
    type(macropore_history_reference_result_t),intent(out)::result
    type(current_reference_receipt_report_t)::report
    integer::cost
    result=macropore_history_reference_result_t();result%status=3
    report=current_reference_receipt_report_t()
    if(work_limit==0)then
      result%work_used=1;result%status=2;receipt%valid=.false.;return
    endif
    if(work_limit<1.or.work_limit>20000.or.paid_prefix<0.or.paid_prefix>20000-work_limit)then
      receipt%valid=.false.;return
    endif
    if(.not.pay(report,work_limit,1))then
      call refuse();return
    endif
    if(.not.receipt%valid)then
      call refuse();return
    endif
    if(node<1.or.node>size(receipt%used))then
      call refuse();return
    endif
    if(receipt%used(node).or.paid_prefix/=receipt%paid_prefix)then
      call refuse();return
    endif
    if(.not.same_words([query_day,tolerance],[receipt%history%accepted_day,2d-15]))then
      call refuse();return
    endif
    if(.not.same_config(config,receipt%config))then
      call refuse();return
    endif
    if(size(indices)/=size(receipt%indices(node)%frames))then
      call refuse();return
    endif
    if(any(indices/=receipt%indices(node)%frames))then
      call refuse();return
    endif
    cost=3+receipt%history%num_nodes+size(receipt%history%frames)+ &
      size(receipt%history%patches)+size(receipt%history%closed_epochs)
    if(.not.pay(report,work_limit,cost))then
      call refuse();return
    endif
    if(.not.history%same_values(receipt%history))then
      call refuse();return
    endif
    result=receipt%clocks(node);result%work_used=report%work_used
    receipt%used(node)=.true.;receipt%paid_prefix=receipt%paid_prefix+report%work_used
  contains
    subroutine refuse()
      receipt%valid=.false.;result%work_used=report%work_used;result%status=report%status
    end subroutine
  end subroutine
  subroutine advance_current_reference_receipt(receipt,ending_paid_prefix,report,work_limit)
    type(current_reference_receipt_t),intent(inout)::receipt
    integer,intent(in)::ending_paid_prefix,work_limit
    type(current_reference_receipt_report_t),intent(out)::report
    report=current_reference_receipt_report_t()
    if(work_limit==0)then
      report%work_used=1;report%status=2;receipt%valid=.false.;return
    endif
    if(work_limit<1.or.work_limit>20000)then
      receipt%valid=.false.;return
    endif
    if(.not.pay(report,work_limit,1))then
      receipt%valid=.false.;return
    endif
    if(.not.receipt%valid)return
    if(ending_paid_prefix<receipt%paid_prefix.or.ending_paid_prefix>20000-report%work_used)then
      receipt%valid=.false.;return
    endif
    ! Caller reports already charged physical source/other-node work between
    ! consumptions. This never grants work credit or makes another receipt.
    receipt%paid_prefix=ending_paid_prefix+report%work_used
    report%valid=.true.;report%status=1
  end subroutine
  logical function pay(report,limit,amount) result(ok)
    type(current_reference_receipt_report_t),intent(inout)::report
    integer,intent(in)::limit,amount
    ok=amount<=limit-report%work_used
    if(ok)then
      report%work_used=report%work_used+amount
    else
      report%work_used=limit+1;report%status=2
    endif
  end function
  pure logical function same_words(a,b) result(ok)
    real(real64),intent(in)::a(:),b(:)
    ok=.false.
    if(size(a)/=size(b))return
    ok=all(transfer(a,[0_int64],size(a))==transfer(b,[0_int64],size(b)))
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
