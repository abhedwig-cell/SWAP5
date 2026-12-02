! Source-derived capacity hysteresis and native candidate ownership; no field run.
program water_supported_geometry_probe
  use, intrinsic :: iso_fortran_env,only:real64
  use, intrinsic :: ieee_arithmetic,only:ieee_value,ieee_quiet_nan
  use MOD_macropore,only:MPVOLUME,NumDm,IcTopMp,ICpBtDm,ICpBtDmPot,swmbf, &
    VlMpDm,VlMpDmCp,VlMpDmCpM1,VlMpStCp,VlMpDyCp,WaSrMpDm,WaUnMpDm,PpDmCp,DiPoCp,ZBtDm
  use MOD_grid,only:numnod,dz,z
  use mod_macropore_continuation_state,only:macropore_continuation_state_t,copy_macropore_continuation_state
  use mod_ppa_wu05a5_multi_domain_process,only:macropore_geometry_config_t,macropore_geometry_result_t, &
    evaluate_macropore_geometry,evaluate_macropore_geometry_return,retain_water_supported_macropore_geometry
  use mod_macropore_standard_storage,only:macropore_standard_storage_view_t,macropore_standard_candidate_receipt_t, &
    canonicalize_macropore_standard_storage,build_macropore_standard_candidate
  use mod_ppa_wu05a5_top_partition,only:macropore_top_partition_result_t,macropore_top_partition_request_t, &
    evaluate_macropore_top_partition
  implicit none
  type(macropore_geometry_config_t)::cfg
  type(macropore_geometry_result_t)::predicted,supported,retry,bad
  type(macropore_continuation_state_t)::accepted,before,candidate,copied
  type(macropore_continuation_state_t)::following
  type(macropore_standard_storage_view_t)::view
  type(macropore_standard_candidate_receipt_t)::receipt
  type(macropore_top_partition_request_t)::topreq
  type(macropore_top_partition_result_t)::top
  real(real64),allocatable::restored(:,:),again(:,:),old_return(:,:),failed(:,:)
  real(real64)::oldcap(2,2),predcell(2),water(2),nativecap(2,2),zz(2),dd(2),rates(2,2),rapid(2),badwater(2)
  real(real64)::requested(2),difference,prefix_difference
  integer::k,n,i,work,retrywork,refusework
  logical::ok
  character(2048)::mode,input_path,output_path
  call get_command_argument(1,mode)
  if(trim(mode)=='cold')then
    call get_command_argument(2,input_path);call get_command_argument(3,output_path)
    call read_component_state(trim(input_path),copied)
    call compose_followup(copied,following,work)
    call write_component_state(trim(output_path),following)
    write(*,'(A,1X,I5)')'COLD',work
    stop
  endif
  do k=1,7
    cfg=macropore_geometry_config_t();oldcap=0d0;predcell=0d0;water=0d0
    n=2
    oldcap(:,1)=.04d0;oldcap(:,2)=.06d0;predcell=.04d0;water=[.07d0,.03d0]
    if(k<=2.or.k==7)then
      n=1;oldcap(:,1)=.05d0;predcell(1)=.06d0;water=[.04d0,.04d0]
      if(k==2)water=[.04d0,.01d0]
      if(k==7)water=[.01d0,.04d0]
    endif
    if(k==4)water=[.01d0,.03d0]
    if(k==5)water=[.05d0,.01d0]
    if(k==6)predcell=[.10d0,.14d0]
    cfg%num_domains=2;cfg%num_nodes=n;cfg%top_node=1
    cfg%static_volume_cp=spread(.02d0,1,n)
    if(n==1)cfg%static_volume_cp=.05d0
    allocate(cfg%domain_fraction(2,n));cfg%domain_fraction=.5d0
    cfg%potential_bottom_domain=[n,n];cfg%dz=spread(1d0,1,n);cfg%characteristic_diameter=spread(10d0,1,n)
    call evaluate_macropore_geometry(cfg,predcell(:n)-cfg%static_volume_cp,predicted)
    if(.not.predicted%valid)error stop 'Water-supported predicted geometry'
    call accepted%initialize(2,n,ok)
    if(.not.ok)error stop 'Water-supported state initialization'
    accepted%icp_bottom_domain=n;accepted%volume_domain_cp=oldcap(:,:n)
    accepted%dynamic_volume_cp=sum(oldcap(:,:n),dim=1)-cfg%static_volume_cp
    accepted%water_domain_cp=0d0;accepted%water_domain_cp(:,n)=water
    accepted%sorptivity=.1d0;accepted%theta_sorption_ref=.3d0;accepted%absorption_time=1d0
    do i=1,n
      zz(i)=-(i-.5d0);dd(i)=1d0
    enddo
    call canonicalize_macropore_standard_storage(accepted,1,zz(:n),dd(:n),view,ok)
    if(.not.ok)error stop 'Water-supported accepted canonical storage'
    call copy_macropore_continuation_state(accepted,before,ok)
    if(.not.ok)error stop 'Water-supported accepted checkpoint copy'
    requested=sum(accepted%water_domain_cp,dim=2)
    call retain_water_supported_macropore_geometry(cfg,accepted,predicted,requested,supported,restored,ok, &
      work_used=work)
    if(.not.ok)error stop 'Native supported geometry failed'
    ! Actual original MPVOLUME(2), not a duplicate reference formula.
    numnod=n;NumDm=2;IcTopMp=1;ICpBtDm=n;ICpBtDmPot=n;swmbf=1;PpDmCp=.5d0;DiPoCp=10d0
    dz=1d0;z=0d0;z(1:n)=zz(:n);ZBtDm=-real(n,real64)
    VlMpDmCp=0d0;VlMpDmCpM1=0d0;VlMpStCp=0d0;VlMpDyCp=0d0
    VlMpDm=0d0;VlMpDmCp(1:2,1:n)=predicted%volume_domain_cp;VlMpDm(1:2)=sum(predicted%volume_domain_cp,dim=2)
    VlMpDmCpM1(1:2,1:n)=accepted%volume_domain_cp;VlMpStCp(1:n)=cfg%static_volume_cp
    WaSrMpDm=0d0;WaSrMpDm(1:2)=requested;WaUnMpDm=WaSrMpDm
    call MPVOLUME(2)
    nativecap=0d0;nativecap(:,:n)=VlMpDmCp(1:2,1:n)
    difference=maxval(abs(supported%volume_domain_cp-nativecap(:,:n)))
    if(difference>2d-14.or..not.accepted%same_values(before))error stop 'Water-supported original/ownership mismatch'
    call evaluate_macropore_geometry_return(accepted,predicted,old_return,ok)
    if(.not.ok)error stop 'Reference geometry-return control'
    topreq%num_domains=2;topreq%top_node=1;topreq%requested_vertical_cm=[0d0,0d0];topreq%requested_lateral_cm=[0d0,0d0]
    topreq%available_capacity_cm=[0d0,0d0];topreq%domain_fraction=[.5d0,.5d0]
    call evaluate_macropore_top_partition(topreq,top)
    rates=0d0;rapid=0d0
    call build_macropore_standard_candidate(accepted,supported,top,rates(:,:n),rapid(:n),.01d0,1,zz(:n),dd(:n), &
      candidate,view,receipt,ok)
    if(.not.ok.or..not.receipt%valid)error stop 'Water-supported conservative composition'
    if(maxval(abs(sum(candidate%water_domain_cp,dim=2)-requested))>2d-14.or. &
      abs(receipt%internal_exchange_to_matrix_cm)>2d-14.or.abs(receipt%macro_storage_change_cm)>2d-14) &
      error stop 'Water-supported geometry fabricated a water transfer'
    if(.not.accepted%same_values(before))error stop 'Water-supported proposal changed accepted state'
    call copy_macropore_continuation_state(candidate,copied,ok)
    if(.not.ok.or..not.candidate%same_values(copied))error stop 'Actual supported capacities lost from continuation'
    write(*,'(A,1X,I3,1X,I3,1X,*(ES25.16E3,1X))')'CASE',k,work,difference,sum(old_return), &
      sum(restored),sum(candidate%water_domain_cp),receipt%macro_balance_residual_cm, &
      maxval(abs(sum(candidate%water_domain_cp,dim=2)-requested)), &
      reshape(supported%volume_domain_cp,[2*n]),sqrt(1d0-supported%total_volume_cp/cfg%dz)
    if(k==3)then
      call write_component_state('geometry-state.bin',candidate)
      call compose_followup(candidate,following,retrywork)
      call write_component_state('geometry-direct-next.bin',following)
      call retain_water_supported_macropore_geometry(cfg,accepted,predicted,requested,bad,failed,ok,11,refusework)
      if(ok.or.bad%valid.or.allocated(failed).or.refusework/=12)error stop 'Actual geometry work refusal failed'
      if(.not.accepted%same_values(before))error stop 'Geometry work refusal changed accepted'
      call retain_water_supported_macropore_geometry(cfg,accepted,predicted,requested,retry,again,ok,work_used=retrywork)
      if(.not.ok.or.any(again/=restored).or.any(retry%volume_domain_cp/=supported%volume_domain_cp)) &
        error stop 'Geometry retry differs from direct'
      badwater=requested;badwater(1)=.2d0
      call retain_water_supported_macropore_geometry(cfg,accepted,predicted,badwater,bad,failed,ok)
      if(ok.or.bad%valid.or.allocated(failed))error stop 'Invented unsupported opening'
      badwater=requested;badwater(1)=ieee_value(0d0,ieee_quiet_nan)
      call retain_water_supported_macropore_geometry(cfg,accepted,predicted,badwater,bad,failed,ok)
      if(ok.or.bad%valid.or.allocated(failed))error stop 'Accepted nonfinite candidate water'
      if(.not.accepted%same_values(before))error stop 'Rejected geometry changed accepted source'
      write(*,'(A,1X,2I5)')'CONTROL',refusework,retrywork
    endif
  enddo
