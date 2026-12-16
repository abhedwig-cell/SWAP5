! Composition of existing fixed phenology, table, canopy and root owners.
! No file/calendar, hydraulic solver, commit authority or additional state.
module mod_crop_fixed_forcing_view
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_crop_fixed_phenology,only:fixed_crop_parameters_t,fixed_crop_state_t,initialize_fixed_crop,FIXED_CROP_OK
  use mod_wofost_rate_table,only:wofost_rate_table_t,construct_wofost_rate_table,WOFOST_RATE_TABLE_OK
  use mod_crop_et_canopy_view_provider,only:crop_et_canopy_parameters_t,crop_et_canopy_state_view_t, &
    crop_et_canopy_forcing_t,crop_et_canopy_view_t,crop_et_canopy_diagnostics_t, &
    construct_crop_et_canopy_parameters,evaluate_crop_et_canopy_view,CROP_ET_CANOPY_OK
  use mod_crop_root_depth_dvs,only:evaluate_crop_root_depth_dvs,CROP_ROOT_DEPTH_DVS_OK
  use mod_crop_root_profile_static,only:materialize_static_root_profile,CROP_ROOT_PROFILE_OK
  implicit none
  private
  integer,parameter,public::FIXED_FORCING_OK=0,FIXED_FORCING_INVALID=1
  type,public::fixed_crop_forcing_parameters_t
    private
    logical::initialized=.false.
    type(fixed_crop_parameters_t)::development
    type(wofost_rate_table_t)::leaf_area,root_depth,root_density
    type(crop_et_canopy_parameters_t)::canopy
    real(real64)::maximum_root_depth_cm=0d0,canopy_capacity_per_lai_cm=0d0
  contains
    procedure::ready=>parameters_ready
    procedure::phenology=>phenology_parameters
  end type
  type,public::fixed_crop_forcing_view_t
    logical::valid=.false.
    real(real64)::development_stage=0d0,leaf_area_index=0d0,root_depth_cm=0d0,canopy_capacity_cm=0d0
    integer::rooted_nodes=0
    real(real64),allocatable::cumulative_root_fraction(:)
    type(crop_et_canopy_view_t)::canopy
  end type
  public::construct_fixed_crop_forcing_parameters,evaluate_fixed_crop_forcing_view
