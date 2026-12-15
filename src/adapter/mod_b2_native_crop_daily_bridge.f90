! Experimental adapter to existing F-KT/F-WOF38 acceptance owners.
! All clocks here are DAYS. Native B2 physics may integrate seconds internally.
! There is no constructor accepting loose revisions or reconstructed CSV fluxes.
module mod_b2_native_crop_daily_bridge
 use iso_fortran_env,only:real64,int64
 use mod_transaction_reference,only:transaction_state_t,TX_TEMPORAL_MODEL_CERTIFICATE
 use mod_kernel_transactions
 use mod_canonical_contracts,only:canonical_numerical_config_t
 use mod_fmr_wofost_accepted_window_lineage
 use mod_fmr_wofost_crop_transaction
 use mod_wofost_one_day_structural_evolution,only:wofost_one_day_forcing_t
 use mod_crop_lifecycle_daily_composition,only:crop_daily_lifecycle_candidate_t
 use mod_crop_germination_preflight,only:crop_germination_candidate_t
 implicit none
 private
 type,public::b2_native_crop_daily_bridge_t
  private
  type(kernel_committed_state_t)::crop
  type(fmr_wofost_crop_transaction_parameters_t)::parameters
  type(fmr_wofost_accepted_window_t)::window
  real(real64)::day_start=0d0,day_end=0d0
  logical::initialized=.false.,day_open=.false.
 contains
  procedure::initialize=>initialize_bridge
  procedure::open_day=>open_bridge_day
  procedure::admit_physical_interval=>admit_bridge_interval
  procedure::finish_day=>finish_bridge_day
  procedure::snapshot_crop=>snapshot_bridge_crop
 end type
