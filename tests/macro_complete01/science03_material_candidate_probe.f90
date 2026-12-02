program material_candidate_probe
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_continuation_state
  use mod_ppa_wu05a5_multi_domain_process,only:macropore_geometry_result_t
  use mod_macropore_standard_storage
  use mod_macropore_material_candidate
  use mod_macropore_history_reference
  use mod_macropore_history_prefix_cache
  use mod_macropore_material_age_cache
  use mod_macropore_growing_history_exchange
  implicit none
  type(macropore_continuation_state_t)::old,target,made,retry,before,bad
  type(macropore_geometry_result_t)::geometry
  type(macropore_history_reference_config_t)::config
  type(macropore_standard_storage_view_t)::view,other
  type(material_node_frame_index_t),allocatable::indices(:),again(:)
  type(material_candidate_report_t)::report,rejected
  type(macropore_history_reference_result_t)::plain,indexed
  type(material_age_cache_t)::prefix
  type(material_age_cache_build_t)::cache_report
  type(macropore_growing_exchange_result_t)::flux
  real(real64),allocatable::theta0(:),theta1(:),z(:),dz(:),heads(:,:),failed_heads(:,:),badwater(:,:),xn(:),wn(:)
  real(real64)::flow(12),end_day,matrix_residual,macro_residual,balance
  integer::i,node,work,cap,total_work,controls,saved_work
  logical::ok
  character(2048)::mode,path,folder,file
  call get_command_argument(1,mode);call get_command_argument(2,path);call get_command_argument(3,folder)
  if(trim(mode)=='retained')then
    call retained_context(path)
  else if(trim(mode)=='geometry')then
    call geometry_context(path)
  else
    error stop 'declared mode'
  endif
  before=old
  call build_macropore_active_continuation_candidate(old,theta0,theta1,geometry,target%water_domain_cp,z,dz,end_day, &
    config,made,view,heads,report,node_indices=indices)
  if(.not.report%valid)then
    write(*,*)'BUILD_REFUSED',report%status,report%work_used
    error stop 'same-state candidate construction'
  endif
  if(.not.old%same_values(before))error stop 'accepted state changed'
  if(any(view%normalized_water_cm/=target%water_domain_cp).or.any(made%water_domain_cp/=target%water_domain_cp)) &
    error stop 'candidate water silently repartitioned'
  do node=1,old%num_nodes
    i=size(made%material_history%frames)-old%num_nodes+node
    associate(f=>made%material_history%frames(i))
      if(f%theta_begin/=theta0(node).or.f%theta_end/=theta1(node).or.f%end_day/=end_day)error stop 'matrix path detached'
      if(any(f%capacity_end_cm/=target%volume_domain_cp(:,node)))error stop 'geometry detached'
      if(any(f%wet_upper_end_cm/=view%wet_fraction(:,node)*dz(node)))error stop 'contact detached'
    end associate
    call evaluate_history_reference(made%material_history,config,node,end_day,2d-15,plain)
    call evaluate_history_reference(made%material_history,config,node,end_day,2d-15,indexed, &
      frame_indices=indices(node)%candidate)
    if(.not.plain%valid.or..not.indexed%valid.or.plain%reference/=indexed%reference)error stop 'indexed reference mismatch'
    if(indexed%reference/=made%material_history%common_reference(node))error stop 'stale reference published'
    if(old%num_nodes>1.and.indexed%work_used>=plain%work_used)error stop 'node index did not eliminate global scans'
    call evaluate_history_reference(made%material_history,config,node,end_day,2d-15,plain, &
      frame_indices=indices(node)%accepted)
    if(plain%valid.or.plain%reference/=0)error stop 'incomplete index admitted'
    write(file,'(A,I0,A)')trim(folder)//'/node',node,'.txt'
    call write_node(file,node)
  enddo
  if(trim(mode)=='retained')then
    if(.not.made%same_values(target))error stop 'retained native recipe/candidate changed'
    call build_history_prefix_age_cache(old,config,1,end_day,.5d0,2d-15,prefix,cache_report, &
      20000-report%work_used,indices(1)%accepted)
    if(.not.cache_report%valid)error stop 'shared candidate prefix'
    total_work=report%work_used+cache_report%work_used
    call evaluate_growing_history_exchange(made,config,1,1,flow(1),heads(1,1),flow(3),flow(4),flow(5),xn,wn,flux, &
      20000-total_work,prefix,indices(1)%candidate)
    if(.not.flux%valid)error stop 'same candidate native flux'
    total_work=total_work+flux%work_used
    matrix_residual=flow(7)-flow(8)-flow(10)-flow(12)*flux%rate_cm_per_day
    macro_residual=flow(6)-flow(9)-flow(11)+flow(12)*flux%rate_cm_per_day
    if(max(abs(matrix_residual),abs(macro_residual))+flow(12)*flux%rate_cache_error_cm_per_day>2d-15) &
      error stop 'complete candidate uncertainty inventory gate'
    write(*,'(A,3I8,5ES27.17)')'RETAINED_CANDIDATE_PASS ',report%work_used,cache_report%work_used,total_work, &
      flux%rate_cm_per_day,flux%rate_cache_error_cm_per_day,matrix_residual,macro_residual,report%maximum_reference_error
  else
    target%material_history=made%material_history
    if(.not.made%same_values(target))error stop 'original geometry/stock bytes changed'
    balance=report%reference_matrix_stock_change_cm+report%macro_stock_change_cm
    if(abs(balance)>2d-14)error stop 'prescribed geometry transfer inventory'
    if(any(heads(:,1)/=(target%water_domain_cp(:,1)/target%volume_domain_cp(:,1))*dz(1))) &
      error stop 'actual front pressure detached from stock'
    if(any(heads(:,2)/=heads(:,1)+dz(2)))error stop 'relative submerged pore pressure'
    bad=old;bad%water_domain_cp(1,1)=1d-20;bad%water_domain_cp(1,2)=0
    call derive_actual_macropore_contact_view(bad,1,z,dz,other,failed_heads,ok,work)
    if(ok.or.allocated(failed_heads))error stop 'disconnected tiny pocket admitted'
    bad=old;bad%water_domain_cp(1,1)=1d-20
    call derive_actual_macropore_contact_view(bad,1,z,dz,other,failed_heads,ok,work)
    if(.not.ok.or.other%normalized_water_cm(1,1)/=1d-20.or.failed_heads(1,1)<=0)error stop 'positive tiny front lost'
    call evaluate_history_reference(made%material_history,config,1,end_day,2d-15,plain,frame_indices=indices(2)%candidate)
    if(plain%valid)error stop 'foreign-node frame index admitted'
    write(*,'(A,I8,4ES27.17)')'GEOMETRY_CANDIDATE_PASS ',report%work_used, &
      made%material_history%common_reference,balance,report%maximum_reference_error
  endif
  cap=report%work_used-1;saved_work=report%work_used
  call build_macropore_active_continuation_candidate(old,theta0,theta1,geometry,target%water_domain_cp,z,dz,end_day, &
    config,retry,other,failed_heads,rejected,cap,again)
  if(rejected%valid.or.rejected%status/=2.or.rejected%work_used/=cap+1.or.retry%ready().or. &
    allocated(failed_heads).or.allocated(again))error stop 'late candidate construction refusal'
  call build_macropore_active_continuation_candidate(old,theta0,theta1,geometry,target%water_domain_cp,z,dz,end_day, &
    config,retry,other,failed_heads,rejected,node_indices=again)
  if(.not.rejected%valid.or..not.retry%same_values(made).or.rejected%work_used/=saved_work)error stop 'direct candidate retry'
  if(.not.old%same_values(before))error stop 'rollback state changed'
  controls=2
  call build_macropore_active_continuation_candidate(old,theta0+1d-6,theta1,geometry,target%water_domain_cp,z,dz,end_day, &
    config,retry,other,failed_heads,rejected)
  if(rejected%valid.or.retry%ready())error stop 'foreign accepted matrix path'
  controls=controls+1
  call build_macropore_active_continuation_candidate(old,theta0,config%theta_s,geometry,target%water_domain_cp,z,dz,end_day, &
    config,retry,other,failed_heads,rejected)
  if(rejected%valid.or.rejected%status/=3)error stop 'saturation silently reused active epoch'
  controls=controls+1
  badwater=target%water_domain_cp;badwater(1,1)=geometry%volume_domain_cp(1,1)+1d-6
  call build_macropore_active_continuation_candidate(old,theta0,theta1,geometry,badwater,z,dz,end_day, &
    config,retry,other,failed_heads,rejected)
  if(rejected%valid.or.retry%ready())error stop 'overcapacity stock admitted'
  controls=controls+1
  badwater=old%water_domain_cp*.9d0
  call build_macropore_active_continuation_candidate(old,theta0,theta1,geometry,badwater,z,dz,end_day, &
    config,retry,other,failed_heads,rejected)
  if(rejected%valid.or.retry%ready())error stop 'receding contact silently treated as growth'
  controls=controls+1
  write(*,'(A,I8)')'CANDIDATE_CONTROLS ',controls
