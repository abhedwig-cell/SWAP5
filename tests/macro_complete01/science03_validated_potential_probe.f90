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
  type(pooled_potential_partition_report_t)::partition,refused
  type(pooled_potential_report_t)::potential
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
  physical%conductivity_cm_per_day=100d0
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
  call prepare_pooled_potential_source_owner(state,config,physical,owner,prepared_owner,cap,validated_crossings=.true.)
  call require(prepared_owner%available,'owned preparation')
  write(*,'(a,i10)')'POTENTIAL_PREP ',owner%work_used()
  if(trim(mode)=='guards')then
    badstate=state;badstate%material_history%lineage_id=badstate%material_history%lineage_id+1
    call evaluate_owned_pooled_potential(owner,badstate,config,physical,1,2.e-15_real128,potential)
    call require(.not.potential%available.and.potential%stage=='candidate-owner','candidate guard')
    badphysical=physical;badphysical%conductivity_cm_per_day(1)=2
    call evaluate_owned_pooled_potential(owner,state,config,badphysical,1,2.e-15_real128,potential)
    call require(.not.potential%available.and.potential%stage=='physical-owner','physical guard')
    badconfig=config;badconfig%source_rule_identity=badconfig%source_rule_identity+1
    call evaluate_owned_pooled_potential(owner,state,badconfig,physical,1,2.e-15_real128,potential)
    call require(.not.potential%available.and.potential%stage=='physical-owner','config guard')
    call evaluate_owned_pooled_potential(owner,state,config,physical,2,2.e-15_real128,potential)
    call require(.not.potential%available.and.potential%stage=='curve-family','unsupported node guard')
    call evaluate_owned_pooled_potential(owner,state,config,physical,1,-1._real128,potential)
    call require(.not.potential%available,'tolerance guard')
    write(*,'(a,i10)')'POTENTIAL_GUARDS ',owner%work_used()
    goto 800
  endif
  call evaluate_owned_pooled_potential(owner,state,config,physical,1,2.e-15_real128,potential)
  write(*,'(a,7i10,l3,1x,a)')'POTENTIAL ',potential%status,potential%work_used,owner%work_used(),potential%regions,potential%panels, &
    potential%panel_attempts,potential%curve_work,potential%available,trim(potential%stage)
  write(*,'(a,l3,3i8)')'POTENTIAL_VALIDATED ',potential%validated_crossings,potential%derivative_intervals,potential%contractions
  write(*,'(a,6es46.36e4)')'POTENTIAL_ROOTS ',potential%root_bracket,potential%derivative_lower
  if(potential%available)then
    write(*,'(a,4es46.36e4)')'POTENTIAL_VALUES ',potential%value_cm_per_day,potential%error_cm_per_day
    write(*,'(a,4es27.17e4)')'POTENTIAL_CLOCKS ',potential%current_reference,potential%current_reference_error
    call require(sum(potential%error_cm_per_day)<=2.e-15_real128,'dimensional potential error target')
  else
    call require(all(potential%value_cm_per_day==0).and.all(potential%error_cm_per_day==0),'no partial potential')
    call require(all(potential%current_reference==0).and.all(potential%current_reference_error==0),'no partial clocks')
  endif
  if(trim(mode)=='budget')then
    call require(.not.potential%available.and.potential%status==2.and..not.owner%ready(),'genuine late refusal')
    call evaluate_owned_pooled_potential(owner,state,config,physical,1,2.e-15_real128,potential)
    call require(.not.potential%available.and.potential%status==2.and..not.owner%ready(),'exhausted owner cannot reset')
  endif
800 continue
  if(trim(mode)=='fresh-final')then
    call evaluate_owned_pooled_potential(owner,state,config,physical,1,2.e-15_real128,potential)
    write(*,'(a,3i10,l3,1x,a)')'POTENTIAL_FRESH_FINAL ',potential%status,potential%work_used,owner%work_used(),potential%available,trim(potential%stage)
    call require(.not.potential%available.and.potential%status==2.and..not.owner%ready(),'fresh same-state budget refusal')
    call require(all(potential%value_cm_per_day==0).and.all(potential%current_reference==0),'no partial fresh packet')
  endif
  call require(owner%work_used()<=cap+1,'same budget')
  call require(state%same_values(before),'unchanged physical state')
  call encode_macropore_material_words(state,after,ok)
  call require(ok.and.all(after==words),'native bytes unchanged')
  open(newunit=unit,file='own-component.bin',access='stream',form='unformatted',status='new');write(unit)after;close(unit)
contains
  subroutine require(valid,label)
    logical,intent(in)::valid
    character(*),intent(in)::label
    if(.not.valid)then
      write(*,*)'NATIVE_POTENTIAL_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
