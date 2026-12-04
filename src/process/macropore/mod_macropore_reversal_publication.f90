module mod_macropore_reversal_publication
  use,intrinsic::iso_fortran_env,only:int64,real64,real128
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite,ieee_next_after
  use mod_macropore_continuation_state,only:macropore_continuation_state_t,macropore_material_history_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_pooled_reference
  use mod_macropore_reversal_prefix
  implicit none
  private
  public::complete_reversal_reference_candidate
contains
  subroutine complete_reversal_reference_candidate(candidate,config,expected_day,expected_theta,result,work_limit)
    type(macropore_continuation_state_t),intent(inout)::candidate
    type(macropore_history_reference_config_t),intent(in)::config
    real(real64),intent(in)::expected_day,expected_theta(:)
    type(pooled_reference_publication_report_t),intent(out)::result
    integer,intent(in)::work_limit
    type(pooled_reference_context_t)::context
    type(pooled_reference_report_t)::prepared
    type(reversal_prefix_report_t)::prefix
    type(pooled_reference_enclosure_report_t)::window
    type(pooled_reference_enclosure_report_t),allocatable::clocks(:)
    type(macropore_material_history_t)::trial
    real(real64),allocatable::references(:)
    real(real128)::value,error,distance
    integer::n,nf,node,spent,cost
    result=pooled_reference_publication_report_t()
    if(work_limit<1.or.work_limit>20000)return
    if(.not.pay(1))return
    if(.not.candidate%ready().or..not.allocated(candidate%material_history))return
    n=candidate%num_nodes
    if(n/=2.or.candidate%num_domains/=2)then
      result%status=POOLED_REFERENCE_UNSUPPORTED;return
    endif
    if(.not.ieee_is_finite(expected_day).or..not.all(ieee_is_finite(expected_theta)))return
    if(size(expected_theta)/=n)return
    result%failure_stage='candidate-time'
    if(transfer(expected_day,0_int64)/=transfer(candidate%material_history%accepted_day,0_int64))return
    if(expected_day/=4)return
    result%failure_stage='legacy-source-rule'
    if(allocated(config%source_nodes).or.allocated(config%source_weights))then
      result%status=POOLED_REFERENCE_UNSUPPORTED;return
    endif
    nf=size(candidate%material_history%frames)
    if(nf/=8)then
      result%status=POOLED_REFERENCE_UNSUPPORTED;return
    endif
    result%failure_stage='candidate-theta'
    do node=1,n
      if(.not.pay(1))return
      if(transfer(expected_theta(node),0_int64)/=transfer(candidate%material_history%frames(nf-n+node)%theta_end,0_int64))return
    enddo
    allocate(references(n),clocks(n));references=0
    do node=1,n
      result%failure_stage='prefix-enclosure'
      if(.not.room())return
      call evaluate_reversal_prefix(candidate,config,node,prefix,work_limit-result%work_used,256)
      spent=prefix%work_used;result%work_used=result%work_used+spent;result%source_work=result%source_work+spent
      if(.not.prefix%available)then
        result%status=prefix%status;return
      endif
      if(prefix%query_day/=3)return
      result%failure_stage='prepare-window'
      if(.not.room())return
      call prepare_pooled_reference(candidate,config,node,context,prepared,work_limit-result%work_used,.true.)
      spent=prepared%work_used;result%work_used=result%work_used+spent;result%source_work=result%source_work+spent
      if(.not.prepared%available)then
        result%status=prepared%status;return
      endif
      result%failure_stage='window-enclosure'
      if(.not.room())return
      call evaluate_pooled_reference_window(context,3._real128,4._real128,2d-15,window,work_limit-result%work_used,256)
      spent=window%work_used;result%work_used=result%work_used+spent;result%source_work=result%source_work+spent
      if(.not.window%available.or..not.window%spatial_error_bound_available)then
        result%status=window%status;return
      endif
      result%failure_stage='clock-composition'
      if(.not.pay(3))return
      value=prefix%value+real(window%reference,real128)
      error=prefix%error_allowance+real(window%error_allowance,real128)+ &
        128*epsilon(1._real128)*(abs(prefix%value)+abs(real(window%reference,real128)))
      if(.not.all(ieee_is_finite([value,error])).or.abs(value)>real(huge(1d0),real128))return
      references(node)=real(value,real64);error=error+abs(value-real(references(node),real128))
      ! Inherit the existing common-reference monotonic projection contract;
      ! its full numerical distance stays inside the same error allowance.
      if(references(node)<candidate%material_history%common_reference(node))then
        distance=real(candidate%material_history%common_reference(node),real128)-real(references(node),real128)
        error=error+distance;references(node)=candidate%material_history%common_reference(node)
      endif
      if(error>2.e-15_real128.or.references(node)<0)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      clocks(node)%reference=references(node)
      clocks(node)%error_allowance=ieee_next_after(real(error,real64),huge(1d0))
      if(clocks(node)%error_allowance>2d-15)then
        result%status=POOLED_REFERENCE_PRECISION;return
      endif
      clocks(node)%available=.true.;clocks(node)%spatial_error_bound_available=.true.
      clocks(node)%status=POOLED_REFERENCE_AVAILABLE
      clocks(node)%work_used=prefix%work_used+prepared%work_used+window%work_used
      clocks(node)%panels=prefix%panels+window%panels
      clocks(node)%range_panels=window%range_panels
      clocks(node)%maximum_depth=window%maximum_depth
      result%reconstructed_nodes=result%reconstructed_nodes+1
    enddo
    result%failure_stage='publication-budget'
    cost=3+n+nf+size(candidate%material_history%patches)+size(candidate%material_history%closed_epochs)
    if(.not.pay(cost))return
    result%failure_stage='candidate-ready'
    trial=candidate%material_history;trial%common_reference=references
    if(.not.trial%ready())return
    ! Sole mutation, after both actual source packets and all owner guards.
    call move_alloc(trial%common_reference,candidate%material_history%common_reference)
    result%maximum_reference_error=maxval(clocks%error_allowance)
    call move_alloc(clocks,result%clocks)
    result%valid=.true.;result%reference_published=.true.;result%status=POOLED_REFERENCE_AVAILABLE
    result%failure_stage='complete'
  contains
    logical function room()
      room=result%work_used<work_limit
      if(.not.room)then
        result%work_used=work_limit+1;result%status=POOLED_REFERENCE_WORK_LIMIT
      endif
    end function
    logical function pay(amount)
      integer,intent(in)::amount
      pay=amount<=work_limit-result%work_used
      if(pay)then
        result%work_used=result%work_used+amount
      else
        result%work_used=work_limit+1;result%status=POOLED_REFERENCE_WORK_LIMIT
      endif
    end function
  end subroutine
end module