contains
  subroutine make_geometry()
    geometry%valid=.true.;geometry%num_domains=target%num_domains;geometry%num_nodes=target%num_nodes;geometry%top_node=1
    geometry%bottom_domain=target%icp_bottom_domain;geometry%volume_domain_cp=target%volume_domain_cp
    geometry%total_volume_cp=sum(target%volume_domain_cp,dim=1);geometry%dynamic_volume_cp=target%dynamic_volume_cp
  end subroutine
  subroutine retained_context(filename)
    character(*),intent(in)::filename
    integer::nd,nf,nq,nt,nflux,i
    real(real64)::header(11),discard,old_reference,expected_T
    type(macropore_material_frame_t),allocatable::kept(:)
    open(10,file=filename,status='old',action='read');read(10,*)nd,nf,nq,nt;read(10,*)header
    call target%initialize(nd,1,ok);allocate(target%material_history)
    associate(h=>target%material_history)
      h%num_domains=nd;h%num_nodes=1;h%physics_identity=1001;h%source_rule_identity=1002+nq
      h%lineage_id=1003;h%revision=nf;h%accepted_day=header(1)
      h%activation_epoch=[1_int64];h%activation_begin_day=[header(2)];h%common_reference=[header(3)]
      h%matrix_reference_volume_cm=[header(6)]
      config%physics_identity=1001;config%source_rule_identity=1002+nq
      config%height_cm=[header(4)];config%diameter_cm=[header(5)];config%theta_s=[header(7)];config%theta_r=[header(8)]
      config%sorptivity_max=[header(9)];config%sorptivity_alpha=[header(10)]
      allocate(config%nominal_wall_fraction(nd,1),config%source_nodes(nq),config%source_weights(nq))
      read(10,*)config%nominal_wall_fraction
      do i=1,nq
        read(10,*)config%source_nodes(i),config%source_weights(i)
      enddo
      allocate(h%frames(nf),h%patches(0),h%closed_epochs(0))
      do i=1,nf
        associate(f=>h%frames(i))
          f%node=1;f%frame_id=i;f%activation_epoch=1
          allocate(f%capacity_begin_cm(nd),f%capacity_end_cm(nd),f%wet_lower_begin_cm(nd),f%wet_lower_end_cm(nd), &
            f%wet_upper_begin_cm(nd),f%wet_upper_end_cm(nd))
          f%wet_lower_begin_cm=0;f%wet_lower_end_cm=0
          read(10,*)f%begin_day,f%end_day,f%theta_begin,f%theta_end
          read(10,*)f%capacity_begin_cm,f%capacity_end_cm,f%wet_upper_begin_cm,f%wet_upper_end_cm
        end associate
      enddo
      do i=1,nt
        read(10,*)discard
      enddo
      read(10,*)flow;read(10,*)nflux;allocate(xn(nflux),wn(nflux))
      do i=1,nflux
        read(10,*)xn(i),wn(i)
      enddo
      read(10,*)old_reference;read(10,*)expected_T
      target%volume_domain_cp(:,1)=h%frames(nf)%capacity_end_cm;target%water_domain_cp(1,1)=flow(6);target%icp_bottom_domain=1
      h%common_reference=[expected_T];end_day=h%accepted_day
      theta0=[h%frames(nf)%theta_begin];theta1=[h%frames(nf)%theta_end];z=[-.5d0];dz=[1d0]
      old=target;old%water_domain_cp(1,1)=flow(9)
      allocate(kept(nf-1));kept=h%frames(:nf-1);call move_alloc(kept,old%material_history%frames)
      old%material_history%accepted_day=h%frames(nf)%begin_day;old%material_history%revision=h%revision-1
      old%material_history%common_reference=[old_reference]
    end associate
    close(10);call make_geometry()
  end subroutine
  subroutine read_geometry_state(filename,s)
    character(*),intent(in)::filename
    type(macropore_continuation_state_t),intent(out)::s
    character(8)::tag
    integer::nd,n
    open(11,file=filename,status='old',access='stream',form='unformatted',action='read')
    read(11)tag,nd,n
    if(tag/='S3WG0001'.or.nd/=2.or.n/=2)error stop 'geometry source identity'
    call s%initialize(nd,n,ok)
    read(11)s%icp_bottom_domain,s%sorptivity,s%theta_sorption_ref,s%absorption_time, &
      s%volume_domain_cp,s%water_domain_cp,s%dynamic_volume_cp
    close(11)
  end subroutine
  subroutine geometry_context(filename)
    character(*),intent(in)::filename
    character(2048)::source
    integer::nq,i,node
    real(real64),allocatable::wet(:,:)
    open(10,file=filename,status='old',action='read')
    read(10,'(A)')source;call read_geometry_state(trim(source),old)
    read(10,'(A)')source;call read_geometry_state(trim(source),target)
    read(10,*)nq;allocate(config%source_nodes(nq),config%source_weights(nq))
    do i=1,nq
      read(10,*)config%source_nodes(i),config%source_weights(i)
    enddo
    close(10)
    config%physics_identity=1001;config%source_rule_identity=1002+nq
    config%height_cm=[1d0,1d0];config%diameter_cm=[10d0,10d0]
    config%theta_s=[.405d0,.405d0];config%theta_r=[.055d0,.055d0]
    config%sorptivity_max=[2.129973435840454d0,2.129973435840454d0]
    config%sorptivity_alpha=[.7873493975544719d0,.7873493975544719d0]
    allocate(config%nominal_wall_fraction(2,2));config%nominal_wall_fraction=.5d0
    theta0=[.404d0,.404d0];z=[-.5d0,-1.5d0];dz=[1d0,1d0];end_day=1.01d0
    allocate(old%material_history)
    associate(h=>old%material_history)
      h%num_domains=2;h%num_nodes=2;h%physics_identity=1001;h%source_rule_identity=config%source_rule_identity
      h%lineage_id=1003;h%revision=1;h%accepted_day=1
      h%activation_epoch=[1_int64,1_int64];h%activation_begin_day=[0d0,0d0];h%common_reference=[0d0,0d0]
      h%matrix_reference_volume_cm=1-sum(old%volume_domain_cp,dim=1)
      theta1=theta0+sum(old%water_domain_cp-target%water_domain_cp,dim=1)/h%matrix_reference_volume_cm
      allocate(h%frames(2),h%patches(0),h%closed_epochs(0))
      do node=1,2
        associate(f=>h%frames(node))
          f%node=node;f%frame_id=node;f%activation_epoch=1;f%end_day=1;f%theta_begin=theta0(node);f%theta_end=theta0(node)
          f%capacity_begin_cm=old%volume_domain_cp(:,node);f%capacity_end_cm=f%capacity_begin_cm
          f%wet_lower_begin_cm=[0d0,0d0];f%wet_lower_end_cm=f%wet_lower_begin_cm
          f%wet_upper_begin_cm=old%water_domain_cp(:,node)/old%volume_domain_cp(:,node);f%wet_upper_end_cm=f%wet_upper_begin_cm
        end associate
      enddo
      do node=1,2
        call evaluate_history_reference(h,config,node,1d0,2d-15,plain)
        if(.not.plain%valid)error stop 'initial declared geometry history'
        h%common_reference(node)=plain%reference
      enddo
    end associate
    call make_geometry()
  end subroutine
  subroutine write_node(filename,node)
    character(*),intent(in)::filename
    integer,intent(in)::node
    integer::i,j,nq
    nq=size(config%source_nodes)
    open(30,file=filename,status='replace',action='write')
    associate(h=>made%material_history)
      write(30,*)old%num_domains,size(indices(node)%candidate),nq,1
      write(30,'(*(ES26.17,1X))')end_day,h%activation_begin_day(node),h%common_reference(node), &
        config%height_cm(node),config%diameter_cm(node),h%matrix_reference_volume_cm(node),config%theta_s(node), &
        config%theta_r(node),config%sorptivity_max(node),config%sorptivity_alpha(node),2d-15
      write(30,'(*(ES26.17,1X))')config%nominal_wall_fraction(:,node)
      do j=1,nq
        write(30,'(*(ES26.17,1X))')config%source_nodes(j),config%source_weights(j)
      enddo
      do j=1,size(indices(node)%candidate)
        i=indices(node)%candidate(j)
        associate(f=>h%frames(i))
          write(30,'(*(ES26.17,1X))')f%begin_day,f%end_day,f%theta_begin,f%theta_end
          write(30,'(*(ES26.17,1X))')f%capacity_begin_cm,f%capacity_end_cm,f%wet_upper_begin_cm,f%wet_upper_end_cm
        end associate
      enddo
      write(30,'(ES26.17)')end_day
    end associate
    close(30)
  end subroutine
end program
