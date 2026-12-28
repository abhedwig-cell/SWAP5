! SWRAIN=3 source intervals over a manufactured matrix. All rain is prescribed
! inflow. Canopy, pond/runoff, crop, macro and historical field soil are absent.
program andelst_rain_matrix
  use iso_fortran_env, only: real64,int64,error_unit
  use MOD_grid, only: numnod,z,dz,disnod
  use mod_transaction_reference, only: transaction_state_t,TX_TEMPORAL_MODEL_CERTIFICATE,TX_MASS_MISSING_NONE
  use mod_canonical_contracts, only: canonical_numerical_config_t,CANONICAL_STATUS_SUBSTEP_LIMIT
  use mod_kernel_transactions, only: kernel_committed_state_t,kernel_checkpoint_t,kernel_result_t, &
       kernel_candidate_state_t,kernel_diagnostics_t
  use mod_fmr_runtime_core, only: fmr_logical_column_t,fmr_template_t,FMR_BACKEND_SERIALIZED_REFERENCE, &
       FMR_OPTIONAL_STATE_LAYOUT_BASE,FMR_NUMERICAL_CONTINUATION_RICHARDS_TEMPORAL_HISTORY
  use mod_fmr_checkpoint_orchestrator, only: fmr_capture_checkpoint
  use mod_fmr_serialized_reference_backend, only: fmr_b110_physical_parameters_t,fmr_b110_physical_forcing_t, &
       fmr_b110_physical_state_t,fmr_serialized_reference_backend_t,fmr_new_b110_temporal_indicator_committed_state, &
       fmr_b110_temporal_indicator_state_t
  use mod_fmr_committed_restart, only: fmr_committed_restart_bundle_t,fmr_export_committed_restart, &
       fmr_restore_committed_restart,FMR_RESTART_OK
  use mod_b110_default_mvg_provider, only: b110_default_mvg_parameters_t,b110_default_mvg_provider_t, &
       initialize_b110_default_mvg_parameters,bind_b110_default_mvg_provider
  use mod_fixed_flux_top_boundary_provider, only: fixed_flux_top_boundary_provider_t
  use mod_swap_detailed_rain_file_adapter, only: swap_detailed_rain_series_t,read_swap_detailed_rain_files,SWAP_RAIN_FILE_OK
  implicit none
  integer,parameter::n=numnod,nv=3*n+4
  real(real64),parameter::budget=1d-5,eps_mass=1d-10,epoch=35795d0
  type(fmr_serialized_reference_backend_t)::backend,replay_worker,peak_worker
  type(fixed_flux_top_boundary_provider_t),target::top
  type(fmr_b110_physical_parameters_t),target::parameters
  type(fmr_b110_physical_forcing_t)::forcing
  type(fmr_b110_physical_state_t)::initial
  type(fmr_logical_column_t)::column
  type(fmr_template_t)::template
  type(canonical_numerical_config_t)::config
  type(b110_default_mvg_parameters_t),target::hp
  type(b110_default_mvg_provider_t)::hyd
  type(swap_detailed_rain_series_t)::rain
  type(kernel_committed_state_t)::owner,copy(1)
  type(fmr_committed_restart_bundle_t)::record
  real(real64)::head(n),water(n),cond(n),cap(n),dkdh(n),rate(n),v(nv),resumed(nv)
  real(real64)::t,t0,t1,finish,q,total_in,total_out,residual,max_balance,amount
  integer::bisected
  integer::i,m,segments,intervals,grid,status,replayed,restarts,attempts,accepted
  logical::ok
  character(2048)::path,arg
  call get_command_argument(1,path)
  call get_command_argument(2,arg)
  read(arg,*,iostat=status)grid
  if(status/=0)error stop 'grid'
  call require(command_argument_count()==2,'annual source and grid required')
  call require(grid>=2000.and.grid<=256000.and.mod(grid,2000)==0,'event-aligned resolution')
  ! The adapter ingests the full year, retaining a local time origin.
  call read_swap_detailed_rain_files([path],epoch,epoch+365d0,rain,status,epoch)
  call require(status==SWAP_RAIN_FILE_OK,'annual input')
  call rain%integral(0d0,2d0,amount,status)
  call require(status==SWAP_RAIN_FILE_OK.and.abs(amount-1.2341d0)<1d-12,'two-day source integral')
  call initialize_parameters(parameters)
  call initialize_forcing(forcing)
  call initialize_b110_default_mvg_parameters(hp,parameters%cofgen)
  call bind_b110_default_mvg_provider(hyd,hp,1d-3)
  head=-100d0
  call hyd%evaluate(head,water,cond,cap,dkdh)
  initial%active_nodes=n
  initial%pressure_head=head
  initial%water_content=water
  initial%ponding_depth=0d0
  initial%groundwater_level=-1000d0
  template%template_id=508001_int64
  template%physics_topology_id=508002_int64
  template%vertical_layout_id=508003_int64
  template%state_layout_id=508004_int64
  template%solver_interface_id=508005_int64
  template%optional_state_layout_id=FMR_OPTIONAL_STATE_LAYOUT_BASE
  template%numerical_continuation_layout_id=FMR_NUMERICAL_CONTINUATION_RICHARDS_TEMPORAL_HISTORY
  template%compatible_backend_id=FMR_BACKEND_SERIALIZED_REFERENCE
  column%column_id=508001_int64
  column%template_id=template%template_id
  column%parameter_ref=1_int64
  column%state_handle=1_int64
  column%forcing_handle=1_int64
  column%backend_id=FMR_BACKEND_SERIALIZED_REFERENCE
  config%transaction%temporal_mode=TX_TEMPORAL_MODEL_CERTIFICATE
  config%transaction%temporal_tolerance=0d0
  config%transaction%mass_tolerance=1d-9
  config%transaction%retry_scale=0.5d0
  config%transaction%max_retries=16
  config%max_committed_substeps=128
  config%progress_tolerance=0d0
  config%model_temporal_indicator_budget_available=.true.
  config%model_temporal_indicator_budget=budget
  call backend%initialize(top)
  call replay_worker%initialize(top)
  call peak_worker%initialize(top)
  ! Establish zero prior rate from a separate equal-flux predecessor.
  bisected=0
  rate=0d0
  call fmr_new_b110_temporal_indicator_committed_state(owner,column%column_id,initial,0d0,ok,rate)
  call require(ok,'steady owner')
  attempts=0;accepted=0
  call advance(backend,owner,0d0,1d-3,cond(1),v)
  rate=v(2*n+1:3*n)
  call require(all(rate==0d0).and.all(v(1:n)==head),'steady history')
  call fmr_new_b110_temporal_indicator_committed_state(owner,column%column_id,initial,0d0,ok,rate)
  call require(ok,'rain owner')
  total_in=0d0;total_out=0d0;t=0d0;max_balance=0d0
  segments=0;intervals=0;replayed=0;restarts=0;attempts=0;accepted=0
  do while(t<2d0)
    call rain%segment(t,2d0,finish,q,status)
    call require(status==SWAP_RAIN_FILE_OK.and.finish>t.and.q>=0d0,'rain segment')
    segments=segments+1
    if(grid==2000.and.abs(t-1.89d0)<1d-12)call isolate_peak(t,finish,q)
    m=nint((finish-t)*grid)
    call require(m>0.and.abs((finish-t)*grid-m)<1d-8,'complete interval')
    t0=t
    do i=1,m
      t1=t+(finish-t)*i/m
      if(i==m)t1=finish
      intervals=intervals+1
      call advance(backend,owner,t0,t1,q,v)
      if(restarts>0)then
        call advance(replay_worker,copy(1),t0,t1,q,resumed)
        call require(all(transfer(resumed,[0_int64])==transfer(v,[0_int64])),'exact replay')
        replayed=replayed+1
      endif
      total_in=total_in+v(nv-1)
      total_out=total_out+v(nv)
      residual=sum((v(n+1:2*n)-water)*dz)+v(3*n+1)-total_in+total_out
      max_balance=max(max_balance,abs(residual))
      call require(max_balance<=eps_mass,'independent storage balance')
      t0=t1
    enddo
    t=finish
    write(*,'(*(g0))')'EVENT ',segments,' ',t,' ',q,' ',total_in,' ',total_out,(' ',v(i),i=1,n)
    ! Restart at rain onset after dry-down and immediately before the largest pulse.
    if(abs(t-0.8665d0)<1d-12.or.abs(t-1.89d0)<1d-12)then
      call require(any(v(2*n+1:3*n)/=0d0),'nonzero predecessor history')
      call restart(owner,record,copy)
      restarts=restarts+1
    endif
  enddo
  call require(segments==24.and.intervals==2*grid,'full event coverage')
  call require(restarts==2.and.replayed==nint(1.1335d0*grid),'restart coverage')
  call require(abs(total_in-amount)<=eps_mass.and.total_out>0d0,'cumulative supplied rain and drainage')
  write(*,'(*(g0))')'DAY2 ',grid,' ',total_in,' ',total_out,' ',max_balance,' ',replayed,' ',attempts,' ',accepted
  if(grid==2000)call require(bisected>0,'coarse control reached original refusal')
  print '(a,i0)','BISECTIONS_INCLUDING_REPLAY=',bisected
  print '(a)','AND_RAIN_MATRIX=PASS'
