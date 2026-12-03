module mod_macropore_material_candidate
  use,intrinsic::iso_fortran_env,only:int64,real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_continuation_state,only:macropore_continuation_state_t,macropore_material_frame_t
  use mod_ppa_wu05a5_multi_domain_process,only:macropore_geometry_result_t
  use mod_macropore_standard_storage,only:macropore_standard_storage_view_t,derive_actual_macropore_contact_view
  use mod_macropore_history_reference,only:macropore_history_reference_config_t, &
    macropore_history_reference_result_t,evaluate_history_reference
  use mod_macropore_current_reference_receipt,only:current_reference_receipt_t,current_reference_receipt_report_t, &
    current_reference_indices_t,build_current_reference_receipt
  use mod_macropore_past_begin_cache,only:past_begin_cache_t
  implicit none
  private
  type,public::material_node_frame_index_t
    integer,allocatable::accepted(:),candidate(:)
  end type
  type,public::material_candidate_report_t
    logical::valid=.false.
    integer::status=0,work_used=0,frame_scans=0,reference_work=0
    real(real64)::maximum_reference_error=0,macro_stock_change_cm=0,reference_matrix_stock_change_cm=0
  end type
  public::build_macropore_active_continuation_candidate
  public::build_macropore_inactive_continuation_candidate
