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
  integer::unit,bytes,cap,node,paid,panels,uses,stage,status,id,j,k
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
  call get_command_argument(7,arg);read(arg,*)second_coordinate
  if(trim(mode)=='uncached')then
    call prepare_pooled_birth_point_source_owner(state,config,physical,owner,prepared_owner,cap)
  else
    call prepare_pooled_cached_root_source_owner(state,config,physical,owner,prepared_owner,cap)
  endif
  if(trim(mode)=='init-budget')then
    call require(.not.prepared_owner%available.and..not.owner%ready().and.prepared_owner%status==2,'initialization budget refusal')
    write(*,'(a,2i10,1x,a)')'CACHE_INIT_REFUSED ',prepared_owner%status,owner%work_used(),trim(prepared_owner%stage)
    goto 800
  endif
  call require(prepared_owner%available.and.owner%ready(),'owned preparation')
  write(*,'(a,i10)')'CACHE_PREP ',owner%work_used()
  if(trim(mode)=='shifted')second_coordinate=second_coordinate+1.e-31_real128
  call evaluate_owned_pooled_root(owner,state,config,physical,1,1,query,0._real128,root_result)
  call show('CACHE_FIRST',root_result,query)
  if(root_result%available)then
    if(trim(mode)=='guards')then
      badstate=state;badstate%material_history%lineage_id=badstate%material_history%lineage_id+1
      call evaluate_owned_pooled_root(owner,badstate,config,physical,1,2,second_coordinate,0._real128,root_failed)
      call require(.not.root_failed%available.and.root_failed%stage=='candidate-owner'.and.root_failed%cache_work==0,'foreign candidate before lookup')
      badphysical=physical;badphysical%conductivity_cm_per_day(1)=2
      call evaluate_owned_pooled_root(owner,state,config,badphysical,1,2,second_coordinate,0._real128,root_failed)
      call require(.not.root_failed%available.and.root_failed%stage=='physical-owner'.and.root_failed%cache_work==0,'foreign hydraulics before lookup')
      badconfig=config;badconfig%source_rule_identity=badconfig%source_rule_identity+1
      call evaluate_owned_pooled_root(owner,state,badconfig,physical,1,2,second_coordinate,0._real128,root_failed)
      call require(.not.root_failed%available.and.root_failed%stage=='physical-owner'.and.root_failed%cache_work==0,'foreign config before lookup')
    endif
    call evaluate_owned_pooled_root(owner,state,config,physical,1,2,second_coordinate,0._real128,root_result)
    call show('CACHE_SECOND',root_result,second_coordinate)
    if(cap==20000)then
      call require(root_result%available,'cross-domain same-time query')
      call require(root_result%reference_cache_used.eqv.(trim(mode)/='uncached'),'explicit cached numerical policy')
      call evaluate_owned_pooled_root(owner,state,config,physical,1,2,.5_real128,0._real128,root_result)
      call require(root_result%available.and..not.root_result%reference_cache_used,'far query cannot infer a clock identity')
      call show('CACHE_FAR',root_result,.5_real128)
    endif
  else
    call evaluate_owned_pooled_root(owner,state,config,physical,1,2,second_coordinate,0._real128,root_failed)
    call require(.not.root_failed%available.and..not.owner%ready(),'exhausted owner cannot reuse a stored observation')
    call show('CACHE_EXHAUSTED',root_failed,second_coordinate)
  endif
800 continue
  call require(owner%work_used()<=cap+1,'all visits remain in one counter')
  call require(state%same_values(before),'physical source owner immutable')
  call encode_macropore_material_words(state,after,ok)
  call require(ok.and.all(after==words),'native owner exact')
  open(newunit=unit,file='own-component.bin',access='stream',form='unformatted',status='new');write(unit)after;close(unit)
contains
  subroutine show(label,r,u)
    character(*),intent(in)::label
    type(pooled_root_source_report_t),intent(in)::r
    real(real128),intent(in)::u
    write(*,'(a,6i10,2l3,1x,a)')label,r%status,r%work_used,owner%work_used(),r%birth_chart_work,r%generic_window_work,r%cache_work, &
      r%available,r%reference_cache_used,trim(r%stage)
    if(r%available)then
      write(*,'(a,12es46.36e4)')label//'_COORD',r%coordinate%height,r%coordinate%height_error,r%coordinate%birth_day, &
        r%coordinate%birth_error,r%coordinate%root_age,r%coordinate%root_error,r%coordinate%front_derivative,r%coordinate%derivative_error, &
        r%coordinate%root_scale,r%coordinate%scale_error,u,0._real128
      write(*,'(a,es27.17e4,es46.36e4)')label//'_INCREMENT',r%reference_increment,r%increment_error
      write(*,'(a,3es27.17e4,3es46.36e4)')label//'_VALUE',r%coordinate_phi,r%coordinate_darcy,r%coordinate_rate,r%phi_error,r%darcy_error,r%rate_error
    else
      call require(r%coordinate_rate==0.and.r%rate_error==0.and.r%reference_increment==0,'no partial source value')
    endif
  end subroutine
  subroutine require(valid,label)
    logical,intent(in)::valid
    character(*),intent(in)::label
    if(.not.valid)then
      write(*,*)'REFERENCE_CACHE_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
