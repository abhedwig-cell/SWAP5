! Immutable project source composition. No solver, trial state or flux ownership.
module mod_fmr_project_sources
 use,intrinsic::iso_fortran_env,only:int32,int64,real64,iostat_end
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
 use mod_crop_fixed_forcing_view,only:fixed_crop_forcing_parameters_t
 ! ARCH-MOD14-BEGIN
 use mod_crop_root_uptake_input_contract,only:crop_root_uptake_input_t,validate_crop_root_uptake_input,CROP_ROOT_INPUT_OK
 ! ARCH-MOD14-END
 use mod_reference_et_demand_process
 implicit none
 private
 type,public::fmr_project_sources_t
  private
  logical::ready=.false.
  character(:),allocatable::directory
  integer(int64)::material_id=0
  type(mapped_v5_water_input_t)::material
  type(mapped_v5_first_forcing_t),allocatable::crops(:)
  type(prescribed_fixed_calendar_t)::plan
  type(swap_detailed_rain_series_t)::rain
  real(real64),allocatable::starts(:),ends(:)
  type(fmr_b110_physical_forcing_t)::base
  integer::horizon=0
 contains
  procedure::initialize=>initialize_sources
  procedure::propose=>propose_sources
  procedure::harvest_due
  procedure::last_day
 end type
