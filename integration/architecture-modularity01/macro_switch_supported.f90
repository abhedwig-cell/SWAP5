program arch_mod01_macro_switch_supported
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
       fmr_b110_physical_state_t, fmr_serialized_reference_backend_t, fmr_new_b110_committed_state, fmr_serialized_physical_observation_t
  use mod_fmr_macropore_configuration, only: initialize_fmr_macropore_standard_config
  use mod_macropore_runtime_policy, only: macropore_runtime_policy_t
  use mod_macropore_single_column_runtime, only: macropore_single_column_runtime_t
  use mod_ppa_wu05a5_multi_domain_process, only: macropore_geometry_result_t, evaluate_macropore_geometry
  use mod_macropore_standard_storage, only: macropore_standard_storage_view_t, canonicalize_macropore_standard_storage
  use mod_b110_default_mvg_provider, only: b110_default_mvg_parameters_t, b110_default_mvg_provider_t, &
       initialize_b110_default_mvg_parameters, bind_b110_default_mvg_provider
  use mod_fixed_flux_top_boundary_provider, only: fixed_flux_top_boundary_provider_t
  use mod_fmr_committed_restart,only:fmr_committed_restart_bundle_t,fmr_export_committed_restart,fmr_restore_committed_restart,FMR_RESTART_OK
 use MOD_swap_base,only:g0_swmacro => swmacro,g0_i_instance => i_instance
 use MOD_arrays,only:g1_macp => macp,g1_mabbc => mabbc
 use MOD_params,only:g2_nihil => nihil
 use MOD_grid,only:g3_numnod => numnod,g3_z => z,g3_dz => dz,g3_disnod => disnod
 use variables,only:g4_fldaystart => fldaystart,g4_swbotb => swbotb,g4_runon => runon,g4_epd => epd,g4_reva => reva,g4_pondm1 => pondm1,g4_dt => dt,g4_runots => runots,g4_t1900 => t1900,g4_thetm1 => thetm1,g4_qrot => qrot,g4_swkimpl => swkimpl,g4_swkmean => swkmean,g4_hplate => hplate,g4_swbotb3impl => swbotb3impl,g4_swbotb3resvert => swbotb3resvert,g4_deepgw => deepgw,g4_rimlay => rimlay,g4_sw4 => sw4,g4_qbotab => qbotab,g4_fldtmin => fldtmin,g4_maxit => maxit,g4_maxbacktr => maxbacktr,g4_critdevh2cp => critdevh2cp,g4_critdevh1cp => critdevh1cp,g4_critdevponddt => critdevponddt,g4_dtmin => dtmin,g4_nodgwl => nodgwl,g4_gwlm1 => gwlm1,g4_hm1 => hm1,g4_CritDevBalCp => CritDevBalCp,g4_CritDevBalTot => CritDevBalTot,g4_h => h,g4_theta => theta,g4_kmean => kmean,g4_gwlinp => gwlinp,g4_pond => pond,g4_dtold => dtold,g4_qtop => qtop,g4_qbot => qbot,g4_hbot => hbot,g4_itnumb => itnumb,g4_fllowgwl => fllowgwl,g4_k => k,g4_dimoca => dimoca,g4_numbit => numbit,g4_fldecdt => fldecdt,g4_gwl => gwl
 use MOD_top,only:g6_q0 => q0,g6_flrunoff => flrunoff,g6_ftoph => ftoph,g6_hsurf => hsurf
 use MOD_meteo,only:g7_nraidt => nraidt
 use MOD_snow,only:g10_melt => melt
 use MOD_frost,only:g11_rfcp => rfcp
 use MOD_drain,only:g12_nrlevs => nrlevs,g12_qdra => qdra
 use MOD_irrigation,only:g13_qssdi => qssdi,g13_nird => nird
 use MOD_swap_mp,only:g14_armpss => armpss,g14_frarmtrx => frarmtrx,g14_qexcmpmtx => qexcmpmtx,g14_dfdhmp => dfdhmp,g14_ictopmp => ictopmp,g14_qmplatss => qmplatss,g14_idecmprat => idecmprat,g14_fldecmprat => fldecmprat,g14_fldecMPmbf => fldecMPmbf
  implicit none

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
  real(real64) :: macro_before, macro_after, macro_residual
  real(real64), allocatable :: accepted_macro(:,:)
  type(fmr_serialized_physical_observation_t)::off_observation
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
  integer(kind=1),allocatable::ambient_before(:),ambient_after(:)
  integer :: commit_status

  ambient_before=private_snapshot()
  call initialize_parameters(parameters)
  ! Matched common supported physics: a consistent unit-cell hydrostatic
  ! matrix, no external flux, prescribed-zero bottom. The active macro column
  ! additionally owns its original nonzero macro stock and real exchange.
  parameters%dz=1.0_real64
  parameters%z=[-0.5_real64,-1.5_real64,-2.5_real64,-3.5_real64]
  parameters%node_distance=1.0_real64
  parameters%bottom_mode=2
  call initialize_macropore_config(parameters,ok)
  call require(ok,'physical macropore config initialized')
  parameters%macropore_active=.true.

  call initialize_b110_default_mvg_parameters(hp,parameters%cofgen)
  call bind_b110_default_mvg_provider(hyd,hp,dt)
  heads=-100.0_real64-parameters%z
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
  call canonicalize_macropore_standard_storage(physical%macropore,1,parameters%z,parameters%dz,storage_view,ok)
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
  ! A failed replacement must leave the backend-owned executor intact.
  call backend%configure_macropore_policy(policy,ok)
  call require(.not.ok,'missing replacement executor refused')

  ! First macro-off run: same worker, genuine base-state owner, same forcing.
  off_parameters=parameters;off_parameters%macropore_active=.false.
  deallocate(off_parameters%macropore) ! Inactive option has no immutable macro carrier either.
  off_physical=physical;deallocate(off_physical%macropore)
  off_template=template;off_template%optional_state_layout_id=FMR_OPTIONAL_STATE_LAYOUT_BASE
  off_column=column
  call fmr_new_b110_committed_state(off_origin,column_id,off_physical,0.0_real64,ok)
  call require(ok,'off origin')
  call fmr_capture_checkpoint(off_origin,off_checkpoint,ok);call require(ok,'off checkpoint')
  call backend%run_trial(off_column,off_template,off_parameters,off_origin,forcing,config,0.0_real64,dt, &
       off_checkpoint,off_result_first,off_candidate,off_diagnostics)
  off_observation=backend%observation()
  write(*,'(*(g0))')'OFF_ROUTE=',trim(off_observation%solver_diagnostics%route),'|SOLVER_STATUS=',off_observation%solver_status
  write(*,'(*(g0))')'OFF_INITIAL|STATUS=',off_result_first%status,'|ADMISSION=',off_diagnostics%admission_rejections,'|ATTEMPTS=',off_diagnostics%attempts,'|HEAD=',off_diagnostics%headcalc_calls,'|MASS=',off_result_first%mass%residual,'|SOLVER_REJ=',off_diagnostics%solver_rejections,'|TEMP_REJ=',off_diagnostics%temporal_rejections,'|MASS_REJ=',off_diagnostics%mass_rejections,'|TEMP_MAX=',off_diagnostics%max_temporal_indicator,'|MASS_MAX=',off_diagnostics%max_abs_step_mass_residual
  call require(off_result_first%completed,'first actual off trial')
  call off_candidate%snapshot(snapshot,available);call require(available,'off candidate snapshot')
  select type(t=>snapshot)
  type is(fmr_b110_physical_state_t)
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
  select type(t=>restored_bundle%records(1)%physical_state)
  type is(fmr_b110_physical_state_t)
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
    accepted_macro=s%macropore%water_domain_cp
    macro_residual=result%mass%residual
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
  call fmr_new_b110_committed_state(off_origin,column_id,off_physical,0.0_real64,ok)
  call require(ok,'second independent off origin')
  call fmr_capture_checkpoint(off_origin,off_checkpoint,ok);call require(ok,'second off checkpoint')
  call backend%run_trial(off_column,off_template,off_parameters,off_origin,forcing,config,0.0_real64,dt, &
       off_checkpoint,off_result_again,off_candidate,off_diagnostics)
  call require(off_result_again%completed,'second actual off trial')
  call off_candidate%snapshot(snapshot,available);call require(available,'second off snapshot')
  select type(t=>snapshot)
  type is(fmr_b110_physical_state_t)
   call require(.not.allocated(t%macropore),'macro state must not leak into off owner')
   call require(all(transfer(t%pressure_head,[0_int64],numnod)==transfer(off_heads,[0_int64],numnod)),'off on off exact head')
   call require(all(transfer(t%water_content,[0_int64],numnod)==transfer(off_water,[0_int64],numnod)),'off on off exact water')
  class default
   error stop 'second off wrong snapshot type'
  end select
  call require(all([off_result_again%mass%total_in,off_result_again%mass%total_out]==off_fluxes),'off on off exact integrated fluxes')
  call require(off_result_again%mass%residual==off_mass,'off on off exact mass')
  call require(abs(off_mass)<=1.0e-10_real64,'off unchanged hard mass')
  ! Reinitializing this worker must drop its previous macro configuration.
  ! Use a new origin so that a stale checkpoint cannot explain the refusal.
  call backend%initialize(top)
  call fmr_new_b110_committed_state(committed,column_id,physical,0.0_real64,ok)
  call require(ok,'fresh macro origin after reset')
  call fmr_capture_checkpoint(committed,checkpoint,ok)
  call require(ok,'fresh macro checkpoint after reset')
  call backend%run_trial(column,template,parameters,committed,forcing,config,0.0_real64,dt,checkpoint, &
       result,candidate,diagnostics)
  call require(.not.result%completed.and..not.candidate%ready(),'no macro candidate after reset')
  call require(diagnostics%admission_rejections==1.and.diagnostics%transaction_calls==0,'reset refuses before solve')
  call require(committed%current_revision()==0_int64,'reset refusal leaves origin untouched')
  ! Retry the identical checkpoint with only the executor/policy restored.
  block
    type(macropore_single_column_runtime_t) :: executor
    call backend%configure_macropore_policy(policy,ok,executor=executor)
  end block
  call require(ok,'macro policy restored')
  call backend%run_trial(column,template,parameters,committed,forcing,config,0.0_real64,dt,checkpoint, &
       result,candidate,diagnostics)
  call require(result%completed.and.candidate%ready(),'retry after reset')
  call require(result%mass%complete.and.result%mass%residual==macro_residual,'retry exact water balance')
  call candidate%snapshot(snapshot,available)
  call require(available,'retry snapshot')
  select type(t=>snapshot)
  type is(fmr_b110_physical_state_t)
    call require(allocated(t%macropore),'retry macro owner')
    call require(all(shape(t%macropore%water_domain_cp)==shape(accepted_macro)),'retry domain shape')
    call require(all(t%macropore%water_domain_cp==accepted_macro),'retry exact domain storage')
  class default
    error stop 'unexpected retry snapshot type'
  end select
  call require(committed%current_revision()==0_int64,'retry is uncommitted')
  print '(a)','ARCH_MOD01_EXECUTOR_REPLACEMENT_RESET_AND_RETRY=PASS'
  ambient_after=private_snapshot()
  call require(size(ambient_before)==size(ambient_after),'complete fixture ambient extent')
  call require(all(ambient_before==ambient_after),'all77 ambient legacy fields preserved across off on off')
  print '(a)','ARCH_MOD01_SAME_WORKER_OFF_ON_OFF_AND_RESTART_RECORD=PASS'

