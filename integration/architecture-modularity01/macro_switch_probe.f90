program arch_mod01_macro_switch
  use, intrinsic :: iso_fortran_env, only: int64, real64, error_unit
  use MOD_grid, only: numnod, z, dz, disnod
  use mod_transaction_reference, only: transaction_state_t, TX_TEMPORAL_EXTERNAL_FULL_HALF, TX_MASS_MISSING_NONE
  use mod_canonical_contracts, only: canonical_numerical_config_t, CANONICAL_STATUS_COMPLETED
  use mod_kernel_transactions, only: kernel_committed_state_t, kernel_checkpoint_t, kernel_result_t, &
       kernel_candidate_state_t, kernel_diagnostics_t
  use mod_fmr_runtime_core, only: fmr_logical_column_t, fmr_template_t, &
       FMR_BACKEND_SERIALIZED_REFERENCE, FMR_NUMERICAL_CONTINUATION_NONE, FMR_OPTIONAL_STATE_LAYOUT_MACROPORE, FMR_OPTIONAL_STATE_LAYOUT_BASE
  use mod_fmr_checkpoint_orchestrator, only: fmr_capture_checkpoint
  use mod_fmr_serialized_reference_backend, only: fmr_b110_physical_parameters_t, fmr_b110_physical_forcing_t, &
       fmr_b110_physical_state_t, fmr_serialized_reference_backend_t, fmr_new_b110_committed_state
  use mod_fmr_macropore_configuration, only: initialize_fmr_macropore_standard_config
  use mod_macropore_runtime_policy, only: macropore_runtime_policy_t
  use mod_macropore_single_column_runtime, only: macropore_single_column_runtime_t
  use mod_ppa_wu05a5_multi_domain_process, only: macropore_geometry_result_t, evaluate_macropore_geometry
  use mod_macropore_standard_storage, only: macropore_standard_storage_view_t, canonicalize_macropore_standard_storage
  use mod_b110_default_mvg_provider, only: b110_default_mvg_parameters_t, b110_default_mvg_provider_t, &
       initialize_b110_default_mvg_parameters, bind_b110_default_mvg_provider
  use mod_fixed_flux_top_boundary_provider, only: fixed_flux_top_boundary_provider_t
  use mod_fmr_committed_restart,only:fmr_committed_restart_bundle_t,fmr_export_committed_restart,fmr_restore_committed_restart,FMR_RESTART_OK
  use mod_transaction_reference, only: TX_TEMPORAL_MODEL_CERTIFICATE
  use mod_fmr_runtime_core, only: FMR_NUMERICAL_CONTINUATION_RICHARDS_TEMPORAL_HISTORY
  use mod_fmr_serialized_reference_backend, only: fmr_new_b110_temporal_indicator_committed_state, &
       fmr_b110_temporal_indicator_state_t
  implicit none
  ! No argument retains the original full/half rejection diagnostic.
  ! With "history", only the matrix route uses its existing mode-7 certificate.
  ! Explicit local pressure-head budget in cm for this manufactured problem only.
  real(real64), parameter :: local_budget=1.0e-5_real64, endpoint_target=1.0e-3_real64
  type(canonical_numerical_config_t) :: off_config, matched
  real(real64) :: day_heads(numnod), day_drainage
  real(real64) :: origin_rate(numnod), accepted_rate(numnod), storage_change
  character(32) :: mode
  logical :: history

  integer(int64),parameter :: column_id=508001_int64
  real(real64),parameter :: dt=1.0e-3_real64

  type(fmr_serialized_reference_backend_t) :: backend
  type(fixed_flux_top_boundary_provider_t),target :: top
  type(fmr_b110_physical_parameters_t),target :: parameters
  type(fmr_b110_physical_forcing_t) :: forcing
  type(fmr_b110_physical_state_t) :: physical
  type(fmr_logical_column_t) :: column
  type(fmr_template_t) :: template
  type(canonical_numerical_config_t) :: config
  type(kernel_committed_state_t) :: committed
  type(kernel_checkpoint_t) :: checkpoint
  type(kernel_result_t) :: result
  type(kernel_candidate_state_t) :: candidate
  type(kernel_diagnostics_t) :: diagnostics
  type(macropore_runtime_policy_t) :: policy
  type(macropore_geometry_result_t) :: geometry
  type(macropore_standard_storage_view_t) :: storage_view
  type(b110_default_mvg_parameters_t),target :: hp
  type(b110_default_mvg_provider_t) :: hyd
  class(transaction_state_t),allocatable :: snapshot
  real(real64),allocatable :: static_volume(:), domain_fraction(:,:), diameter(:)
  real(real64),allocatable :: theta_s(:),theta_r(:),wall_correction(:),sorp_max(:),sorp_alpha(:)
  real(real64),allocatable :: conductivity(:),entry_head(:),sorp_fac_parallel(:),ksat_horizontal(:),cdarcy(:,:)
  integer,allocatable :: potential_bottom(:)
  real(real64) :: heads(numnod),water(numnod),cond(numnod),cap(numnod),dkdh(numnod)
  real(real64) :: macro_before, macro_after
  type(fmr_b110_physical_parameters_t)::off_parameters
  type(fmr_b110_physical_state_t)::off_physical
  type(fmr_template_t)::off_template
  type(fmr_logical_column_t)::off_column
  type(kernel_committed_state_t)::off_origin,off_accepted(1),off_restored(1)
  type(kernel_checkpoint_t)::off_checkpoint
  type(kernel_result_t)::off_result_first,off_result_again
  type(kernel_candidate_state_t)::off_candidate
  type(kernel_diagnostics_t)::off_diagnostics
  type(fmr_committed_restart_bundle_t)::off_bundle,restored_bundle
  real(real64)::off_heads(numnod),off_water(numnod),off_fluxes(2),off_mass
  logical :: ok, did_commit, available
  integer :: commit_status

  call initialize_parameters(parameters)
  call initialize_macropore_config(parameters,ok)
  call require(ok,'physical macropore config initialized')
  parameters%macropore_active=.true.

  call initialize_b110_default_mvg_parameters(hp,parameters%cofgen)
  call bind_b110_default_mvg_provider(hyd,hp,dt)
  heads=-100.0_real64
  call hyd%evaluate(heads,water,cond,cap,dkdh)

  physical%active_nodes=numnod
  allocate(physical%pressure_head(numnod),physical%water_content(numnod),physical%macropore)
  physical%pressure_head=heads
  physical%water_content=water
  physical%ponding_depth=0.0_real64
  physical%groundwater_level=-1000.0_real64
  call physical%macropore%initialize(1,numnod,ok)
  call require(ok,'macropore continuation initialized')
  physical%macropore%dynamic_volume_cp=0.0_real64
  call evaluate_macropore_geometry(parameters%macropore%geometry,physical%macropore%dynamic_volume_cp,geometry)
  call require(geometry%valid,'initial macropore geometry')
  physical%macropore%icp_bottom_domain=geometry%bottom_domain
  physical%macropore%volume_domain_cp=geometry%volume_domain_cp
  physical%macropore%water_domain_cp=0.0_real64
  physical%macropore%water_domain_cp(1,numnod)=0.20_real64
  call canonicalize_macropore_standard_storage(physical%macropore,1,z,dz,storage_view,ok)
  call require(ok,'initial macropore standard storage canonical')
  macro_before=sum(physical%macropore%water_domain_cp)

  call fmr_new_b110_committed_state(committed,column_id,physical,0.0_real64,ok)
  call require(ok,'committed state initialized')
  call fmr_capture_checkpoint(committed,checkpoint,ok)
  call require(ok,'checkpoint captured')

  call initialize_forcing(forcing)

  template%template_id=508001_int64
  template%physics_topology_id=508002_int64
  template%vertical_layout_id=508003_int64
  template%state_layout_id=508004_int64
  template%solver_interface_id=508005_int64
  template%optional_state_layout_id=FMR_OPTIONAL_STATE_LAYOUT_MACROPORE
  template%numerical_continuation_layout_id=FMR_NUMERICAL_CONTINUATION_NONE
  template%compatible_backend_id=FMR_BACKEND_SERIALIZED_REFERENCE

  column%column_id=column_id
  column%template_id=template%template_id
  column%parameter_ref=1_int64
  column%state_handle=1_int64
  column%forcing_handle=1_int64
  column%backend_id=FMR_BACKEND_SERIALIZED_REFERENCE

  config%transaction%temporal_mode=TX_TEMPORAL_EXTERNAL_FULL_HALF
  config%transaction%temporal_tolerance=1.0_real64
  config%transaction%mass_tolerance=1.0e-9_real64
  config%transaction%retry_scale=0.5_real64
  config%transaction%max_retries=4
  config%max_committed_substeps=16
  config%progress_tolerance=0.0_real64

  policy%enabled=.true.
  policy%max_correctors=80
  policy%exchange_relative_tolerance=1.0e-10_real64
  policy%exchange_floor=1.0e-12_real64
  policy%damping_previous_weight=0.5_real64
  policy%solver_mass_tolerance_cm=1.0e-9_real64
  policy%internal_exchange_tolerance_cm=1.0e-9_real64

  call backend%initialize(top)
  block
    type(macropore_single_column_runtime_t) :: executor
    call backend%configure_macropore_policy(policy,ok,executor=executor)
  end block
  call require(ok,'macropore policy configured independently')

  ! First macro-off run: same worker, genuine base-state owner, same forcing.
  off_parameters=parameters;off_parameters%macropore_active=.false.
  deallocate(off_parameters%macropore) ! Inactive option has no immutable macro carrier either.
  off_physical=physical;deallocate(off_physical%macropore)
  off_template=template;off_template%optional_state_layout_id=FMR_OPTIONAL_STATE_LAYOUT_BASE
  off_column=column
  off_config=config
  history=command_argument_count()>0
  if (history) then
    call get_command_argument(1,mode)
    call require(command_argument_count()==1.and.mode=='history','expected history or no arguments')
    ! Preserve the genuine refusal on the same worker and physical forcing.
    call fmr_new_b110_committed_state(off_origin,column_id,off_physical,0.0_real64,ok)
    call require(ok,'baseline origin')
    call refused(off_origin,config,.false.)
    off_config%transaction%temporal_mode=TX_TEMPORAL_MODEL_CERTIFICATE
    off_config%transaction%temporal_tolerance=0.0_real64
    off_config%model_temporal_indicator_budget_available=.true.
    off_config%model_temporal_indicator_budget=local_budget
    off_config%transaction%max_retries=16
    off_config%max_committed_substeps=128
    ! Isolate extra work limits from the change of temporal policy.
    matched=config
    matched%transaction%max_retries=off_config%transaction%max_retries
    matched%max_committed_substeps=off_config%max_committed_substeps
    call refused(off_origin,matched,.false.)
    off_template%numerical_continuation_layout_id=FMR_NUMERICAL_CONTINUATION_RICHARDS_TEMPORAL_HISTORY
    call check_history_inputs()
  end if
  call new_origin(off_origin,ok)
  call require(ok,'off origin')
  call fmr_capture_checkpoint(off_origin,off_checkpoint,ok);call require(ok,'off checkpoint')
  call backend%run_trial(off_column,off_template,off_parameters,off_origin,forcing,off_config,0.0_real64,dt, &
       off_checkpoint,off_result_first,off_candidate,off_diagnostics)
  write(*,'(*(g0))')'OFF_INITIAL|STATUS=',off_result_first%status,'|ADMISSION=',off_diagnostics%admission_rejections,'|ATTEMPTS=',off_diagnostics%attempts,'|HEAD=',off_diagnostics%headcalc_calls,'|MASS=',off_result_first%mass%residual,'|SOLVER_REJ=',off_diagnostics%solver_rejections,'|TEMP_REJ=',off_diagnostics%temporal_rejections,'|MASS_REJ=',off_diagnostics%mass_rejections,'|TEMP_MAX=',off_diagnostics%max_temporal_indicator,'|MASS_MAX=',off_diagnostics%max_abs_step_mass_residual
  call require(off_result_first%completed,'first actual off trial')
  if(history)then
    call check_balance(off_result_first,off_diagnostics)
    call require(off_diagnostics%temporal_rejections>0,'actual time refinement')
    write(*,'(*(g0))')'LOCAL_BUDGET_CM=',local_budget,'|ACCEPTED=',off_diagnostics%accepted_substeps
  end if
  call off_candidate%snapshot(snapshot,available);call require(available,'off candidate snapshot')
  if(history)call inspect_rate(snapshot,accepted_rate)
  select type(t=>snapshot)
  class is(fmr_b110_physical_state_t)
   if(.not.history)call require(same_type_as(t,off_physical),'exact base state type')
   off_heads=t%pressure_head;off_water=t%water_content
   call require(.not.allocated(t%macropore),'off has no macro persistent state')
  class default
   error stop 'unexpected off snapshot type'
  end select
  deallocate(snapshot)
  off_fluxes=[off_result_first%mass%total_in,off_result_first%mass%total_out];off_mass=off_result_first%mass%residual
  call backend%commit_trial_candidate(off_origin,off_candidate,off_diagnostics,did_commit,commit_status)
  call require(did_commit,'first off commit')
  call off_origin%clone(snapshot)
  select type(k=>snapshot)
  type is(kernel_committed_state_t)
   off_accepted(1)=k
  class default
   error stop 'off owner clone type'
  end select
  deallocate(snapshot)
  call fmr_export_committed_restart([off_column],[off_template],off_accepted,parameters%parameter_set_id,off_bundle,ok,commit_status)
  call require(ok.and.commit_status==FMR_RESTART_OK,'off actual restart export')
  call fmr_restore_committed_restart(off_bundle,parameters%parameter_set_id,[off_column],[off_template],off_restored,ok,commit_status)
  call require(ok.and.commit_status==FMR_RESTART_OK,'off actual restart restore')
  call fmr_export_committed_restart([off_column],[off_template],off_restored,parameters%parameter_set_id,restored_bundle,ok,commit_status)
  call require(ok.and.commit_status==FMR_RESTART_OK,'off actual restart re-export')
  call require(off_bundle%records(1)%revision==restored_bundle%records(1)%revision,'cold revision identity')
  if(history)call match_rate(restored_bundle%records(1)%physical_state)
  select type(t=>restored_bundle%records(1)%physical_state)
  class is(fmr_b110_physical_state_t)
   if(.not.history)call require(same_type_as(t,off_physical),'exact base state type')
   call require(all(transfer(t%pressure_head,[0_int64],numnod)==transfer(off_heads,[0_int64],numnod)),'cold complete heads')
   call require(all(transfer(t%water_content,[0_int64],numnod)==transfer(off_water,[0_int64],numnod)),'cold complete water')
  class default
   error stop 'cold wrong state type'
  end select

  call backend%run_trial(column,template,parameters,committed,forcing,config,0.0_real64,dt,checkpoint, &
       result,candidate,diagnostics)
  write(error_unit,'(*(g0))') 'PPA_WU05A8_FMR_DIAG|STATUS=',result%status,'|COMPLETED=',result%completed, &
       '|ADMISSION_REJECTIONS=',diagnostics%admission_rejections,'|TRANSACTION_CALLS=',diagnostics%transaction_calls, &
       '|ATTEMPTS=',diagnostics%attempts,'|RETRIES=',diagnostics%retries,'|HEAD_CALC=',diagnostics%headcalc_calls, &
       '|NONLINEAR=',diagnostics%nonlinear_iterations,'|CANDIDATE_READY=',candidate%ready()
  flush(error_unit)
  call require(result%status==CANONICAL_STATUS_COMPLETED .and. result%completed,'FMR macropore trial completed')
  call require(result%mass%complete,'FMR macropore mass complete')
  call require(result%mass%missing_contribution_mask==TX_MASS_MISSING_NONE,'FMR macropore mass missing mask')
  call require(abs(result%mass%residual)<=1.0e-9_real64,'FMR macropore mass residual')
  call require(candidate%ready(),'FMR macropore candidate ready')

  ! A trial must not mutate committed authority.
  call committed%snapshot(snapshot,available)
  call require(available,'precommit snapshot available')
  select type(s=>snapshot)
  type is(fmr_b110_physical_state_t)
    call require(allocated(s%macropore),'precommit macro state present')
    call require(abs(sum(s%macropore%water_domain_cp)-macro_before)<=1.0e-14_real64, &
         'trial leaves committed macropore storage unchanged')
  class default
    error stop 'A8 precommit snapshot type'
  end select
  deallocate(snapshot)

  call backend%commit_trial_candidate(committed,candidate,diagnostics,did_commit,commit_status)
  call require(did_commit,'FMR macropore candidate committed')
  call require(committed%current_revision()==1_int64,'FMR macropore revision advanced')
  call require(.not.candidate%ready(),'committed candidate consumed')

  call committed%snapshot(snapshot,available)
  call require(available,'postcommit snapshot available')
  select type(s=>snapshot)
  type is(fmr_b110_physical_state_t)
    call require(allocated(s%macropore),'postcommit macro state present')
    call require(s%macropore%ready(),'postcommit macro state ready')
    macro_after=sum(s%macropore%water_domain_cp)
    call require(macro_after<macro_before,'postcommit macro storage responds to matrix exchange')
    call require(abs(sum(s%macropore%water_domain_cp)-macro_after)<=1.0e-14_real64,'macro storage finite identity')
  class default
    error stop 'A8 postcommit snapshot type'
  end select

  write(*,'(*(g0))') 'PPA_WU05A8_FMR_MACRO_TRIAL|MASS=',result%mass%residual, &
       '|MACRO_BEFORE=',macro_before,'|MACRO_AFTER=',macro_after, &
       '|HEAD_CALC=',diagnostics%headcalc_calls,'|NONLINEAR=',diagnostics%nonlinear_iterations
  print '(a)', 'PPA_WU05A8_FMR_MACRO_TRIAL=PASS'

  ! Macro-on has just committed on this same backend. Recreate only the first
  ! off physical origin, not worker/scratch; then repeat the exact off request.
  call new_origin(off_origin,ok)
  call require(ok,'second independent off origin')
  call fmr_capture_checkpoint(off_origin,off_checkpoint,ok);call require(ok,'second off checkpoint')
  call backend%run_trial(off_column,off_template,off_parameters,off_origin,forcing,off_config,0.0_real64,dt, &
       off_checkpoint,off_result_again,off_candidate,off_diagnostics)
  call require(off_result_again%completed,'second actual off trial')
  if(history)call check_balance(off_result_again,off_diagnostics)
  call off_candidate%snapshot(snapshot,available);call require(available,'second off snapshot')
  if(history)call match_rate(snapshot)
  select type(t=>snapshot)
  class is(fmr_b110_physical_state_t)
   if(.not.history)call require(same_type_as(t,off_physical),'exact base state type')
   call require(.not.allocated(t%macropore),'macro state must not leak into off owner')
   call require(all(transfer(t%pressure_head,[0_int64],numnod)==transfer(off_heads,[0_int64],numnod)),'off on off exact head')
   call require(all(transfer(t%water_content,[0_int64],numnod)==transfer(off_water,[0_int64],numnod)),'off on off exact water')
  class default
   error stop 'second off wrong snapshot type'
  end select
  call require(all([off_result_again%mass%total_in,off_result_again%mass%total_out]==off_fluxes),'off on off exact integrated fluxes')
  call require(off_result_again%mass%residual==off_mass,'off on off exact mass')
  call require(abs(off_mass)<=1.0e-10_real64,'off unchanged hard mass')
  if(history)then
    storage_change=sum((off_water-water)*dz)
    call require(off_fluxes(1)==0.0_real64.and.off_fluxes(2)>0.0_real64,'actual free drainage')
    call require(abs(storage_change+off_fluxes(2))<=1.0e-10_real64,'independent storage balance')
    call require(maxval(abs(off_heads-heads))>endpoint_target,'nonstationary off trajectory')
    call verify_continuation()
    call verify_refinement()
    call compare_day()
    write(*,'(*(g0))')'FREE_DRAINAGE|OUT_CM=',off_fluxes(2),'|BALANCE_CM=',storage_change+off_fluxes(2)
    print '(a)','ARCH_MOD30_EVOLVING_OFF_ON_OFF=PASS'
  end if
  print '(a)','ARCH_MOD01_SAME_WORKER_OFF_ON_OFF_AND_RESTART_RECORD=PASS'

