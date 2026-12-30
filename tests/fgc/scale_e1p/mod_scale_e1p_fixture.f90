! Research fixture only: production FMR participants, context and ABI.
! The production library has no SCALE-specific code or altered gate.
module mod_scale_e1p_fixture
  use, intrinsic :: iso_c_binding, only: c_double, c_int, c_int64_t
  use, intrinsic :: iso_fortran_env, only: int64, real64
  use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
  use MOD_grid, only: numnod, z, dz, disnod
  use mod_transaction_reference, only: TX_TEMPORAL_MODEL_CERTIFICATE, transaction_state_t
  use mod_canonical_contracts, only: canonical_numerical_config_t, canonical_forcing_t
  use mod_kernel_transactions, only: kernel_committed_state_t, kernel_checkpoint_t, &
       kernel_result_t, kernel_candidate_state_t, kernel_diagnostics_t
  use mod_fmr_runtime_core, only: fmr_logical_column_t, fmr_template_t, FMR_BACKEND_SERIALIZED_REFERENCE, &
       FMR_NUMERICAL_CONTINUATION_RICHARDS_TEMPORAL_HISTORY
  use mod_fmr_serialized_reference_backend, only: fmr_b110_physical_parameters_t, fmr_b110_physical_forcing_t, &
       fmr_b110_physical_state_t, fmr_serialized_reference_backend_t, fmr_new_b110_temporal_indicator_committed_state
  use mod_fmr_groundwater_head_forcing_adapter, only: fmr_groundwater_head_forcing_materializer_t
  use mod_groundwater_swap_forcing_adapter, only: GW_SWAP_FORCING_OK
  use mod_fmr_groundwater_participant_registry, only: fmr_groundwater_participant_registry_t, FMR_GW_REGISTRY_OK
  use mod_fmr_groundwater_application_context, only: fmr_groundwater_application_context_t, FMR_GW_APP_CONTEXT_OK
  use mod_fmr_groundwater_application_c_api, only: register_fmr_groundwater_application_context, FMR_GW_APP_C_API_OK
  use mod_groundwater_interface_mass_ledger, only: groundwater_interface_mass_ledger_t, &
       groundwater_interface_mass_snapshot_t, GW_MASS_LEDGER_OK
  use mod_groundwater_coupling_contract, only: groundwater_head_datum_t, groundwater_coupling_window_t
  use mod_groundwater_topology_composition, only: groundwater_topology_tile_t, groundwater_topology_cell_t, &
       groundwater_topology_t, materialize_groundwater_topology, GW_TOPOLOGY_OK, &
       GW_STORAGE_STATE_ROLE_HEAD_STATE_CAPACITANCE, GW_DRAINAGE_OWNER_NONE
  use mod_groundwater_application_plan, only: groundwater_tile_predictor_input_t, groundwater_cell_area_input_t, &
       groundwater_application_plan_t, materialize_groundwater_application_plan, GW_APP_PLAN_OK
  use mod_modflow6_swap_predictor_response, only: modflow6_swap_predictor_lineage_t, &
       modflow6_derivative_coverage_t, compose_modflow6_swap_predictor_response, MODFLOW6_PREDICTOR_OK, &
       MODFLOW6_DERIVATIVE_CENTERED_FD
  use mod_modflow6_swap_prescribed_qbot_bottom_face, only: modflow6_prescribed_qbot_bottom_face_t, &
       materialize_modflow6_prescribed_qbot_bottom_face, MODFLOW6_BOTTOM_FACE_OK
  use mod_b110_default_mvg_provider, only: b110_default_mvg_parameters_t, b110_default_mvg_provider_t, &
       initialize_b110_default_mvg_parameters, bind_b110_default_mvg_provider
  use mod_fixed_flux_top_boundary_provider, only: fixed_flux_top_boundary_provider_t
  implicit none
  private

  integer, parameter :: MAX_PART=2
  integer(int64), parameter :: TILE(MAX_PART)=[810101_int64,810102_int64], &
       LEDGER(MAX_PART)=[820101_int64,820102_int64]
  integer(int64), parameter :: CELL=830101_int64, COUPLING=840101_int64, &
       GW_LINEAGE=850101_int64, SERVICE=860101_int64
  real(real64), parameter :: T1=0.5_real64, TOL=1.0e-12_real64, Z_BOTTOM=-0.03_real64
  real(real64), parameter :: SEED_Q_STEP=1.0e-4_real64
  real(real64), parameter :: MATERIAL(6,3)=reshape([ &
       0.02_real64,0.427494_real64,31.225016_real64,0.021659_real64,0.98087_real64,1.734737_real64, &
       0.02_real64,0.44279_real64,19.077237_real64,0.014993_real64,0.139209_real64,1.50488_real64, &
       2.00000000000000004e-02_real64,4.35142000000000029e-01_real64,2.51511265000000002e+01_real64, &
       1.91065837655260660e-02_real64,4.01230057992658817e-01_real64,1.58544969822988002e+00_real64 ],[6,3])
  type(fmr_b110_physical_parameters_t), target, save :: parameters(MAX_PART)
  type(fmr_b110_physical_forcing_t), save :: forcing
  type(fmr_logical_column_t), save :: columns(MAX_PART)
  type(fmr_template_t), save :: templates(MAX_PART)
  type(canonical_numerical_config_t), save :: numerical
  type(kernel_committed_state_t), target, save :: committed(MAX_PART)
  type(fmr_serialized_reference_backend_t), target, save :: backend, oracle_backend
  type(fmr_groundwater_head_forcing_materializer_t), target, save :: materializer
  type(fmr_groundwater_participant_registry_t), target, save :: registry
  type(groundwater_interface_mass_ledger_t), target, save :: ledgers(MAX_PART)
  type(groundwater_application_plan_t), target, save :: plan
  type(fmr_groundwater_application_context_t), target, save :: context
  type(fixed_flux_top_boundary_provider_t), target, save :: top
  type(groundwater_head_datum_t), save :: datum
  integer(int64), save :: handles(MAX_PART)=0_int64
  integer, save :: npart=0
  real(real64), save :: fraction(MAX_PART)=0.0_real64, href=0.0_real64
  logical, save :: initialized=.false., bound=.false.
  public :: scale_e1p_initialize_c, scale_e1p_plan_c, scale_e1p_probe_c, scale_e1p_receipt_c

