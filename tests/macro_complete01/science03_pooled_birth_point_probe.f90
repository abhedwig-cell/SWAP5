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
  integer(int64),allocatable::words(:),after(:)
  integer::unit,bytes,cap,node,paid,panels,uses,stage,status,id,j,k
  real(real64)::gwl,remainder
  real(real128)::coordinate_error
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
  call prepare_pooled_birth_point_source_owner(state,config,physical,owner,prepared_owner,cap)
  call require(prepared_owner%available.and.owner%ready(),'owned full-profile preparation')
  write(*,'(a,i10)')'POINT_OWNER_PREP ',owner%work_used()
  if(trim(mode)=='guards')then
    badstate=state;badstate%material_history%lineage_id=badstate%material_history%lineage_id+1
    call evaluate_owned_pooled_point(owner,badstate,config,physical,1,2,real(.1d0,real128),0._real128,failed)
    call require(.not.failed%available.and.failed%stage=='candidate-owner','foreign lineage refused')
    badphysical=physical;badphysical%conductivity_cm_per_day(1)=2
    call evaluate_owned_pooled_point(owner,state,config,badphysical,1,2,real(.1d0,real128),0._real128,failed)
    call require(.not.failed%available.and.failed%stage=='physical-owner','foreign hydraulic view refused')
    badconfig=config;badconfig%source_rule_identity=badconfig%source_rule_identity+1
    call evaluate_owned_pooled_point(owner,state,badconfig,physical,1,2,real(.1d0,real128),0._real128,failed)
    call require(.not.failed%available.and.failed%stage=='physical-owner','foreign configuration refused')
  endif
  id=2;if(trim(mode)=='old-material')id=1
  coordinate_error=0;if(trim(mode)=='coordinate')coordinate_error=5.e-17_real128
  if(trim(mode)=='fallback')then
    call evaluate_owned_pooled_point(owner,state,config,physical,1,1,real(.3d0,real128),0._real128,point)
  else
    call evaluate_owned_pooled_point(owner,state,config,physical,1,id,real(.1d0,real128),coordinate_error,point)
  endif
  write(*,'(a,3i10,2l3,1x,a)')'POINT_OWNER_RESULT ',point%status,point%work_used,owner%work_used(),point%available,owner%ready(),trim(point%stage)
  if(point%available)then
    write(*,'(a,3es27.17,3es46.36e4,i6)')'POINT_POTENTIAL ',point%point%phi,point%point%darcy,point%point%rate, &
      point%point%phi_error,point%point%darcy_error,point%point%rate_error,point%point%winner
    write(*,'(a,es27.17,es46.36e4)')'POINT_INCREMENT ',point%reference_increment,point%increment_error
    write(*,'(a,2i10)')'BIRTH_WORK ',point%birth_chart_work,point%generic_window_work
    write(*,'(a,2es27.17,4es46.36e4)')'POINT_REFERENCE ',point%reference_now,point%reference_birth,point%now_error,point%birth_error, &
      point%activation_day,point%activation_error
    write(*,'(a,13es27.17)')'POINT_LAW ',point%law%wall,point%law%smax,point%law%alpha,point%law%theta_deficit, &
      point%law%moisture_range,point%law%age,point%law%gap,point%law%parallel,point%law%shape,point%law%nominal, &
      point%law%conductivity,point%law%diameter,point%law%head_difference
    write(*,'(a,6es46.36e4)')'POINT_ERRORS ',point%law_errors%wall,point%law_errors%theta_deficit,point%law_errors%moisture_range, &
      point%law_errors%age,point%law_errors%gap,point%law_errors%head_difference
    if(trim(mode)=='switch')then
      ! Separate arithmetic control; it is not a changed hydraulic source
      ! view accepted by the owner. Its three point visits are counted below.
      switch_law=point%law;switch_errors=point%law_errors
      switch_law%conductivity=switch_law%conductivity*point%point%phi/point%point%darcy
      call evaluate_bounded_material_point(switch_law,switch_errors,switch_bound,20000-owner%work_used())
      call require(switch_bound%available.and.switch_bound%winner==0,'uncertain max switch')
      call evaluate_bounded_material_point(switch_law,switch_errors,invalid_bound,0)
      call require(.not.invalid_bound%available.and.invalid_bound%work_used==1.and.invalid_bound%status==2.and. &
        invalid_bound%rate==0,'arithmetic zero-budget refusal')
      switch_errors%age=-1
      call evaluate_bounded_material_point(switch_law,switch_errors,invalid_bound,20000-owner%work_used()-2)
      call require(.not.invalid_bound%available.and.invalid_bound%work_used==1.and.invalid_bound%rate==0,'negative uncertainty refused')
      call require(owner%work_used()+3<=20000,'source plus independent arithmetic control visits')
      write(*,'(a,es27.17,3es27.17,3es46.36e4,2i10)')'POINT_SWITCH ',switch_law%conductivity, &
        switch_bound%phi,switch_bound%darcy,switch_bound%rate,switch_bound%phi_error,switch_bound%darcy_error, &
        switch_bound%rate_error,switch_bound%winner,owner%work_used()+3
    endif
    if(cap==20000)then
      call evaluate_owned_pooled_point(owner,state,config,physical,1,2,real(.2d0,real128),0._real128,failed)
      call require(failed%available,'second distinct point fits same source cap')
      write(*,'(a,2i10,3es27.17,3es46.36e4)')'WINDOW_SECOND ',failed%work_used,owner%work_used(), &
        failed%point%phi,failed%point%darcy,failed%point%rate,failed%point%phi_error,failed%point%darcy_error,failed%point%rate_error
      if(trim(mode)/='old-material')then
        call evaluate_owned_pooled_point(owner,state,config,physical,1,2,real(.3d0,real128),0._real128,retry)
        call require(retry%available,'third distinct point fits same source cap')
        write(*,'(a,2i10,3es27.17,3es46.36e4)')'BIRTH_THIRD ',retry%work_used,owner%work_used(), &
          retry%point%phi,retry%point%darcy,retry%point%rate,retry%point%phi_error,retry%point%darcy_error,retry%point%rate_error
      endif
    endif
  else
    call require(point%point%rate==0.and.point%reference_now==0,'no partial point source')
  endif
  call require(state%same_values(before),'original physical state exact')
  call encode_macropore_material_words(state,after,ok)
  call require(ok.and.all(after==words),'native owner exact')
  open(newunit=unit,file='own-component.bin',access='stream',form='unformatted',status='new');write(unit)after;close(unit)
contains
  subroutine require(valid,label)
    logical,intent(in)::valid
    character(*),intent(in)::label
    if(.not.valid)then
      write(*,*)'POINT_SOURCE_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
