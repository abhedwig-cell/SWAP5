  subroutine bootstrap_case()
    type(fmr_production_application_bootstrap_t)::app
    type(fmr_production_application_config_t)::input
    type(fmr_serialized_column_result_t),allocatable::outputs(:)
    type(kernel_committed_state_t)::actual
    character(1024)::prefix
    character(40)::action
    integer::st
    call get_command_argument(2,prefix);call get_command_argument(3,action)
    input%standard_macropore=.true.;input%macropore_policy=policy;input%numerical=config
    allocate(input%tiles(1));input%tiles(1)%tile_id=column_id
    input%tiles(1)%template=template;input%tiles(1)%parameters=parameters
    input%tiles(1)%base_forcing=forcing;input%tiles(1)%initial_state=physical
    if(index(trim(action),'incumbent')==1)then
      ! Existing macro-off stationary-predecessor input. A new arbitrary
      ! transient without its measured temporal history is not that contract.
      if(trim(action)=='incumbent')then
        dt=1d-5;forcing%top_flux=-cond(1);input%tiles(1)%base_forcing=forcing
      endif
      input%standard_macropore=.false.;input%macropore_policy=macropore_runtime_policy_t()
      input%tiles(1)%parameters%macropore_active=.false.
      deallocate(input%tiles(1)%parameters%macropore,input%tiles(1)%initial_state%macropore)
      input%tiles(1)%template%optional_state_layout_id=FMR_OPTIONAL_STATE_LAYOUT_BASE
      call app%initialize(input,st);call require(st==0.and.app%ready(),'incumbent macro-off profile retained')
      call app%run_standalone_with_forcing(0d0,dt,[forcing],outputs,st)
      if(trim(action)=='incumbent')then
        call require(st==0.and.outputs(1)%mass%complete.and.abs(outputs(1)%mass%residual)<=1d-9,'incumbent macro-off actual solve and mass')
      else
        call require(st/=0.and..not.outputs(1)%completed.and..not.outputs(1)%committed,'unqualified transient macro-off bootstrap refusal')
      endif
      call app%copy_committed_for_crop(1,actual,st);call require(st==0,'incumbent application owner')
      call write_base_comparison(actual,trim(prefix)//'-bootstrap-physical.bin')
      parameters=input%tiles(1)%parameters;template=input%tiles(1)%template
      committed=kernel_committed_state_t()
      call fmr_new_b110_committed_state(committed,column_id,input%tiles(1)%initial_state,0d0,ok)
      call require(ok,'independent incumbent kernel origin')
      call fmr_capture_checkpoint(committed,checkpoint,ok);call require(ok,'incumbent kernel checkpoint')
      call backend%run_trial(column,template,parameters,committed,forcing,config,0d0,dt,checkpoint,result,candidate,diagnostics)
      if(trim(action)=='incumbent-transient')then
        call require(.not.result%completed.and..not.candidate%ready(),'same transient refused by independent unchanged kernel')
        call require(diagnostics%headcalc_calls>0.and.outputs(1)%solver_headcalc_calls>0,'both refusal routes execute actual hydraulics')
        call require(actual%current_revision()==0.and.committed%current_revision()==0,'both refused routes preserve authoritative revision')
        call write_base_comparison(committed,trim(prefix)//'-kernel-physical.bin')
        call app%close(st);call require(st==0,'refused incumbent application closes')
        write(*,*)'BOOTSTRAP_INCUMBENT_TRANSIENT_REFUSAL_PASS ',outputs(1)%solver_rejections,outputs(1)%temporal_rejections, &
          outputs(1)%mass_rejections,diagnostics%solver_rejections,diagnostics%temporal_rejections,diagnostics%mass_rejections
        return
      endif
      call require(result%completed.and.result%mass%complete.and.abs(result%mass%residual)<=1d-9,'independent macro-off kernel solve')
      call backend%commit_trial_candidate(committed,candidate,diagnostics,did_commit,st)
      call require(did_commit,'independent macro-off kernel commit')
      call write_base_comparison(committed,trim(prefix)//'-kernel-physical.bin')
      call app%close(st);call require(st==0,'incumbent application closed')
      write(*,*)'BOOTSTRAP_INCUMBENT_MACRO_OFF_PASS'
      return
    endif
    select case(trim(action))
    case('missing-selector');input%standard_macropore=.false.
    case('source-reduction');input%macropore_policy%source_reduction_retry_enabled=.true.
    case('missing-policy');input%macropore_policy%enabled=.false.
    case('wrong-layout');input%tiles(1)%template%optional_state_layout_id=FMR_OPTIONAL_STATE_LAYOUT_BASE
    case('unsupported-store');allocate(input%tiles(1)%initial_state%micro_drought_factor_carry);input%tiles(1)%initial_state%micro_drought_factor_carry=.5d0
    case('heat');input%tiles(1)%parameters%soil_temperature_active=.true.
    case('allocated');input%allocate_macro_interval_mass=.true.
    case('reject');input%tiles(1)%parameters%max_iterations=1;input%numerical%transaction%max_retries=0
    case('positive','typed-native')
    case default
      error stop 'unknown bootstrap control'
    end select
    if(trim(action)=='typed-native')then
      call app%initialize(input,st,[committed])
    else
      call app%initialize(input,st)
    endif
    if(trim(action)/='positive'.and.trim(action)/='allocated'.and.trim(action)/='reject'.and.trim(action)/='typed-native')then
      call require(st/=FMR_APP_BOOT_OK.and..not.app%ready(),'unsupported bootstrap profile publishes no application')
      write(*,*)'BOOTSTRAP_PROFILE_REFUSAL_PASS ',trim(action),st
      return
    endif
    call require(st==FMR_APP_BOOT_OK.and.app%ready(),'standard macro production bootstrap ready')
    if(trim(action)=='reject')then
      call app%copy_committed_for_crop(1,actual,st);call require(st==0,'bootstrap rejection origin')
      call write_fmr_macropore_standard_restart(trim(prefix)//'-before.bin',column,template,parameters%parameter_set_id, &
        parameters%macropore,actual,st);call require(st==0,'native bootstrap rejection origin')
      call app%run_standalone_with_forcing(0d0,.1d0,[forcing],outputs,st)
      call require(st/=FMR_APP_BOOT_OK.and.allocated(outputs),'actual macro bootstrap hydraulic refusal')
      call require(.not.outputs(1)%completed.and..not.outputs(1)%committed.and.outputs(1)%solver_headcalc_calls>0, &
        'actual bootstrap solve rejects without commit')
      call app%copy_committed_for_crop(1,actual,st);call require(st==0,'bootstrap rejected owner preserved')
      call write_fmr_macropore_standard_restart(trim(prefix)//'-after.bin',column,template,parameters%parameter_set_id, &
        parameters%macropore,actual,st);call require(st==0,'native bootstrap owner after refusal')
      call app%close(st);call require(st==0,'rejected bootstrap closed without physical advance')
      input%tiles(1)%parameters%max_iterations=parameters%max_iterations;input%numerical=config
      call app%initialize(input,st);call require(st==0,'fresh ordinary-policy smaller retry from exact same physical origin')
    endif
    if(trim(action)=='allocated')config%transaction%mass_tolerance=config%transaction%mass_tolerance/real(config%max_committed_substeps,real64)
    call app%run_standalone_with_forcing(0d0,dt,[forcing],outputs,st)
    call require(st==FMR_APP_BOOT_OK.and.size(outputs)==1,'actual production bootstrap interval')
    call require(outputs(1)%completed.and.outputs(1)%committed.and.outputs(1)%mass%complete,'bootstrap accepted mass receipt')
    call require(abs(outputs(1)%mass%residual)<=1d-9,'bootstrap hard mass')
    call app%copy_committed_for_crop(1,actual,st);call require(st==0,'bootstrap accepted owner copy')
    call write_fmr_macropore_standard_restart(trim(prefix)//'-bootstrap.bin',column,template,parameters%parameter_set_id, &
      parameters%macropore,actual,st);call require(st==0,'actual bootstrap native output')
    call step(committed,0d0)
    call write_fmr_macropore_standard_restart(trim(prefix)//'-kernel.bin',column,template,parameters%parameter_set_id, &
      parameters%macropore,committed,st);call require(st==0,'independent actual kernel native output')
    call app%close(st);call require(st==0,'bootstrap closes owned resources')
    write(*,*)'BOOTSTRAP_KERNEL_COMPARISON_PASS ',trim(case_name),trim(action),outputs(1)%mass%residual
  end subroutine
  subroutine write_base_comparison(owner,path)
    type(kernel_committed_state_t),intent(in)::owner
    character(*),intent(in)::path
    class(transaction_state_t),allocatable::v
    integer::u
    real(real64)::time
    logical::found
    call owner%current_time(time,found);call require(found,'macro-off authoritative clock available')
    if(owner%current_revision()==0)then
      call require(time==0d0,'rejected macro-off exact original clock')
    else
      call require(time==dt,'macro-off exact accepted clock')
    endif
    call owner%snapshot(v,found);call require(found,'macro-off owned snapshot')
    select type(q=>v)
    type is(fmr_b110_physical_state_t)
      if(owner%current_revision()==0)call require(all(q%pressure_head==physical%pressure_head).and. &
        all(q%water_content==physical%water_content).and.q%ponding_depth==physical%ponding_depth.and. &
        q%groundwater_level==physical%groundwater_level,'rejected macro-off exact original physical fields')
      call require(.not.allocated(q%macropore).and..not.allocated(q%rutter).and..not.allocated(q%snow).and. &
        .not.allocated(q%soil_temperature).and..not.allocated(q%salt).and..not.allocated(q%reactive_solute).and. &
        .not.allocated(q%micro_drought_factor_carry).and..not.allocated(q%hysteresis),'inactive macro-off fields remain absent')
      open(newunit=u,file=path,access='stream',form='unformatted',status='new',action='write')
      write(u)q%pressure_head,q%water_content,q%ponding_depth,q%groundwater_level,owner%current_revision(),time
      close(u)
    class default
      error stop 'unexpected macro-off owned type'
    end select
  end subroutine