contains
  logical function parameters_ready(self)result(ok)
    class(fixed_crop_forcing_parameters_t),intent(in)::self
    ok=self%initialized.and.self%leaf_area%ready().and.self%root_depth%ready().and. &
      self%root_density%ready().and.self%canopy%ready()
  end function
  function phenology_parameters(self)result(p)
    class(fixed_crop_forcing_parameters_t),intent(in)::self
    type(fixed_crop_parameters_t)::p
    p=self%development
  end function
  subroutine construct_fixed_crop_forcing_parameters(development,maximum_root_depth_cm,capacity_per_lai_cm, &
      kdir,kdif,cftb_x,cftb_y,laitb_x,laitb_y,rdtb_x,rdtb_y,rdctb_x,rdctb_y,p,status)
    type(fixed_crop_parameters_t),intent(in)::development
    real(real64),intent(in)::maximum_root_depth_cm,capacity_per_lai_cm,kdir,kdif
    real(real64),intent(in)::cftb_x(:),cftb_y(:),laitb_x(:),laitb_y(:),rdtb_x(:),rdtb_y(:),rdctb_x(:),rdctb_y(:)
    type(fixed_crop_forcing_parameters_t),intent(out)::p
    integer,intent(out)::status
    type(fixed_crop_state_t)::initial
    type(fixed_crop_forcing_parameters_t)::candidate
    integer::s
    p=fixed_crop_forcing_parameters_t();status=FIXED_FORCING_INVALID
    call initialize_fixed_crop(development,initial,s);if(s/=FIXED_CROP_OK)return
    if(.not.all(ieee_is_finite([maximum_root_depth_cm,capacity_per_lai_cm])))return
    if(maximum_root_depth_cm<=0d0.or.capacity_per_lai_cm<0d0.or.capacity_per_lai_cm>.5d0)return
    if(.not.table_domain(laitb_x,laitb_y,2d0,12d0))return
    if(.not.table_domain(rdtb_x,rdtb_y,2d0,5000d0))return
    if(.not.table_domain(rdctb_x,rdctb_y,1d0,1d0))return
    call construct_wofost_rate_table(laitb_x,laitb_y,candidate%leaf_area,s);if(s/=WOFOST_RATE_TABLE_OK)return
    call construct_wofost_rate_table(rdtb_x,rdtb_y,candidate%root_depth,s);if(s/=WOFOST_RATE_TABLE_OK)return
    call construct_wofost_rate_table(rdctb_x,rdctb_y,candidate%root_density,s);if(s/=WOFOST_RATE_TABLE_OK)return
    call construct_crop_et_canopy_parameters(kdir,kdif,cftb_x,cftb_y,.false.,candidate%canopy,s)
    if(s/=CROP_ET_CANOPY_OK)return
    candidate%development=development;candidate%maximum_root_depth_cm=maximum_root_depth_cm
    candidate%canopy_capacity_per_lai_cm=capacity_per_lai_cm;candidate%initialized=.true.
    p=candidate;status=FIXED_FORCING_OK
  end subroutine
  logical function table_domain(x,y,xmax,ymax)result(ok)
    real(real64),intent(in)::x(:),y(:),xmax,ymax
    ok=.false.
    if(size(x)<1.or.size(y)/=size(x))return
    if(.not.all(ieee_is_finite(x)).or..not.all(ieee_is_finite(y)))return
    ok=all(x>=0d0).and.all(x<=xmax).and.all(y>=0d0).and.all(y<=ymax)
  end function
  subroutine evaluate_fixed_crop_forcing_view(p,state,emerged,zbotcp,view,status)
    type(fixed_crop_forcing_parameters_t),intent(in)::p
    type(fixed_crop_state_t),intent(in)::state
    logical,intent(in)::emerged
    real(real64),intent(in)::zbotcp(:)
    type(fixed_crop_forcing_view_t),intent(out)::view
    integer,intent(out)::status
    type(fixed_crop_forcing_view_t)::candidate
    type(crop_et_canopy_state_view_t)::canopy_state
    type(crop_et_canopy_forcing_t)::canopy_forcing
    type(crop_et_canopy_diagnostics_t)::d
    integer::s
    view=fixed_crop_forcing_view_t();status=FIXED_FORCING_INVALID
    if(.not.p%ready())return
    if(emerged)then
      if(.not.state%initialized.or..not.ieee_is_finite(state%development_stage))return
      if(state%development_stage<0d0.or.state%development_stage>2d0)return
      candidate%development_stage=state%development_stage
      call p%leaf_area%evaluate(state%development_stage,candidate%leaf_area_index,s);if(s/=WOFOST_RATE_TABLE_OK)return
      call evaluate_crop_root_depth_dvs(p%root_depth,state%development_stage,p%maximum_root_depth_cm, &
        candidate%root_depth_cm,s);if(s/=CROP_ROOT_DEPTH_DVS_OK)return
      call materialize_static_root_profile(p%root_density,zbotcp,p%maximum_root_depth_cm,candidate%root_depth_cm, &
        candidate%rooted_nodes,candidate%cumulative_root_fraction,s);if(s/=CROP_ROOT_PROFILE_OK)return
      candidate%canopy_capacity_cm=p%canopy_capacity_per_lai_cm*candidate%leaf_area_index
    endif
    canopy_state%crop_emerged=emerged;canopy_state%development_stage=candidate%development_stage
    canopy_state%leaf_area_index=candidate%leaf_area_index
    call evaluate_crop_et_canopy_view(p%canopy,canopy_state,canopy_forcing,candidate%canopy,d)
    if(d%status/=CROP_ET_CANOPY_OK.or..not.d%result_produced)return
    candidate%valid=.true.;view=candidate;status=FIXED_FORCING_OK
  end subroutine
end module
