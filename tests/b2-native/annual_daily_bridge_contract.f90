! Actual original Lemvig maize parameters. Controlled weather/head/uptake
! and F-WOF34 scalar physical test carrier, NOT a regional coupled result.
program annual_daily_bridge_contract
 use iso_fortran_env,only:real64,int64
 use mod_transaction_reference,only:transaction_state_t
 use mod_canonical_contracts
 use mod_kernel_transactions
 use mod_fwof34_test_model
 use mod_b2_wofost_parameter_packet
 use mod_b2_annual_owner_packet
 use mod_b2_native_crop_daily_bridge
 use mod_b2_crop_day_preparation
 use mod_wofost_rate_parameters
 use mod_wofost_crop_owner_state
 use mod_fmr_wofost_crop_transaction
 use mod_wofost_one_day_structural_evolution
 use mod_crop_lifecycle_daily_composition
 use mod_crop_germination_preflight
 use mod_crop_adaptive_root_profile_owner
 implicit none
 type(wofost_rate_parameter_bundle_t)::rates
 type(fmr_wofost_crop_transaction_parameters_t)::parameters
 type(fmr_wofost_crop_transaction_state_t)::initial,crop
 type(wofost_crop_owner_state_t)::owner
 type(b2_annual_lifecycle_configuration_t)::lifecycle
 type(b2_native_crop_daily_bridge_t)::bridge
 type(crop_daily_lifecycle_candidate_t)::plan
 type(crop_germination_candidate_t)::germination
 type(adaptive_root_profile_state_t)::profile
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
 type(wofost_one_day_forcing_t)::weather
 class(transaction_state_t),allocatable::scalar
 character(1024)::path
 integer::s,day,ks,first_emergence
 integer(int64)::revision
 real(real64)::tp,ta,potential(10),actual(10),reduction(10)
 logical::ok,available,emerge,active
 call get_command_argument(1,path);call read_b2_wofost_rate_packet(trim(path),rates,s)
 if(s/=0)error stop 1
 call get_command_argument(2,path)
 call read_b2_annual_owner_packet(trim(path),rates,spread(10d0,1,10),81_int64,parameters,initial,lifecycle,s,18d0,-200d0)
 if(s/=0)error stop 2
 call bridge%initialize(initial,parameters,801_int64,0d0,s);if(s/=0)error stop 3
 allocate(fwof34_state_t::scalar)
 call physical%initialize(800_int64,scalar,ok,initial_time=0d0);if(.not.ok)error stop 4
 p%flux_rate=0d0;call executor%bind_model(model)
 config%transaction%temporal_tolerance=1;config%transaction%mass_tolerance=1d-12
 config%transaction%max_retries=0;config%max_committed_substeps=8
 first_emergence=0
 do day=1,120
  call bridge%snapshot_crop(crop,available);if(.not.available)error stop 5
  call crop%snapshot_owner(owner,available);if(.not.available)error stop 6
  tp=0;ta=0;potential=0;actual=0;reduction=0
  if(owner%crop_is_emerged())then
   call crop%snapshot_root_profile(profile,available);if(.not.available)error stop 7
   tp=.3d0;ta=.2d0
   potential=tp*profile%root_biomass_by_node/sum(profile%root_biomass_by_node)
   actual=ta*profile%root_biomass_by_node/sum(profile%root_biomass_by_node)
   reduction=max(0d0,potential-actual)
  endif
  call physical%capture_checkpoint(checkpoint,ok);if(.not.ok)error stop 8
  call bridge%open_day(checkpoint,real(day,real64),s);if(s/=0)error stop 9
  call executor%advance_interval(p,physical,f,config,real(day-1,real64),real(day,real64),result,candidate,diagnostic,checkpoint)
  if(.not.result%completed.or..not.candidate%ready())error stop 10
  call executor%commit_candidate(physical,candidate,diagnostic,ok);if(.not.ok)error stop 11
  call bridge%admit_physical_interval(checkpoint,physical,real(day-1,real64),real(day,real64),ta,tp, &
   1d0,merge(2d0/3d0,0d0,tp>0),potential,reduction,actual,.true.,s)
  if(s/=0)error stop 12
  call prepare_b2_crop_day_weather(120+day,56.5d0,10d0,18d0,21d0,16d6,15d0,1d0,1d0,weather,s)
  if(s/=0)error stop 13
  call propose_b2_annual_lifecycle(crop,lifecycle,-200d0,weather%average_temperature, &
   plan,germination,revision,emerge,active,s)
  if(s/=0)error stop 14
  if(active)then
   call bridge%finish_day(weather,s,ks,active_expected_revision=revision)
  else if(emerge)then
   call bridge%finish_day(weather,s,ks,active_expected_revision=revision,emergence_dry_weight=lifecycle%emergence_dry_weight)
   ! Event at end of root-free window is the next morning's source emergence.
   if(first_emergence==0)first_emergence=day+1
  else
   call bridge%finish_day(weather,s,ks,lifecycle_plan=plan,lifecycle_germination=germination,lifecycle_expected_revision=revision)
  endif
  if(s/=0)then
   print *, 'ANNUAL_FAIL',day,s,ks,emerge,active
   error stop 15
  endif
  call bridge%snapshot_crop(crop,available);if(.not.available)error stop 16
  call crop%snapshot_owner(owner,available);if(.not.available)error stop 17
  if(owner%crop_is_emerged())then
   print '(a,i3,3es24.15)','MAIZE_DAY ',day,owner%development_stage,owner%biomass%root_biomass,owner%biomass%storage_biomass
  endif
 enddo
 if(first_emergence/=9)error stop 18
 if(owner%biomass%root_biomass<=10d0.or.owner%development_stage<=0d0)error stop 19
 print *, 'NATIVE_SOURCE_PREVIOUS_DAY_EMERGENCE ',first_emergence
 print '(a)','B2_ANNUAL_DAILY_BRIDGE_CONTROLLED_120D=PASS'
end program