contains
 subroutine initialize_sources(self,directory,material_id,config,status,prepared_config,prepared_material)
  class(fmr_project_sources_t),intent(inout)::self
  character(*),intent(in)::directory
  integer(int64),intent(in)::material_id
  type(fmr_production_application_config_t),intent(out)::config
  integer,intent(out)::status
  type(fmr_production_application_config_t),optional,intent(in)::prepared_config
  type(mapped_v5_water_input_t),optional,intent(in)::prepared_material
  type(crop_calendar_t)::calendar
  type(fixed_crop_forcing_parameters_t),allocatable::parameters(:)
  integer(int64)::header(4),extra
  integer(int32)::checksum
  real(real64),allocatable::bounds(:,:)
  character(2048)::rains(2),path
  character(16)::index
  integer::u,s,i,n
  self%ready=.false.;status=1
  ! ARCH-MOD13-BEGIN: all-or-none normalized constructor, no physical fork.
  if(present(prepared_config).neqv.present(prepared_material))return
  if(present(prepared_config))then
   if(.not.prepared_material%ready.or.prepared_material%material_id/=material_id)return
   if(.not.allocated(prepared_config%tiles))return
   if(size(prepared_config%tiles)/=1)return
   if(prepared_config%tiles(1)%parameters%parameter_set_id/=material_id)return
   config=prepared_config;self%material=prepared_material
  else
  ! ARCH-MOD13-END
  call prepare_public_macro_application08(directory,material_id,config,s);if(s/=0)return
  ! ARCH-MOD13-BEGIN
  endif
  ! ARCH-MOD13-END
  ! Full source-window application uses the already qualified core numerical
  ! proposal, not Public08's deliberately bounded initial-window default.
  config%macropore_policy%source_window_step_proposal=.true.
  ! ARCH-MOD13-BEGIN
  if(.not.present(prepared_material))then
  ! ARCH-MOD13-END
  call read_source_bound_v5_material(trim(directory)//'/material.bin',material_id,self%material,s);if(s/=0)return
  ! ARCH-MOD13-BEGIN
  endif
  ! ARCH-MOD13-END
  path=trim(directory)//'/project-calendar.bin'
  if(.not.mapping_packet_integrity(trim(path)))return
  open(newunit=u,file=trim(path),access='stream',form='unformatted',status='old',action='read',iostat=s)
  if(s/=0)return
  read(u,iostat=s)header
  if(s/=0)then;close(u);return;endif
  if(header(1)/=506061_int64.or.header(2)/=material_id.or.header(3)<1.or.header(3)>64.or.header(4)<1.or.header(4)>10000)then
   close(u);return
  endif
  n=int(header(3));allocate(bounds(2,n),self%crops(n),parameters(n))
  read(u,iostat=s)bounds,checksum
  if(s/=0)then;close(u);return;endif
  read(u,iostat=s)extra;close(u);if(s/=iostat_end)return
  self%starts=bounds(1,:);self%ends=bounds(2,:);self%horizon=int(header(4))
  call initialize_crop_calendar(self%starts,self%ends,calendar,s);if(s/=CROP_CAL_OK)return
  rains=[trim(directory)//'/sources/andelst_rain.998',trim(directory)//'/sources/andelst_rain.999']
  do i=1,n
   write(index,'(i0)')i;path=trim(directory)//'/crop-'//trim(index)//'.bin'
   call map_source_bound_v5_first_forcing(trim(path),trim(directory)//'/sources/andelst_meteo.998', &
    rains,self%material,self%crops(i),s);if(s/=0)return
   parameters(i)=self%crops(i)%crop_parameters
  enddo
  call construct_prescribed_fixed_calendar(calendar,parameters,self%plan,s);if(s/=PRESCRIBED_FIXED_OK)return
  call read_swap_detailed_rain_files(rains,self%material%values(1),self%material%values(1)+self%horizon-1d0, &
   self%rain,s,clock_origin_t1900=self%material%values(1));if(s/=SWAP_RAIN_FILE_OK)return
  self%directory=trim(directory);self%material_id=material_id;self%base=config%tiles(1)%base_forcing
  self%ready=.true.;status=0
 end subroutine
 integer function last_day(self)result(day)
  class(fmr_project_sources_t),intent(in)::self
  day=0;if(self%ready)day=self%horizon
 end function
 logical function harvest_due(self,time)result(due)
  class(fmr_project_sources_t),intent(in)::self
  real(real64),intent(in)::time
  due=.false.;if(.not.self%ready)return
  due=any(time==self%ends-self%material%values(1)+1d0)
 end function
 subroutine propose_sources(self,owner,forcing,until,status,prepared_crop)
  class(fmr_project_sources_t),intent(in)::self
  type(kernel_committed_state_t),intent(in)::owner
  type(fmr_b110_physical_forcing_t),intent(out)::forcing
  real(real64),intent(out)::until
  integer,intent(out)::status
  ! ARCH-MOD14-BEGIN: explicit mutable crop view; absent path stays literal.
  type(prescribed_fixed_day_view_t),optional,intent(in)::prepared_crop
  ! ARCH-MOD14-END
  type(fmr_b110_physical_forcing_t)::f
  type(rutter_source_restart_t)::history
  ! ARCH-MOD14-BEGIN
  type(crop_root_uptake_input_t)::prepared_root14
  ! ARCH-MOD14-END
  type(prescribed_fixed_day_view_t)::crop
  type(swap_daily_weather_record_t)::record
  type(daily_atmospheric_demand_parameters_t)::parameters
  type(traditional_pm_weather_t)::weather
  type(reference_et_demand_canopy_view_t)::canopy
  type(reference_et_demand_parameters_t)::wet_parameters
  type(reference_et_demand_forcing_t)::wet_forcing
  type(reference_et_demand_result_t)::dry
  type(traditional_pm_daily_result_t)::wet
  type(reference_et_demand_diagnostics_t)::etdiag
  class(transaction_state_t),allocatable::view
  type(mapped_v5_water_input_t)::m
  character(3)::suffix
  real(real64)::time,start,finish,segment_end,rate,amount,tol,day,tmin,tmax,daily_rain,et
  integer(int64)::window_id
  integer::s,epoch,ordinal,year,month,date,ci
  logical::ok,new_window,available
  forcing=fmr_b110_physical_forcing_t();until=0d0;status=1
  if(.not.self%ready.or..not.owner%ready())return
  call owner%current_time(time,ok);if(.not.ok)return
  if(time<0d0.or.time>=self%horizon)return
  m=self%material
  call self%plan%evaluate_day(m%values(1)+real(floor(time),real64),m%z-.5d0*m%dz,crop,s)
  if(s/=PRESCRIBED_FIXED_OK.or..not.crop%valid)return
  ! ARCH-MOD14-BEGIN
  if(present(prepared_crop))then
   if(.not.prepared_crop%valid)return
   if(prepared_crop%day/=crop%day.or.prepared_crop%crop_index/=crop%crop_index)return
   if(prepared_crop%completed_crop_days/=crop%completed_crop_days)return
   if(prepared_crop%crop_active.and..not.crop%crop_active)return
   if(.not.prepared_crop%forcing%valid)return
   if(prepared_crop%forcing%canopy%crop_emerged.neqv.prepared_crop%crop_active)return
   if(prepared_crop%forcing%rooted_nodes<0.or.prepared_crop%forcing%rooted_nodes>size(m%z))return
   if(.not.prepared_crop%crop_active.and.prepared_crop%forcing%rooted_nodes/=0)return
   prepared_root14%crop_emerged=prepared_crop%crop_active
   prepared_root14%potential_transpiration=0d0
   prepared_root14%rooted_nodes=prepared_crop%forcing%rooted_nodes
   if(allocated(prepared_crop%forcing%cumulative_root_fraction)) &
    prepared_root14%cumulative_root_fraction=prepared_crop%forcing%cumulative_root_fraction
   call validate_crop_root_uptake_input(prepared_root14,size(m%z),s)
   if(s/=CROP_ROOT_INPUT_OK)return
   crop=prepared_crop
  endif
  ! ARCH-MOD14-END
  epoch=swap_weather_calendar_day(1899,12,31);ordinal=epoch+int(m%values(1))+floor(time)
  year=swap_weather_calendar_year(ordinal);month=1
  do while(month<12)
   if(ordinal<swap_weather_calendar_day(year,month+1,1))exit
   month=month+1
  enddo
  date=ordinal-swap_weather_calendar_day(year,month,1)+1
  write(suffix,'(i3.3)')mod(year,1000)
  call read_swap_daily_weather_file(self%directory//'/sources/andelst_meteo.'//suffix,year,month,date,record,s)
  if(s/=SWAP_WEATHER_FILE_OK)return
  call record%values(day,tmin,tmax,daily_rain,et,available);if(.not.available)return
  parameters%mode=1;parameters%soil_factor_enabled=.true.;parameters%soil_factor=m%values(10);parameters%pond_factor=m%values(11)
  canopy%crop_emerged=crop%crop_active;canopy%vegetation_cover_fraction=crop%forcing%canopy%vegetation_cover_fraction
  canopy%crop_factor=crop%forcing%canopy%crop_factor;canopy%co2_transpiration_factor=1d0
  call evaluate_daily_atmospheric_demand(parameters,weather,et,canopy,dry,s);if(s/=0)return
  wet_parameters%pond_evaporation_factor=m%values(11);wet_forcing%reference_et_mm_per_day=et
  call evaluate_reference_et_rutter_demand(wet_parameters,wet_forcing,canopy,wet,etdiag)
  if(.not.etdiag%result_produced)return
  call owner%snapshot(view,ok);if(.not.ok)return
  select type(q=>view)
  class is(fmr_b110_physical_state_t)
   if(.not.allocated(q%rutter).or..not.allocated(q%macropore))return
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
   window_id=history%source_progress%id;start=history%source_progress%t0;finish=history%source_progress%t1
   if(start>time.or.start<real(floor(time),real64).or.finish>real(floor(time)+1,real64))return
  endif
  call self%rain%segment(start,finish,segment_end,rate,s);if(s/=SWAP_RAIN_FILE_OK)return
  if(new_window)then
   finish=segment_end;amount=rate*(finish-start)
  else
   if(segment_end/=finish)return
   amount=rate*(finish-start);if(amount/=history%source_progress%aggregate)return
  endif
  if(finish<=time)return
  f=self%base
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
  ci=max(1,crop%crop_index);f%substep_root%parameters=self%crops(ci)%root_parameters
  f%substep_root%request%potential_transpiration=dry%potential_transpiration_cm_per_day
  f%substep_root%request%rooted_nodes=crop%forcing%rooted_nodes
  if(allocated(crop%forcing%cumulative_root_fraction))then
   f%substep_root%request%cumulative_root_fraction=crop%forcing%cumulative_root_fraction
  else
   ! An inactive calendar view deliberately has no root CDF. Never read an
   ! unallocated array or keep the preceding crop's CDF in the cloned request.
   if(crop%crop_active.or.crop%forcing%rooted_nodes/=0.or.dry%potential_transpiration_cm_per_day/=0d0)return
   if(allocated(f%substep_root%request%cumulative_root_fraction))deallocate(f%substep_root%request%cumulative_root_fraction)
  endif
  print *,'PROJECT_SOURCE',time,crop%crop_active,crop%crop_index,crop%completed_crop_days,crop%forcing%development_stage,et,rate,start,finish
  forcing=f;until=finish;status=0
 end subroutine
end module