contains
  subroutine write_component_state(path,state)
    character(*),intent(in)::path
    type(macropore_continuation_state_t),intent(in)::state
    integer::unit
    open(newunit=unit,file=path,access='stream',form='unformatted',status='replace',action='write')
    write(unit)'S3WG0001',state%num_domains,state%num_nodes
    write(unit)state%icp_bottom_domain,state%sorptivity,state%theta_sorption_ref,state%absorption_time, &
      state%volume_domain_cp,state%water_domain_cp,state%dynamic_volume_cp
    close(unit)
  end subroutine
  subroutine read_component_state(path,state)
    character(*),intent(in)::path
    type(macropore_continuation_state_t),intent(out)::state
    integer::unit,ios,nd,nn,trailer
    character(8)::tag
    logical::valid
    open(newunit=unit,file=path,access='stream',form='unformatted',status='old',action='read',iostat=ios)
    if(ios/=0)error stop 'Missing geometry component state'
    read(unit,iostat=ios)tag,nd,nn
    if(ios/=0)error stop 'Incomplete geometry component header'
    if(tag/='S3WG0001'.or.nd/=2.or.nn/=2)error stop 'Foreign geometry component identity'
    call state%initialize(nd,nn,valid)
    if(.not.valid)error stop 'Geometry component shape'
    read(unit,iostat=ios)state%icp_bottom_domain,state%sorptivity,state%theta_sorption_ref,state%absorption_time, &
      state%volume_domain_cp,state%water_domain_cp,state%dynamic_volume_cp
    if(ios/=0)error stop 'Incomplete geometry component state'
    read(unit,iostat=ios)trailer
    if(ios/=-1)error stop 'Trailing geometry component data'
    close(unit)
  end subroutine
  subroutine compose_followup(old,next,work)
    type(macropore_continuation_state_t),intent(in)::old
    type(macropore_continuation_state_t),intent(out)::next
    integer,intent(out)::work
    type(macropore_geometry_config_t)::config
    type(macropore_geometry_result_t)::prediction,held,invalid
    type(macropore_continuation_state_t)::lost
    type(macropore_standard_storage_view_t)::v
    type(macropore_standard_candidate_receipt_t)::r
    type(macropore_top_partition_result_t)::p
    type(macropore_top_partition_request_t)::tr
    real(real64),allocatable::restoration(:,:),badrestoration(:,:)
    real(real64)::stocks(2),flow(2,2),zero(2),coords(2),height(2)
    logical::valid
    config%num_domains=2;config%num_nodes=2;config%top_node=1
    config%static_volume_cp=[.02d0,.02d0];config%potential_bottom_domain=[2,2]
    config%dz=[1d0,1d0];config%characteristic_diameter=[10d0,10d0]
    allocate(config%domain_fraction(2,2));config%domain_fraction=.5d0
    call evaluate_macropore_geometry(config,[.02d0,.02d0],prediction)
    if(.not.prediction%valid)error stop 'Component followup prediction'
    flow=0d0;flow(1,2)=.1d0;zero=0d0;coords=[-.5d0,-1.5d0];height=1d0
    stocks=sum(old%water_domain_cp,dim=2)-sum(flow,dim=2)*.01d0
    call retain_water_supported_macropore_geometry(config,old,prediction,stocks,held,restoration,valid,work_used=work)
    if(.not.valid)error stop 'Component cold capacity followup'
    tr%num_domains=2;tr%top_node=1;tr%requested_vertical_cm=zero;tr%requested_lateral_cm=zero
    tr%available_capacity_cm=zero;tr%domain_fraction=[.5d0,.5d0]
    call evaluate_macropore_top_partition(tr,p)
    call build_macropore_standard_candidate(old,held,p,flow,zero,.01d0,1,coords,height,next,v,r,valid)
    if(.not.valid.or..not.r%valid)error stop 'Component cold stock-transfer composition'
    if(abs(r%internal_exchange_to_matrix_cm-.001d0)>2d-14.or.abs(r%macro_storage_change_cm+.001d0)>2d-14) &
      error stop 'Component cold independent inventory'
    call copy_macropore_continuation_state(old,lost,valid)
    if(.not.valid)error stop 'Component lost-capacity control copy'
    lost%volume_domain_cp=prediction%volume_domain_cp
    call retain_water_supported_macropore_geometry(config,lost,prediction,stocks,invalid,badrestoration,valid)
    if(valid.or.invalid%valid.or.allocated(badrestoration))error stop 'Equilibrium geometry substituted for accepted hysteresis'
  end subroutine
end program