contains
 function private_snapshot() result(bytes)
  integer(kind=1),allocatable::bytes(:)
  integer::unit,extent
  open(newunit=unit,status='scratch',access='stream',form='unformatted')
  write(unit) g0_swmacro,g0_i_instance,g1_macp,g1_mabbc,g2_nihil,g3_numnod,g3_z,g3_dz,g3_disnod,g4_fldaystart,g4_swbotb,g4_runon,g4_epd,g4_reva,g4_pondm1,g4_dt,g4_runots,g4_t1900,g4_thetm1,g4_qrot,g4_swkimpl,g4_swkmean,g4_hplate,g4_swbotb3impl,g4_swbotb3resvert,g4_deepgw,g4_rimlay,g4_sw4,g4_qbotab,g4_fldtmin,g4_maxit,g4_maxbacktr,g4_critdevh2cp,g4_critdevh1cp,g4_critdevponddt,g4_dtmin,g4_nodgwl,g4_gwlm1,g4_hm1,g4_CritDevBalCp,g4_CritDevBalTot,g4_h,g4_theta,g4_kmean,g4_gwlinp,g4_pond,g4_dtold,g4_qtop,g4_qbot,g4_hbot,g4_itnumb,g4_fllowgwl,g4_k,g4_dimoca,g4_numbit,g4_fldecdt,g4_gwl,g6_q0,g6_flrunoff,g6_ftoph,g6_hsurf,g7_nraidt,g10_melt,g11_rfcp,g12_nrlevs,g12_qdra,g13_qssdi,g13_nird,g14_armpss,g14_frarmtrx,g14_qexcmpmtx,g14_dfdhmp,g14_ictopmp,g14_qmplatss,g14_idecmprat,g14_fldecmprat,g14_fldecMPmbf
  inquire(unit,size=extent);allocate(bytes(extent));rewind(unit);read(unit)bytes;close(unit)
 end function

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

end program arch_mod01_macro_switch_supported
