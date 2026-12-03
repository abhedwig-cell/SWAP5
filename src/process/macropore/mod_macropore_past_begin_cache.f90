module mod_macropore_past_begin_cache
  use,intrinsic::iso_fortran_env,only:int64,real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_continuation_state,only:macropore_continuation_state_t,macropore_material_frame_t,macropore_material_history_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t, &
    macropore_history_reference_result_t,evaluate_history_reference,history_reference_prefix_t,history_prefix_report_t, &
    prepare_history_reference_prefix,bind_history_reference_prefix,prepare_history_reference_atoms
  implicit none
  private
  type,public::past_begin_cache_t
    private
    type(history_reference_prefix_t)::context
    logical,allocatable::stored(:)
    real(real64),allocatable::reference(:),error(:)
  contains
    procedure::ready=>past_cache_ready
    procedure::prepare_immutable=>past_prepare_immutable
    procedure::evaluate_current_reference=>past_evaluate_current_reference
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
    ok=self%context%ready()
  end function
  subroutine past_prepare_immutable(self,report,work_limit)
    class(past_begin_cache_t),intent(inout)::self
    type(history_prefix_report_t),intent(out)::report
    integer,intent(in)::work_limit
    call prepare_history_reference_atoms(self%context,report,work_limit)
  end subroutine
  subroutine past_evaluate_current_reference(self,history,config,node,indices,result,work_limit)
    class(past_begin_cache_t),intent(in)::self
    type(macropore_material_history_t),intent(in)::history
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node,indices(:),work_limit
    type(macropore_history_reference_result_t),intent(out)::result
    call evaluate_history_reference(history,config,node,history%accepted_day,2d-15,result,work_limit,indices,self%context)
  end subroutine
  subroutine prepare_past_begin_cache(accepted,config,node,end_day,indices,cache,report,work_limit)
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node,indices(:)
    real(real64),intent(in)::end_day
    type(past_begin_cache_t),intent(out)::cache
    type(past_begin_report_t),intent(out)::report
    integer,intent(in)::work_limit
    type(history_prefix_report_t)::built
    integer::n
    report=past_begin_report_t();cache=past_begin_cache_t()
    call prepare_history_reference_prefix(accepted,config,node,end_day,indices,cache%context,built,work_limit)
    report%valid=built%valid;report%status=built%status;report%work_used=built%work_used
    if(.not.built%valid)return
    n=cache%context%past_count()
    allocate(cache%stored(n),cache%reference(n),cache%error(n))
    cache%stored=.false.;cache%reference=0;cache%error=0
  end subroutine
  subroutine evaluate_cached_past_begins(cache,candidate,config,node,indices,report,work_limit)
    type(past_begin_cache_t),intent(inout)::cache
    type(macropore_continuation_state_t),intent(in)::candidate
    type(macropore_history_reference_config_t),intent(in)::config
    integer,intent(in)::node,indices(:),work_limit
    type(past_begin_report_t),intent(out)::report
    type(macropore_history_reference_result_t)::fresh
    type(history_prefix_report_t)::bound
    integer::j,nold
    report=past_begin_report_t()
    if(.not.candidate%ready())then
      if(work_limit>=1.and.work_limit<=20000)report%work_used=1
      return
    endif
    if(.not.allocated(candidate%material_history))return
    call bind_history_reference_prefix(cache%context,candidate%material_history,config,node,indices,bound,work_limit)
    report%work_used=bound%work_used;report%status=bound%status
    if(.not.bound%valid)return
    nold=cache%context%past_count()
    associate(h=>candidate%material_history)
      allocate(report%reference(nold+1),report%error(nold+1));report%reference=0;report%error=0
      ! One call owns this binding and all lookups. The intent(in) candidate
      ! cannot change between validation and a miss/fresh historical query.
      do j=1,nold
        if(.not.cache%context%past_grew(j))cycle
        if(.not.pay(report,work_limit))return
        if(cache%stored(j))then
          report%hits=report%hits+1
        else
          if(report%work_used==work_limit)then
            if(.not.pay(report,work_limit))return
          endif
          call evaluate_history_reference(h,config,node,cache%context%past_begin(j),2d-15,fresh, &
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
        if(.not.cache%context%past_grew(j))cycle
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
end module
