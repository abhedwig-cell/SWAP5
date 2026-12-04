  subroutine qualify_production_bootstrap()
    type(fmr_production_application_bootstrap_t)::app
    type(fmr_production_application_config_t)::input
    type(fmr_serialized_column_result_t),allocatable::outputs(:)
    type(kernel_committed_state_t)::accepted
    integer::j,st
    input%standard_macropore=.true.;input%allocate_macro_interval_mass=.true.
    input%macropore_policy=policy;input%numerical=config
    input%numerical%transaction%mass_tolerance=1d-9
    allocate(input%tiles(1));input%tiles(1)%tile_id=column%column_id
    input%tiles(1)%ordinary_implicit_cauchy=.true.
    input%tiles(1)%parameters=p;input%tiles(1)%template=template;input%tiles(1)%base_forcing=f
    input%tiles(1)%initial_state=physical
    input%tiles(1)%initial_boesten_spev=boesten_pair%spev;input%tiles(1)%initial_boesten_saev=boesten_pair%saev
    input%tiles(1)%initial_rutter_canopy_storage_cm=demand_values(13)
    call app%initialize(input,st);call require(st==FMR_APP_BOOT_OK.and.app%ready(),'original production macro bootstrap initialized')
    do j=1,stage_count
      call app%run_standalone_with_forcing(tstart,tstart+dt,[f],outputs,st)
      if(st/=FMR_APP_BOOT_OK)write(*,*)'ANDELST_BOOTSTRAP_FAILURE ',j,tstart,dt,st
      call require(st==FMR_APP_BOOT_OK.and.size(outputs)==1,'original production macro interval completes')
      call require(outputs(1)%completed.and.outputs(1)%committed.and.outputs(1)%mass%complete,'complete accepted bootstrap water receipt')
      call require(abs(outputs(1)%mass%residual)<=1d-9,'unchanged outer interval budget in production bootstrap')
      write(*,*)'ANDELST_BOOTSTRAP_MASS ',j,tstart,dt,outputs(1)%mass%residual,outputs(1)%solver_headcalc_calls
      call app%copy_committed_for_crop(1,accepted,st);call require(st==0,'accepted production owner is externally immutable copy')
      call accepted%snapshot(snapshot,available);call require(available,'accepted production physical snapshot')
      select type(q=>snapshot)
      class is(fmr_b110_physical_state_t)
        call require_groundwater_profile(q)
      class default
        error stop 'unexpected production macro carrier'
      end select
      deallocate(snapshot)
      tstart=tstart+dt
      if(tstart==window_end)then
        if(tstart>=1.002d0)exit
        if(tstart==1d0)then
          call write_native(trim(capsule),accepted,st);call require(st==0,'production bootstrap exact daily native boundary')
        endif
        transition_started=.true.;call prepare_daily_window(tstart)
      endif
      dt=min(maximum_outer_step,window_end-tstart)
    enddo
    call require(tstart==1.002d0,'production bootstrap completes selected original first day and daily event')
    call write_native(trim(output),accepted,st);call require(st==0,'production bootstrap final native water state')
    call app%close(st);call require(st==0,'production bootstrap releases owned runtime objects')
    write(*,*)'ANDELST_BOOTSTRAP_FIRST_DAY_PASS ',tstart
  end subroutine
