submodule(mod_macropore_pooled_reference) pooled_reference_publication
  use mod_macropore_continuation_state,only:macropore_material_history_t
  implicit none
contains
  module procedure complete_pooled_reference_candidate
    type(pooled_reference_context_t)::context
    type(pooled_reference_report_t)::prepared
    type(pooled_reference_enclosure_report_t),allocatable::clocks(:)
    type(macropore_material_history_t)::trial
    real(real64),allocatable::references(:)
    real(real128)::projected_error,projection_distance
    integer::n,nd,nf,node,cost,spent,limit
    result=pooled_reference_publication_report_t();limit=work_limit
    if(limit<1.or.limit>20000)return
    if(.not.pay(1))return
    if(.not.candidate%ready())return
    if(.not.allocated(candidate%material_history))return
    n=candidate%num_nodes;nd=candidate%num_domains
    if(candidate%material_history%schema/=3)then
      result%status=POOLED_REFERENCE_UNSUPPORTED;return
    endif
    if(.not.ieee_is_finite(expected_day).or..not.all(ieee_is_finite(expected_theta)))return
    if(size(expected_theta)/=n)return
    if(transfer(expected_day,0_int64)/=transfer(candidate%material_history%accepted_day,0_int64))then
      result%failure_stage='candidate-time';return
    endif
    result%failure_stage='configuration'
    if(.not.configuration_matches())return
    if(allocated(config%source_nodes).or.allocated(config%source_weights))then
      result%failure_stage='legacy-source-rule';result%status=POOLED_REFERENCE_UNSUPPORTED;return
    endif
    nf=size(candidate%material_history%frames)
    if(nf<n)then
      result%failure_stage='candidate-frames';result%status=POOLED_REFERENCE_UNSUPPORTED;return
    endif
    result%failure_stage='candidate-theta'
    do node=1,n
      if(.not.pay(1))return
      if(transfer(expected_theta(node),0_int64)/= &
        transfer(candidate%material_history%frames(nf-n+node)%theta_end,0_int64))return
    enddo
    allocate(references(n),clocks(n));references=0
    do node=1,n
      if(candidate%material_history%activation_epoch(node)==0)then
        clocks(node)%available=.true.;clocks(node)%spatial_error_bound_available=.true.
        clocks(node)%status=POOLED_REFERENCE_AVAILABLE
        cycle
      endif
      result%failure_stage='prepare-context'
      if(.not.room())return
      call prepare_pooled_reference(candidate,config,node,context,prepared,limit-result%work_used)
      spent=prepared%work_used;result%work_used=result%work_used+spent;result%source_work=result%source_work+spent
      if(.not.prepared%available)then
        result%status=prepared%status;return
      endif
      result%failure_stage='reference-enclosure'
      if(.not.room())return
      call evaluate_pooled_reference_enclosed(context,real(expected_day,real128),2d-15,clocks(node),limit-result%work_used)
      spent=clocks(node)%work_used;result%work_used=result%work_used+spent;result%source_work=result%source_work+spent
      if(.not.clocks(node)%available.or..not.clocks(node)%spatial_error_bound_available)then
        result%status=clocks(node)%status;return
      endif
      result%reconstructed_nodes=result%reconstructed_nodes+1
      references(node)=clocks(node)%reference
      if(references(node)<candidate%material_history%common_reference(node))then
        result%failure_stage='reference-monotonicity'
        projection_distance=real(candidate%material_history%common_reference(node),real128)-real(references(node),real128)
        projected_error=real(clocks(node)%error_allowance,real128)+projection_distance
        if(projected_error>real(2d-15,real128))then
          result%status=POOLED_REFERENCE_PRECISION;return
        endif
        clocks(node)%error_allowance=ieee_next_after(real(projected_error,real64),huge(1d0))
        if(clocks(node)%error_allowance>2d-15)then
          result%status=POOLED_REFERENCE_PRECISION;return
        endif
        references(node)=candidate%material_history%common_reference(node)
        clocks(node)%reference=references(node)
      endif
    enddo
    result%failure_stage='publication-budget'
    cost=3+n+nf+size(candidate%material_history%patches)+size(candidate%material_history%closed_epochs)
    if(.not.pay(cost))return
    result%failure_stage='candidate-ready'
    trial=candidate%material_history;trial%common_reference=references
    if(.not.trial%ready())return
    ! All source, same-candidate and history guards precede the only mutation.
    ! Accepted physical-step publication remains the runtime owner's decision.
    call move_alloc(trial%common_reference,candidate%material_history%common_reference)
    result%maximum_reference_error=maxval(clocks%error_allowance)
    call move_alloc(clocks,result%clocks)
    result%valid=.true.;result%reference_published=.true.;result%status=POOLED_REFERENCE_AVAILABLE
    result%failure_stage='complete'
  contains
    logical function pay(amount)
      integer,intent(in)::amount
      pay=amount<=limit-result%work_used
      if(pay)then
        result%work_used=result%work_used+amount
      else
        result%work_used=limit+1;result%status=POOLED_REFERENCE_WORK_LIMIT
      endif
    end function
    logical function room()
      room=result%work_used<limit
      if(.not.room)then
        result%work_used=limit+1;result%status=POOLED_REFERENCE_WORK_LIMIT
      endif
    end function
    logical function configuration_matches()
      integer::i
      configuration_matches=.false.
      if(config%physics_identity/=candidate%material_history%physics_identity.or. &
        config%source_rule_identity/=candidate%material_history%source_rule_identity)return
      if(.not.allocated(config%theta_s).or..not.allocated(config%theta_r).or..not.allocated(config%sorptivity_max).or. &
        .not.allocated(config%sorptivity_alpha).or..not.allocated(config%height_cm).or..not.allocated(config%diameter_cm).or. &
        .not.allocated(config%nominal_wall_fraction))return
      if(size(config%theta_s)/=n.or.size(config%theta_r)/=n.or.size(config%sorptivity_max)/=n.or. &
        size(config%sorptivity_alpha)/=n.or.size(config%height_cm)/=n.or.size(config%diameter_cm)/=n)return
      if(any(shape(config%nominal_wall_fraction)/=[nd,n]))return
      if(.not.all(ieee_is_finite(config%theta_s)).or..not.all(ieee_is_finite(config%theta_r)).or. &
        .not.all(ieee_is_finite(config%sorptivity_max)).or..not.all(ieee_is_finite(config%sorptivity_alpha)).or. &
        .not.all(ieee_is_finite(config%height_cm)).or..not.all(ieee_is_finite(config%diameter_cm)).or. &
        .not.all(ieee_is_finite(config%nominal_wall_fraction)))return
      if(any(config%theta_r<0).or.any(config%theta_s>1).or.any(config%theta_s<=config%theta_r))return
      if(any(config%sorptivity_max<0).or.any(config%sorptivity_alpha<=0).or.any(config%sorptivity_alpha>1))return
      if(any(config%diameter_cm<=0).or.any(config%height_cm/=candidate%material_history%contact_height_cm))return
      if(any(candidate%material_history%matrix_reference_volume_cm>config%height_cm))return
      if(any(config%nominal_wall_fraction<0).or.any(config%nominal_wall_fraction>1+4*epsilon(1d0)))return
      do i=1,n
        if(sum(config%nominal_wall_fraction(:,i))>1+4*epsilon(1d0))return
        if(expected_theta(i)<config%theta_r(i).or.expected_theta(i)>config%theta_s(i))return
      enddo
      configuration_matches=.true.
    end function
  end procedure
end submodule