contains
  subroutine build_macropore_inactive_continuation_candidate(accepted,accepted_theta,candidate_theta,geometry, &
      candidate_water_cp,z,dz,end_day,config,candidate,view,head_bottom_cm,report,work_limit)
    type(macropore_continuation_state_t),intent(in)::accepted
    real(real64),intent(in)::accepted_theta(:),candidate_theta(:),candidate_water_cp(:,:),z(:),dz(:),end_day
    type(macropore_geometry_result_t),intent(in)::geometry
    type(macropore_history_reference_config_t),intent(in)::config
    type(macropore_continuation_state_t),intent(out)::candidate
    type(macropore_standard_storage_view_t),intent(out)::view
    real(real64),allocatable,intent(out)::head_bottom_cm(:,:)
    type(material_candidate_report_t),intent(out)::report
    integer,intent(in),optional::work_limit
    type(macropore_continuation_state_t)::local
    type(macropore_standard_storage_view_t)::old_view,new_view
    type(macropore_material_frame_t),allocatable::frames(:)
    real(real64),allocatable::old_heads(:,:),new_heads(:,:)
    integer,allocatable::last(:)
    integer::limit,n,nf,node,i,remaining,view_work
    logical::ok
    report=material_candidate_report_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000)return
    if(.not.accepted%ready().or..not.geometry%valid)return
    if(.not.allocated(accepted%material_history))return
    n=accepted%num_nodes
    if(accepted%num_domains/=1.or.geometry%num_domains/=1.or.geometry%num_nodes/=n.or.geometry%top_node/=1)return
    if(size(accepted_theta)/=n.or.size(candidate_theta)/=n.or.size(z)/=n.or.size(dz)/=n)return
    if(any(shape(candidate_water_cp)/=[1,n]))return
    if(any(.not.ieee_is_finite(candidate_water_cp)).or.any(.not.ieee_is_finite(z)).or. &
       any(.not.ieee_is_finite(dz)).or..not.ieee_is_finite(end_day))return
    if(.not.allocated(config%theta_s).or..not.allocated(config%height_cm))return
    if(size(config%theta_s)/=n.or.size(config%height_cm)/=n)return
    if(any(accepted_theta/=config%theta_s).or.any(candidate_theta/=config%theta_s).or. &
       any(dz/=config%height_cm).or.any(dz<=0))return
    if(.not.allocated(geometry%volume_domain_cp).or..not.allocated(geometry%dynamic_volume_cp).or. &
       .not.allocated(geometry%bottom_domain))return
    if(any(shape(geometry%volume_domain_cp)/=[1,n]).or.size(geometry%dynamic_volume_cp)/=n.or. &
       size(geometry%bottom_domain)/=1)return
    if(any(geometry%volume_domain_cp/=accepted%volume_domain_cp).or. &
       any(geometry%dynamic_volume_cp/=accepted%dynamic_volume_cp).or. &
       any(geometry%bottom_domain/=accepted%icp_bottom_domain))return
    associate(h=>accepted%material_history)
      if(h%schema/=2.or.any(h%activation_epoch/=0))return
      if(config%physics_identity/=h%physics_identity.or.config%source_rule_identity/=h%source_rule_identity)return
      if(end_day<=h%accepted_day.or.h%revision==huge(h%revision))return
      nf=size(h%frames)
      if(nf+n>20000)return
      allocate(last(n));last=0
      do i=1,nf
        if(.not.tick())return
        report%frame_scans=report%frame_scans+1;node=h%frames(i)%node
        if(last(node)==0)then
          last(node)=i
        else if(h%frames(i)%end_day>h%frames(last(node))%end_day)then
          last(node)=i
        endif
      enddo
      do node=1,n
        if(.not.tick())return
        if(last(node)==0)return
        associate(f=>h%frames(last(node)))
          if(f%end_day/=h%accepted_day.or.f%theta_end/=config%theta_s(node))return
          if(any(f%capacity_end_cm/=accepted%volume_domain_cp(:,node)))return
        end associate
      enddo
      remaining=limit-report%work_used
      if(remaining==0)then
        report%work_used=limit+1;report%status=2;return
      endif
      call derive_actual_macropore_contact_view(accepted,1,z,dz,old_view,old_heads,ok,view_work,remaining)
      report%work_used=report%work_used+view_work
      if(.not.ok)then
        if(view_work>remaining)report%status=2
        return
      endif
      local=accepted;local%water_domain_cp=candidate_water_cp
      remaining=limit-report%work_used
      if(remaining==0)then
        report%work_used=limit+1;report%status=2;return
      endif
      call derive_actual_macropore_contact_view(local,1,z,dz,new_view,new_heads,ok,view_work,remaining)
      report%work_used=report%work_used+view_work
      if(.not.ok)then
        if(view_work>remaining)report%status=2
        return
      endif
      allocate(frames(nf+n));frames(:nf)=h%frames
      do node=1,n
        if(.not.tick())return
        if(any(h%frames(last(node))%wet_upper_end_cm/=old_view%wet_fraction(:,node)*dz(node)))return
        if(any(new_view%wet_fraction(:,node)<old_view%wet_fraction(:,node)))return
        associate(f=>frames(nf+node))
          f%node=node;f%frame_id=nf+node;f%activation_epoch=0
          f%begin_day=h%accepted_day;f%end_day=end_day
          f%theta_begin=config%theta_s(node);f%theta_end=config%theta_s(node)
          f%capacity_begin_cm=accepted%volume_domain_cp(:,node);f%capacity_end_cm=f%capacity_begin_cm
          f%wet_lower_begin_cm=[0d0];f%wet_lower_end_cm=[0d0]
          f%wet_upper_begin_cm=old_view%wet_fraction(:,node)*dz(node)
          f%wet_upper_end_cm=new_view%wet_fraction(:,node)*dz(node)
        end associate
      enddo
      call move_alloc(frames,local%material_history%frames)
      local%material_history%accepted_day=end_day;local%material_history%revision=h%revision+1
      ! No absorption reference/age query in this phase. Closed episodes,
      ! source identities and physical material records remain bit exact.
      if(.not.local%ready())return
      report%macro_stock_change_cm=sum(candidate_water_cp)-sum(accepted%water_domain_cp)
    end associate
    candidate=local;view=new_view;call move_alloc(new_heads,head_bottom_cm)
    report%valid=.true.;report%status=1
  contains
    logical function tick() result(ok)
      report%work_used=report%work_used+1;ok=report%work_used<=limit
      if(.not.ok)report%status=2
    end function
  end subroutine

  subroutine build_macropore_active_continuation_candidate(accepted,accepted_theta,candidate_theta,geometry, &
      candidate_water_cp,z,dz,end_day,config,candidate,view,head_bottom_cm,report,work_limit,node_indices,boundary_trial, &
      allow_inactive_saturated,current_receipt,paid_prefix,prefixes)
    type(macropore_continuation_state_t),intent(in)::accepted
    real(real64),intent(in)::accepted_theta(:),candidate_theta(:),candidate_water_cp(:,:),z(:),dz(:),end_day
    type(macropore_geometry_result_t),intent(in)::geometry
    type(macropore_history_reference_config_t),intent(in)::config
    type(macropore_continuation_state_t),intent(out)::candidate
    type(macropore_standard_storage_view_t),intent(out)::view
    real(real64),allocatable,intent(out)::head_bottom_cm(:,:)
    type(material_candidate_report_t),intent(out)::report
    integer,intent(in),optional::work_limit
    type(material_node_frame_index_t),allocatable,intent(out),optional::node_indices(:)
    logical,intent(in),optional::boundary_trial
    logical,intent(in),optional::allow_inactive_saturated
    type(current_reference_receipt_t),intent(out),optional::current_receipt
    integer,intent(in),optional::paid_prefix
    type(past_begin_cache_t),intent(in),optional::prefixes(:)
    type(current_reference_receipt_report_t)::receipt_report
    type(current_reference_indices_t),allocatable::receipt_indices(:)
    logical::receipt_built
    type(macropore_continuation_state_t)::local
    type(macropore_standard_storage_view_t)::old_view,new_view
    type(material_node_frame_index_t),allocatable::index(:)
    type(macropore_material_frame_t),allocatable::frames(:)
    type(macropore_history_reference_result_t)::reference
    real(real64),allocatable::old_heads(:,:),new_heads(:,:)
    integer,allocatable::count(:),position(:),physical_last(:)
    integer::limit,n,nd,nf,i,node,last,remaining,view_work
    logical::ok,permit_boundary,permit_inactive
    if(present(current_receipt))current_receipt=current_reference_receipt_t()
    receipt_built=.false.
    report=material_candidate_report_t();limit=20000
    permit_boundary=.false.
    if(present(boundary_trial))permit_boundary=boundary_trial
    permit_inactive=.false.
    if(present(allow_inactive_saturated))permit_inactive=allow_inactive_saturated
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000)return
    if(.not.accepted%ready().or..not.geometry%valid)return
    if(.not.allocated(accepted%material_history))return
    n=accepted%num_nodes;nd=accepted%num_domains
    if(size(accepted_theta)/=n.or.size(candidate_theta)/=n.or.size(z)/=n.or.size(dz)/=n)return
    if(any(shape(candidate_water_cp)/=[nd,n]).or.geometry%num_nodes/=n.or.geometry%num_domains/=nd)return
    if(.not.all(ieee_is_finite(accepted_theta)).or..not.all(ieee_is_finite(candidate_theta)).or. &
       .not.all(ieee_is_finite(candidate_water_cp)).or..not.ieee_is_finite(end_day))return
    if(.not.allocated(config%theta_s).or..not.allocated(config%theta_r).or..not.allocated(config%height_cm))return
    if(size(config%theta_s)/=n.or.size(config%theta_r)/=n.or.size(config%height_cm)/=n)return
    if(.not.all(ieee_is_finite(config%theta_s)).or..not.all(ieee_is_finite(config%theta_r)).or. &
       .not.all(ieee_is_finite(config%height_cm)).or..not.all(ieee_is_finite(dz)))return
    if(any(config%height_cm/=dz))return
    if(.not.allocated(geometry%volume_domain_cp).or..not.allocated(geometry%dynamic_volume_cp).or. &
       .not.allocated(geometry%total_volume_cp).or..not.allocated(geometry%bottom_domain))return
    if(any(shape(geometry%volume_domain_cp)/=[nd,n]).or.size(geometry%dynamic_volume_cp)/=n.or. &
       size(geometry%total_volume_cp)/=n.or.size(geometry%bottom_domain)/=nd)return
    if(.not.all(ieee_is_finite(geometry%volume_domain_cp)).or..not.all(ieee_is_finite(geometry%dynamic_volume_cp)).or. &
       .not.all(ieee_is_finite(geometry%total_volume_cp)))return
    if(any(geometry%volume_domain_cp<0).or.any(geometry%dynamic_volume_cp<0).or. &
       any(abs(sum(geometry%volume_domain_cp,dim=1)-geometry%total_volume_cp)>2d-14))return
    if(any(sum(geometry%volume_domain_cp,dim=1)>=config%height_cm))return
    associate(h=>accepted%material_history)
      if(any(h%activation_epoch==0))then
        if(.not.permit_inactive.or.h%schema/=2.or.all(h%activation_epoch==0))then
          report%status=3;return
        endif
      endif
      if(end_day<=h%accepted_day.or.h%revision==huge(h%revision))return
      if(config%physics_identity/=h%physics_identity.or.config%source_rule_identity/=h%source_rule_identity)return
      if(any(accepted_theta<config%theta_r).or.any(accepted_theta>config%theta_s).or. &
         any(candidate_theta<config%theta_r).or.any(candidate_theta>config%theta_s))then
        report%status=3;return
      endif
      nf=size(h%frames)
      if(nf+n>20000)then
        report%status=3;return
      endif
      allocate(index(n),count(n),position(n),physical_last(n));count=0;physical_last=0
      ! Two linear passes build all node indices, instead of a separate global
      ! scan per node. Evaluation validates chronological completeness.
      do i=1,nf
        if(.not.tick())return
        report%frame_scans=report%frame_scans+1
        node=h%frames(i)%node
        physical_last(node)=i
        if(h%activation_epoch(node)==0)cycle
        if(h%frames(i)%activation_epoch==h%activation_epoch(node))count(node)=count(node)+1
      enddo
      do node=1,n
        if(h%activation_epoch(node)==0)then
          if(accepted_theta(node)/=config%theta_s(node).or.candidate_theta(node)/=config%theta_s(node).or. &
             physical_last(node)==0)return
          allocate(index(node)%accepted(0),index(node)%candidate(0));cycle
        else if(count(node)==0)then
          if(h%schema/=2.or.h%activation_begin_day(node)/=h%accepted_day.or.h%common_reference(node)/=0.or. &
             accepted_theta(node)/=config%theta_s(node).or.physical_last(node)==0)return
          if(candidate_theta(node)==config%theta_s(node).and..not.permit_boundary)return
        else
          if(accepted_theta(node)>=config%theta_s(node).or.candidate_theta(node)>=config%theta_s(node))return
        endif
        allocate(index(node)%accepted(count(node)),index(node)%candidate(count(node)+1))
      enddo
      position=0
      do i=1,nf
        if(.not.tick())return
        report%frame_scans=report%frame_scans+1
        node=h%frames(i)%node
        if(h%activation_epoch(node)==0)cycle
        if(h%frames(i)%activation_epoch/=h%activation_epoch(node))cycle
        position(node)=position(node)+1;index(node)%accepted(position(node))=i
      enddo
      do node=1,n
        last=physical_last(node)
        if(count(node)>0)last=index(node)%accepted(count(node))
        if(h%frames(last)%end_day/=h%accepted_day.or.h%frames(last)%theta_end/=accepted_theta(node))return
        if(any(h%frames(last)%capacity_end_cm/=accepted%volume_domain_cp(:,node)))return
        if(h%activation_epoch(node)>0)then
          index(node)%candidate(:count(node))=index(node)%accepted
          index(node)%candidate(count(node)+1)=nf+node
        endif
      enddo
      remaining=limit-report%work_used
      if(remaining==0)then
        report%work_used=report%work_used+1;report%status=2;return
      endif
      call derive_actual_macropore_contact_view(accepted,geometry%top_node,z,dz,old_view,old_heads,ok,view_work,remaining)
      report%work_used=report%work_used+view_work
      if(.not.ok)then
        if(view_work>remaining)report%status=2
        return
      endif
      local=accepted;local%volume_domain_cp=geometry%volume_domain_cp;local%water_domain_cp=candidate_water_cp
      local%dynamic_volume_cp=geometry%dynamic_volume_cp;local%icp_bottom_domain=geometry%bottom_domain
      remaining=limit-report%work_used
      if(remaining==0)then
        report%work_used=report%work_used+1;report%status=2;return
      endif
      call derive_actual_macropore_contact_view(local,geometry%top_node,z,dz,new_view,new_heads,ok,view_work,remaining)
      report%work_used=report%work_used+view_work
      if(.not.ok)then
        if(view_work>remaining)report%status=2
        return
      endif
      allocate(frames(nf+n));frames(:nf)=h%frames
      do node=1,n
        if(.not.tick())return
        last=physical_last(node)
        if(count(node)>0)last=index(node)%accepted(count(node))
        if(any(h%frames(last)%wet_upper_end_cm/=old_view%wet_fraction(:,node)*dz(node)))return
        if(any(new_view%wet_fraction(:,node)<old_view%wet_fraction(:,node)))then
          report%status=3;return
        endif
        associate(f=>frames(nf+node))
          f%node=node;f%frame_id=nf+node;f%activation_epoch=h%activation_epoch(node)
          f%begin_day=h%accepted_day;f%end_day=end_day;f%theta_begin=accepted_theta(node);f%theta_end=candidate_theta(node)
          f%capacity_begin_cm=accepted%volume_domain_cp(:,node);f%capacity_end_cm=geometry%volume_domain_cp(:,node)
          f%wet_lower_begin_cm=0*old_view%wet_fraction(:,node);f%wet_lower_end_cm=f%wet_lower_begin_cm
          f%wet_upper_begin_cm=old_view%wet_fraction(:,node)*dz(node);f%wet_upper_end_cm=new_view%wet_fraction(:,node)*dz(node)
        end associate
      enddo
      call move_alloc(frames,local%material_history%frames)
      local%material_history%accepted_day=end_day;local%material_history%revision=h%revision+1
      if(present(current_receipt).and.present(paid_prefix))then
        allocate(receipt_indices(n))
        do node=1,n
          if(.not.tick())return
          receipt_indices(node)%frames=index(node)%candidate
        enddo
        remaining=limit-report%work_used
        call build_current_reference_receipt(local%material_history,config,receipt_indices, &
          paid_prefix+report%work_used,current_receipt,receipt_report,remaining,prefixes)
        report%work_used=report%work_used+receipt_report%work_used
        report%reference_work=report%reference_work+receipt_report%source_work
        if(receipt_report%status==2)then
          report%status=2;return
        endif
        receipt_built=receipt_report%valid
        if(receipt_built)report%maximum_reference_error=receipt_report%maximum_reference_error
      endif
      if(.not.receipt_built)then
        do node=1,n
          ! Inactive physical frames carry no absorption source or prefix.
          if(h%activation_epoch(node)==0)cycle
          remaining=limit-report%work_used
          if(remaining==0)then
            report%work_used=report%work_used+1;report%status=2;return
          endif
          call evaluate_history_reference(local%material_history,config,node,end_day,2d-15,reference,remaining,index(node)%candidate)
          report%work_used=report%work_used+reference%work_used;report%reference_work=report%reference_work+reference%work_used
          if(.not.reference%valid)then
            report%status=reference%status;return
          endif
          local%material_history%common_reference(node)=reference%reference
          report%maximum_reference_error=max(report%maximum_reference_error,reference%error_allowance)
        enddo
      endif
      if(.not.local%ready())return
      report%macro_stock_change_cm=sum(candidate_water_cp)-sum(accepted%water_domain_cp)
      report%reference_matrix_stock_change_cm=sum(h%matrix_reference_volume_cm*(candidate_theta-accepted_theta))
    end associate
    candidate=local;view=new_view;call move_alloc(new_heads,head_bottom_cm)
    if(present(node_indices))call move_alloc(index,node_indices)
    report%valid=.true.;report%status=1
  contains
    logical function tick() result(ok)
      report%work_used=report%work_used+1;ok=report%work_used<=limit
      if(.not.ok)report%status=2
    end function
  end subroutine build_macropore_active_continuation_candidate
end module mod_macropore_material_candidate
