  subroutine qualify_production_bootstrap()
    type(fmr_production_application_bootstrap_t)::app
    type(fmr_production_application_config_t)::input
    type(fmr_serialized_column_result_t),allocatable::outputs(:)
    type(kernel_committed_state_t)::accepted
    character(32)::native_control
    character(32)::day_text
    integer::j,st
    type(kernel_result_t)::event_result
    real(real64)::endpoint_export,before_event_inventory,canopy_stock
    integer(int64)::before_event_revision
    logical::endpoint_due
    real(real64)::inventory_origin,inventory_previous,inventory_current,total_input,total_output,period_residual
    call get_command_argument(20,native_control)
    input%standard_macropore=.true.;input%allocate_macro_interval_mass=.true.
    input%certified_standard_macropore=len_trim(canopy_boundary_option)>0
    input%macropore_policy=policy;input%numerical=config
    input%numerical%transaction%mass_tolerance=1d-9
    allocate(input%tiles(1));input%tiles(1)%tile_id=column%column_id
    input%tiles(1)%ordinary_implicit_cauchy=.true.
    input%tiles(1)%parameters=p;input%tiles(1)%template=template;input%tiles(1)%base_forcing=f
    input%tiles(1)%initial_state=physical
    input%tiles(1)%initial_boesten_spev=boesten_pair%spev;input%tiles(1)%initial_boesten_saev=boesten_pair%saev
    input%tiles(1)%initial_rutter_canopy_storage_cm=demand_values(13)
    if(index(trim(mode),'cold')>0)then
      input%initial_time=tstart
      call owner%snapshot(snapshot,available);call require(available,'own accepted native physical import')
      select type(q=>snapshot)
      type is(fmr_b110_boesten_macropore_state_t)
        input%tiles(1)%initial_state=q%fmr_b110_boesten_evaporation_state_t%fmr_b110_physical_state_t
        input%tiles(1)%initial_boesten_spev=q%boesten_evaporation%spev
        input%tiles(1)%initial_boesten_saev=q%boesten_evaporation%saev
        input%tiles(1)%initial_rutter_canopy_storage_cm=q%rutter%canopy_storage()
      class default
        error stop 'unexpected own native compound carrier'
      end select
      deallocate(snapshot)
      select case(trim(native_control))
      case('wrong-lineage');input%tiles(1)%tile_id=input%tiles(1)%tile_id+1
      case('wrong-clock');input%initial_time=tstart+.001d0
      case('wrong-matrix');input%tiles(1)%initial_state%pressure_head(1)=input%tiles(1)%initial_state%pressure_head(1)+1d0
      case('wrong-matrix-nan');input%tiles(1)%initial_state%pressure_head(1)=transfer(int(z'7FF0000000000001',int64),0d0)
      case('wrong-boesten');input%tiles(1)%initial_boesten_spev=input%tiles(1)%initial_boesten_spev+.001d0
      case('wrong-source-history')
        call initialize_rutter_canopy_state(input%tiles(1)%initial_rutter_canopy_storage_cm,input%tiles(1)%initial_state%rutter,st)
        call require(st==0,'control retains stock but loses declared canopy history')
      case('')
      case default
        error stop 'unknown native bootstrap control'
      end select
      call app%initialize(input,st,[owner])
      if(len_trim(native_control)>0)then
        call require(st/=FMR_APP_BOOT_OK.and..not.app%ready(),'mismatched native declaration publishes no application')
        call write_native(trim(output)//'-refused-owner.bin',owner,st);call require(st==0,'native mismatch retains complete supplied owner')
        write(*,*)'ANDELST_BOOTSTRAP_NATIVE_REFUSAL_PASS ',trim(native_control)
        return
      endif
    else
      call app%initialize(input,st)
    endif
    call require(st==FMR_APP_BOOT_OK.and.app%ready(),'original production macro bootstrap initialized')
    if(index(trim(mode),'cold')>0)then
      call app%copy_committed_for_crop(1,accepted,st);call require(st==0,'production imported opaque owner copy')
      call require(accepted%current_revision()==owner%current_revision(),'native accepted revision preserved')
      call write_native(trim(output)//'-restored-initial.bin',accepted,st);call require(st==0,'whole production native import exact before continuation')
    endif
    total_input=0d0;total_output=0d0
    call app%copy_committed_for_crop(1,accepted,st);call require(st==0,'initial production inventory owner')
    inventory_origin=bootstrap_inventory(accepted);inventory_previous=inventory_origin
    do j=1,stage_count
      call app%run_standalone_with_forcing(tstart,tstart+dt,[f],outputs,st)
      if(st/=FMR_APP_BOOT_OK)then
        write(*,*)'ANDELST_BOOTSTRAP_FAILURE ',j,tstart,dt,st
        if(allocated(outputs))then
          if(size(outputs)>0)then
            write(*,*)'ANDELST_BOOTSTRAP_REFUSAL ',trim(outputs(1)%admission_status), &
              outputs(1)%kernel_status,outputs(1)%solver_status,outputs(1)%solver_rejections, &
              outputs(1)%temporal_rejections,outputs(1)%mass_rejections,outputs(1)%solver_headcalc_calls
          endif
        endif
        call app%copy_committed_for_crop(1,accepted,st);call require(st==0,'actual refusal origin retained')
        call write_native(trim(output)//'-refusal-origin.bin',accepted,st);call require(st==0,'preserve actual accepted refusal origin')
        error stop 'original production macro interval refused'
      endif
      call require(st==FMR_APP_BOOT_OK.and.size(outputs)==1,'original production macro interval completes')
      call require(outputs(1)%completed.and.outputs(1)%committed.and.outputs(1)%mass%complete,'complete accepted bootstrap water receipt')
      call require(abs(outputs(1)%mass%residual)<=1d-9,'unchanged outer interval budget in production bootstrap')
      write(*,*)'ANDELST_BOOTSTRAP_MASS ',j,tstart,dt,outputs(1)%mass%residual,outputs(1)%solver_headcalc_calls
      call app%copy_committed_for_crop(1,accepted,st);call require(st==0,'accepted production owner is externally immutable copy')
      inventory_current=bootstrap_inventory(accepted)
      call require(abs(inventory_current-inventory_previous-outputs(1)%mass%storage_change)<=1d-10,'independent owned storage increment')
      endpoint_export=0d0;endpoint_due=.false.
      if(trim(canopy_boundary_option)=='canopy-endpoint-control')endpoint_due=tstart+dt==1d0
      if(trim(canopy_boundary_option)=='harvest-endpoints')then
        call original_fixed_crop_harvest_boundary(daily_crop,tstart+dt,o_z-.5d0*o_dz,endpoint_due,st)
        call require(st==0,'source prescribed harvest chronology')
      endif
      if(endpoint_due)then
        before_event_inventory=inventory_current;before_event_revision=accepted%current_revision()
        if(trim(canopy_boundary_option)=='canopy-endpoint-control')then
          call accepted%snapshot(snapshot,available);call require(available,'positive canopy endpoint origin')
          select type(q=>snapshot)
          class is(fmr_b110_physical_state_t)
            canopy_stock=q%rutter%canopy_storage()
            call require(canopy_stock>0d0,'controlled actual nonzero canopy')
          end select
          deallocate(snapshot)
          call write_native(trim(output)//'-canopy-before.bin',accepted,st);call require(st==0,'capacity origin native')
          call app%run_canopy_capacity_event(1,-1d0,tstart+dt,event_result,st)
          call require(st/=FMR_APP_BOOT_OK.and..not.event_result%completed,'negative capacity refused')
          call app%copy_committed_for_crop(1,accepted,st);call require(st==0,'owner after negative capacity')
          call write_native(trim(output)//'-canopy-negative.bin',accepted,st);call require(st==0,'negative capacity native')
        endif
        call app%run_canopy_capacity_event(1,0d0,tstart+dt,event_result,st)
        write(*,*)'ANDELST_CANOPY_ENDPOINT_STATUS ',st,event_result%status,event_result%completed,event_result%mass%complete
        call require(st==FMR_APP_BOOT_OK.and.event_result%completed.and.event_result%mass%complete,'certified canopy endpoint')
        call require(event_result%mass%total_in==0d0,'no invented capacity event input')
        endpoint_export=event_result%mass%total_out
        call app%copy_committed_for_crop(1,accepted,st);call require(st==0,'committed capacity owner')
        inventory_current=bootstrap_inventory(accepted)
        call require(accepted%current_revision()==before_event_revision+1,'endpoint advances revision once')
        call require(abs(inventory_current-before_event_inventory+endpoint_export)<=1d-12,'independent endpoint stock export')
        write(*,*)'ANDELST_CANOPY_ENDPOINT_MASS ',tstart+dt,endpoint_export,event_result%mass%residual,before_event_revision, &
          accepted%current_revision()
        if(trim(canopy_boundary_option)=='canopy-endpoint-control')then
          call require(endpoint_export==canopy_stock,'entire original accepted canopy exported once')
          call write_native(trim(output)//'-canopy-after.bin',accepted,st);call require(st==0,'capacity endpoint native')
          call app%run_canopy_capacity_event(1,0d0,tstart+dt,event_result,st)
          call require(st/=FMR_APP_BOOT_OK.and..not.event_result%completed,'duplicate capacity endpoint refused')
          call app%copy_committed_for_crop(1,accepted,st);call require(st==0,'owner after duplicate')
          call write_native(trim(output)//'-canopy-duplicate.bin',accepted,st);call require(st==0,'duplicate endpoint native')
        endif
      endif
      total_input=total_input+outputs(1)%mass%total_in
      total_output=total_output+outputs(1)%mass%total_out+endpoint_export
      period_residual=inventory_current-inventory_origin-total_input+total_output
      write(*,*)'ANDELST_BOOTSTRAP_PERIOD ',tstart+dt,inventory_origin,inventory_current,total_input,total_output,period_residual
      if((next_original_day.or.len_trim(macro_hydraulic_profile)>0).and.abs(period_residual)>1d-9)then
        call write_native(trim(output)//'-period-budget-refusal.bin',accepted,st)
        error stop 'independent selected period budget exceeded'
      endif
      inventory_previous=inventory_current
      call accepted%snapshot(snapshot,available);call require(available,'accepted production physical snapshot')
      select type(q=>snapshot)
      class is(fmr_b110_physical_state_t)
        call require_groundwater_profile(q)
      class default
        error stop 'unexpected production macro carrier'
      end select
      deallocate(snapshot)
      tstart=tstart+dt
      if(j==1.and.len_trim(macro_hydraulic_profile)>0)then
        call write_native(trim(output)//'-first-accepted.bin',accepted,st)
        call require(st==0,'own matrix-origin first accepted native checkpoint')
      endif
      if(next_original_day.and.tstart==1.002d0)then
        call write_native(trim(output)//'-source-identity-control.bin',accepted,st);call require(st==0,'first next-day step identity control')
      endif
      if(tstart==window_end)then
        if(tstart>=selected_end)exit
        if(len_trim(trajectory_end_text)>0.and.tstart==real(floor(tstart),real64))then
          write(day_text,'(i0)')floor(tstart)
          call write_native(trim(output)//'-day-'//trim(day_text)//'.bin',accepted,st)
          call require(st==0,'preserve actual accepted daily prefix within bounded original trajectory')
        endif
        if(next_original_day.and.tstart==2d0)then
          call write_native(trim(next_checkpoint),accepted,st);call require(st==0,'own next original daily native checkpoint')
        else if(.not.next_original_day.and.tstart==1d0)then
          call write_native(trim(capsule),accepted,st);call require(st==0,'production bootstrap exact daily native boundary')
        endif
        transition_started=.true.;call prepare_daily_window(tstart)
      endif
      dt=plan_original_window_step(tstart,window_end,maximum_outer_step,p%min_step_duration)
    enddo
    call require(tstart==selected_end,'production bootstrap completes selected original day and daily event')
    call write_native(trim(output),accepted,st);call require(st==0,'production bootstrap final native water state')
    call app%close(st);call require(st==0,'production bootstrap releases owned runtime objects')
    write(*,*)'ANDELST_BOOTSTRAP_FIRST_DAY_PASS ',tstart
  end subroutine
  subroutine qualify_matrix_reject_retry()
    type(fmr_serialized_reference_backend_t)::fresh_backend
    type(kernel_committed_state_t)::retry_owner,direct_owner
    type(kernel_candidate_state_t)::direct_candidate
    type(kernel_diagnostics_t)::direct_diagnostics
    type(kernel_result_t)::direct_result
    type(kernel_checkpoint_t)::direct_checkpoint
    integer::st
    real(real64)::retry_dt,origin_inventory
    call require(p%macropore%rate_template%matrix_origin_conductivity,'actual K binding selected for rejection')
    retry_owner=owner;direct_owner=owner;origin_inventory=bootstrap_inventory(owner)
    call write_native(trim(output)//'-before.bin',owner,st);call require(st==0,'whole current identity before refusal')
    call fmr_capture_checkpoint(owner,checkpoint,ok);call require(ok,'actual native origin checkpoint')
    p%compartment_balance_tolerance=min(o_scalars(6),config%transaction%mass_tolerance/(real(n,real64)*dt))
    p%total_balance_tolerance=min(o_scalars(7),config%transaction%mass_tolerance/dt)
    if(trim(residual_budget_option)=='core-residual-budget')then
      call configure_fmr_macropore_core_residual_budget(p%compartment_balance_tolerance,p%total_balance_tolerance,ok)
      call require(ok,'retry retains declared core residual budget')
    endif
    ! Explicit negative control: one actual Newton iteration, no retry. It is
    ! not a claim of natural refusal under the ordinary30iteration envelope.
    p%max_iterations=1;config%transaction%max_retries=0
    call backend%run_trial(column,template,p,owner,f,config,tstart,tstart+dt,checkpoint,result,candidate,diagnostics, &
      trace_accepted_water_flux_substeps=.true.)
    call require(.not.result%completed.and..not.candidate%ready().and.diagnostics%solver_rejections>0.and. &
      diagnostics%headcalc_calls>0,'genuine active matrix-origin negative-control refusal')
    write(*,*)'ANDELST_MATRIX_REFUSAL ',diagnostics%headcalc_calls,diagnostics%solver_rejections
    call write_native(trim(output)//'-after.bin',owner,st);call require(st==0,'whole current identity after refusal')
    p%max_iterations=30;config%transaction%max_retries=4;retry_dt=.5d0*dt
    p%compartment_balance_tolerance=min(o_scalars(6),config%transaction%mass_tolerance/(real(n,real64)*retry_dt))
    p%total_balance_tolerance=min(o_scalars(7),config%transaction%mass_tolerance/retry_dt)
    if(trim(residual_budget_option)=='core-residual-budget')then
      call configure_fmr_macropore_core_residual_budget(p%compartment_balance_tolerance,p%total_balance_tolerance,ok)
      call require(ok,'retry retains declared core residual budget')
    endif
    ! Deliberately keep the used backend instance for this retry. Compare with
    ! a separate fresh backend, rather than clearing possible trial scratch.
    call backend%run_trial(column,template,p,retry_owner,f,config,tstart,tstart+retry_dt,checkpoint,result,candidate,diagnostics, &
      trace_accepted_water_flux_substeps=.true.)
    call require(result%completed.and.result%mass%complete,'ordinary smaller retry completes')
    call backend%commit_trial_candidate(retry_owner,candidate,diagnostics,did_commit,st)
    call require(did_commit,'ordinary smaller retry commits')
    call require(abs(bootstrap_inventory(retry_owner)-origin_inventory-result%mass%total_in+result%mass%total_out)<=1d-9, &
      'retry independently closes complete inventory')
    write(*,*)'ANDELST_MATRIX_RETRY_MASS ',result%mass%total_in,result%mass%total_out,result%mass%residual
    call write_native(trim(output)//'-retry.bin',retry_owner,st);call require(st==0,'native retry result')
    call fresh_backend%initialize(top)
    block
      use mod_macropore_single_column_runtime, only: macropore_single_column_runtime_t
      type(macropore_single_column_runtime_t) :: injected_macro_executor
      call fresh_backend%configure_macropore_policy(policy,ok,executor=injected_macro_executor)
    end block
    call require(ok,'fresh backend same policy')
    call fmr_capture_checkpoint(direct_owner,direct_checkpoint,ok);call require(ok,'fresh direct checkpoint')
    call fresh_backend%run_trial(column,template,p,direct_owner,f,config,tstart,tstart+retry_dt,direct_checkpoint, &
      direct_result,direct_candidate,direct_diagnostics,trace_accepted_water_flux_substeps=.true.)
    call require(direct_result%completed.and.direct_result%mass%complete,'direct smaller route completes')
    call fresh_backend%commit_trial_candidate(direct_owner,direct_candidate,direct_diagnostics,did_commit,st)
    call require(did_commit,'direct smaller route commits')
    call require(abs(bootstrap_inventory(direct_owner)-origin_inventory-direct_result%mass%total_in+ &
      direct_result%mass%total_out)<=1d-9,'direct independently closes complete inventory')
    call write_native(trim(output)//'-direct-small.bin',direct_owner,st);call require(st==0,'native direct result')
    write(*,*)'ANDELST_MATRIX_REJECT_RETRY_PASS ',tstart,retry_dt
  end subroutine
  real(real64) function bootstrap_inventory(owner)result(volume)
    type(kernel_committed_state_t),intent(in)::owner
    class(transaction_state_t),allocatable::v
    logical::found
    call owner%snapshot(v,found);call require(found,'independent owned inventory snapshot')
    select type(q=>v)
    class is(fmr_b110_physical_state_t)
      volume=sum(p%dz*p%macropore%matrix_area_fraction*q%water_content)+sum(q%macropore%water_domain_cp)+q%ponding_depth
      if(allocated(q%rutter))volume=volume+q%rutter%canopy_storage()
    class default
      error stop 'unexpected independent inventory owner'
    end select
  end function
