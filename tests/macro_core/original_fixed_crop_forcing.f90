! Selected original input fixture. Physical algorithms stay in existing modules.
module original_fixed_crop_forcing
  use,intrinsic::iso_fortran_env,only:int64,real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_crop_fixed_forcing_view
  use mod_crop_fixed_phenology,only:fixed_crop_parameters_t,fixed_crop_state_t,initialize_fixed_crop,propose_fixed_crop_day,FIXED_CROP_OK
  use mod_swap_daily_weather_file_adapter,only:swap_daily_weather_record_t,read_swap_daily_weather_file, &
    swap_weather_calendar_day,swap_weather_calendar_year,SWAP_WEATHER_FILE_OK
  use mod_root_water_uptake_process,only:root_water_uptake_parameters_t
  use mod_crop_prescribed_fixed_calendar
  use mod_crop_rotation_calendar,only:crop_calendar_t,initialize_crop_calendar,CROP_CAL_OK
  implicit none
  private
  public::original_fixed_crop_harvest_boundary
  type,public::original_fixed_crop_forcing_t
    type(fixed_crop_forcing_parameters_t)::parameters
    type(fixed_crop_state_t)::crop
    type(root_water_uptake_parameters_t)::roots
    real(real64)::initial_canopy_storage_cm=0d0
    integer::epoch_day=0
    type(prescribed_fixed_calendar_t)::plan
    type(root_water_uptake_parameters_t),allocatable::crop_roots(:)
    character(:),allocatable::weather_prefix
  end type
  public::read_original_fixed_crop_forcing,resolve_original_fixed_crop_day
