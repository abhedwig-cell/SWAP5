! History-only event transform at an already verified common matrix/macro
! boundary. This does not locate a saturation event or solve its water fluxes.
module mod_macropore_absorption_epoch
  use,intrinsic::iso_fortran_env,only:int64,real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_continuation_state,only:macropore_continuation_state_t,macropore_material_closed_epoch_t
  use mod_macropore_history_reference,only:macropore_history_reference_config_t, &
    macropore_history_reference_result_t,evaluate_history_reference
  implicit none
  private
  type,public::absorption_epoch_report_t
    logical::valid=.false.
    integer::status=3,work_used=0,reference_work=0,closed_nodes=0,opened_nodes=0
  end type
  public::close_macropore_absorption_epochs
  public::open_macropore_absorption_epochs
contains
  subroutine open_macropore_absorption_epochs(accepted,config,matrix_head,matrix_theta,selected,candidate,report,work_limit)
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_history_reference_config_t),intent(in)::config
    real(real64),intent(in)::matrix_head(:),matrix_theta(:)
    logical,intent(in)::selected(:)
    type(macropore_continuation_state_t),intent(out)::candidate
    type(absorption_epoch_report_t),intent(out)::report
    integer,intent(in),optional::work_limit
    type(macropore_continuation_state_t)::local
    integer(int64),allocatable::last_epoch(:)
    integer,allocatable::last(:)
    integer::n,i,node,limit
    report=absorption_epoch_report_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or..not.accepted%ready())return
    if(.not.allocated(accepted%material_history).or..not.allocated(config%theta_s))return
    n=accepted%num_nodes
    if(size(matrix_head)/=n.or.size(matrix_theta)/=n.or.size(selected)/=n.or.size(config%theta_s)/=n)return
    if(any(.not.ieee_is_finite(matrix_head)).or.any(.not.ieee_is_finite(matrix_theta)).or..not.any(selected))return
    associate(h=>accepted%material_history)
      if(h%schema/=2.or.h%revision==huge(h%revision).or.size(h%patches)>0)return
      if(config%physics_identity/=h%physics_identity.or.config%source_rule_identity/=h%source_rule_identity)return
      allocate(last(n),last_epoch(n));last=0;last_epoch=0
      do i=1,size(h%frames)
        if(.not.tick())return
        node=h%frames(i)%node;last(node)=i;last_epoch(node)=max(last_epoch(node),h%frames(i)%activation_epoch)
      enddo
      do i=1,size(h%closed_epochs)
        if(.not.tick())return
        node=h%closed_epochs(i)%node;last_epoch(node)=max(last_epoch(node),h%closed_epochs(i)%epoch_id)
      enddo
      local=accepted
      do node=1,n
        if(.not.selected(node))cycle
        if(.not.tick())return
        if(h%activation_epoch(node)/=0.or.matrix_head(node)/=0.or.matrix_theta(node)/=config%theta_s(node))return
        if(last(node)==0.or.last_epoch(node)==huge(last_epoch(node)))return
        if(h%frames(last(node))%end_day/=h%accepted_day.or.h%frames(last(node))%theta_end/=matrix_theta(node))return
        local%material_history%activation_epoch(node)=last_epoch(node)+1
        local%material_history%activation_begin_day(node)=h%accepted_day
        local%material_history%common_reference(node)=0
      enddo
      local%material_history%revision=h%revision+1
      if(.not.local%ready())return
    end associate
    candidate=local;report%valid=.true.;report%status=1;report%opened_nodes=count(selected)
  contains
    logical function tick() result(ok)
      report%work_used=report%work_used+1;ok=report%work_used<=limit
      if(.not.ok)report%status=2
    end function
  end subroutine

  subroutine close_macropore_absorption_epochs(accepted,config,matrix_head,matrix_theta,selected,candidate,report,work_limit)
    type(macropore_continuation_state_t),intent(in)::accepted
    type(macropore_history_reference_config_t),intent(in)::config
    real(real64),intent(in)::matrix_head(:),matrix_theta(:)
    logical,intent(in)::selected(:)
    type(macropore_continuation_state_t),intent(out)::candidate
    type(absorption_epoch_report_t),intent(out)::report
    integer,intent(in),optional::work_limit
    type(macropore_continuation_state_t)::local
    type(macropore_material_closed_epoch_t),allocatable::closed(:)
    type(macropore_history_reference_result_t)::reference
    integer,allocatable::last(:)
    integer::n,nc,i,node,j,k,limit,remaining
    report=absorption_epoch_report_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or..not.accepted%ready())return
    if(.not.allocated(accepted%material_history))return
    n=accepted%num_nodes
    if(size(matrix_head)/=n.or.size(matrix_theta)/=n.or.size(selected)/=n)return
    if(.not.all(ieee_is_finite(matrix_head)).or..not.all(ieee_is_finite(matrix_theta)))return
    if(.not.any(selected).or..not.allocated(config%theta_s))return
    if(size(config%theta_s)/=n)return
    associate(h=>accepted%material_history)
      if(config%physics_identity/=h%physics_identity.or.config%source_rule_identity/=h%source_rule_identity)return
      if(h%revision==huge(h%revision))return
      nc=size(h%closed_epochs)
      if(nc+count(selected)>20000)return
      allocate(last(n));last=0
      do i=1,size(h%frames)
        if(.not.tick())return
        node=h%frames(i)%node
        if(h%frames(i)%activation_epoch==h%activation_epoch(node).and.h%activation_epoch(node)>0)last(node)=i
      enddo
      do node=1,n
        if(.not.selected(node))cycle
        if(.not.tick())return
        if(h%activation_epoch(node)<=0.or.matrix_head(node)<0.or.matrix_theta(node)/=config%theta_s(node))return
        if(last(node)==0)return
        if(h%frames(last(node))%theta_end/=matrix_theta(node).or.h%frames(last(node))%end_day/=h%accepted_day)return
        remaining=limit-report%work_used
        if(remaining<=0)then
          report%status=2;return
        endif
        call evaluate_history_reference(h,config,node,h%accepted_day,2d-15,reference,remaining)
        report%work_used=report%work_used+reference%work_used;report%reference_work=report%reference_work+reference%work_used
        if(.not.reference%valid)then
          report%status=reference%status;return
        endif
        if(abs(reference%reference-h%common_reference(node))>reference%error_allowance)return
      enddo
      allocate(closed(nc+count(selected)));j=1;k=0
      do node=1,n
        do while(j<=nc)
          if(h%closed_epochs(j)%node/=node)exit
          if(.not.tick())return
          k=k+1;closed(k)=h%closed_epochs(j)
          if(h%schema==1)closed(k)%source_rule_identity=h%source_rule_identity
          j=j+1
        enddo
        if(selected(node))then
          if(.not.tick())return
          k=k+1;closed(k)%node=node;closed(k)%epoch_id=h%activation_epoch(node)
          closed(k)%source_rule_identity=h%source_rule_identity
          closed(k)%begin_day=h%activation_begin_day(node);closed(k)%end_day=h%accepted_day
          ! Freeze the accepted bits, after the independent fresh clock gate.
          closed(k)%reference=h%common_reference(node)
        endif
      enddo
      local=accepted;local%material_history%schema=2
      call move_alloc(closed,local%material_history%closed_epochs)
      do i=1,size(h%patches)
        if(.not.tick())return
        node=h%patches(i)%node
        if(.not.selected(node).or.h%patches(i)%disposition/=0)cycle
        local%material_history%patches(i)%disposition=2
        local%material_history%patches(i)%closed_day=h%accepted_day
        local%material_history%patches(i)%closed_reference=h%common_reference(node)
      enddo
      do node=1,n
        if(.not.selected(node))cycle
        local%material_history%activation_epoch(node)=0
        local%material_history%activation_begin_day(node)=0
        local%material_history%common_reference(node)=0
      enddo
      local%material_history%revision=h%revision+1
      if(.not.local%ready())return
    end associate
    candidate=local;report%valid=.true.;report%status=1;report%closed_nodes=count(selected)
  contains
    logical function tick() result(ok)
      report%work_used=report%work_used+1;ok=report%work_used<=limit
      if(.not.ok)report%status=2
    end function
  end subroutine
end module