contains

  ! Separate initialization and plan publication so independent probes never
  ! need to consume or observe a production corrector or published ledger.
  integer(c_int) function scale_e1p_initialize_c(representation,h0,budget,grid,out_npart,out_href) &
       bind(C,name='scale_e1p_initialize_c') result(rc)
    integer(c_int), value :: representation,grid
    real(c_double), value :: h0,budget
    integer(c_int), intent(out) :: out_npart
    real(c_double), intent(out) :: out_href
    integer :: mat(MAX_PART),i,status
    logical :: ok
    rc=1; out_npart=0; out_href=0.0_c_double
    if(initialized.or.grid/=numnod) return
    if(h0/=-75.0_real64.and.h0/=-25.0_real64) return
    if(budget/=0.005_real64.and.budget/=0.0025_real64) return
    if(abs(sum(dz)-3.0_real64)>TOL.or.abs(z(numnod)-0.5_real64*dz(numnod)+3.0_real64)>TOL)return
    if(abs(disnod(1)+z(1))>TOL.or.abs(disnod(numnod+1)-0.5_real64*dz(numnod))>TOL)return
    if(any(abs(disnod(2:numnod)-(z(1:numnod-1)-z(2:numnod)))>TOL))return
    select case(representation)
    case(1)
      npart=2; mat=[1,2]
    case(2)
      npart=1; mat=[3,0]
    case(3)
      npart=2; mat=[1,1]
    case(4)
      npart=1; mat=[1,0]
    case default
      return
    end select
    fraction(:npart)=1.0_real64/real(npart,real64)
    datum%available=.true.; datum%datum_id=810101_int64
    datum%bottom_boundary_elevation_m=Z_BOTTOM
    href=Z_BOTTOM+h0/100.0_real64

    call initialize_config(numerical,budget)
    call initialize_forcing(forcing,h0)
    call materializer%initialize(forcing)
    call backend%initialize(top)
    call oracle_backend%initialize(top)
    call registry%initialize(npart,status)
    if(status/=FMR_GW_REGISTRY_OK)return
    do i=1,npart
      call initialize_parameters(parameters(i),mat(i),i)
      call initialize_column_template(columns(i),templates(i),TILE(i),i)
      call initialize_committed(committed(i),parameters(i),TILE(i),h0,ok)
      if(.not.ok)return
      ! Explicit fixed-budget research route, as in the admitted FGC49D
      ! qualification context. Do not change the full bootstrap's history policy.
      call registry%bind(TILE(i),backend,columns(i),templates(i),parameters(i),committed(i),materializer, &
           numerical,datum,handles(i),status)
      if(status/=FMR_GW_REGISTRY_OK.or.handles(i)<=0_int64)return
      call ledgers(i)%bind_identity(LEDGER(i),status)
      if(status/=GW_MASS_LEDGER_OK)return
    end do
    initialized=.true.; out_npart=int(npart,c_int); out_href=href; rc=0
  end function

  ! Real prescribed-qbot predictor probes from the *same* initial state,
  ! independent of any MODFLOW solve or accepted production ledger.
  ! Finite difference of physical lower-face heads, not a synthetic tangent.
  integer(c_int) function scale_e1p_plan_c(handle_out,seed) bind(C,name='scale_e1p_plan_c') result(rc)
    integer(c_int64_t), intent(out) :: handle_out
    real(c_double), intent(out) :: seed(3,MAX_PART)
    type(groundwater_topology_tile_t) :: tiles(MAX_PART)
    type(groundwater_topology_cell_t) :: cells(1)
    type(groundwater_tile_predictor_input_t) :: predictors(MAX_PART)
    type(groundwater_cell_area_input_t) :: areas(1)
    type(groundwater_topology_t) :: topology
    integer(int64) :: handle
    real(real64) :: hm,hp,hzero,slope
    logical :: ok
    integer :: i,status
    rc=1; handle_out=0_c_int64_t; seed=0.0_c_double
    if(.not.initialized.or.bound) return
    do i=1,npart
      call predictor_head(i,-SEED_Q_STEP,hm,ok); if(.not.ok)then; rc=11; return; endif
      call predictor_head(i, SEED_Q_STEP,hp,ok); if(.not.ok)then; rc=12; return; endif
      call predictor_head(i,0.0_real64,hzero,ok); if(.not.ok)then; rc=13; return; endif
      slope=(hp-hm)*100.0_real64/(2.0_real64*SEED_Q_STEP)
      if(.not.ieee_is_finite(slope).or.abs(slope)<=128*epsilon(slope))then; rc=14; return; endif
      seed(:,i)=[hm,hzero,hp]
      call make_predictor(predictors(i),i,hzero,slope,status)
      if(status/=MODFLOW6_PREDICTOR_OK)then; rc=15; return; endif
      tiles(i)%tile_id=TILE(i)
      tiles(i)%swap_lineage_id=TILE(i)
      tiles(i)%ledger_id=LEDGER(i)
      tiles(i)%groundwater_cell_id=CELL
      tiles(i)%area_fraction=fraction(i)
    end do
    cells(1)%groundwater_cell_id=CELL
    cells(1)%coupling_id=COUPLING
    cells(1)%groundwater_service_id=SERVICE
    cells(1)%groundwater_lineage_id=GW_LINEAGE
    cells(1)%package_slot=1
    cells(1)%modflow_node_id=1
    cells(1)%storage_state_role=GW_STORAGE_STATE_ROLE_HEAD_STATE_CAPACITANCE
    cells(1)%drainage_owner=GW_DRAINAGE_OWNER_NONE
    call materialize_groundwater_topology(tiles(:npart),cells,topology,status)
    if(status/=GW_TOPOLOGY_OK.or..not.topology%ready())then; rc=20; return; endif
    areas(1)%groundwater_cell_id=CELL; areas(1)%cell_area_m2=1.0_real64
    call materialize_groundwater_application_plan(topology,predictors(:npart),areas,plan,status)
    if(status/=GW_APP_PLAN_OK.or..not.plan%ready())then; rc=21; return; endif
    call context%bind(plan,registry,handles(:npart),ledgers(:npart),status)
    if(status/=FMR_GW_APP_CONTEXT_OK.or..not.context%ready())then; rc=22; return; endif
    call register_fmr_groundwater_application_context(context,handle,status)
    if(status/=FMR_GW_APP_C_API_OK.or.handle<=0_int64)then; rc=23; return; endif
    handle_out=int(handle,c_int64_t); bound=.true.; rc=0
  end function

  ! Independent real-SWAP response to an imposed fixed-interface head. No
  ! context%trial, FGC40 or FGC33 operations, no publication.
  integer(c_int) function scale_e1p_probe_c(head,values,counts) bind(C,name='scale_e1p_probe_c') result(rc)
    real(c_double), value :: head
    real(c_double), intent(out) :: values(6,MAX_PART)
    integer(c_int), intent(out) :: counts(6,MAX_PART)
    type(kernel_checkpoint_t) :: cp
    type(kernel_result_t) :: result
    type(kernel_candidate_state_t) :: candidate
    type(kernel_diagnostics_t) :: diag
    type(canonical_numerical_config_t) :: cfg
    class(canonical_forcing_t), allocatable :: local_forcing
    integer :: i,status
    logical :: ok
    rc=1; values=0.0_c_double; counts=0_c_int
    if(.not.initialized.or..not.ieee_is_finite(head))return
    cfg=numerical
    ! Do not use the tangent/corrector derivative to obtain the independent root.
    cfg%accepted_trajectory_direction%requested=.false.
    call materializer%materialize(head,datum,local_forcing,status)
    if(status/=GW_SWAP_FORCING_OK.or..not.allocated(local_forcing))return
    do i=1,npart
      if(committed(i)%current_revision()/=0_int64)return
      call committed(i)%capture_checkpoint(cp,ok)
      if(.not.ok)return
      select type(local_forcing)
      type is(fmr_b110_physical_forcing_t)
        call oracle_backend%run_trial(columns(i),templates(i),parameters(i),committed(i),local_forcing,cfg, &
             0.0_real64,T1,cp,result,candidate,diag)
      class default
        return
      end select
      counts(:,i)=int([result%status,diag%accepted_substeps,diag%retries,diag%solver_rejections, &
           diag%mass_rejections,diag%temporal_rejections],c_int)
      values(:,i)=[-result%bottom_outward_exchange_native,result%mass%storage_start, &
           result%mass%storage_end,result%mass%residual,diag%max_temporal_indicator,diag%max_abs_step_mass_residual]
      ok=result%completed.and.candidate%ready().and.result%bottom_interface_exchange_available.and. &
           abs(result%mass%residual)<=TOL
      if(candidate%ready())call oracle_backend%discard_trial_candidate(candidate,diag)
      if(.not.ok.or.committed(i)%current_revision()/=0_int64)then;rc=30+i;return;endif
    end do
    rc=0
  end function

  integer(c_int) function scale_e1p_receipt_c(revisions,commits,receipts) bind(C,name='scale_e1p_receipt_c') result(rc)
    integer(c_int64_t), intent(out) :: revisions(MAX_PART)
    integer(c_int), intent(out) :: commits(MAX_PART)
    real(c_double), intent(out) :: receipts(4,MAX_PART)
    type(groundwater_interface_mass_snapshot_t) :: ledger_view
    class(transaction_state_t), allocatable :: state
    logical :: ok
    integer :: i
    rc=1; revisions=-1_c_int64_t; commits=-1_c_int; receipts=0.0_c_double
    if(.not.initialized)return
    do i=1,npart
      call ledgers(i)%snapshot(ledger_view)
      if(.not.ledger_view%available)return
      revisions(i)=int(committed(i)%current_revision(),c_int64_t)
      commits(i)=int(ledger_view%committed_exchange_count,c_int)
      call committed(i)%snapshot(state,ok)
      if(.not.ok)return
      select type(state)
      class is(fmr_b110_physical_state_t)
        receipts(1,i)=sum(state%water_content*parameters(i)%dz)+state%ponding_depth
      class default
        return
      end select
      receipts(2,i)=ledger_view%committed_swap_outward_exchange_m
      receipts(3,i)=ledger_view%committed_groundwater_outward_exchange_m
      receipts(4,i)=ledger_view%conservation_residual_m
    end do
    rc=0
  end function

  subroutine predictor_head(i,q,head,ok)
    integer, intent(in) :: i
    real(real64), intent(in) :: q
    real(real64), intent(out) :: head
    logical, intent(out) :: ok
    type(fmr_b110_physical_parameters_t), target :: p
    type(fmr_b110_physical_forcing_t) :: f
    type(kernel_checkpoint_t) :: cp
    type(kernel_result_t) :: result
    type(kernel_candidate_state_t) :: candidate
    type(kernel_diagnostics_t) :: diag
    type(b110_default_mvg_parameters_t), target :: hp
    type(b110_default_mvg_provider_t) :: provider
    type(modflow6_prescribed_qbot_bottom_face_t) :: face
    real(real64) :: theta(numnod),k(numnod),cap(numnod),dk(numnod)
    class(transaction_state_t), allocatable :: state
    integer :: status
    logical :: available
    head=0.0_real64; ok=.false.
    if(committed(i)%current_revision()/=0_int64)return
    call committed(i)%capture_checkpoint(cp,available)
    if(.not.available)return
    p=parameters(i); p%bottom_mode=2
    f=forcing; f%bottom_flux=q
    call oracle_backend%run_trial(columns(i),templates(i),p,committed(i),f,numerical, &
         0.0_real64,T1,cp,result,candidate,diag)
    if(result%completed.and.candidate%ready().and.abs(result%mass%residual)<=TOL)then
      call candidate%snapshot(state,available)
      if(available)then
        select type(state)
        class is(fmr_b110_physical_state_t)
          call initialize_b110_default_mvg_parameters(hp,p%cofgen,enable_ksatexm_extension=.false.)
          call bind_b110_default_mvg_provider(provider,hp,T1)
          call provider%evaluate(state%pressure_head,theta,k,cap,dk)
          call materialize_modflow6_prescribed_qbot_bottom_face(state%pressure_head(numnod),k(numnod),q, &
               0.5_real64*p%dz(numnod),datum,face,status)
          if(status==MODFLOW6_BOTTOM_FACE_OK)then
            head=face%hydraulic_head_m; ok=.true.
          end if
        end select
      end if
    endif
    if(candidate%ready())call oracle_backend%discard_trial_candidate(candidate,diag)
    ok=ok.and.committed(i)%current_revision()==0_int64
  end subroutine

  subroutine make_predictor(input,i,hzero,slope,status)
    type(groundwater_tile_predictor_input_t), intent(out) :: input
    integer, intent(in) :: i
    real(real64), intent(in) :: hzero,slope
    integer, intent(out) :: status
    type(modflow6_swap_predictor_lineage_t) :: lineage
    type(modflow6_derivative_coverage_t) :: coverage
    type(groundwater_coupling_window_t) :: window
    input%tile_id=TILE(i)
    window%t0=0.0_real64; window%t1=T1
    lineage%coupling_id=COUPLING; lineage%swap_lineage_id=TILE(i)
    lineage%swap_origin_revision=0_int64; lineage%groundwater_service_id=SERVICE
    lineage%groundwater_lineage_id=GW_LINEAGE; lineage%groundwater_origin_revision=0_int64
    coverage%lower_face_head_semantics_covered=.true.
    call compose_modflow6_swap_predictor_response(window,lineage,0.0_real64,href,hzero,slope, &
         MODFLOW6_DERIVATIVE_CENTERED_FD,coverage,'real-qbot-centered-fd','SCALE-E1P',input%response,status)
  end subroutine

  subroutine initialize_parameters(p,mat,i)
    type(fmr_b110_physical_parameters_t), intent(out) :: p
    integer, intent(in) :: mat,i
    integer :: k
    p%parameter_set_id=870000_int64+int(10*mat+i,int64)
    p%active_nodes=numnod
    allocate(p%z(numnod),p%dz(numnod),p%node_distance(numnod),p%cofgen(24,numnod))
    p%z=z; p%dz=dz; p%node_distance=disnod(:numnod); p%cofgen=0.0_real64
    do k=1,numnod
      p%cofgen(1:6,k)=MATERIAL(:,mat)
      p%cofgen(7,k)=1.0_real64-1.0_real64/p%cofgen(6,k)
      p%cofgen(8,k)=p%cofgen(4,k)
      p%cofgen(10,k)=4.75_real64
      p%cofgen(11,k)=0.999_real64
      p%cofgen(12,k)=0.99_real64*p%cofgen(3,k)
      p%cofgen(22,k)=-1.0e6_real64; p%cofgen(23,k)=TOL
    end do
    p%bottom_mode=5; p%swkimpl=0; p%swkmean=1; p%swsophy=0
    p%max_iterations=8; p%max_backtracking=4
    p%compartment_balance_tolerance=TOL; p%total_balance_tolerance=TOL
    p%head_abs_tolerance=TOL; p%head_rel_tolerance=TOL; p%ponding_tolerance=TOL
    p%ksatexm_extension_active=.false.
    p%root_extraction_active=.false.; p%macropore_active=.false.; p%snow_active=.false.
    p%hysteresis_active=.false.; p%tabulated_hydraulics_active=.false.
    p%elasticity_active=.false.; p%frost_active=.false.; p%soil_temperature_active=.false.
    p%drainage_response_active=.false.
  end subroutine

  subroutine initialize_forcing(f,h)
    type(fmr_b110_physical_forcing_t), intent(out) :: f
    real(real64), intent(in) :: h
    f%top_flux=0.0_real64; f%top_head=h; f%bottom_flux=0.0_real64; f%bottom_head=h
    allocate(f%drainage_flux_by_level(1,numnod),f%subsurface_irrigation_source(numnod),f%root_extraction_sink(numnod))
    f%drainage_flux_by_level=0.0_real64; f%subsurface_irrigation_source=0.0_real64; f%root_extraction_sink=0.0_real64
  end subroutine

  subroutine initialize_column_template(column,template,id,i)
    type(fmr_logical_column_t), intent(out) :: column
    type(fmr_template_t), intent(out) :: template
    integer(int64), intent(in) :: id
    integer, intent(in) :: i
    template%template_id=880000_int64+int(i,int64)
    template%physics_topology_id=880010_int64; template%vertical_layout_id=880020_int64
    template%state_layout_id=880030_int64; template%solver_interface_id=880040_int64
    template%optional_state_layout_id=0_int64
    template%numerical_continuation_layout_id=FMR_NUMERICAL_CONTINUATION_RICHARDS_TEMPORAL_HISTORY
    template%compatible_backend_id=FMR_BACKEND_SERIALIZED_REFERENCE
    column%column_id=id; column%template_id=template%template_id; column%parameter_ref=int(i,int64)
    column%state_handle=int(i,int64); column%forcing_handle=1_int64
    column%backend_id=FMR_BACKEND_SERIALIZED_REFERENCE
  end subroutine

  subroutine initialize_config(value,budget)
    type(canonical_numerical_config_t), intent(out) :: value
    real(real64), intent(in) :: budget
    value%transaction%temporal_mode=TX_TEMPORAL_MODEL_CERTIFICATE
    value%transaction%temporal_tolerance=1.0_real64; value%transaction%mass_tolerance=TOL
    value%transaction%retry_scale=0.5_real64; value%transaction%max_retries=28
    value%max_committed_substeps=512; value%progress_tolerance=0.0_real64
    value%model_temporal_indicator_budget_available=.true.
    value%model_temporal_indicator_budget=budget
    value%accepted_trajectory_direction%requested=.false.
  end subroutine

  subroutine initialize_committed(state,p,id,h0,ok)
    type(kernel_committed_state_t), intent(out) :: state
    type(fmr_b110_physical_parameters_t), intent(in) :: p
    integer(int64), intent(in) :: id
    real(real64), intent(in) :: h0
    logical, intent(out) :: ok
    type(fmr_b110_physical_state_t) :: physical
    type(b110_default_mvg_parameters_t), target :: hp
    type(b110_default_mvg_provider_t) :: provider
    real(real64) :: heads(numnod),theta(numnod),k(numnod),cap(numnod),dk(numnod),initial_derivative(numnod)
    heads=h0+100.0_real64*Z_BOTTOM-z
    call initialize_b110_default_mvg_parameters(hp,p%cofgen,enable_ksatexm_extension=.false.)
    call bind_b110_default_mvg_provider(provider,hp,T1)
    call provider%evaluate(heads,theta,k,cap,dk)
    physical%active_nodes=numnod
    allocate(physical%pressure_head(numnod),physical%water_content(numnod))
    physical%pressure_head=heads; physical%water_content=theta
    physical%ponding_depth=0.0_real64; physical%groundwater_level=-2.0_real64
    initial_derivative=0.0_real64
    call fmr_new_b110_temporal_indicator_committed_state(state,id,physical,0.0_real64,ok,initial_derivative)
  end subroutine
end module