contains
  recursive subroutine read_original_fixed_crop_forcing(path,weather_prefix,legacy_origin,forcing,status,calendar_path,second_path)
    character(*),intent(in)::path,weather_prefix
    real(real64),intent(in)::legacy_origin
    type(original_fixed_crop_forcing_t),intent(out)::forcing
    integer,intent(out)::status
    character(*),optional,intent(in)::calendar_path,second_path
    type(original_fixed_crop_forcing_t)::second
    type(crop_calendar_t)::calendar
    integer(int64)::periods(4)
    integer(int64)::header(16)
    real(real64)::v(11)
    real(real64),allocatable::cf(:,:),leaf(:,:),depth(:,:),density(:,:)
    type(fixed_crop_parameters_t)::development
    integer::u,s
    forcing=original_fixed_crop_forcing_t();status=1
    open(newunit=u,file=path,access='stream',form='unformatted',status='old',action='read',iostat=s)
    if(s/=0)return
    read(u,iostat=s)header,v
    if(s/=0)then;close(u);return;endif
    if(any(header(13:16)<1).or.any(header(13:16)>1000))then;close(u);return;endif
    allocate(cf(2,header(13)),leaf(2,header(14)),depth(2,header(15)),density(2,header(16)))
    read(u,iostat=s)cf,leaf,depth,density;close(u);if(s/=0)return
    if(header(2)<1.or.header(2)>366)return
    if(header(1)/=1.or.any(header(3:12)/=[1_int64,0_int64,1_int64,0_int64,0_int64,0_int64,3_int64,0_int64,0_int64,1_int64]))return
    development%development_mode=int(header(1));development%cycle_days=int(header(2));development%base_temperature_c=v(11)
    call construct_fixed_crop_forcing_parameters(development,v(1),v(4),v(2),v(3), &
      cf(1,:),cf(2,:),leaf(1,:),leaf(2,:),depth(1,:),depth(2,:),density(1,:),density(2,:),forcing%parameters,s)
    if(s/=FIXED_FORCING_OK)return
    call initialize_fixed_crop(forcing%parameters%phenology(),forcing%crop,s);if(s/=FIXED_CROP_OK)return
    forcing%roots%hlim3h=v(6);forcing%roots%hlim3l=v(7);forcing%roots%hlim4=v(8)
    forcing%roots%adcrh=v(9);forcing%roots%adcrl=v(10);forcing%roots%empirical_oxygen_enabled=.false.
    forcing%initial_canopy_storage_cm=v(5)
    forcing%epoch_day=swap_weather_calendar_day(1899,12,31)+int(legacy_origin)
    forcing%weather_prefix=weather_prefix
    if(present(calendar_path).neqv.present(second_path))return
    if(present(calendar_path))then
      open(newunit=u,file=calendar_path,access='stream',form='unformatted',status='old',action='read',iostat=s)
      if(s/=0)return
      read(u,iostat=s)periods;close(u);if(s/=0)return
      call read_original_fixed_crop_forcing(second_path,weather_prefix,legacy_origin,second,s)
      if(s/=0)return
      call initialize_crop_calendar(real(periods(1:4:2),real64),real(periods(2:4:2),real64),calendar,s)
      if(s/=CROP_CAL_OK)return
      call construct_prescribed_fixed_calendar(calendar,[forcing%parameters,second%parameters],forcing%plan,s)
      if(s/=0)return
      forcing%crop_roots=[forcing%roots,second%roots]
    else
      call initialize_crop_calendar([real(forcing%epoch_day,real64)], &
        [real(forcing%epoch_day+int(header(2))-1,real64)],calendar,s)
      if(s/=CROP_CAL_OK)return
      call construct_prescribed_fixed_calendar(calendar,[forcing%parameters],forcing%plan,s)
      if(s/=0)return
      forcing%crop_roots=[forcing%roots]
    endif
    status=0
  end subroutine
  subroutine read_day(forcing,model_day,record,mean_temperature,etref,status)
    type(original_fixed_crop_forcing_t),intent(in)::forcing
    integer,intent(in)::model_day
    type(swap_daily_weather_record_t),intent(out)::record
    real(real64),intent(out)::mean_temperature,etref
    integer,intent(out)::status
    integer::ordinal,year,month,day
    real(real64)::native_day,tmin,tmax,rain
    logical::ok
    character(4)::suffix
    ordinal=forcing%epoch_day+model_day;year=swap_weather_calendar_year(ordinal)
    month=1
    do while(month<12)
      if(ordinal<swap_weather_calendar_day(year,month+1,1))exit
      month=month+1
    enddo
    day=ordinal-swap_weather_calendar_day(year,month,1)+1
    write(suffix,'(a,i3.3)')'.',mod(year,1000)
    call read_swap_daily_weather_file(forcing%weather_prefix//suffix,year,month,day,record,status)
    if(status/=SWAP_WEATHER_FILE_OK)return
    call record%values(native_day,tmin,tmax,rain,etref,ok)
    if(.not.ok)then;status=1;return;endif
    mean_temperature=.5d0*(tmin+tmax);status=0
  end subroutine
  subroutine original_fixed_crop_harvest_boundary(forcing,time,zbotcp,due,status)
    type(original_fixed_crop_forcing_t),intent(in)::forcing
    real(real64),intent(in)::time,zbotcp(:)
    logical,intent(out)::due
    integer,intent(out)::status
    type(prescribed_fixed_day_view_t)::prior
    due=.false.;status=1
    if(.not.ieee_is_finite(time))return
    if(time<1d0.or.time/=anint(time))then;status=0;return;endif
    call forcing%plan%evaluate_day(real(forcing%epoch_day,real64)+time-1d0,zbotcp,prior,status)
    if(status/=0.or..not.prior%valid)return
    due=prior%last_day;status=0
  end subroutine
  subroutine resolve_original_fixed_crop_day(forcing,time,zbotcp,view,etref,status)
    type(original_fixed_crop_forcing_t),intent(inout)::forcing
    real(real64),intent(in)::time,zbotcp(:)
    type(fixed_crop_forcing_view_t),intent(out)::view
    real(real64),intent(out)::etref
    integer,intent(out)::status
    type(fixed_crop_state_t)::current,candidate
    type(prescribed_fixed_day_view_t)::day_view
    type(swap_daily_weather_record_t)::record
    real(real64)::temperature,previous_et
    integer::target,j,s
    view=fixed_crop_forcing_view_t();status=1;etref=0d0
    if(.not.ieee_is_finite(time))return
    if(time<0d0.or.time>10000d0)return
    target=floor(time)
    if(target<0.or.target<forcing%crop%completed_days)return
    call forcing%plan%evaluate_day(real(forcing%epoch_day+target,real64),zbotcp,day_view,s)
    if(s/=0.or..not.day_view%valid)return
    call read_day(forcing,target,record,temperature,etref,s);if(s/=0)return
    view=day_view%forcing
    if(day_view%crop_active)forcing%roots=forcing%crop_roots(day_view%crop_index)
    ! Compatibility cursor is fixture-only. Physical forcing is reconstructed
    ! by the production read-only plan, independently of this cursor/TSUM.
    forcing%crop%completed_days=target
    forcing%crop%development_stage=view%development_stage
    status=0
  end subroutine
end module
