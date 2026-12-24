program test_ppa_wu05a8_fmr_macropore_trial
  use, intrinsic :: iso_fortran_env, only: int64, real64, error_unit
  use mod_transaction_reference, only: transaction_state_t, TX_TEMPORAL_EXTERNAL_FULL_HALF, TX_MASS_MISSING_NONE,TX_TEMPORAL_MODEL_CERTIFICATE
  use mod_canonical_contracts, only: canonical_numerical_config_t, CANONICAL_STATUS_COMPLETED
  use mod_kernel_transactions, only: kernel_committed_state_t, kernel_checkpoint_t, kernel_result_t, &
       kernel_candidate_state_t, kernel_diagnostics_t
  use mod_fmr_runtime_core, only: fmr_logical_column_t, fmr_template_t, &
       FMR_BACKEND_SERIALIZED_REFERENCE, FMR_NUMERICAL_CONTINUATION_NONE, FMR_OPTIONAL_STATE_LAYOUT_MACROPORE,FMR_OPTIONAL_STATE_LAYOUT_BASE, &
       FMR_NUMERICAL_CONTINUATION_RICHARDS_TEMPORAL_HISTORY
  use mod_fmr_checkpoint_orchestrator, only: fmr_capture_checkpoint
  use mod_fmr_serialized_reference_backend, only: fmr_b110_physical_parameters_t, fmr_b110_physical_forcing_t, &
       fmr_b110_physical_state_t, fmr_serialized_reference_backend_t, fmr_new_b110_committed_state, fmr_serialized_physical_observation_t,prepare_fmr_b110_default_mvg, &
       fmr_new_b110_temporal_indicator_committed_state,fmr_b110_temporal_indicator_state_t
  use mod_fmr_macropore_configuration, only: initialize_fmr_macropore_standard_config
  use mod_macropore_single_column_runtime, only: macropore_runtime_policy_t, macropore_single_column_runtime_t
  use mod_ppa_wu05a5_multi_domain_process, only: macropore_geometry_result_t, evaluate_macropore_geometry
  use mod_macropore_standard_storage, only: macropore_standard_storage_view_t, canonicalize_macropore_standard_storage
  use mod_b110_default_mvg_provider, only: b110_default_mvg_parameters_t, b110_default_mvg_provider_t, &
       initialize_b110_default_mvg_parameters, bind_b110_default_mvg_provider
  use mod_fmr_macropore_standard_restart_file
  use mod_fixed_flux_top_boundary_provider, only: fixed_flux_top_boundary_provider_t
  implicit none
  type(macropore_single_column_runtime_t) :: injected_macro_executor

  integer(int64),parameter :: column_id=508001_int64
  real(real64) :: dt=1.0e-3_real64
  integer::numnod=2,refinement_steps=1,grid_index,parse_status
  real(real64),allocatable::z(:),dz(:),disnod(:)
  character(32)::numeric_argument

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
  real(real64),allocatable :: heads(:),water(:),cond(:),cap(:),dkdh(:)
  real(real64) :: macro_before, macro_after
  type(fmr_serialized_physical_observation_t)::obs
  character(32)::case_name
  logical :: ok, did_commit, available
  integer :: commit_status

  call get_command_argument(1,case_name)
  if(trim(case_name)=='refine')then
    call get_command_argument(2,numeric_argument);read(numeric_argument,*,iostat=parse_status)refinement_steps
    call require(parse_status==0,'valid refinement step count')
    call get_command_argument(3,numeric_argument);read(numeric_argument,*,iostat=parse_status)numnod
    call require(parse_status==0,'valid explicit runtime grid')
    call require(refinement_steps>=1.and.refinement_steps<=4,'selected refinement time envelope')
    call require(numnod==2.or.numnod==4.or.numnod==8,'selected refinement grid envelope')
    dt=1d-3/refinement_steps
  endif
  allocate(z(numnod),dz(numnod),disnod(numnod+1),heads(numnod),water(numnod),cond(numnod),cap(numnod),dkdh(numnod))
  dz=2d0/numnod;disnod=dz(1);disnod(1)=.5d0*dz(1)
  do grid_index=1,numnod
    z(grid_index)=-(grid_index-.5d0)*dz(grid_index)
  enddo
  call initialize_parameters(parameters)
  call initialize_macropore_config(parameters,ok)
  call require(ok,'physical macropore config initialized')
  parameters%macropore_active=.true.
  if(index(trim(case_name),'drainage')>0)parameters%parameter_set_id=508004_int64
  if(index(trim(case_name),'wetdry')>0)parameters%parameter_set_id=508003_int64
  if(numnod/=2)parameters%parameter_set_id=508001_int64+100*numnod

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
  if(trim(case_name)=='matrix-gwl-absent')then
    call absent_groundwater_contract()
    stop
  endif
  call physical%macropore%initialize(1,numnod,ok)
  call require(ok,'macropore continuation initialized')
  physical%macropore%dynamic_volume_cp=0.0_real64
  call evaluate_macropore_geometry(parameters%macropore%geometry,physical%macropore%dynamic_volume_cp,geometry)
  call require(geometry%valid,'initial macropore geometry')
  physical%macropore%icp_bottom_domain=geometry%bottom_domain
  physical%macropore%volume_domain_cp=geometry%volume_domain_cp
  physical%macropore%water_domain_cp=0.0_real64
  physical%macropore%water_domain_cp(1,numnod)=0.20_real64
  if(index(trim(case_name),'wetdry')>0)physical%macropore%water_domain_cp(1,numnod)=.2499999d0
  if(index(trim(case_name),'drainage')>0)then
    physical%macropore%water_domain_cp(1,numnod)=.25d0
    physical%macropore%water_domain_cp(1,1)=.20d0
  endif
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
  if(numnod/=2)template%vertical_layout_id=508003_int64+numnod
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
  policy%inner_richards_exchange_enabled=.true.
  policy%max_correctors=80
  policy%exchange_relative_tolerance=1.0e-10_real64
  policy%exchange_floor=1.0e-12_real64
  policy%damping_previous_weight=0.5_real64
  policy%solver_mass_tolerance_cm=1.0e-9_real64
  policy%internal_exchange_tolerance_cm=1.0e-9_real64

  call backend%initialize(top)
  call backend%configure_macropore_policy(policy,ok,executor=injected_macro_executor)
  call require(ok,'macropore policy configured independently')

  if(trim(case_name)=='refine')then
    call refinement_case()
    stop
  endif

  if(index(trim(case_name),'wetdry')>0)then
    call wetdry_case()
    stop
  endif

  if(trim(case_name)=='matrix-only')then
    call matrix_only()
    stop
  endif

  if(index(trim(case_name),'cold-')==1)then
    call cold_case()
    stop
  endif

  if(trim(case_name)=='reject-retry')then
    parameters%max_iterations=1
    config%transaction%max_retries=0
    call backend%run_trial(column,template,parameters,committed,forcing,config,0.0_real64,.1_real64,checkpoint, &
         result,candidate,diagnostics,trace_accepted_water_flux_substeps=.true.)
    write(*,*)'PRIORITY04_REJECT ',result%completed,candidate%ready(),diagnostics%headcalc_calls
    call require(.not.result%completed.and..not.candidate%ready().and.diagnostics%headcalc_calls>0,'actual nonlinear rejection')
    call committed%snapshot(snapshot,available);call require(available,'rejected owner snapshot')
    select type(s=>snapshot)
    type is(fmr_b110_physical_state_t)
      call require(all(s%pressure_head==physical%pressure_head).and.all(s%water_content==physical%water_content), &
           'rejection preserves matrix authority')
      call require(s%macropore%same_values(physical%macropore),'rejection preserves complete macro authority')
    class default
      error stop 'unexpected rejection owner type'
    end select
    deallocate(snapshot)
    parameters%max_iterations=64
    config%transaction%max_retries=4
    call backend%initialize(top)
    call backend%configure_macropore_policy(policy,ok,executor=injected_macro_executor);call require(ok,'retry policy configured')
  endif

  call backend%run_trial(column,template,parameters,committed,forcing,config,0.0_real64,dt,checkpoint, &
       result,candidate,diagnostics,trace_accepted_water_flux_substeps=.true.)
  obs=backend%observation()
  write(*,*)'PRIORITY04_CORE_OBS ',obs%macropore_accepted_top_cm,obs%macropore_inner_richards_exchange_used, &
    obs%solver_equation_residual_available,obs%solver_equation_residual
  write(error_unit,'(*(g0))') 'PPA_WU05A8_FMR_DIAG|STATUS=',result%status,'|COMPLETED=',result%completed, &
       '|ADMISSION_REJECTIONS=',diagnostics%admission_rejections,'|TRANSACTION_CALLS=',diagnostics%transaction_calls, &
       '|ATTEMPTS=',diagnostics%attempts,'|RETRIES=',diagnostics%retries,'|HEAD_CALC=',diagnostics%headcalc_calls, &
       '|NONLINEAR=',diagnostics%nonlinear_iterations,'|CANDIDATE_READY=',candidate%ready()
  flush(error_unit)
  call require(result%status==CANONICAL_STATUS_COMPLETED .and. result%completed,'FMR macropore trial completed')
  call require(obs%solver_equation_residual_available,'actual full local coupled residual available')
  call require(obs%solver_equation_residual<=1.e-12_real64,'actual full local coupled residual criterion')
  call audit_water(obs,0d0,dt)
  call require(result%mass%complete,'FMR macropore mass complete')
  call require(result%mass%missing_contribution_mask==TX_MASS_MISSING_NONE,'FMR macropore mass missing mask')
  call require(abs(result%mass%residual)<=1.0e-9_real64,'FMR macropore mass residual')
  call require(candidate%ready(),'FMR macropore candidate ready')

  call audit_endpoint(committed,obs,.false.)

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
  call audit_endpoint(committed,obs,.true.)

  call committed%snapshot(snapshot,available)
  call require(available,'postcommit snapshot available')
  select type(s=>snapshot)
  type is(fmr_b110_physical_state_t)
    call require(allocated(s%macropore),'postcommit macro state present')
    call require(s%macropore%ready(),'postcommit macro state ready')
    macro_after=sum(s%macropore%water_domain_cp)
    call require(macro_after/=macro_before,'postcommit macro storage responds to actual processes')
    write(*,*)'PRIORITY04_CORE_STATE ',s%pressure_head,s%water_content,s%macropore%water_domain_cp
    call require(abs(sum(s%macropore%water_domain_cp)-macro_after)<=1.0e-14_real64,'macro storage finite identity')
  class default
    error stop 'A8 postcommit snapshot type'
  end select

  write(*,'(*(g0))') 'PPA_WU05A8_FMR_MACRO_TRIAL|MASS=',result%mass%residual, &
       '|MACRO_BEFORE=',macro_before,'|MACRO_AFTER=',macro_after, &
       '|HEAD_CALC=',diagnostics%headcalc_calls,'|NONLINEAR=',diagnostics%nonlinear_iterations
  print '(a)', 'PPA_WU05A8_FMR_MACRO_TRIAL=PASS'

