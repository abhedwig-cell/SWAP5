program science03_pooled_window_point_probe
  use,intrinsic::iso_fortran_env,only:int64,real64,real128
  use mod_macropore_continuation_state
  use mod_macropore_material_codec
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_pooled_reference
  use mod_macropore_material_exchange
  use mod_macropore_pooled_point_source
  use mod_macropore_material_point_bounds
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
  integer::unit,bytes,cap,node,paid,panels,uses,stage,status,id,j,k,prep_work
  real(real64)::gwl,remainder
  real(real128)::coordinate_error,second_coordinate
  character(2048)::mode
  logical::ok,capture,valid
  real(real128)::query,values(3),errors(3)
  character(2048)::capsule,arg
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
  call prepare_pooled_curve_source_owner(state,config,physical,owner,prepared_owner,cap)
  write(*,'(a,2i10,l3,1x,a)')'PREP ',prepared_owner%status,owner%work_used(),prepared_owner%available,trim(prepared_owner%stage)
  if(trim(mode)=='init-budget')then
    call require(.not.prepared_owner%available.and..not.owner%ready().and.prepared_owner%status==2,'prepare refusal')
    goto 800
  endif
  call require(prepared_owner%available.and.owner%ready(),'curve owner prepared')
  prep_work=owner%work_used()
  if(trim(mode)=='guards')then
    badstate=state;badstate%material_history%lineage_id=badstate%material_history%lineage_id+1
    call evaluate_owned_pooled_root(owner,badstate,config,physical,1,1,.5_real128,0._real128,root_failed)
    call require(.not.root_failed%available.and.root_failed%stage=='candidate-owner','candidate guard')
    badphysical=physical;badphysical%conductivity_cm_per_day(1)=2
    call evaluate_owned_pooled_root(owner,state,config,badphysical,1,1,.5_real128,0._real128,root_failed)
    call require(.not.root_failed%available.and.root_failed%stage=='physical-owner','physical guard')
    badconfig=config;badconfig%source_rule_identity=badconfig%source_rule_identity+1
    call evaluate_owned_pooled_root(owner,state,badconfig,physical,1,1,.5_real128,0._real128,root_failed)
    call require(.not.root_failed%available.and.root_failed%stage=='physical-owner','config guard')
    call evaluate_owned_pooled_root(owner,state,config,physical,1,1,.5_real128,.01_real128,root_failed)
    call require(.not.root_failed%available,'uncertainty refuses without fallback')
    call show('UNCERTAINTY_REFUSED',root_failed)
  endif
  call evaluate_owned_pooled_root(owner,state,config,physical,1,1,query,0._real128,root_result)
  call show('FIRST',root_result)
  if(trim(mode)=='budget')then
    call require(.not.root_result%available.and.root_result%status==2.and..not.owner%ready(),'actual query budget refusal')
    call evaluate_owned_pooled_root(owner,state,config,physical,1,1,query,0._real128,root_failed)
    call require(.not.root_failed%available.and..not.owner%ready(),'no reset after refusal')
    call prepare_pooled_curve_source_owner(state,config,physical,direct_owner,retry,20000)
    call require(retry%available,'fresh prepared retry')
    call evaluate_owned_pooled_root(direct_owner,state,config,physical,1,1,query,0._real128,root_result)
    call require(root_result%available,'fresh actual retry')
    call require(owner%work_used()+direct_owner%work_used()<=20000,'combined failure and recovery bounded')
    call show('FRESH_RETRY',root_result)
    goto 800
  endif
  call require(root_result%available,'first root source')
  if(trim(mode)=='points'.or.trim(mode)=='darcy'.or.trim(mode)=='guards')then
    do id=1,2
      do j=0,4
        query=real(j,real128)/4
        call evaluate_owned_pooled_root(owner,state,config,physical,1,id,query,0._real128,root_result)
        call require(root_result%available,'root source')
        call show('ROOT',root_result)
        if(j==0)call require(root_result%wide_increment==0.and.root_result%reference_increment==0,'exact endpoint')
      enddo
    enddo
    call evaluate_owned_pooled_root(owner,state,config,physical,1,1,1.e-200_real128,0._real128,root_result)
    call require(root_result%available.and.root_result%wide_increment>0.and.root_result%reference_increment==0,'positive tiny retained')
    call require(root_result%coordinate%birth_day==4,'tiny rounded absolute day')
    call require(root_result%wide_increment_error<root_result%wide_increment,'tiny sign resolved')
    call show('TINY',root_result)
    call evaluate_owned_pooled_point(owner,state,config,physical,1,2,.1_real128,0._real128,point)
    call require(point%available.and.point%curve_work>0,'actual height curve')
    write(*,'(a,3es27.17e4,3es46.36e4)')'HEIGHT ',point%reference_now,point%reference_increment,point%point%rate, &
      point%now_error,point%increment_error,point%point%rate_error
    call evaluate_owned_pooled_point(owner,state,config,physical,1,1,.1_real128,0._real128,point)
    call require(point%available.and.point%curve_work==0,'old birth current clock')
    write(*,'(a,2es27.17e4,2es46.36e4)')'OLD ',point%reference_now,point%reference_increment,point%now_error,point%increment_error
  endif
800 continue
  call require(owner%work_used()<=cap+1,'same actual work counter')
  call require(state%same_values(before),'unchanged physical state')
  call encode_macropore_material_words(state,after,ok)
  call require(ok.and.all(after==words),'native bytes unchanged')
  open(newunit=unit,file='own-component.bin',access='stream',form='unformatted',status='new');write(unit)after;close(unit)
  write(*,'(a,i10)')'OWNER_TOTAL ',owner%work_used()
contains
  subroutine show(label,r)
    character(*),intent(in)::label
    type(pooled_root_source_report_t),intent(in)::r
    write(*,'(a,5i10,l3,1x,a)')label,r%status,r%work_used,owner%work_used(),r%curve_work,r%generic_window_work,r%available,trim(r%stage)
    if(r%available)then
      write(*,'(a,6es46.36e4)')label//'_WIDE ',r%wide_increment,r%wide_increment_error, &
        r%coordinate%root_age,r%coordinate%root_error,r%coordinate%height,r%coordinate%height_error
      write(*,'(a,3es27.17e4,3es46.36e4)')label//'_VALUE ',r%reference_increment,r%coordinate_phi,r%coordinate_darcy, &
        r%increment_error,r%phi_error,r%darcy_error
    else
      call require(r%coordinate_rate==0.and.r%rate_error==0.and.r%wide_increment==0,'no partial source')
    endif
  end subroutine
  subroutine require(valid,label)
    logical,intent(in)::valid
    character(*),intent(in)::label
    if(.not.valid)then
      write(*,*)'CURVE_OWNER_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
