! Controlled integration test: actual original grass parameters and native
! crop growth; manufactured weather/soil and F-WOF34 scalar physical carrier.
! This is not a regional water/energy application or an observed grass result.
program crop_daily_bridge_contract
 use iso_fortran_env,only:real64,int64
 use mod_transaction_reference,only:transaction_state_t
 use mod_canonical_contracts
 use mod_kernel_transactions
 use mod_fwof34_test_model
 use mod_b2_wofost_parameter_packet
 use mod_b2_grass_owner_packet
 use mod_b2_native_crop_daily_bridge
 use mod_wofost_rate_parameters
 use mod_wofost_crop_owner_state
 use mod_fmr_wofost_crop_transaction
 use mod_wofost_one_day_structural_evolution
 use mod_crop_solar_geometry
 use mod_b2_crop_day_preparation
 use mod_wofost_oxygen_respiration
 use mod_wofost_grass_development,only:grass_management_continuation_t
 implicit none
 type(wofost_rate_parameter_bundle_t)::rates
 type(fmr_wofost_crop_transaction_parameters_t)::crop_parameters
 type(fmr_wofost_crop_transaction_state_t)::initial,crop,before_crop
 type(wofost_crop_owner_state_t)::owner,before_owner
 type(b2_native_crop_daily_bridge_t)::bridge
 type(kernel_committed_state_t)::physical
 type(kernel_checkpoint_t)::checkpoint
 type(kernel_candidate_state_t)::candidate
 type(kernel_result_t)::result
 type(kernel_diagnostics_t)::diagnostic
 type(kernel_executor_t)::executor
 type(fwof34_model_t),target::model
 type(fwof34_parameters_t)::p
 type(fwof34_forcing_t)::f
 type(canonical_numerical_config_t)::config
 type(wofost_one_day_forcing_t)::weather,bad
 type(crop_solar_geometry_t)::solar
 type(wofost_oxygen_respiration_t)::respiration
 type(grass_management_continuation_t)::management
 type(wofost_one_day_rate_packet_t)::daily_receipt
 class(transaction_state_t),allocatable::scalar
 character(1024)::path
 integer::s,day,half,ks
 real(real64)::t0,t1,old_mass,pgass
 logical::ok,available
 call get_command_argument(1,path);call read_b2_wofost_rate_packet(trim(path),rates,s)
 if(s/=0)error stop 1
 call get_command_argument(2,path)
 call read_b2_grass_owner_packet(trim(path),rates,[10d0,10d0,10d0],crop_parameters,initial,s)
 if(s/=0)error stop 2
 call bridge%initialize(initial,crop_parameters,701_int64,0d0,s);if(s/=0)error stop 3
 allocate(fwof34_state_t::scalar)
 call physical%initialize(700_int64,scalar,ok,initial_time=0d0);if(.not.ok)error stop 4
 p%flux_rate=0d0;call executor%bind_model(model)
 config%transaction%temporal_tolerance=1d0;config%transaction%mass_tolerance=1d-12
 config%transaction%max_retries=0;config%max_committed_substeps=8
 do day=1,60
  call physical%capture_checkpoint(checkpoint,ok);if(.not.ok)error stop 5
  call bridge%open_day(checkpoint,real(day,real64),s);if(s/=0)error stop 6
  ! Two real F-KT commits per source day; uncommitted pair is refused first.
  do half=1,2
   t0=real(day-1,real64)+.5d0*(half-1);t1=t0+.5d0
   call physical%capture_checkpoint(checkpoint,ok);if(.not.ok)error stop 7
   if(day==1.and.half==1)then
    call bridge%admit_physical_interval(checkpoint,physical,t0,t1,.2d0,.3d0,1d0,2d0/3d0, &
     [.2d0,.1d0,0d0],[.05d0,.05d0,0d0],[.15d0,.05d0,0d0],.true.,s)
    if(s==0)error stop 8
   endif
   call executor%advance_interval(p,physical,f,config,t0,t1,result,candidate,diagnostic,checkpoint)
   if(.not.result%completed.or..not.candidate%ready())then
    print *, 'PHYSICAL_TEST_CARRIER_FAIL',result%status,diagnostic%mass_rejections
    error stop 9
   endif
   call executor%commit_candidate(physical,candidate,diagnostic,ok);if(.not.ok)error stop 10
   call bridge%admit_physical_interval(checkpoint,physical,t0,t1,.2d0,.3d0,1d0,2d0/3d0, &
    [.2d0,.1d0,0d0],[.05d0,.05d0,0d0],[.15d0,.05d0,0d0],.true.,s)
   if(s/=0)then
    print *, 'ADMISSION',day,half,s
    error stop 11
   endif
  enddo
  weather%calendar_day_of_year=day
  weather%minimum_temperature=10;weather%average_temperature=15;weather%daytime_average_temperature=18
  weather%global_radiation=12d6
  weather%grass_soil_temperature_available=.true.;weather%grass_soil_temperature_c=12
  call evaluate_crop_solar_geometry(day,60.25d0,weather%global_radiation,solar,s)
  if(s/=CROP_SOLAR_OK)error stop 12
  weather%daylength_hours=solar%daylength_hours;weather%photoperiodic_daylength_hours=solar%photoperiod_hours
  weather%sinld=solar%sine_offset;weather%cosld=solar%sine_amplitude
  weather%diffuse_perpendicular_radiation=solar%diffuse_perpendicular
  weather%daily_sine_solar_elevation_integral=solar%effective_solar_height
  call bridge%snapshot_crop(crop,available);if(.not.available)error stop 24
  call prepare_b2_crop_day_respiration(crop,rates,weather,real(day-1,real64),.0004d0,0d0,respiration,pgass,s)
  if(s/=0.or.pgass<0.or.respiration%root_q10/=2d0)error stop 25
  if(b2_source_atmospheric_oxygen(15d0)/=672d0/(8.314472d0*288d0))error stop 26
  if(day==1)then
   call bridge%snapshot_crop(before_crop,available);if(.not.available)error stop 13
   bad=weather;bad%global_radiation=-1
   call bridge%finish_day(bad,s,ks);if(s==0)error stop 14
   call bridge%snapshot_crop(crop,available);if(.not.available)error stop 15
   call before_crop%snapshot_owner(before_owner,available);if(.not.available)error stop 16
   call crop%snapshot_owner(owner,available);if(.not.available)error stop 17
   if(owner%biomass%root_biomass/=before_owner%biomass%root_biomass)error stop 18
  endif
  call bridge%finish_day(weather,s,ks)
  if(s/=0)then
   print *, 'CROP_DAY_FAIL',day,s,ks
   error stop 19
  endif
  call bridge%snapshot_daily_rates(daily_receipt,available)
  if(.not.available.or..not.daily_receipt%prepared_pgass_available)error stop 28
  if(day==1)then
   if(.not.daily_receipt%physiology_disabled.or.daily_receipt%actual_gass_available)error stop 29
  endif
  if(day==30)then
   if(.not.daily_receipt%actual_gass_available.or.daily_receipt%physiology_disabled)error stop 30
   if(daily_receipt%actual_gass_kg_ch2o_ha_day/=daily_receipt%prepared_pgass_kg_ch2o_ha_day* &
    daily_receipt%relative_transpiration_used)error stop 31
  endif
  call bridge%finish_day(weather,s,ks);if(s==0)error stop 20
  call bridge%snapshot_crop(crop,available);if(.not.available)error stop 21
  call crop%snapshot_owner(owner,available);if(.not.available)error stop 22
  if(day==1)old_mass=owner%biomass%root_biomass
  print '(a,i3,3es24.15)','CROP_DAY ',day,owner%development_stage,owner%biomass%root_biomass,owner%biomass%living_leaf_biomass()
 enddo
 if(owner%biomass%root_biomass==old_mass)error stop 23
 call crop%snapshot_grass_management(management,available)
 ! Source max-age shortcut applies only AFTER the first cut (cut_index>1).
 ! This low-biomass controlled winter case stays below first-cut threshold.
 if(.not.available.or.management%cut_index/=1)error stop 27
 print *, 'SOURCE_MOWING_CUT_INDEX ',management%cut_index
 print '(a)','B2_CROP_DAILY_BRIDGE_CONTROLLED_60D=PASS'
end program