contains
  subroutine absent_groundwater_contract()
    use mod_soil_water_solver_contract,only:soil_water_physical_state_t
    use mod_macropore_standard_rate_adapter,only:matrix_saturated_zone_view_t,derive_matrix_saturated_zone_view
    type(soil_water_physical_state_t)::q
    type(matrix_saturated_zone_view_t)::below,absent
    q%active_nodes=numnod;q%pressure_head=heads;q%water_content=water;q%groundwater_level=-1000d0
    call derive_matrix_saturated_zone_view(q,z,dz,below)
    q%groundwater_level=999d0
    call derive_matrix_saturated_zone_view(q,z,dz,absent)
    write(*,*)'PRIORITY04_ABSENT_GWL ',below%valid,below%active,absent%valid,absent%active
    call require(below%valid.and..not.below%active,'below-profile matrix is unsaturated')
    call require(absent%valid.and..not.absent%active,'CALCGWL absence cannot mean full saturation')
    call require(below%top_node==absent%top_node.and.below%bottom_node==absent%bottom_node,'typed absence topology')
  end subroutine
  subroutine refinement_case()
    type(kernel_committed_state_t)::owner
    class(transaction_state_t),allocatable::v
    character(1024)::output
    integer::j,status
    owner=committed
    do j=0,refinement_steps-1
      call step(owner,j*dt)
    enddo
    call owner%snapshot(v,available);call require(available,'refined accepted owner')
    select type(q=>v)
    type is(fmr_b110_physical_state_t)
      write(*,*)'PRIORITY04_REFINED_STATE ',refinement_steps,numnod, &
        sum(dz*parameters%macropore%matrix_area_fraction*q%water_content),sum(q%macropore%water_domain_cp), &
        q%pressure_head,q%water_content
    end select
    call get_command_argument(4,output)
    call write_fmr_macropore_standard_restart(trim(output),column,template,parameters%parameter_set_id, &
      parameters%macropore,owner,status)
    call require(status==MACRO_FILE_OK,'refined complete native owner')
  end subroutine

  subroutine wetdry_case()
    type(kernel_committed_state_t)::owner
    class(transaction_state_t),allocatable::v
    character(1024)::capsule,output
    integer::status,j
    call get_command_argument(2,capsule);call get_command_argument(3,output)
    if(trim(case_name)=='wetdry-write')then
      call require(physical%macropore%water_domain_cp(1,1)==0d0,'initial top cell dry')
      owner=committed
      call step(owner,0d0)
      call write_fmr_macropore_standard_restart(trim(capsule),column,template,parameters%parameter_set_id, &
        parameters%macropore,owner,status)
      call require(status==MACRO_FILE_OK,'wet endpoint checkpoint')
    else if(trim(case_name)=='wetdry-read')then
      call read_fmr_macropore_standard_restart(trim(capsule),column,template,parameters%parameter_set_id, &
        parameters%macropore,owner,status)
      call require(status==MACRO_FILE_OK,'cold wet endpoint restored')
    else
      error stop 'unknown wetdry mode'
    endif
    call owner%snapshot(v,available);call require(available,'wet endpoint owner')
    select type(q=>v)
    type is(fmr_b110_physical_state_t)
      write(*,*)'PRIORITY04_WET_ENDPOINT ',q%macropore%water_domain_cp
      call require(q%macropore%water_domain_cp(1,1)>0d0,'actual accepted top cell activates')
    end select
    deallocate(v)
    forcing%top_flux=0d0;forcing%macropore_top_input%net_rain_rate_cm_per_day=0d0
    do j=1,2
      call step(owner,j*dt)
    enddo
    call owner%snapshot(v,available);call require(available,'dry endpoint owner')
    select type(q=>v)
    type is(fmr_b110_physical_state_t)
      write(*,*)'PRIORITY04_DRY_ENDPOINT ',q%macropore%water_domain_cp
      call require(q%macropore%water_domain_cp(1,1)==0d0,'actual accepted top cell deactivates')
      call require(all(q%macropore%water_domain_cp>=0d0),'transition stocks nonnegative')
    end select
    call write_fmr_macropore_standard_restart(trim(output),column,template,parameters%parameter_set_id, &
      parameters%macropore,owner,status)
    call require(status==MACRO_FILE_OK,'transition final full state written')
    write(*,*)'PRIORITY04_WETDRY_PASS ',trim(case_name)
  end subroutine

  subroutine matrix_only()
    type(kernel_committed_state_t)::owner,history_owner
    type(fmr_b110_physical_state_t)::predecessor
    class(transaction_state_t),allocatable::v
    real(real64),allocatable::history(:)
    real(real64),parameter::ndt=1d-5
    character(1024)::output
    integer::u
    call get_command_argument(2,output)
    parameters%macropore_active=.false.;deallocate(parameters%macropore);deallocate(physical%macropore)
    template%optional_state_layout_id=FMR_OPTIONAL_STATE_LAYOUT_BASE
    call prepare_fmr_b110_default_mvg(parameters,ok);call require(ok,'macro-off real MvG prepared')
    ! Follow the existing serialized hydraulic qualification contract: execute
    ! a stationary predecessor, then retain its measured derivative for the
    ! established transient model-certificate route. No invented history.
    config%transaction%max_retries=12;config%max_committed_substeps=64
    forcing%top_flux=-cond(1)
    call fmr_new_b110_committed_state(owner,column_id,physical,0d0,ok);call require(ok,'macro-off owner')
    call fmr_capture_checkpoint(owner,checkpoint,ok);call require(ok,'macro-off checkpoint')
    call backend%run_trial(column,template,parameters,owner,forcing,config,0d0,ndt,checkpoint,result,candidate,diagnostics)
    call require(result%completed.and.candidate%ready(),'macro-off stationary predecessor')
    call backend%commit_trial_candidate(owner,candidate,diagnostics,did_commit,commit_status)
    call require(did_commit,'macro-off predecessor committed')
    call owner%snapshot(v,available);call require(available,'macro-off predecessor snapshot')
    select type(q=>v)
    type is(fmr_b110_physical_state_t)
      predecessor=q
    class default
      error stop 'unexpected macro-off predecessor type'
    end select
    deallocate(v)
    call fmr_new_b110_temporal_indicator_committed_state(history_owner,column_id,predecessor,ndt,ok, &
      (predecessor%pressure_head-physical%pressure_head)/ndt)
    call require(ok,'macro-off measured predecessor history')
    template%numerical_continuation_layout_id=FMR_NUMERICAL_CONTINUATION_RICHARDS_TEMPORAL_HISTORY
    config%transaction%temporal_mode=TX_TEMPORAL_MODEL_CERTIFICATE
    config%transaction%temporal_tolerance=0d0
    config%model_temporal_indicator_budget_available=.true.
    config%model_temporal_indicator_budget=1d-6
    forcing%top_flux=0d0
    call fmr_capture_checkpoint(history_owner,checkpoint,ok);call require(ok,'macro-off measured-history checkpoint')
    call backend%run_trial(column,template,parameters,history_owner,forcing,config,ndt,2*ndt,checkpoint, &
      result,candidate,diagnostics)
    call require(result%completed.and.candidate%ready(),'macro-off actual transient hydraulic solve')
    call require(result%mass%complete.and.abs(result%mass%residual)<=1d-9,'macro-off mass')
    obs=backend%observation()
    call require(.not.obs%solver_equation_residual_available,'macro-only residual observation does not activate off')
    call backend%commit_trial_candidate(history_owner,candidate,diagnostics,did_commit,commit_status)
    call require(did_commit,'macro-off actual transient commit')
    call history_owner%snapshot(v,available);call require(available,'macro-off transient snapshot')
    select type(q=>v)
    type is(fmr_b110_temporal_indicator_state_t)
      call require(.not.allocated(q%macropore),'macro-off state layout')
      call require(any(q%pressure_head/=predecessor%pressure_head),'macro-off actual nonstationary state')
      call q%temporal_history_snapshot(history,ok);call require(ok,'macro-off measured history retained')
      open(newunit=u,file=trim(output),access='stream',form='unformatted',status='new',action='write')
      write(u)q%active_nodes,q%pressure_head,q%water_content,q%ponding_depth,q%groundwater_level, &
        history_owner%current_revision(),result%mass%total_in,result%mass%total_out,result%mass%residual, &
        diagnostics%headcalc_calls,diagnostics%nonlinear_iterations,history
      close(u)
      write(*,*)'PRIORITY04_MATRIX_OFF_PASS ',q%pressure_head,q%water_content,result%mass%residual
    class default
      error stop 'unexpected macro-off owner type'
    end select
  end subroutine

  subroutine audit_endpoint(owner,o,at_end)
    type(kernel_committed_state_t),intent(in)::owner
    type(fmr_serialized_physical_observation_t),intent(in)::o
    logical,intent(in)::at_end
    class(transaction_state_t),allocatable::v
    logical::found
    integer::i
    call owner%snapshot(v,found);call require(found,'independent endpoint owner available')
    i=1
    if(at_end)i=size(o%accepted_water_flux_substeps)
    select type(q=>v)
    type is(fmr_b110_physical_state_t)
      associate(a=>o%accepted_water_flux_substeps(i))
        if(at_end)then
          call require(all(q%water_content==a%water_end),'accepted matrix endpoint is committed authority')
          call require(all(q%macropore%water_domain_cp==a%macropore_water_end),'accepted macro endpoint is committed authority')
        else
          call require(all(q%water_content==a%water_start),'initial matrix endpoint is committed authority')
          call require(all(q%macropore%water_domain_cp==a%macropore_water_start),'initial macro endpoint is committed authority')
        endif
      end associate
    class default
      error stop 'unexpected endpoint owner type'
    end select
  end subroutine

  subroutine audit_water(o,t0,t1)
    type(fmr_serialized_physical_observation_t),intent(in)::o
    real(real64),intent(in)::t0,t1
    real(real64)::elapsed,h,md,wd,e,mt,mb,wt,wo,mr,wr,tm,tw,te,tt,tb,twt,two
    integer::i
    call require(o%accepted_water_flux_trace_available,'independent accepted water trace available')
    call require(allocated(o%accepted_water_flux_substeps),'independent accepted substeps present')
    call require(size(o%accepted_water_flux_substeps)>0,'independent nonempty water trace')
    elapsed=t0;tm=0;tw=0;te=0;tt=0;tb=0;twt=0;two=0
    do i=1,size(o%accepted_water_flux_substeps)
      associate(a=>o%accepted_water_flux_substeps(i))
        call require(a%t0==elapsed.and.a%t1>a%t0,'accepted trace contiguous and forward')
        h=a%t1-a%t0;elapsed=a%t1
        call require(all(a%subsurface_source==0d0).and.all(a%root_sink==0d0).and.all(a%drainage_sink==0d0), &
          'declared no-other-sources process case')
        call require(a%pond_start_cm==0d0.and.a%pond_end_cm==0d0,'declared nonponded process case')
        md=sum(dz*a%matrix_area_fraction*(a%water_end-a%water_start))
        wd=sum(a%macropore_water_end-a%macropore_water_start)
        e=h*sum(a%macropore_matrix_exchange_domain)
        mt=-h*a%top_flux;mb=h*a%bottom_flux
        wt=h*sum(a%macropore_vertical_face_rate(:,1))
        wo=h*(sum(a%macropore_vertical_face_rate(:,numnod+1))+sum(a%macropore_external_outflow_rate))
        mr=md-mt-mb-e;wr=wd-wt+wo+e
        call require(abs(mr)<=1d-12,'independent matrix inventory and accepted fluxes')
        call require(abs(wr)<=1d-12,'independent macro inventory and opposite exchange')
        call require(maxval(abs(a%macropore_matrix_exchange-sum(a%macropore_matrix_exchange_domain,dim=1)))<=1d-14, &
          'same exchange enters matrix')
        if(i>1)then
          call require(all(a%water_start==o%accepted_water_flux_substeps(i-1)%water_end),'matrix accepted trace continuity')
          call require(all(a%macropore_water_start==o%accepted_water_flux_substeps(i-1)%macropore_water_end), &
            'macro accepted trace continuity')
        endif
        tm=tm+md;tw=tw+wd;te=te+e;tt=tt+mt;tb=tb+mb;twt=twt+wt;two=two+wo
      end associate
    enddo
    call require(elapsed==t1,'accepted trace covers requested interval')
    call require(abs(te)>0d0,'actual nonzero matrix macro exchange')
    if(index(trim(case_name),'drainage')>0)then
      call require(two>1d-12,'actual nonzero physical macro outflow')
      call require(o%macropore_rapid_drain_active,'selected rapid drain process active')
    endif
    write(*,*)'PRIORITY04_PAIRED_WATER ',t0,t1,tm,tw,te,tt,tb,twt,two,tm-tt-tb-te,tw-twt+two+te
    if(allocated(forcing%macropore_top_input))then
      call require(abs(tt+twt-forcing%macropore_top_input%net_rain_rate_cm_per_day*(t1-t0))<=1d-14, &
        'documented rain partitions once')
      if(forcing%macropore_top_input%net_rain_rate_cm_per_day>0d0) &
        call require(twt>0d0,'actual preferential infiltration')
    else
      call require(tt==0d0.and.twt==0d0,'zero-input exchange case')
    endif
  end subroutine

  subroutine cold_case()
    type(kernel_committed_state_t)::fresh
    character(1024)::capsule,output
    integer::status
    integer(int64)::pid
    call get_command_argument(2,capsule);call get_command_argument(3,output)
    pid=parameters%parameter_set_id
    select case(trim(case_name))
    case('cold-write','cold-write-drainage')
      call step(committed,0d0)
      call write_fmr_macropore_standard_restart(trim(capsule),column,template,pid,parameters%macropore,committed,status)
      call require(status==MACRO_FILE_OK,'standard accepted checkpoint written')
      call step(committed,dt)
      call write_fmr_macropore_standard_restart(trim(output),column,template,pid,parameters%macropore,committed,status)
      call require(status==MACRO_FILE_OK,'standard direct continuation written')
    case('cold-read','cold-read-drainage')
      call read_fmr_macropore_standard_restart(trim(capsule),column,template,pid,parameters%macropore,fresh,status)
      call require(status==MACRO_FILE_OK,'standard fresh process owner restored')
      call require(fresh%current_revision()==1,'restored revision')
      call step(fresh,dt)
      call write_fmr_macropore_standard_restart(trim(output),column,template,pid,parameters%macropore,fresh,status)
      call require(status==MACRO_FILE_OK,'standard cold continuation written')
    case('cold-existing-owner')
      call read_fmr_macropore_standard_restart(trim(capsule),column,template,pid,parameters%macropore,committed,status)
      call require(status==MACRO_FILE_INVALID,'existing owner refused')
      call require(committed%current_revision()==0,'existing owner unchanged')
    case('cold-existing-file')
      call write_fmr_macropore_standard_restart(trim(capsule),column,template,pid,parameters%macropore,committed,status)
      call require(status==MACRO_FILE_IO,'existing checkpoint refused')
    case('cold-unsupported')
      allocate(physical%micro_drought_factor_carry);physical%micro_drought_factor_carry=.75d0
      call fmr_new_b110_committed_state(fresh,column_id,physical,0d0,ok)
      call require(ok,'unsupported-store owner initialized')
      call write_fmr_macropore_standard_restart(trim(output),column,template,pid,parameters%macropore,fresh,status)
      call require(status==MACRO_FILE_INVALID,'unrepresented physical store refused')
    case default
      select case(trim(case_name))
      case('cold-wrong-parameter');pid=pid+1
      case('cold-wrong-template');template%physics_topology_id=template%physics_topology_id+1
      case('cold-wrong-forcing');column%forcing_handle=column%forcing_handle+1
      case('cold-corrupt','cold-malformed')
      case default
        error stop 'unknown cold case'
      end select
      call read_fmr_macropore_standard_restart(trim(capsule),column,template,pid,parameters%macropore,fresh,status)
      call require(status/=MACRO_FILE_OK.and..not.fresh%ready(),'invalid capsule publishes no owner')
      if(trim(case_name)=='cold-corrupt')call require(status==MACRO_FILE_CHECKSUM,'CRC refusal')
    end select
    write(*,*)'PRIORITY04_COLD_PASS ',trim(case_name)
  end subroutine

  subroutine step(owner,t)
    type(kernel_committed_state_t),intent(inout)::owner
    real(real64),intent(in)::t
    call fmr_capture_checkpoint(owner,checkpoint,ok);call require(ok,'cold trajectory checkpoint')
    call backend%run_trial(column,template,parameters,owner,forcing,config,t,t+dt,checkpoint,result,candidate,diagnostics, &
      trace_accepted_water_flux_substeps=.true.)
    obs=backend%observation()
    call require(result%completed.and.candidate%ready(),'cold trajectory actual solve converged')
    call require(obs%solver_equation_residual_available,'cold trajectory full residual available')
    call require(obs%solver_equation_residual<=1d-12,'cold trajectory full residual criterion')
    call require(result%mass%complete.and.abs(result%mass%residual)<=1d-9,'cold trajectory mass')
    call audit_water(obs,t,t+dt)
    call audit_endpoint(owner,obs,.false.)
    write(*,*)'PRIORITY04_COLD_STEP ',t,result%mass%residual,obs%solver_equation_residual,diagnostics%headcalc_calls
    call backend%commit_trial_candidate(owner,candidate,diagnostics,did_commit,commit_status)
    call require(did_commit.and..not.candidate%ready(),'cold trajectory candidate committed')
    call audit_endpoint(owner,obs,.true.)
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
    static_volume=0.25_real64*dz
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
         sorp_fac_parallel,ksat_horizontal,cdarcy,1.0_real64,1.0_real64,0,initialized, &
         rapid_enabled=index(trim(case_name),'drainage')>0,rapid_drain_type=2,rapid_drain_level_cm=-1d0, &
         rapid_area_exponent=3d0,rapid_kd_reference=.001d0,rapid_resistance_reference_day=20d0)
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
    if(trim(case_name)=='rain'.or.trim(case_name)=='refine'.or.trim(case_name)=='reject-retry'.or.index(trim(case_name),'wetdry')>0.or. &
       (index(trim(case_name),'cold-')==1.and.index(trim(case_name),'drainage')==0))then
      ! Fixed-flux provider expects the already partitioned matrix flux per
      ! column area. The separate macro request takes its surface-area share.
      f%top_flux=-.1_real64*parameters%macropore%matrix_area_fraction(1)
      allocate(f%macropore_top_input)
      f%macropore_top_input%supplied=.true.
      f%macropore_top_input%net_rain_rate_cm_per_day=.1_real64
    endif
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

end program test_ppa_wu05a8_fmr_macropore_trial
