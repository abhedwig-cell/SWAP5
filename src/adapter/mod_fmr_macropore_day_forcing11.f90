! Read-only source IDEV1 calendar/weather composition; no new state or physics.
module mod_fmr_macropore_day_forcing11
 use,intrinsic::iso_fortran_env,only:int32,int64,real64,iostat_end
 use,intrinsic::ieee_arithmetic,only:ieee_is_finite
 use mod_fmr_macropore_public_input08
 use mod_fmr_macropore_v5_input_mapping
 use mod_fmr_macropore_v5_forcing_mapping
 use mod_fmr_production_application_bootstrap,only:fmr_production_application_config_t
 use mod_fmr_serialized_reference_backend,only:fmr_b110_physical_forcing_t,fmr_b110_physical_state_t
 use mod_kernel_transactions,only:kernel_committed_state_t
 use mod_transaction_reference,only:transaction_state_t
 use mod_rutter_source_window_processor,only:rutter_source_restart_t
 use mod_interception_source_window_runtime,only:initialize_interception_window
 use mod_swap_detailed_rain_file_adapter
 use mod_swap_daily_weather_file_adapter
 use mod_crop_prescribed_fixed_calendar
 use mod_crop_rotation_calendar
 use mod_reference_et_demand_process
 implicit none
 private
 integer,parameter,public::DAY11_OK=0,DAY11_INVALID=1,DAY11_INCOMPLETE_OR_SLIVER=2
 public::prepare_macro_day_forcing11