contains
 subroutine initialize_bridge(self,initial_crop,parameters,crop_lineage_id,start_day,status)
  class(b2_native_crop_daily_bridge_t),intent(out)::self
  type(fmr_wofost_crop_transaction_state_t),intent(in)::initial_crop
  type(fmr_wofost_crop_transaction_parameters_t),intent(in)::parameters
  integer(int64),intent(in)::crop_lineage_id
  real(real64),intent(in)::start_day
  integer,intent(out)::status
  logical::ok
  class(transaction_state_t),allocatable::initial
  status=1
  if(.not.initial_crop%ready().or..not.parameters%ready())return
  call initial_crop%clone(initial)
  call self%crop%initialize(crop_lineage_id,initial,ok,initial_time=start_day)
  if(.not.ok)return
  self%parameters=parameters;self%initialized=.true.;self%day_start=start_day
  status=0
 end subroutine
 subroutine open_bridge_day(self,physical_checkpoint,end_day,status)
  class(b2_native_crop_daily_bridge_t),intent(inout)::self
  type(kernel_checkpoint_t),intent(in)::physical_checkpoint
  real(real64),intent(in)::end_day
  integer,intent(out)::status
  type(fmr_wofost_accepted_window_t)::window
  real(real64)::t0,crop_t
  logical::ok
  status=1
  if(.not.self%initialized.or.self%day_open)return
  call physical_checkpoint%current_time(t0,ok);if(.not.ok)return
  call self%crop%current_time(crop_t,ok);if(.not.ok)return
  if(abs(t0-crop_t)>64*epsilon(t0)*max(1d0,abs(t0)))return
  if(abs(end_day-t0-1d0)>64*epsilon(t0)*max(1d0,abs(t0)))return
  call open_wofost_accepted_window(physical_checkpoint,end_day,window,status)
  if(status/=FMR_WOFOST_LINEAGE_OK)return
  self%window=window;self%day_start=t0;self%day_end=end_day;self%day_open=.true.
  status=0
 end subroutine
 subroutine admit_bridge_interval(self,before,after,t0,t1,actual_rate,potential_rate, &
  deepest_oxygen,drought_factor,potential_sink,root_reduction,actual_sink,source_clipped,status)
  class(b2_native_crop_daily_bridge_t),intent(inout)::self
  type(kernel_checkpoint_t),intent(in)::before
  type(kernel_committed_state_t),intent(in)::after
  real(real64),intent(in)::t0,t1,actual_rate,potential_rate,deepest_oxygen,drought_factor
  real(real64),intent(in)::potential_sink(:),root_reduction(:),actual_sink(:)
  logical,intent(in)::source_clipped
  integer,intent(out)::status
  type(fmr_wofost_trial_contribution_t)::trial
  type(fmr_wofost_accepted_interval_certificate_t)::certificate
  type(fmr_wofost_accepted_window_t)::pending
  status=1
  if(.not.self%initialized.or..not.self%day_open)return
  call begin_wofost_trial_contribution(before,t1,trial,status)
  if(status/=FMR_WOFOST_LINEAGE_OK)return
  if(source_clipped)then
   call accumulate_wofost_trial_process_rate(trial,t0,t1,actual_rate,potential_rate,status, &
    deepest_root_oxygen_factor=deepest_oxygen,rootzone_drought_uptake_factor=drought_factor, &
    potential_root_sink=potential_sink,root_sink_reduction=root_reduction, &
    source_clipped_root_reduction=.true.,actual_root_sink=actual_sink)
  else
   call accumulate_wofost_trial_process_rate(trial,t0,t1,actual_rate,potential_rate,status, &
    deepest_root_oxygen_factor=deepest_oxygen,rootzone_drought_uptake_factor=drought_factor, &
    potential_root_sink=potential_sink,root_sink_reduction=root_reduction)
  endif
  if(status/=FMR_WOFOST_LINEAGE_OK)return
  call certify_fkt_accepted_interval(before,after,certificate,status)
  if(status/=FMR_WOFOST_LINEAGE_OK)return
  pending=self%window
  call admit_wofost_accepted_trial(pending,certificate,trial,status)
  if(status/=FMR_WOFOST_LINEAGE_OK)return
  self%window=pending;status=0
 end subroutine
 subroutine finish_bridge_day(self,weather,status,kernel_status,lifecycle_plan,lifecycle_germination, &
  lifecycle_expected_revision,active_expected_revision,emergence_dry_weight)
  class(b2_native_crop_daily_bridge_t),intent(inout)::self
  type(wofost_one_day_forcing_t),intent(in)::weather
  integer,intent(out)::status
  integer,optional,intent(out)::kernel_status
  type(crop_daily_lifecycle_candidate_t),optional,intent(in)::lifecycle_plan
  type(crop_germination_candidate_t),optional,intent(in)::lifecycle_germination
  integer(int64),optional,intent(in)::lifecycle_expected_revision,active_expected_revision
  real(real64),optional,intent(in)::emergence_dry_weight
  type(fmr_wofost_crop_event_forcing_t)::forcing
  type(fmr_wofost_crop_transaction_model_t),target::model
  type(kernel_executor_t)::executor
  type(kernel_committed_state_t)::crop_pending
  type(kernel_candidate_state_t)::candidate
  type(kernel_result_t)::result
  type(kernel_diagnostics_t)::diagnostic
  type(canonical_numerical_config_t)::config
  type(fmr_wofost_accepted_window_t)::window_pending
  type(fmr_wofost_crop_event_token_t)::token
  ! Prepare delivery token through owner; never mark it delivered on failed crop.
  logical::ok,did_commit
  integer::code
  status=1;if(present(kernel_status))kernel_status=-1
  if(.not.self%initialized.or..not.self%day_open)return
  if(.not.self%window%complete().or..not.self%window%event_due())return
  call prepare_fmr_wofost_crop_event_forcing(self%window,weather,forcing,code,lifecycle_plan, &
   lifecycle_germination,lifecycle_expected_revision,active_expected_revision,emergence_dry_weight)
  if(code/=FMR_WOF38_OK)then
   if(present(kernel_status))kernel_status=code
   return
  endif
  call prepare_token(self%window,token,ok,code);if(.not.ok.or.code/=0)return
  config%transaction%temporal_mode=TX_TEMPORAL_MODEL_CERTIFICATE
  config%transaction%max_retries=0;config%max_committed_substeps=1
  call executor%bind_model(model)
  call executor%advance_interval(self%parameters,self%crop,forcing,config,self%day_start,self%day_end, &
   result,candidate,diagnostic)
  if(present(kernel_status))kernel_status=result%status
  if(.not.result%completed.or..not.candidate%ready())return
  crop_pending=self%crop
  call executor%commit_candidate(crop_pending,candidate,diagnostic,did_commit,code)
  if(.not.did_commit)return
  window_pending=self%window
  call commit_wofost_crop_event_delivery(window_pending,token,code)
  if(code/=FMR_WOFOST_LINEAGE_OK)return
  ! Atomic publication only after both native owners succeed.
  self%crop=crop_pending;self%window=window_pending;self%day_open=.false.
  status=0
 end subroutine
 subroutine prepare_token(window,token,ok,status)
  use mod_wofost_one_day_structural_evolution,only:wofost_accepted_window_aggregates_t
  type(fmr_wofost_accepted_window_t),intent(in)::window
  type(fmr_wofost_crop_event_token_t),intent(out)::token
  logical,intent(out)::ok
  integer,intent(out)::status
  type(wofost_accepted_window_aggregates_t)::aggregates
  call prepare_wofost_crop_event_delivery(window,aggregates,token,ok,status)
 end subroutine
 subroutine snapshot_bridge_crop(self,crop,available)
  class(b2_native_crop_daily_bridge_t),intent(in)::self
  type(fmr_wofost_crop_transaction_state_t),intent(out)::crop
  logical,intent(out)::available
  class(transaction_state_t),allocatable::snapshot
  crop=fmr_wofost_crop_transaction_state_t();available=.false.
  if(.not.self%initialized)return
  call self%crop%snapshot(snapshot,available);if(.not.available)return
  available=.false.
  select type(snapshot)
  type is(fmr_wofost_crop_transaction_state_t)
   crop=snapshot;available=.true.
  end select
 end subroutine
end module
