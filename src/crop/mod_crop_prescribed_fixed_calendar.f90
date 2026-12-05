! Read-only physical forcing view of an existing prescribed crop calendar.
! No hydraulic/biological commit owner, file reader or mutable restart state.
module mod_crop_prescribed_fixed_calendar
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_crop_rotation_calendar,only:crop_calendar_t,CROP_CAL_OK,CROP_CAL_OUTSIDE
  use mod_crop_fixed_forcing_view,only:fixed_crop_forcing_parameters_t,fixed_crop_forcing_view_t, &
    evaluate_fixed_crop_forcing_view,FIXED_FORCING_OK
  use mod_crop_fixed_phenology,only:fixed_crop_parameters_t,fixed_crop_state_t, &
    initialize_fixed_crop,propose_fixed_crop_day,FIXED_CROP_OK
  implicit none
  private
  integer,parameter,public::PRESCRIBED_FIXED_OK=0,PRESCRIBED_FIXED_INVALID=1
  type,public::prescribed_fixed_calendar_t
    private
    type(crop_calendar_t)::calendar
    type(fixed_crop_forcing_parameters_t),allocatable::crops(:)
    real(real64),allocatable::starts(:),ends(:)
  contains
    procedure::ready=>calendar_ready
    procedure::evaluate_day=>evaluate_calendar_day
  end type
  type,public::prescribed_fixed_day_view_t
    logical::valid=.false.,crop_active=.false.,first_day=.false.,last_day=.false.
    integer::crop_index=0,completed_crop_days=0
    real(real64)::day=0d0
    type(fixed_crop_forcing_view_t)::forcing
  end type
  public::construct_prescribed_fixed_calendar
contains
  logical function calendar_ready(self)result(ok)
    class(prescribed_fixed_calendar_t),intent(in)::self
    ok=self%calendar%ready().and.allocated(self%crops).and.allocated(self%starts).and.allocated(self%ends)
  end function
  subroutine construct_prescribed_fixed_calendar(calendar,crops,plan,status)
    type(crop_calendar_t),intent(in)::calendar
    type(fixed_crop_forcing_parameters_t),intent(in)::crops(:)
    type(prescribed_fixed_calendar_t),intent(out)::plan
    integer,intent(out)::status
    type(fixed_crop_parameters_t)::development
    real(real64),allocatable::starts(:),ends(:)
    logical::available
    integer::i
    plan=prescribed_fixed_calendar_t();status=PRESCRIBED_FIXED_INVALID
    call calendar%snapshot_periods(starts,ends,available)
    if(.not.available)return
    if(size(crops)/=size(starts))return
    if(any(starts>1d7).or.any(ends>1d7))return
    if(any(starts/=anint(starts)).or.any(ends/=anint(ends)))return
    if(any(ends-starts>10000d0))return
    do i=1,size(crops)
      if(.not.crops(i)%ready())return
      development=crops(i)%phenology()
      ! Only source IDEV1 physical forcing is reconstructible without air
      ! temperature history. TSUM is deliberately not exposed by this view.
      if(development%development_mode/=1)return
    enddo
    plan%calendar=calendar;plan%crops=crops;plan%starts=starts;plan%ends=ends
    status=PRESCRIBED_FIXED_OK
  end subroutine
  subroutine evaluate_calendar_day(self,time,zbotcp,view,status)
    class(prescribed_fixed_calendar_t),intent(in)::self
    real(real64),intent(in)::time,zbotcp(:)
    type(prescribed_fixed_day_view_t),intent(out)::view
    integer,intent(out)::status
    type(prescribed_fixed_day_view_t)::candidate
    type(fixed_crop_state_t)::state,next
    type(fixed_crop_parameters_t)::development
    integer::index,s,j,age
    logical::active,begins
    real(real64)::day
    view=prescribed_fixed_day_view_t();status=PRESCRIBED_FIXED_INVALID
    if(.not.self%ready())return
    if(.not.ieee_is_finite(time))return
    if(time<1d0.or.time>1d7)return
    day=real(floor(time),real64)
    call self%calendar%select_at(day,index,active,begins,s)
    if(s/=CROP_CAL_OK.and.s/=CROP_CAL_OUTSIDE)return
    candidate%day=day;candidate%crop_active=active;candidate%crop_index=index
    if(active)then
      age=int(day-self%starts(index));development=self%crops(index)%phenology()
      call initialize_fixed_crop(development,state,s);if(s/=FIXED_CROP_OK)return
      ! Identical source recurrence, including min(DVS,2), avoids replacing
      ! repeated source addition with a distinct closed-form rounding rule.
      do j=1,age
        call propose_fixed_crop_day(development,state,development%base_temperature_c,next,s)
        if(s/=FIXED_CROP_OK)return
        state=next
      enddo
      call evaluate_fixed_crop_forcing_view(self%crops(index),state,.true.,zbotcp,candidate%forcing,s)
      if(s/=FIXED_FORCING_OK)return
      candidate%completed_crop_days=age;candidate%first_day=begins
      candidate%last_day=day==self%ends(index)
    else
      ! Existing canopy view owns bare-soil cover/crop-factor semantics.
      call evaluate_fixed_crop_forcing_view(self%crops(1),state,.false.,zbotcp,candidate%forcing,s)
      if(s/=FIXED_FORCING_OK)return
    endif
    candidate%valid=.true.;view=candidate;status=PRESCRIBED_FIXED_OK
  end subroutine
end module
