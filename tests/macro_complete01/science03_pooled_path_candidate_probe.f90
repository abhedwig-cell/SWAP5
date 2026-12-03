program science03_pooled_path_candidate_probe
  use,intrinsic::iso_fortran_env,only:int64,real64,real128
  use mod_macropore_continuation_state
  use mod_macropore_history_reference
  use mod_macropore_material_candidate
  use mod_macropore_standard_storage
  use mod_ppa_wu05a5_multi_domain_process
  use mod_macropore_pooled_contact_path
  implicit none
  type(macropore_continuation_state_t)::accepted,endpoint,candidate,before
  type(macropore_history_reference_config_t)::config
  type(macropore_history_reference_result_t)::reference
  type(macropore_geometry_result_t)::geometry
  type(macropore_standard_storage_view_t)::view
  type(material_candidate_report_t)::report
  type(pooled_contact_path_t)::path
  type(pooled_contact_report_t)::path_report
  real(real64),allocatable::heads(:,:)
  real(real64)::coeff(42),node,weight,z(2),dz(2),theta(2),total,raw_height,raw_water,capacity
  real(real128)::f,c,w,wet,actual_total,raw_total
  integer::unit,i,j,nq,domain,step,paid,read_n,read_nd,build_work
  logical::ok
  character(2048)::input,capsule
  character(8)::tag
  call get_command_argument(1,input);call get_command_argument(2,capsule)
  open(newunit=unit,file=trim(input),status='old',action='read')
  read(unit,*)coeff;read(unit,*)nq
  allocate(config%source_nodes(nq),config%source_weights(nq))
  do i=1,nq
    read(unit,*)config%source_nodes(i),config%source_weights(i)
  enddo
  close(unit)
  open(newunit=unit,file=trim(capsule),access='stream',form='unformatted',status='old')
  read(unit)tag,read_nd,read_n
  call require(tag=='S3WG0001'.and.read_nd==2.and.read_n==2,'actual preserved geometry component')
  call endpoint%initialize(2,2,ok);call require(ok,'endpoint initialization')
  read(unit)endpoint%icp_bottom_domain,endpoint%sorptivity,endpoint%theta_sorption_ref,endpoint%absorption_time, &
    endpoint%volume_domain_cp,endpoint%water_domain_cp,endpoint%dynamic_volume_cp
  close(unit)
  call accepted%initialize(2,2,ok);call require(ok,'original comparison input')
  accepted%icp_bottom_domain=2;accepted%volume_domain_cp(:,1)=.04d0;accepted%volume_domain_cp(:,2)=.06d0
  accepted%dynamic_volume_cp=sum(accepted%volume_domain_cp,dim=1)-.02d0
  accepted%water_domain_cp=0;accepted%water_domain_cp(:,2)=[.07d0,.03d0]
  z=[-.5d0,-1.5d0];dz=1;theta=.3d0
  call canonicalize_macropore_standard_storage(accepted,1,z,dz,view,ok)
  call require(ok,'same original pooled initial stock construction')
  config%physics_identity=1001;config%source_rule_identity=1010
  config%theta_s=[.405d0,.405d0];config%theta_r=[.055d0,.055d0]
  ! Explicit constant-matrix source limit; no full hydraulic state is claimed.
  config%sorptivity_max=[.1d0,.1d0];config%sorptivity_alpha=[1d0,1d0]
  config%height_cm=dz;config%diameter_cm=[10d0,10d0]
  allocate(config%nominal_wall_fraction(2,2));config%nominal_wall_fraction=.5d0
  allocate(accepted%material_history)
  associate(h=>accepted%material_history)
    h%schema=2;h%num_domains=2;h%num_nodes=2
    h%physics_identity=1001;h%source_rule_identity=1010;h%lineage_id=2050303;h%revision=0;h%accepted_day=1
    h%activation_epoch=[1_int64,1_int64];h%common_reference=[0d0,0d0]
    h%matrix_reference_volume_cm=[.98d0,.98d0];h%activation_begin_day=[0d0,0d0]
    allocate(h%patches(0),h%frames(2),h%closed_epochs(0))
    do i=1,2
      associate(fr=>h%frames(i))
        fr%node=i;fr%frame_id=i;fr%activation_epoch=1;fr%begin_day=0;fr%end_day=1
        fr%theta_begin=.3d0;fr%theta_end=.3d0
        fr%capacity_begin_cm=accepted%volume_domain_cp(:,i);fr%capacity_end_cm=fr%capacity_begin_cm
        fr%wet_lower_begin_cm=[0d0,0d0];fr%wet_lower_end_cm=[0d0,0d0]
        fr%wet_upper_begin_cm=accepted%water_domain_cp(:,i)/accepted%volume_domain_cp(:,i)
        fr%wet_upper_end_cm=fr%wet_upper_begin_cm
      end associate
    enddo
  end associate
  call require(accepted%ready(),'ready source-derived initial owner')
  paid=0
  do i=1,2
    call evaluate_history_reference(accepted%material_history,config,i,1d0,2d-15,reference,20000-paid)
    paid=paid+reference%work_used;call require(reference%valid,'initial native source reference')
    accepted%material_history%common_reference(i)=reference%reference
  enddo
  before=accepted
  geometry%valid=.true.;geometry%num_domains=2;geometry%num_nodes=2;geometry%top_node=1
  geometry%bottom_domain=endpoint%icp_bottom_domain;geometry%volume_domain_cp=endpoint%volume_domain_cp
  geometry%total_volume_cp=sum(endpoint%volume_domain_cp,dim=1);geometry%dynamic_volume_cp=endpoint%dynamic_volume_cp
  call build_macropore_active_continuation_candidate(accepted,theta,theta,geometry,endpoint%water_domain_cp,z,dz,2d0, &
    config,candidate,view,heads,report,20000-paid)
  paid=paid+report%work_used;call require(report%valid,'current native candidate accepts this source-derived geometry path')
  build_work=paid
  write(*,*)'POOLED_WITNESS_CANDIDATE ',report%valid,report%work_used,paid
  do domain=1,2
    call build_pooled_contact_path(1d0,2d0,dz,accepted%volume_domain_cp(domain,:),endpoint%volume_domain_cp(domain,:), &
      accepted%water_domain_cp(domain,:),endpoint%water_domain_cp(domain,:),path,path_report,20000-paid)
    paid=paid+path_report%work_used;call require(path_report%valid,'actual pooled affine-capacity stock path')
    do i=1,2
      write(*,'(A,2I5,4ES27.17)')'POOLED_WITNESS_INPUT ',domain,i,accepted%volume_domain_cp(domain,i), &
        endpoint%volume_domain_cp(domain,i),accepted%water_domain_cp(domain,i),endpoint%water_domain_cp(domain,i)
    enddo
    do step=0,4
      f=real(step,real128)/4;actual_total=0;raw_total=0
      do i=1,2
        call evaluate_pooled_contact_path(path,i,f,c,w,wet,path_report,20000-paid)
        paid=paid+path_report%work_used;call require(path_report%valid,'pooled witness query')
        associate(fr=>candidate%material_history%frames(2+i))
          raw_height=(1-real(f,real64))*fr%wet_upper_begin_cm(domain)+real(f,real64)*fr%wet_upper_end_cm(domain)
          capacity=(1-real(f,real64))*fr%capacity_begin_cm(domain)+real(f,real64)*fr%capacity_end_cm(domain)
          raw_water=capacity*raw_height/dz(i)
        end associate
        actual_total=actual_total+w;raw_total=raw_total+real(raw_water,real128)
        write(*,'(A,3I5,4ES46.35E4)')'POOLED_WITNESS_CONTACT ',domain,step,i,wet,real(raw_height,real128),w,real(raw_water,real128)
      enddo
      write(*,'(A,2I5,3ES46.35E4)')'POOLED_WITNESS_LEDGER ',domain,step,actual_total,raw_total,raw_total-actual_total
      if(domain==2.and.step==2)then
        call require(abs(raw_total-actual_total)>.007d0,'observable raw affine-contact inventory defect')
      endif
    enddo
  enddo
  call require(accepted%same_values(before),'witness never changes accepted owner')
  call require(paid<=20000,'one witness material counter')
  write(*,*)'POOLED_WITNESS_PASS ',build_work,paid
contains
  subroutine require(ok,label)
    logical,intent(in)::ok
    character(*),intent(in)::label
    if(.not.ok)then
      write(*,*)'POOLED_WITNESS_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
