program science03_pooled_window_point_probe
  use,intrinsic::iso_fortran_env,only:int64,real64,real128
  use mod_macropore_continuation_state
  use mod_macropore_material_codec
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_pooled_reference
  use mod_macropore_material_exchange
  use mod_macropore_pooled_point_source
  use mod_macropore_material_point_bounds
  use mod_macropore_reference_disc
  implicit none
  type(macropore_continuation_state_t)::state,before,badstate
  type(macropore_history_reference_config_t)::config
  type(pooled_reference_context_t)::context(2)
  type(pooled_reference_report_t)::prepared
  type(pooled_reference_enclosure_report_t)::r
  type(pooled_point_source_owner_t)::owner,direct_owner
  type(pooled_point_source_report_t)::prepared_owner,point,retry,failed
  type(macropore_material_exchange_request_t)::physical,badphysical
  type(macropore_history_reference_config_t)::badconfig
  type(macropore_material_point_law_t)::switch_law
  type(material_point_error_t)::switch_errors
  type(material_point_bound_t)::switch_bound,invalid_bound
  type(pooled_point_clock_report_t)::clock
  type(pooled_reference_time_bound_t)::time_bound
  type(pooled_root_source_report_t)::root_result,root_failed
  integer(int64),allocatable::words(:),after(:)
  integer::unit,bytes,cap,node,paid,panels,uses,stage,status,id,j,k
  real(real64)::gwl,remainder
  real(real128)::coordinate_error
  character(2048)::mode
  logical::ok,capture,valid
  real(real128)::query,values(3),errors(3)
  character(2048)::capsule,arg
  real(real128),parameter::gx(14)=[ &
    -0.986283808696812338841597266704052801676091407239_real128, &
    -0.92843488366357351733639113937787426447703921041_real128, &
    -0.827201315069764993189794742650394961039701101475_real128, &
    -0.687292904811685470148019803019334137538401212747_real128, &
    -0.515248636358154091965290718551188662308885282569_real128, &
    -0.319112368927889760435671824168475466834261203534_real128, &
    -0.108054948707343662066244650219834747611951605474_real128, &
    0.108054948707343662066244650219834747611951605474_real128, &
    0.319112368927889760435671824168475466834261203534_real128, &
    0.515248636358154091965290718551188662308885282569_real128, &
    0.687292904811685470148019803019334137538401212747_real128, &
    0.827201315069764993189794742650394961039701101475_real128, &
    0.92843488366357351733639113937787426447703921041_real128, &
    0.986283808696812338841597266704052801676091407239_real128]
  real(real128),parameter::gw(14)=[ &
    0.0351194603317518630318328761381917806197056092771_real128, &
    0.0801580871597602098056332770628543095836977853946_real128, &
    0.12151857068790318468941480907247662595666934569_real128, &
    0.157203167158193534569601938623842156605668037337_real128, &
    0.185538397477937813741716590125157036248922602937_real128, &
    0.205198463721295603965924065661218055710339061309_real128, &
    0.215263853463157790195876443316260035274997558054_real128, &
    0.215263853463157790195876443316260035274997558054_real128, &
    0.205198463721295603965924065661218055710339061309_real128, &
    0.185538397477937813741716590125157036248922602937_real128, &
    0.157203167158193534569601938623842156605668037337_real128, &
    0.12151857068790318468941480907247662595666934569_real128, &
    0.0801580871597602098056332770628543095836977853946_real128, &
    0.0351194603317518630318328761381917806197056092771_real128]
  integer::external,nf,g,ep,jd,jp,visited,failed_at,panel_domain(3)
  real(real128)::A(2),B(2),C(2),D(2),entry(2),old_width(2),end_width(2),phi_sum(2),rate_sum(2),inner_error(2)
  real(real128)::cover_sum(2),cover_error(2),span,last,qday,u,lo,hi,split,weight,jac,old_phi,old_D,bulk_D,Dtop,width_cm
  real(real128)::wp,cp,w0,c0,panel_bounds(2,3)
  type(reference_disc_t)::Jdisc
  logical::complete
  call get_command_argument(1,capsule);call get_command_argument(2,arg);read(arg,*)query
  cap=20000;call get_command_argument(3,arg);if(len_trim(arg)>0)read(arg,*)cap
  node=1;call get_command_argument(4,arg);if(len_trim(arg)>0)read(arg,*)node
  panels=256;call get_command_argument(5,arg);if(len_trim(arg)>0)read(arg,*)panels
  call get_command_argument(6,mode)
  inquire(file=trim(capsule),size=bytes);allocate(words(bytes/8))
  open(newunit=unit,file=trim(capsule),access='stream',form='unformatted',status='old');read(unit)words;close(unit)
  call decode_macropore_material_words(words,state,ok);call require(ok,'actual prior schema3 component')
  before=state
  config%physics_identity=state%material_history%physics_identity;config%source_rule_identity=state%material_history%source_rule_identity
  config%theta_s=[.405d0,.405d0];config%theta_r=[.055d0,.055d0]
  config%sorptivity_max=spread(2.129973435840454d0,1,2);config%sorptivity_alpha=spread(.7873493975544719d0,1,2)
  config%height_cm=[1d0,1d0];config%diameter_cm=[10d0,10d0]
  allocate(config%nominal_wall_fraction(2,2));config%nominal_wall_fraction=.5d0
  physical%num_domains=2;physical%num_nodes=2
  physical%physics_identity=config%physics_identity;physical%source_rule_identity=config%source_rule_identity
  physical%candidate_day=state%material_history%accepted_day
  physical%height_cm=config%height_cm;physical%diameter_cm=config%diameter_cm
  physical%theta_s=config%theta_s;physical%theta_r=config%theta_r
  physical%sorptivity_max=config%sorptivity_max;physical%sorptivity_alpha=config%sorptivity_alpha
  physical%nominal_wall_fraction=config%nominal_wall_fraction
  physical%theta=[state%material_history%frames(7)%theta_end,state%material_history%frames(8)%theta_end]
  physical%capacity_cm=state%volume_domain_cp;physical%water_cm=state%water_domain_cp
  physical%current_epoch=state%material_history%activation_epoch
  physical%matrix_head_cm=[-.2d0,-.2d0];physical%shape_factor=[.15d0,.15d0]
  physical%parallel_factor=[.33d0,.33d0];physical%conductivity_cm_per_day=[1d0,1d0]
  if(trim(mode)=='darcy')physical%conductivity_cm_per_day=100d0
  allocate(physical%macro_head_bottom_cm(2,2))
  do id=1,2
    remainder=sum(state%water_domain_cp(id,:));gwl=0
    do j=2,1,-1
      if(remainder>=state%volume_domain_cp(id,j))then
        remainder=remainder-state%volume_domain_cp(id,j);gwl=gwl+1
      else
        gwl=gwl+remainder/state%volume_domain_cp(id,j);exit
      endif
    enddo
    physical%macro_head_bottom_cm(id,:)=[gwl-1,gwl]
  enddo
  ! Deliberately foreign clock arrays: the owner must reconstruct its own.
  physical%common_reference=[1d100,1d100];allocate(physical%points(1))
  physical%points(1)%birth_reference=-999
  ! Paid fixed-rule metadata: eight actual current node/domain/endpoint
  ! source visits, then every old-support endpoint proof and three panels.
  external=0;nf=size(state%material_history%frames);last=state%material_history%frames(nf-1)%begin_day
  qday=state%material_history%accepted_day;span=qday-last
  do jd=1,2
    do j=1,2
      do ep=1,2
        external=external+1
      enddo
    enddo
    A(jd)=(real(state%material_history%frames(nf-1)%water_begin_cm(jd),real128)+real(state%material_history%frames(nf)%water_begin_cm(jd),real128))- &
      real(state%material_history%frames(nf)%capacity_begin_cm(jd),real128)
    B(jd)=(real(state%material_history%frames(nf-1)%water_end_cm(jd),real128)+real(state%material_history%frames(nf)%water_end_cm(jd),real128))- &
      real(state%material_history%frames(nf)%capacity_end_cm(jd),real128)-A(jd)
    C(jd)=state%material_history%frames(nf-1)%capacity_begin_cm(jd)
    D(jd)=real(state%material_history%frames(nf-1)%capacity_end_cm(jd),real128)-C(jd)
    entry(jd)=last;if(A(jd)<0)entry(jd)=last-span*A(jd)/B(jd)
    old_width(jd)=real(state%material_history%frames(nf-1)%water_begin_cm(jd),real128)/C(jd)
    end_width(jd)=real(state%material_history%frames(nf-1)%water_end_cm(jd),real128)/(C(jd)+D(jd))
    if(old_width(jd)>0)then
      w0=state%material_history%frames(nf-1)%water_begin_cm(jd);c0=C(jd)
      do g=1,nf,2
        do ep=1,2
          external=external+1
          if(ep==1)then
            wp=state%material_history%frames(g)%water_begin_cm(jd);cp=state%material_history%frames(g)%capacity_begin_cm(jd)
          else
            wp=state%material_history%frames(g)%water_end_cm(jd);cp=state%material_history%frames(g)%capacity_end_cm(jd)
          endif
          call require(cp>0.and.wp*c0>=w0*cp,'exact uniform old-support endpoint proof')
        enddo
      enddo
    endif
  enddo
  split=sqrt((qday-entry(2))/(qday-entry(1)))
  call require(entry(1)<entry(2).and.split>0.and.split<1,'actual coupled entry split')
  do jp=1,3
    external=external+1;panel_domain(jp)=1;panel_bounds(:,jp)=[0._real128,split]
    if(jp==2)panel_bounds(:,jp)=[split,1._real128]
    if(jp==3)then
      panel_domain(jp)=2;panel_bounds(:,jp)=[0._real128,1._real128]
    endif
  enddo
  if(trim(mode)=='uncached')then
    call prepare_pooled_birth_point_source_owner(state,config,physical,owner,prepared_owner,cap-external)
  else
    call prepare_pooled_cached_root_source_owner(state,config,physical,owner,prepared_owner,cap-external)
  endif
  call require(prepared_owner%available.and.owner%ready(),'owned full-profile preparation')
  write(*,'(a,3i10,es46.36e4)')'PROFILE_PREP ',external,owner%work_used(),external+owner%work_used(),split
  rate_sum=0;phi_sum=0;inner_error=0;cover_sum=0;cover_error=0;visited=0;failed_at=0;complete=.true.
  do jd=1,2
    if(old_width(jd)==0)cycle
    width_cm=old_width(jd)*real(physical%height_cm(1),real128)
    call evaluate_owned_pooled_point(owner,state,config,physical,1,jd,width_cm/2,0._real128,point)
    visited=visited+1
    if(.not.point%available)then
      complete=.false.;failed_at=visited;exit
    endif
    old_phi=point%point%phi;old_D=point%point%darcy
    bulk_D=8._real128*real(physical%shape_factor(1),real128)*real(physical%nominal_wall_fraction(jd,1),real128)* &
      real(physical%conductivity_cm_per_day(1),real128)/real(physical%diameter_cm(1),real128)**2* &
      (real(physical%parallel_factor(1),real128)+(1._real128-real(physical%parallel_factor(1),real128))* &
      (1._real128-(real(point%law%theta_deficit,real128)/real(point%law%moisture_range,real128))**real(point%law%alpha,real128)))
    Dtop=old_D+bulk_D*width_cm/2
    rate_sum(jd)=old_phi*width_cm
    if(bulk_D>0)rate_sum(jd)=rate_sum(jd)+(max(0._real128,Dtop-old_phi)**2- &
      max(0._real128,Dtop-bulk_D*width_cm-old_phi)**2)/(2*bulk_D)
    phi_sum(jd)=old_phi*width_cm
    ! Point errors are reported separately; this prototype does NOT claim an
    ! outer/old-integral bound or a physical source amount.
    inner_error(jd)=point%point%rate_error*width_cm
  enddo
  if(complete)then
    do jp=1,3
      jd=panel_domain(jp);lo=panel_bounds(1,jp);hi=panel_bounds(2,jp)
      do k=1,14
        u=(lo+hi)/2+(hi-lo)*gx(k)/2;weight=(hi-lo)*gw(k)/2
        call evaluate_owned_pooled_root(owner,state,config,physical,1,jd,u,0._real128,root_result)
        visited=visited+1
        write(*,'(a,7i9,l3,2es46.36e4,1x,a)')'PROFILE_POINT ',visited,jd,jp,k,root_result%status,root_result%work_used, &
          external+owner%work_used(),root_result%available,u,root_result%coordinate_rate,trim(root_result%stage)
        if(.not.root_result%available)then
          complete=.false.;failed_at=visited;exit
        endif
        write(*,'(a,3i9,5es46.36e4)')'PROFILE_DETAIL ',visited,root_result%birth_chart_work,root_result%generic_window_work, &
          root_result%coordinate%root_age,root_result%coordinate%birth_day,real(root_result%reference_increment,real128), &
          root_result%increment_error,weight
        if(trim(mode)/='uncached')write(*,'(a,2i9,l3)')'PROFILE_CACHE ',visited,root_result%cache_work,root_result%reference_cache_used
        rate_sum(jd)=rate_sum(jd)+weight*real(root_result%coordinate_rate,real128)*real(physical%height_cm(1),real128)
        phi_sum(jd)=phi_sum(jd)+weight*real(root_result%coordinate_phi,real128)*real(physical%height_cm(1),real128)
        inner_error(jd)=inner_error(jd)+weight*root_result%rate_error*real(physical%height_cm(1),real128)
        Jdisc=2._real128*reference_disc(root_result%coordinate%root_age,root_result%coordinate%root_error)* &
          reference_disc(root_result%coordinate%front_derivative,root_result%coordinate%derivative_error)* &
          reference_disc(root_result%coordinate%root_scale,root_result%coordinate%scale_error)
        call require(Jdisc%valid,'positive geometric coordinate Jacobian')
        cover_sum(jd)=cover_sum(jd)+weight*Jdisc%c;cover_error(jd)=cover_error(jd)+weight*Jdisc%r
      enddo
      if(.not.complete)exit
    enddo
  endif
  write(*,'(a,l3,4i10)')'PROFILE_RESULT ',complete,visited,failed_at,external+owner%work_used(),cap
  if(complete)then
    write(*,'(a,6es46.36e4)')'PROFILE_ESTIMATE ',rate_sum,phi_sum,inner_error
    write(*,'(a,6es46.36e4)')'PROFILE_GEOMETRY ',cover_sum,end_width-old_width,cover_error
  endif
  call require(external+owner%work_used()<=cap+1,'all metadata and source visits in single cap')
  call require(state%same_values(before),'original physical state exact')
  call encode_macropore_material_words(state,after,ok)
  call require(ok.and.all(after==words),'native owner exact')
  open(newunit=unit,file='own-component.bin',access='stream',form='unformatted',status='new');write(unit)after;close(unit)
contains
  subroutine require(valid,label)
    logical,intent(in)::valid
    character(*),intent(in)::label
    if(.not.valid)then
      write(*,*)'POSITIVE_PROFILE_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
