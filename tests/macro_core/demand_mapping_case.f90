! Actual first original forcing through existing process owners, no soil step.
program demand_mapping_case
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_swap_daily_weather_file_adapter
  use mod_swap_detailed_rain_file_adapter
  use mod_reference_et_demand_process
  use mod_rutter_interception_process
  use mod_restricted_surface_evaporation
  implicit none
  type(daily_atmospheric_demand_parameters_t)::parameters
  type(traditional_pm_weather_t)::weather
  type(reference_et_demand_canopy_view_t)::canopy
  type(reference_et_demand_parameters_t)::restricted_parameters
  type(reference_et_demand_forcing_t)::forcing
  type(reference_et_demand_result_t)::dry
  type(traditional_pm_daily_result_t)::wet
  type(reference_et_demand_diagnostics_t)::et_diagnostics
  type(rutter_state_t)::rutter_state
  type(rutter_interval_input_t)::rutter_input
  type(rutter_interval_result_t)::rutter_result
  type(rutter_diagnostics_t)::rutter_diagnostics
  type(boesten_evaporation_parameters_t)::boesten_parameters
  type(boesten_evaporation_state_t)::boesten_state
  type(boesten_evaporation_forcing_t)::boesten_forcing
  type(boesten_evaporation_result_t)::boesten_result
  type(swap_daily_weather_record_t)::record
  type(swap_detailed_rain_series_t)::rain
  integer(int64)::header(8),request_header(8)
  real(real64)::v(21),request(18),original(12),reference_mm,gross,until,tmin,tmax,daily_rain,actual(12),day
  integer::u,status,i
  logical::available
  character(:),allocatable::weather_bytes
  integer::weather_day
  character(1024)::mode,packet,request_path,surface_path,rain_first,rain_second,meteo,output
  call get_command_argument(1,mode);call get_command_argument(2,packet);call get_command_argument(3,request_path)
  call get_command_argument(4,surface_path);call get_command_argument(5,rain_first);call get_command_argument(6,rain_second)
  call get_command_argument(7,meteo);call get_command_argument(8,output)
  open(newunit=u,file=trim(packet),access='stream',form='unformatted',status='old',action='read')
  read(u)header,v;close(u)
  call require(all(header==[0_int64,1_int64,0_int64,1_int64,1_int64,1_int64,3_int64,2_int64]),'original forcing selection')
  open(newunit=u,file=trim(request_path),access='stream',form='unformatted',status='old',action='read')
  read(u)request_header,request;close(u)
  open(newunit=u,file=trim(surface_path),access='stream',form='unformatted',status='old',action='read')
  read(u)original;close(u)
  call read_swap_detailed_rain_files([rain_first,rain_second],35795d0,36275d0,rain,status)
  call require(status==SWAP_RAIN_FILE_OK,'source-backed detailed rainfall')
  call rain%segment(request(1),request(1)+request(2),until,gross,status)
  call require(status==SWAP_RAIN_FILE_OK.and.until==request(1)+request(2),'first original forcing stays inside rain event')
  reference_mm=v(1)
  if(trim(mode)=='file')then
    call read_swap_daily_weather_file(trim(meteo),1998,1,1,record,status)
    call require(status==SWAP_WEATHER_FILE_OK,'actual original daily weather file')
    call record%values(day,tmin,tmax,daily_rain,reference_mm,available)
    call require(available,'typed original reference ET available')
    call near(reference_mm,v(1),'original reference ET within explicit input-rounding bound')
    call record%source_identity(weather_bytes,weather_day,available)
    call require(available,'exact original weather source identity')
    open(newunit=u,file=trim(output)//'.source',access='stream',form='unformatted',status='new',action='write')
    write(u)weather_bytes;close(u)
  endif
  parameters%mode=1;parameters%soil_factor_enabled=.true.;parameters%soil_factor=v(2);parameters%pond_factor=v(3)
  canopy%crop_emerged=.true.;canopy%vegetation_cover_fraction=v(4)
  canopy%crop_factor=v(5);canopy%co2_transpiration_factor=v(6)
  call evaluate_daily_atmospheric_demand(parameters,weather,reference_mm,canopy,dry,status)
  call require(status==REF_ET_DEMAND_OK,'existing daily atmospheric owner')
  restricted_parameters%pond_evaporation_factor=v(3);forcing%reference_et_mm_per_day=reference_mm
  call evaluate_reference_et_rutter_demand(restricted_parameters,forcing,canopy,wet,et_diagnostics)
  call require(et_diagnostics%result_produced,'existing wet-canopy atmospheric owner')
  call near(dry%potential_soil_evaporation_cm_per_day,v(7),'original soil demand with soil factor')
  call near(dry%potential_pond_evaporation_cm_per_day,v(8),'original pond demand')
  call near(dry%potential_transpiration_cm_per_day,v(9),'original dry transpiration')
  call near(wet%potential_transpiration_wet_cm_per_day,v(10),'original wet transpiration')
  call near(wet%interception_evaporation_capacity_cm_per_day,v(11),'original canopy evaporation capacity')
  rutter_state%canopy_storage_cm=v(13)
  rutter_input%gross_rain_cm_per_day=gross;rutter_input%vegetation_cover_fraction=v(4)
  rutter_input%canopy_storage_capacity_cm=v(12)
  rutter_input%interception_evaporation_capacity_cm_per_day=wet%interception_evaporation_capacity_cm_per_day
  rutter_input%potential_transpiration_dry_cm_per_day=dry%potential_transpiration_cm_per_day
  rutter_input%potential_transpiration_wet_cm_per_day=wet%potential_transpiration_wet_cm_per_day
  rutter_input%interval_days=request(2)
  call evaluate_rutter_interval(rutter_state,rutter_input,rutter_result,rutter_diagnostics)
  call require(rutter_diagnostics%result_produced,'actual first forcing through existing Rutter owner')
  boesten_parameters%cofred=v(18);boesten_state%spev=v(19);boesten_state%saev=v(20)
  boesten_forcing%potential_bare_soil_evaporation=dry%potential_soil_evaporation_cm_per_day
  boesten_forcing%wetting_rate=rutter_result%net_rain_cm_per_day+rutter_result%net_surface_irrigation_cm_per_day
  boesten_forcing%surface_is_ponded=request(15)>1d-10
  call evaluate_boesten_evaporation_reduction(boesten_parameters,boesten_state,boesten_forcing,request(2),boesten_result)
  call require(boesten_result%status==BOESTEN_EVAP_AVAILABLE,'actual first forcing through existing Boesten owner')
  actual=[boesten_result%candidate_state%spev,boesten_result%candidate_state%saev,v(21), &
    boesten_result%empirical_bare_soil_evaporation_demand,rutter_result%interception_rate_cm_per_day, &
    rutter_result%net_rain_cm_per_day,rutter_result%potential_transpiration_cm_per_day,rutter_result%wet_canopy_fraction, &
    rutter_result%reservoir_inflow_cm_per_day,rutter_result%reservoir_outflow_cm_per_day, &
    rutter_result%candidate_state%canopy_storage_cm,rutter_result%maximum_event_timestep_days]
  do i=1,size(actual)
    call near(actual(i),original(i),'original first surface forcing and proposed process memories')
  enddo
  call require(boesten_state%spev==v(19).and.boesten_state%saev==v(20),'Boesten proposal preserves process origin')
  call require(rutter_state%canopy_storage_cm==v(13),'Rutter proposal preserves process origin')
  open(newunit=u,file=trim(output),access='stream',form='unformatted',status='new',action='write')
  write(u)reference_mm,dry%potential_soil_evaporation_cm_per_day,dry%potential_pond_evaporation_cm_per_day, &
    dry%potential_transpiration_cm_per_day,wet%potential_transpiration_wet_cm_per_day, &
    wet%interception_evaporation_capacity_cm_per_day,actual
  close(u)
  write(*,*)'ORIGINAL_DEMAND_MAPPING_PASS ',trim(mode),maxval(abs(actual-original)),reference_mm-v(1)
contains
  subroutine near(actual,expected,message)
    real(real64),intent(in)::actual,expected
    character(*),intent(in)::message
    call require(abs(actual-expected)<=8d0*epsilon(1d0)*max(1d-6,abs(expected)),message)
  end subroutine
  subroutine require(condition,message)
    logical,intent(in)::condition
    character(*),intent(in)::message
    if(.not.condition)then
      print *,'ORIGINAL_DEMAND_MAPPING_FAIL ',message
      error stop 1
    endif
  end subroutine
end program