contains
 subroutine prepare_macro_day_forcing11(directory,material_id,owner,forcing,until,status, &
   prepared_config,prepared_material,prepared_first)
  character(*),intent(in)::directory
  integer(int64),intent(in)::material_id
  type(kernel_committed_state_t),intent(in)::owner
  type(fmr_b110_physical_forcing_t),intent(out)::forcing
  real(real64),intent(out)::until
  integer,intent(out)::status
  type(fmr_production_application_config_t),optional,intent(in)::prepared_config
  type(mapped_v5_water_input_t),optional,intent(in)::prepared_material
  type(mapped_v5_first_forcing_t),optional,intent(in)::prepared_first
  type(fmr_production_application_config_t)::config
  type(mapped_v5_water_input_t)::m
  type(mapped_v5_first_forcing_t)::first
  type(fmr_b110_physical_forcing_t)::f
  type(rutter_source_restart_t)::history
  type(swap_detailed_rain_series_t)::rain
  type(swap_daily_weather_record_t)::record
  type(crop_calendar_t)::calendar
  type(prescribed_fixed_calendar_t)::plan
  type(prescribed_fixed_day_view_t)::crop
  type(daily_atmospheric_demand_parameters_t)::parameters
  type(traditional_pm_weather_t)::weather
  type(reference_et_demand_canopy_view_t)::canopy
  type(reference_et_demand_parameters_t)::wet_parameters
  type(reference_et_demand_forcing_t)::wet_forcing
  type(reference_et_demand_result_t)::dry
  type(traditional_pm_daily_result_t)::wet
  type(reference_et_demand_diagnostics_t)::etdiag
  class(transaction_state_t),allocatable::view
  character(2048)::paths(2),weather_path
  character(3)::suffix
  integer(int64)::header(4),extra,window_id
  integer(int32)::checksum
  real(real64)::bounds(2),time,start,finish,rate,amount,segment_end,tol,day,tmin,tmax,daily_rain,et
  integer::s,u,ordinal,year,month,date,epoch
  logical::ok,new_window,available,prepared
  forcing=fmr_b110_physical_forcing_t();until=0d0;status=DAY11_INVALID
  prepared=present(prepared_config)
  if(prepared.neqv.present(prepared_material))return
  if(prepared.neqv.present(prepared_first))return
  if(.not.owner%ready().or.owner%current_lineage_id()/=PUBLIC08_COLUMN_ID)return
  call owner%current_time(time,ok);if(.not.ok)return
  if(.not.ieee_is_finite(time).or.time<0d0.or.time>480d0)return
  if(time<1d0.and..not.prepared)return
  if(prepared)then
   config=prepared_config;m=prepared_material;first=prepared_first
   if(.not.m%ready.or..not.first%ready.or.m%material_id/=material_id)return
   if(.not.allocated(config%tiles))return
   if(size(config%tiles)/=1)return
  else
  call prepare_public_macro_application08(directory,material_id,config,s);if(s/=0)return
  call read_source_bound_v5_material(trim(directory)//'/material.bin',material_id,m,s);if(s/=0)return
  endif
  if(.not.mapping_packet_integrity(trim(directory)//'/calendar.bin'))return
  open(newunit=u,file=trim(directory)//'/calendar.bin',access='stream',form='unformatted',status='old',action='read',iostat=s)
  if(s/=0)return
  read(u,iostat=s)header,bounds,checksum
  if(s/=0)then;close(u);return;endif
  read(u,iostat=s)extra;close(u);if(s/=iostat_end)return
  if(any(header/=[51101_int64,material_id,1_int64,1_int64]).or.any(.not.ieee_is_finite(bounds)))return
  if(bounds(1)/=m%values(1).or.any(bounds/=anint(bounds)).or.bounds(2)<bounds(1))return
  if(m%values(1)+real(floor(time),real64)>bounds(2))return
  paths=[trim(directory)//'/sources/andelst_rain.998',trim(directory)//'/sources/andelst_rain.999']
  if(.not.prepared)then
  call map_source_bound_v5_first_forcing(trim(directory)//'/forcing.bin', &
   trim(directory)//'/sources/andelst_meteo.998',paths,m,first,s);if(s/=0)return
  endif
  call initialize_crop_calendar([bounds(1)],[bounds(2)],calendar,s);if(s/=CROP_CAL_OK)return
  call construct_prescribed_fixed_calendar(calendar,[first%crop_parameters],plan,s);if(s/=PRESCRIBED_FIXED_OK)return
  call plan%evaluate_day(m%values(1)+real(floor(time),real64),m%z-.5d0*m%dz,crop,s)
  if(s/=PRESCRIBED_FIXED_OK.or..not.crop%valid.or..not.crop%crop_active)return
  epoch=swap_weather_calendar_day(1899,12,31);ordinal=epoch+int(m%values(1))+floor(time)
  year=swap_weather_calendar_year(ordinal);month=1
  do while(month<12)
   if(ordinal<swap_weather_calendar_day(year,month+1,1))exit
   month=month+1
  enddo
  date=ordinal-swap_weather_calendar_day(year,month,1)+1
  write(suffix,'(i3.3)')mod(year,1000);weather_path=trim(directory)//'/sources/andelst_meteo.'//suffix
  call read_swap_daily_weather_file(trim(weather_path),year,month,date,record,s);if(s/=SWAP_WEATHER_FILE_OK)return
  call record%values(day,tmin,tmax,daily_rain,et,available);if(.not.available)return
  parameters%mode=1;parameters%soil_factor_enabled=.true.;parameters%soil_factor=m%values(10);parameters%pond_factor=m%values(11)
  canopy%crop_emerged=.true.;canopy%vegetation_cover_fraction=crop%forcing%canopy%vegetation_cover_fraction
  canopy%crop_factor=crop%forcing%canopy%crop_factor;canopy%co2_transpiration_factor=1d0
  call evaluate_daily_atmospheric_demand(parameters,weather,et,canopy,dry,s);if(s/=0)return
  wet_parameters%pond_evaporation_factor=m%values(11);wet_forcing%reference_et_mm_per_day=et
  call evaluate_reference_et_rutter_demand(wet_parameters,wet_forcing,canopy,wet,etdiag)
  if(.not.etdiag%result_produced)return
  call owner%snapshot(view,ok);if(.not.ok)return
  select type(q=>view)
  class is(fmr_b110_physical_state_t)
   if(q%active_nodes/=112.or..not.allocated(q%rutter).or..not.allocated(q%macropore))return
   call q%rutter%export_restart(history,s);if(s/=0)return
  class default
   return
  end select
  if(history%source_progress%accepted_until/=time)return
  tol=64d0*epsilon(1d0)*max(1d0,abs(time),abs(history%source_progress%t1))
  new_window=abs(history%source_progress%t1-time)<=tol
  if(new_window)then
   if(history%source_progress%id>=huge(0_int64))return
   window_id=history%source_progress%id+1;start=time;finish=real(floor(time)+1,real64)
  else
   status=DAY11_INCOMPLETE_OR_SLIVER
   if(history%source_progress%t1-time<config%tiles(1)%parameters%min_step_duration)return
   window_id=history%source_progress%id;start=history%source_progress%t0;finish=history%source_progress%t1
   if(start>time.or.start<real(floor(time),real64).or.finish>real(floor(time)+1,real64))return
  endif
  call read_swap_detailed_rain_files(paths,m%values(1),m%values(1)+480d0,rain,s,clock_origin_t1900=m%values(1))
  if(s/=SWAP_RAIN_FILE_OK)return
  call rain%segment(start,finish,segment_end,rate,s);if(s/=SWAP_RAIN_FILE_OK)return
  if(new_window)then
   finish=segment_end;amount=rate*(finish-start)
  else
   if(segment_end/=finish)return
   amount=rate*(finish-start);if(amount/=history%source_progress%aggregate)return
  endif
  if(finish<=time)return
  f=config%tiles(1)%base_forcing
  call initialize_interception_window(window_id,start,finish,amount,f%rutter%source_window,s);if(s/=0)return
  f%rutter%process%vegetation_cover_fraction=crop%forcing%canopy%vegetation_cover_fraction
  f%rutter%process%canopy_storage_capacity_cm=crop%forcing%canopy_capacity_cm
  f%rutter%process%interception_evaporation_capacity_cm_per_day=wet%interception_evaporation_capacity_cm_per_day
  f%rutter%process%potential_transpiration_dry_cm_per_day=dry%potential_transpiration_cm_per_day
  f%rutter%process%potential_transpiration_wet_cm_per_day=wet%potential_transpiration_wet_cm_per_day
  f%rutter%potential_bare_soil_evaporation_cm_per_day=dry%potential_soil_evaporation_cm_per_day
  f%rutter%potential_pond_evaporation_cm_per_day=dry%potential_pond_evaporation_cm_per_day
  f%boesten_evaporation%precipitation_rate_cm_per_day=rate
  f%boesten_evaporation%potential_bare_soil_evaporation_cm_per_day=dry%potential_soil_evaporation_cm_per_day
  f%boesten_evaporation%potential_pond_evaporation_cm_per_day=dry%potential_pond_evaporation_cm_per_day
  f%root_potential_transpiration=dry%potential_transpiration_cm_per_day
  f%substep_root%request%potential_transpiration=dry%potential_transpiration_cm_per_day
  f%substep_root%request%rooted_nodes=crop%forcing%rooted_nodes
  f%substep_root%request%cumulative_root_fraction=crop%forcing%cumulative_root_fraction
  print *,'DAY11_SOURCE_DAY',crop%completed_crop_days,crop%forcing%development_stage,et,rate,start,finish
  forcing=f;until=finish;status=DAY11_OK
 end subroutine
end module
