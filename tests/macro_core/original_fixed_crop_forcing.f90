! Selected original input fixture. Physical algorithms stay in existing modules.
module original_fixed_crop_forcing
  use,intrinsic::iso_fortran_env,only:int64,real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_crop_fixed_forcing_view
  use mod_crop_fixed_phenology,only:fixed_crop_parameters_t,fixed_crop_state_t,initialize_fixed_crop,propose_fixed_crop_day,FIXED_CROP_OK
  use mod_swap_daily_weather_file_adapter,only:swap_daily_weather_record_t,read_swap_daily_weather_file, &
    swap_weather_calendar_day,swap_weather_calendar_year,SWAP_WEATHER_FILE_OK
  use mod_root_water_uptake_process,only:root_water_uptake_parameters_t
  implicit none
  private
  type,public::original_fixed_crop_forcing_t
    type(fixed_crop_forcing_parameters_t)::parameters
    type(fixed_crop_state_t)::crop
    type(root_water_uptake_parameters_t)::roots
    real(real64)::initial_canopy_storage_cm=0d0
    integer::epoch_day=0
    integer::maximum_completed_days=1
    character(:),allocatable::weather_prefix
  end type
  public::read_original_fixed_crop_forcing,resolve_original_fixed_crop_day
contains
  subroutine read_original_fixed_crop_forcing(path,weather_prefix,legacy_origin,forcing,status)
    character(*),intent(in)::path,weather_prefix
    real(real64),intent(in)::legacy_origin
    type(original_fixed_crop_forcing_t),intent(out)::forcing
    integer,intent(out)::status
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
    if(any(header(1:12)/=[1_int64,232_int64,1_int64,0_int64,1_int64,0_int64,0_int64,0_int64,3_int64,0_int64,0_int64,1_int64]))return
    development%development_mode=int(header(1));development%cycle_days=int(header(2));development%base_temperature_c=v(11)
    call construct_fixed_crop_forcing_parameters(development,v(1),v(4),v(2),v(3), &
      cf(1,:),cf(2,:),leaf(1,:),leaf(2,:),depth(1,:),depth(2,:),density(1,:),density(2,:),forcing%parameters,s)
    if(s/=FIXED_FORCING_OK)return
    call initialize_fixed_crop(forcing%parameters%phenology(),forcing%crop,s);if(s/=FIXED_CROP_OK)return
    forcing%roots%hlim3h=v(6);forcing%roots%hlim3l=v(7);forcing%roots%hlim4=v(8)
    forcing%roots%adcrh=v(9);forcing%roots%adcrl=v(10);forcing%roots%empirical_oxygen_enabled=.false.
    forcing%initial_canopy_storage_cm=v(5)
    forcing%epoch_day=swap_weather_calendar_day(1899,12,31)+int(legacy_origin)
    forcing%weather_prefix=weather_prefix;status=0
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
  subroutine resolve_original_fixed_crop_day(forcing,time,zbotcp,view,etref,status)
    type(original_fixed_crop_forcing_t),intent(inout)::forcing
    real(real64),intent(in)::time,zbotcp(:)
    type(fixed_crop_forcing_view_t),intent(out)::view
    real(real64),intent(out)::etref
    integer,intent(out)::status
    type(fixed_crop_state_t)::current,candidate
    type(swap_daily_weather_record_t)::record
    real(real64)::temperature,previous_et
    integer::target,j,s
    view=fixed_crop_forcing_view_t();status=1;etref=0d0
    if(.not.ieee_is_finite(time))return
    if(forcing%maximum_completed_days<0.or.forcing%maximum_completed_days>2)return
    if(time<0d0.or.time>=real(forcing%maximum_completed_days+1,real64))return
    target=floor(time)
    ! Explicit selected first-crop fixture scope; no silent rotation/harvest.
    if(target<0.or.target>forcing%maximum_completed_days.or.target<forcing%crop%completed_days)return
    current=forcing%crop
    do j=current%completed_days,target-1
      call read_day(forcing,j,record,temperature,previous_et,s);if(s/=0)return
      call propose_fixed_crop_day(forcing%parameters%phenology(),current,temperature,candidate,s)
      if(s/=FIXED_CROP_OK)return
      current=candidate
    enddo
    call read_day(forcing,target,record,temperature,etref,s);if(s/=0)return
    call evaluate_fixed_crop_forcing_view(forcing%parameters,current,.true.,zbotcp,view,s)
    if(s/=FIXED_FORCING_OK)return
    forcing%crop=current;status=0
  end subroutine
end module