contains
  subroutine restart(state,bundle,fresh)
    type(kernel_committed_state_t),intent(in)::state
    type(fmr_committed_restart_bundle_t),intent(out)::bundle
    type(kernel_committed_state_t),intent(out)::fresh(1)
    logical::valid
    integer::code
    call fmr_export_committed_restart([column],[template],[state],parameters%parameter_set_id,bundle,valid,code)
    call require(valid.and.code==FMR_RESTART_OK,'export')
    call fmr_restore_committed_restart(bundle,parameters%parameter_set_id,[column],[template],fresh,valid,code)
    call require(valid.and.code==FMR_RESTART_OK,'restore')
  end subroutine

  ! Repeat only the maximum-rate event. All grids start from exactly the
  ! same committed history, so preceding time discretization is held fixed.
  subroutine isolate_peak(a,b,inflow)
    real(real64),intent(in)::a,b,inflow
    integer,parameter::grids(5)=[128000,256000,512000,1024000,2048000]
    type(kernel_committed_state_t)::branch(1)
    type(fmr_committed_restart_bundle_t)::seed
    integer::j,k,steps,old_attempts,old_accepted
    real(real64)::left,right,x(nv),last(n),dh,drained,start_storage,change
    old_attempts=attempts;old_accepted=accepted
    start_storage=sum(v(n+1:2*n)*dz)
    call require(abs(b-a-0.011d0)<1d-12.and.abs(inflow*(b-a)-0.1505d0)<1d-12,'peak amount')
    last=0d0
    do j=1,size(grids)
      call restart(owner,seed,branch)
      steps=nint(grids(j)*(b-a))
      left=a;drained=0d0
      do k=1,steps
        right=a+(b-a)*k/steps
        if(k==steps)right=b
        call advance(peak_worker,branch(1),left,right,inflow,x)
        drained=drained+x(nv)
        left=right
      enddo
      change=sum(x(n+1:2*n)*dz)-start_storage
      call require(abs(change+drained-0.1505d0)<eps_mass,'peak independent balance')
      dh=maxval(abs(x(1:n)-last))
      if(j==size(grids))call require(dh<1d-3,'peak refinement screen')
      last=x(1:n)
      write(*,'(*(g0))')'PEAK ',grids(j),' ',drained,(' ',x(k),k=1,n)
    enddo
    attempts=old_attempts;accepted=old_accepted
  end subroutine

  subroutine extract(view,x)
    class(transaction_state_t),intent(in)::view
    real(real64),intent(out)::x(nv-2)
    real(real64),allocatable::derivative(:)
    logical::valid
    select type(view)
    type is(fmr_b110_temporal_indicator_state_t)
      call view%temporal_history_snapshot(derivative,valid)
      call require(valid,'history present')
      call require(size(derivative)==n.and..not.allocated(view%macropore),'matrix history type')
      call require(all(view%pressure_head<0d0).and.view%ponding_depth==0d0,'unsaturated matrix')
      x=[view%pressure_head,view%water_content,derivative,view%ponding_depth,view%groundwater_level]
    class default
      error stop 'wrong history owner'
    end select
  end subroutine

  recursive subroutine advance(worker,state,a,b,inflow,values,depth)
    type(fmr_serialized_reference_backend_t),intent(inout)::worker
    type(kernel_committed_state_t),intent(inout)::state
    real(real64),intent(in)::a,b,inflow
    real(real64),intent(out)::values(nv)
    type(kernel_checkpoint_t)::cp
    type(kernel_result_t)::r
    type(kernel_candidate_state_t)::candidate
    type(kernel_diagnostics_t)::d
    class(transaction_state_t),allocatable::view
    integer,optional,intent(in)::depth
    real(real64)::before(nv-2),after(nv-2),first(nv),midpoint,clock
    integer::level
    logical::valid
    integer::code
    forcing%top_flux=-inflow
    call fmr_capture_checkpoint(state,cp,valid)
    call require(valid,'checkpoint')
    call worker%run_trial(column,template,parameters,state,forcing,config,a,b,cp,r,candidate,d)
    attempts=attempts+d%attempts
    if(.not.r%completed)then
      ! Do not continue a partially completed internal trajectory. Only a
      ! bounded-work refusal may be retried from the unmodified checkpoint.
      call require(r%status==CANONICAL_STATUS_SUBSTEP_LIMIT.and..not.candidate%ready(),'unpublished work limit')
      call require(d%accepted_substeps==config%max_committed_substeps.and.d%temporal_rejections>0,'internal cap')
      call require(d%solver_rejections==0.and.d%mass_rejections==0.and. &
                   d%temporal_certificate_unavailable_rejections==0,'temporal retries only')
      call require(cp%origin_revision()==state%current_revision(),'refusal revision')
      call state%current_time(clock,valid)
      call require(valid.and.clock==a,'refusal time')
      call cp%snapshot(view,valid)
      call require(valid,'saved checkpoint')
      call extract(view,before)
      call state%snapshot(view,valid)
      call require(valid,'refused state')
      call extract(view,after)
      call require(all(transfer(before,[0_int64])==transfer(after,[0_int64])),'rejected state and history')
      level=0
      if(present(depth))level=depth
      call require(level<4,'bounded subdivision')
      bisected=bisected+1
      if(bisected==1)write(*,'(*(g0))')'WORK_LIMIT ',a,' ',b,' ',inflow,' ',d%accepted_substeps,' ',d%temporal_rejections
      midpoint=a+0.5d0*(b-a)
      call advance(worker,state,a,midpoint,inflow,first,level+1)
      call advance(worker,state,midpoint,b,inflow,values,level+1)
      values(nv-1:nv)=values(nv-1:nv)+first(nv-1:nv)
      return
    endif
    call require(r%completed_t==b.and.candidate%ready(),'complete interval only')
    call require(r%mass%complete.and.r%mass%missing_contribution_mask==TX_MASS_MISSING_NONE,'complete mass')
    call require(abs(r%mass%residual)<=eps_mass.and.d%max_abs_step_mass_residual<=eps_mass,'step balance')
    call require(d%max_temporal_indicator<=1d0.and.d%accepted_substeps>0,'certificate')
    call require(d%temporal_certificate_unavailable_rejections==0,'continuous history')
    call require(abs(r%mass%total_in-inflow*(b-a))<eps_mass.and.r%mass%total_out>0d0,'inflow and drainage')
    accepted=accepted+d%accepted_substeps
    call worker%commit_trial_candidate(state,candidate,d,valid,code)
    call require(valid,'commit')
    call state%snapshot(view,valid)
    call require(valid,'snapshot')
    call extract(view,values(1:nv-2))
    values(nv-1:nv)=[r%mass%total_in,r%mass%total_out]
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
      write(error_unit,'(a,1x,a)') 'AND_RAIN_MATRIX_FAIL',trim(label)
      flush(error_unit)
      error stop 1
    end if
  end subroutine require
end program andelst_rain_matrix