contains

  subroutine new_origin(origin,valid)
    type(kernel_committed_state_t),intent(out)::origin
    logical,intent(out)::valid
    if(history)then
      call fmr_new_b110_temporal_indicator_committed_state(origin,column_id,off_physical,0.0_real64,valid,origin_rate)
    else
      call fmr_new_b110_committed_state(origin,column_id,off_physical,0.0_real64,valid)
    end if
  end subroutine

  subroutine refused(origin,cfg,missing)
    type(kernel_committed_state_t),intent(in)::origin
    type(canonical_numerical_config_t),intent(in)::cfg
    logical,intent(in)::missing
    type(kernel_checkpoint_t)::cp
    type(kernel_result_t)::r
    type(kernel_candidate_state_t)::trial
    type(kernel_diagnostics_t)::d
    logical::valid
    call fmr_capture_checkpoint(origin,cp,valid)
    call require(valid,'negative checkpoint')
    call backend%run_trial(off_column,off_template,off_parameters,origin,forcing,cfg,0.0_real64,dt,cp,r,trial,d)
    call require(.not.r%completed.and..not.trial%ready(),'refused step unpublished')
    call require(origin%current_revision()==0_int64,'unchanged revision')
    call require(d%mass_rejections==0.and.d%solver_rejections==0,'temporal failure only')
    if(missing)then
      call require(d%temporal_certificate_unavailable_rejections>0,'missing certificate rejected')
    else
      call require(d%temporal_rejections==1+cfg%transaction%max_retries,'full/half retry limit')
      call require(d%headcalc_calls==3*d%temporal_rejections,'one full and two half solves per attempt')
      write(*,'(*(g0))')'IDENTITY|TEMP_REJ=',d%temporal_rejections,'|HEAD=',d%headcalc_calls
    end if
  end subroutine

  subroutine check_history_inputs()
    type(canonical_numerical_config_t)::cfg
    type(fmr_b110_physical_forcing_t)::steady
    type(kernel_committed_state_t)::origin
    type(kernel_checkpoint_t)::cp
    type(kernel_result_t)::r
    type(kernel_candidate_state_t)::trial
    type(kernel_diagnostics_t)::d
    class(transaction_state_t),allocatable::view
    logical::valid
    cfg=off_config
    cfg%transaction%max_retries=0
    call fmr_new_b110_temporal_indicator_committed_state(origin,column_id,off_physical,0.0_real64,valid)
    call require(valid,'unseeded origin')
    call refused(origin,cfg,.true.)
    ! Uniform pressure with q_top = q_bottom = -K is steady before shutoff.
    ! Verify the zero prior dh/dt with a real trial. The actual run uses q_top=0.
    origin_rate=0.0_real64
    call new_origin(origin,valid)
    call require(valid,'steady origin')
    call fmr_capture_checkpoint(origin,cp,valid)
    call require(valid,'steady checkpoint')
    steady=forcing
    steady%top_flux=-cond(1)
    call backend%run_trial(off_column,off_template,off_parameters,origin,steady,cfg,0.0_real64,dt,cp,r,trial,d)
    call require(r%completed.and.trial%ready(),'steady predecessor')
    call check_balance(r,d)
    call require(abs(r%mass%total_in-cond(1)*dt)<=1.0e-10_real64,'steady inflow')
    call require(abs(r%mass%total_out-cond(1)*dt)<=1.0e-10_real64,'steady drainage')
    call trial%snapshot(view,valid)
    call require(valid,'steady snapshot')
    call inspect_rate(view,origin_rate)
    call require(all(origin_rate==0.0_real64),'steady head derivative')
    cfg%model_temporal_indicator_budget_available=.false.
    call refused(origin,cfg,.true.)
    print '(a)','ARCH_MOD30_ORIGINAL_REFUSAL_AND_MISSING_INPUTS=PASS'
  end subroutine

  subroutine inspect_rate(state,rate)
    class(transaction_state_t),intent(in)::state
    real(real64),intent(out)::rate(numnod)
    real(real64),allocatable::values(:)
    logical::valid
    select type(state)
    type is(fmr_b110_temporal_indicator_state_t)
      call state%temporal_history_snapshot(values,valid)
      call require(valid,'history present')
      call require(size(values)==numnod,'history extent')
      rate=values
    class default
      error stop 'unexpected history type'
    end select
  end subroutine

  subroutine match_rate(state)
    class(transaction_state_t),intent(in)::state
    real(real64)::rate(numnod)
    call inspect_rate(state,rate)
    call require(any(accepted_rate/=0.0_real64),'active temporal history')
    call require(all(transfer(rate,[0_int64])==transfer(accepted_rate,[0_int64])),'exact temporal history')
  end subroutine

  subroutine check_balance(r,d)
    type(kernel_result_t),intent(in)::r
    type(kernel_diagnostics_t),intent(in)::d
    call require(r%completed.and.r%mass%complete,'completed with all mass terms')
    call require(r%mass%missing_contribution_mask==TX_MASS_MISSING_NONE,'complete ledger')
    call require(abs(r%mass%residual)<=1.0e-10_real64.and.d%max_abs_step_mass_residual<=1.0e-10_real64,'water balance')
    call require(d%mass_rejections==0.and.d%solver_rejections==0,'no physical rejections')
    call require(d%max_temporal_indicator<=1.0_real64.and.d%accepted_substeps>0,'accepted temporal certificate')
    call require(d%temporal_certificate_unavailable_rejections==0,'no missing certificate')
  end subroutine

  subroutine advance_off(origin,t0,t1,values)
    type(kernel_committed_state_t),intent(inout)::origin
    real(real64),intent(in)::t0,t1
    real(real64),intent(out)::values(3*numnod+4)
    type(kernel_checkpoint_t)::cp
    type(kernel_result_t)::r
    type(kernel_candidate_state_t)::trial
    type(kernel_diagnostics_t)::d
    class(transaction_state_t),allocatable::view
    logical::valid
    integer::status
    real(real64)::rate(numnod)
    call fmr_capture_checkpoint(origin,cp,valid)
    call require(valid,'continuation checkpoint')
    call backend%run_trial(off_column,off_template,off_parameters,origin,forcing,off_config,t0,t1,cp,r,trial,d)
    call check_balance(r,d)
    call require(r%mass%total_in==0.0_real64.and.r%mass%total_out>0.0_real64,'drainage only')
    call backend%commit_trial_candidate(origin,trial,d,valid,status)
    call require(valid,'continuation commit')
    call origin%snapshot(view,valid)
    call require(valid,'continuation snapshot')
    call inspect_rate(view,rate)
    select type(view)
    type is(fmr_b110_temporal_indicator_state_t)
      call require(.not.allocated(view%macropore),'matrix continuation has no macro owner')
      values=[view%pressure_head,view%water_content,rate,view%ponding_depth,view%groundwater_level, &
              r%mass%total_in,r%mass%total_out]
    class default
      error stop 'unexpected continuation'
    end select
  end subroutine

  subroutine verify_continuation()
    real(real64)::direct(3*numnod+4),restored(3*numnod+4)
    integer,parameter::intervals=1000
    integer::i
    real(real64)::drained,initial_storage,storage,max_balance
    initial_storage=sum(water*dz)+off_physical%ponding_depth
    drained=off_fluxes(2)
    max_balance=abs(storage_change+drained)
    do i=2,intervals
      call advance_off(off_accepted(1),dt*(i-1),dt*i,direct)
      call advance_off(off_restored(1),dt*(i-1),dt*i,restored)
      call require(all(transfer(direct,[0_int64])==transfer(restored,[0_int64])),'exact restart continuation')
      drained=drained+direct(size(direct))
      storage=sum(direct(numnod+1:2*numnod)*dz)+direct(3*numnod+1)
      max_balance=max(max_balance,abs(storage-initial_storage+drained))
      call require(max_balance<=1.0e-10_real64,'cumulative storage plus drainage')
    end do
    write(*,'(*(g0))')'DAY|INTERVALS=',intervals,'|OUT_CM=',drained,'|MAX_BALANCE_CM=',max_balance, &
         '|TOP_HEAD_CM=',direct(1),'|BOTTOM_HEAD_CM=',direct(numnod)
    day_heads=direct(1:numnod)
    day_drainage=drained
    print '(a)','ARCH_MOD30_RESTORED_CONTINUATION=PASS'
  end subroutine

  ! A local defect budget is not an end-of-day error guarantee. Evaluate
  ! 16000 intervals against two finer grids, keeping the coarse comparison.
  subroutine compare_day()
    type(kernel_committed_state_t)::origin
    real(real64)::values(3*numnod+4),drained,change,previous(numnod),step
    integer,parameter::grids(6)=[2000,4000,8000,16000,32000,64000]
    real(real64)::reference_heads(numnod),reference_drainage,replay(3*numnod+4),difference
    type(kernel_committed_state_t)::resumed(1)
    type(fmr_committed_restart_bundle_t)::record
    integer::status
    integer::i,j,n
    logical::valid
    previous=day_heads
    reference_heads=0.0_real64
    reference_drainage=0.0_real64
    do j=1,size(grids)
      n=grids(j)
      step=1.0_real64/n
      call new_origin(origin,valid)
      call require(valid,'day refinement origin')
      drained=0.0_real64
      do i=1,n
        call advance_off(origin,step*(i-1),step*i,values)
        drained=drained+values(size(values))
        if(n==16000)then
          if(i==n/2)then
            call fmr_export_committed_restart([off_column],[off_template],[origin],parameters%parameter_set_id, &
                 record,valid,status)
            call require(valid.and.status==FMR_RESTART_OK,'midday export')
            call fmr_restore_committed_restart(record,parameters%parameter_set_id,[off_column],[off_template], &
                 resumed,valid,status)
            call require(valid.and.status==FMR_RESTART_OK,'midday restore')
          else if(i>n/2)then
            call advance_off(resumed(1),step*(i-1),step*i,replay)
            call require(all(transfer(values,[0_int64])==transfer(replay,[0_int64])),'midday continuation')
          end if
        end if
      end do
      change=sum((values(numnod+1:2*numnod)-water)*dz)+values(3*numnod+1)
      call require(abs(change+drained)<=1.0e-10_real64,'refined day balance')
      write(*,'(*(g0))')'DAY_GRID|N=',n,'|OUT_CM=',drained,'|DELTA_OUT_CM=',abs(day_drainage-drained), &
        '|MAX_DH_CM=',maxval(abs(day_heads-values(1:numnod))),'|FROM_PRIOR_CM=',maxval(abs(previous-values(1:numnod)))
      if(n==16000)then
        reference_heads=values(1:numnod)
        reference_drainage=drained
      else if(n>16000)then
        difference=maxval(abs(reference_heads-values(1:numnod)))
        write(*,'(*(g0))')'DAY_CHECK|N=',n,'|MAX_DH_CM=',difference,'|DELTA_OUT_CM=',abs(reference_drainage-drained)
        call require(difference<endpoint_target,'refined day endpoint discrepancy')
      end if
      previous=values(1:numnod)
    end do
    print '(a)','ARCH_MOD30_MIDDAY_RESTART_AND_REFINEMENT=PASS'
  end subroutine

  subroutine verify_refinement()
    ! Independent subdivisions of the same interval, with the same physical
    ! inputs and error policy. This is a refinement check, not an exact solution.
    type(kernel_committed_state_t)::origin
    real(real64)::values(3*numnod+4),previous(numnod),outflow,change,delta(2)
    integer,parameter::grids(3)=[128,256,512]
    integer::i,j,n
    logical::valid
    do j=1,size(grids)
      n=grids(j)
      call new_origin(origin,valid)
      call require(valid,'refinement origin')
      outflow=0.0_real64
      do i=1,n
        call advance_off(origin,dt*(i-1)/n,dt*i/n,values)
        outflow=outflow+values(size(values))
      end do
      change=sum((values(numnod+1:2*numnod)-water)*dz)+values(3*numnod+1)
      call require(abs(change+outflow)<=1.0e-10_real64,'refined water balance')
      if(j>1)delta(j-1)=maxval(abs(values(1:numnod)-previous))
      previous=values(1:numnod)
      write(*,'(*(g0))')'REFINED|N=',n,'|OUT_CM=',outflow,'|MAX_DH_CM=',maxval(abs(previous-off_heads))
    end do
    call require(delta(2)<delta(1).and.delta(2)<0.1_real64*endpoint_target,'refined endpoints agree')
    call require(maxval(abs(previous-off_heads))<endpoint_target,'adaptive endpoint against finest grid')
    write(*,'(*(g0))')'GRID_DIFF_CM=',delta(1),'|',delta(2)
  end subroutine

  subroutine initialize_parameters(p)
    type(fmr_b110_physical_parameters_t),intent(out)::p
    integer::k
    p%parameter_set_id=508001_int64
    p%active_nodes=numnod
    allocate(p%z(numnod),p%dz(numnod),p%node_distance(numnod),p%cofgen(24,numnod))
    p%z=z; p%dz=dz; p%node_distance=disnod(1:numnod)
    p%cofgen=0.0_real64
    do k=1,numnod
      p%cofgen(1,k)=0.02_real64; p%cofgen(2,k)=0.427494_real64; p%cofgen(3,k)=31.225016_real64
      p%cofgen(4,k)=0.021659_real64; p%cofgen(5,k)=0.98087_real64; p%cofgen(6,k)=1.734737_real64
      p%cofgen(7,k)=1.0_real64-1.0_real64/p%cofgen(6,k); p%cofgen(8,k)=p%cofgen(4,k)
      p%cofgen(10,k)=p%cofgen(3,k); p%cofgen(11,k)=0.999_real64; p%cofgen(12,k)=0.99_real64*p%cofgen(3,k)
      p%cofgen(22,k)=-1.0e6_real64; p%cofgen(23,k)=1.0e-12_real64
    end do
    p%bottom_mode=7
    p%swkimpl=0
    p%swkmean=1
    p%swsophy=0
    p%max_iterations=64
    p%max_backtracking=24
    p%min_step_duration=1.0e-12_real64
    p%compartment_balance_tolerance=1.0e-12_real64
    p%total_balance_tolerance=1.0e-12_real64
    p%head_abs_tolerance=1.0e-12_real64
    p%head_rel_tolerance=1.0e-12_real64
    p%ponding_tolerance=1.0e-12_real64
    p%root_extraction_active=.false.
    p%macropore_active=.false.
    p%snow_active=.false.
    p%hysteresis_active=.false.
    p%tabulated_hydraulics_active=.false.
    p%direct_retention_active=.false.
    p%elasticity_active=.false.
    p%frost_active=.false.
    p%soil_temperature_active=.false.
    p%black_evaporation_active=.false.
    p%boesten_evaporation_active=.false.
    p%drainage_response_active=.false.
  end subroutine initialize_parameters

  subroutine initialize_macropore_config(p,initialized)
    type(fmr_b110_physical_parameters_t),intent(inout)::p
    logical,intent(out)::initialized

    allocate(static_volume(numnod),domain_fraction(1,numnod),diameter(numnod),theta_s(numnod),theta_r(numnod), &
         wall_correction(numnod),sorp_max(numnod),sorp_alpha(numnod),conductivity(numnod),entry_head(numnod), &
         sorp_fac_parallel(numnod),ksat_horizontal(numnod),cdarcy(1,numnod),potential_bottom(1))
    static_volume=0.25_real64
    domain_fraction=1.0_real64
    diameter=4.0_real64
    theta_s=0.427494_real64
    theta_r=0.02_real64
    wall_correction=0.95_real64
    sorp_max=0.001_real64
    sorp_alpha=0.5_real64
    conductivity=0.0_real64
    entry_head=-1.0_real64
    sorp_fac_parallel=0.5_real64
    ksat_horizontal=0.0_real64
    cdarcy=0.0_real64
    potential_bottom=numnod

    allocate(p%macropore)
    call initialize_fmr_macropore_standard_config(p%macropore,1,static_volume,domain_fraction,potential_bottom, &
         z,dz,diameter,theta_s,theta_r,wall_correction,sorp_max,sorp_alpha,conductivity,entry_head, &
         sorp_fac_parallel,ksat_horizontal,cdarcy,1.0_real64,1.0_real64,0,initialized)
  end subroutine initialize_macropore_config

  subroutine initialize_forcing(f)
    type(fmr_b110_physical_forcing_t),intent(out)::f
    f%top_flux=0.0_real64
    f%top_head=0.0_real64
    f%bottom_flux=0.0_real64
    f%bottom_head=-100.0_real64
    allocate(f%drainage_flux_by_level(1,numnod),f%subsurface_irrigation_source(numnod),f%root_extraction_sink(numnod))
    f%drainage_flux_by_level=0.0_real64
    f%subsurface_irrigation_source=0.0_real64
    f%root_extraction_sink=0.0_real64
  end subroutine initialize_forcing

  subroutine require(condition,label)
    logical,intent(in)::condition
    character(len=*),intent(in)::label
    if(.not.condition)then
      write(error_unit,'(a,1x,a)') 'PPA_WU05A8_FMR_FAIL',trim(label)
      flush(error_unit)
      error stop 1
    end if
  end subroutine require

end program arch_mod01_macro_switch
