! Experimental operational ET boundary. Original water/heat owners remain native.
! No HeadCalc or soil-temperature trial is called from this module or callback.
module mod_operational_b2_boundary
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_operational_b2_timing,only:observe_operational_ticks
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_operational_b2_canopy_closure
 use mod_operational_b2_ground_closure
 use mod_operational_b2_snow
 use mod_operational_b2_ground_pond
 use mod_operational_b2_zero_end_comparison,only:compatible_exact_zero_end_phase
 use mod_phase_energy13,only:PE_MASS_LIMIT,PE_ENERGY_LIMIT
 implicit none
 private
 public::operational_b2_enabled,operational_result,operational_trial_ready,operational_trials
 public::operational_request,operational_pending,operational_correctors,operational_clock
 public::operational_dt,operational_snow_albedo,operational_surface_hint
 public::root_query_head,root_query_theta,evaluate_operational_boundary
 public::operational_pool,operational_canopy_base,operational_canopy_candidate,operational_precipitation
 public::operational_ground_snapshot,operational_ground_candidate,operational_ground_information,operational_drain
 public::operational_pond_owner,operational_pond_snapshot,operational_pond_trial,operational_pond_projection
 public::operational_actual_ports,operational_actual_ports_ready,operational_phase_source_rate
 public::operational_phase_source_mm,operational_raw_liquid_mm,operational_pond_native_match
 public::operational_pond_input_error,operational_pond_vapor_error,operational_pond_source_error,operational_pond_view_error
 public::begin_operational_ground_pond
 public::operational_view_source_rate,operational_view_source_mm,operational_view_source_error
 public::operational_next_proposal_only
 type(b2_surface_result_t),save::operational_surface_hint
 type(b2_surface_result_t),save::operational_result
 logical,save::operational_trial_ready=.false.
 integer,save::operational_trials=0
 type(b2_surface_request_t),save::operational_request
 logical,save::operational_pending=.false.
 integer,save::operational_correctors=0
 real(real64),save::operational_clock=-1
 real(real64),save::operational_dt=-1
 real(real64),allocatable,save::root_query_head(:),root_query_theta(:)
 type(b2_phase_pool_parameters_t),save::operational_pool
 type(b2_phase_pool_state_t),save::operational_canopy_base
 type(b2_phase_canopy_result_t),save::operational_canopy_candidate
 type(b2_phase_pool_forcing_t),save::operational_precipitation
 type(operational_snow_snapshot_t),save::operational_ground_snapshot
 type(b2_phase_pool_result_t),save::operational_ground_candidate
 type(operational_ground_closure_info_t),save::operational_ground_information
 real(real64),save::operational_snow_albedo=.65d0
 real(real64),save::operational_drain=0
 type(ground_pond_owner_t),save::operational_pond_owner
 type(ground_pond_snapshot_t),save::operational_pond_snapshot
 type(ground_pond_trial_t),save::operational_pond_trial
 type(ground_pond_projection_t),save::operational_pond_projection
 type(ground_pond_native_ports_t),save::operational_actual_ports
 logical,save::operational_actual_ports_ready=.false.,operational_pond_native_match=.false.
 real(real64),save::operational_phase_source_rate=0,operational_phase_source_mm=0,operational_raw_liquid_mm=0
 real(real64),save::operational_pond_input_error=0,operational_pond_vapor_error=0
 real(real64),save::operational_pond_source_error=0,operational_pond_view_error=0
 real(real64),save::operational_view_source_rate=0,operational_view_source_mm=0,operational_view_source_error=0
 logical,save::operational_next_proposal_only=.false.
contains
 subroutine begin_operational_ground_pond(pond,ssnow,slw,status)
  real(real64),intent(in)::pond,ssnow,slw
  integer,intent(out)::status
  call observe_ground_pond(operational_pond_owner,pond,ssnow,slw,operational_pond_snapshot,operational_pond_projection,status)
  if(status/=GP_OK)return
  call ground_pond_snapshot_state(operational_pond_snapshot,operational_ground_snapshot%pool, &
   operational_pond_projection,status)
  operational_ground_snapshot%native_total_cm=ssnow;operational_ground_snapshot%native_liquid_cm=slw
  operational_actual_ports=ground_pond_native_ports_t();operational_actual_ports_ready=.false.
  operational_phase_source_rate=0;operational_phase_source_mm=0;operational_pond_native_match=.false.
  operational_view_source_mm=-operational_pond_projection%native_alias_error_mm
  operational_view_source_rate=0;operational_view_source_error=0
 end subroutine
 recursive subroutine evaluate_operational_boundary(r,y,available,previous_surface,proposal_context)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(out)::y
  logical,intent(out)::available
  type(b2_surface_result_t),optional,intent(in)::previous_surface
  logical,optional,intent(in)::proposal_context
  logical::actual_context
  integer::status
  integer(int64)::start
  type(b2_surface_request_t)::current
  type(b2_phase_pool_forcing_t)::ground_forcing
  actual_context=.true.
  if(present(proposal_context))actual_context=.not.proposal_context
  operational_next_proposal_only=.not.actual_context
  operational_pond_native_match=.false.
  root_query_head=r%hydraulic%pressure_head;root_query_theta=r%hydraulic%water_content
  call ground_pond_snapshot_state(operational_pond_snapshot,operational_ground_snapshot%pool, &
   operational_pond_projection,status)
  available=.false.
  if(status/=0)return
  current=r
  ! ONLY numerical chart metadata from a distinct produced predictor/hint;
  ! all physical providers/stocks and final native certificates are CURRENT.
  current%operational_material_coordinate_hint=.true.
  current%operational_combined_pond=.true.;current%operational_native_runoff_mm=0
  current%operational_actual_ground_ports=actual_context.and.operational_actual_ports_ready
  if(allocated(current%operational_pond_origin))deallocate(current%operational_pond_origin)
  allocate(current%operational_pond_origin);current%operational_pond_origin=operational_pond_snapshot
  ground_forcing=operational_precipitation
  if(actual_context.and.operational_actual_ports_ready)then
   ground_forcing%infiltration=max(0d0,-operational_actual_ports%qtop_mm)+operational_actual_ports%runoff_mm
   ground_forcing%exfiltration=max(0d0,operational_actual_ports%qtop_mm)
   current%operational_native_runoff_mm=operational_actual_ports%runoff_mm
  endif
  ! EXPLICIT EXPERIMENTAL equilibrium-selection recipe. The accepted anchor
  ! is frozen for this entire interval, including every FD/line/FULL query and
  ! native-water corrector. Never use a last evaluated or unaccepted root.
  if(operational_surface_hint%produced)then
   if(operational_surface_hint%transfer%produced)then
    if(ieee_is_finite(operational_surface_hint%transfer%inv_obukhov_m))then
     current%transfer_parameters%stability_root_continuation=.true.
     current%transfer_parameters%stability_root_anchor_inv_m=operational_surface_hint%transfer%inv_obukhov_m
    endif
   endif
  endif
  ! Radiation follows the real canonical snow-origin stock, not an old daily
  ! native Snow2 switch or a temperature-based inferred phase.
  if(operational_ground_snapshot%pool%snow_ice>0)current%ground_albedo=operational_snow_albedo
  call system_clock(start)
  if(present(previous_surface))then
   ! Actual-water corrections reuse a DISTINCT successful trial of THIS
   ! immutable physical interval; no candidate stock/source becomes its base.
   call trial_operational_ground_one_newton(operational_pool,operational_ground_snapshot%pool,operational_canopy_base,current,y, &
    operational_ground_candidate,operational_canopy_candidate,operational_drain,available, &
    input_forcing=ground_forcing,information=operational_ground_information,previous_surface=previous_surface)
  elseif(operational_surface_hint%produced)then
   ! Numerical coordinates from a DISTINCT last ACCEPTED result only. Native
   ! operators, physical bases, sources and every certificate remain CURRENT.
   call trial_operational_ground_one_newton(operational_pool,operational_ground_snapshot%pool,operational_canopy_base,current,y, &
    operational_ground_candidate,operational_canopy_candidate,operational_drain,available, &
    input_forcing=ground_forcing,information=operational_ground_information,previous_surface=operational_surface_hint)
  else
   call trial_operational_ground_one_newton(operational_pool,operational_ground_snapshot%pool,operational_canopy_base,current,y, &
    operational_ground_candidate,operational_canopy_candidate,operational_drain,available, &
    input_forcing=ground_forcing,information=operational_ground_information)
  endif
  if(available)call stage_current_ground_pond(current,y,available,actual_context)
  if(.not.available.and.actual_context.and.operational_actual_ports_ready)then
   ! The original CURRENT actual-ports attempt is never admitted on failure.
   ! Fixed old withdrawals may be outside the CURRENT phase/supply domain.
   ! Form ONE unadmitted NEXT boundary on the SAME immutable origin instead;
   ! it only supplies demands/RHS for another ORIGINAL native water solve.
   call evaluate_operational_boundary(r,y,available,previous_surface,proposal_context=.true.)
   operational_next_proposal_only=.true.;operational_pond_native_match=.false.
   if(available)write(*,*)'OPERATIONAL_SAME_S0_UNADMITTED_NEXT_BOUNDARY',operational_clock,r%seconds
  endif
  if(.not.available)write(*,*)'OPERATIONAL_TRANSFER_ROOT_SELECTION_REFUSAL', &
   current%transfer_parameters%stability_root_continuation,current%transfer_parameters%stability_root_anchor_inv_m
  if(actual_context)then
   ! Outer public call includes its bounded proposal work; never add the
   ! recursive elapsed time twice to the app's local-call observer.
   call observe_operational_ticks(start,2,available)
   operational_trials=operational_trials+1
  endif
 end subroutine

 subroutine stage_current_ground_pond(r,y,available,actual_context)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(in)::y
  logical,intent(in)::actual_context
  logical,intent(out)::available
  type(b2_phase_pool_forcing_t)::raw
  type(ground_pond_native_ports_t)::ports
  type(b2_phase_pool_result_t)::phase
  type(ground_pond_projection_t)::projection
  real(real64)::mass_error,energy_error,source,identity,zero_mass_error,zero_energy_error
  logical::match,temperature_matches,zero_end_matches
  integer::status
  available=.false.;operational_pond_native_match=.false.
  raw=operational_ground_information%accepted_forcing
  raw%infiltration=0;raw%exfiltration=0;raw%vapor_export=0
  operational_raw_liquid_mm=raw%rain+raw%material_liquid_in
  ports=ground_pond_native_ports_t()
  if(actual_context.and.operational_actual_ports_ready)ports=operational_actual_ports
  ports%observed=.true.;ports%seconds=r%seconds
  ports%pond_begin_cm=operational_pond_projection%native_pond_cm;ports%pond_end_cm=r%hydraulic%ponding_depth
  ports%soil_donor_c=r%root_donor_c(1)
  ! NEXT proposal is distinct from actual HeadCalc receipts. It can never
  ! commit until actual vapor/input match the CURRENT full boundary below.
  ports%native_liquid_input_mm=operational_raw_liquid_mm
  ports%reva_mm=operational_ground_information%soil_vapor_mm
  ports%epd_mm=operational_ground_information%surface_liquid_vapor_mm
  ports%pack_vapor_mm=operational_ground_information%pool_vapor_mm
  ports%phase_source_applied_mm=operational_phase_source_rate*r%seconds/8640d0
  ports%native_water_admitted=.false.
  if(.not.(actual_context.and.operational_actual_ports_ready))then
   ! An explicit SAME-origin requested soil-liquid port, not a published
   ! stock/source or actual hydraulic receipt. Fresh HeadCalc replaces it.
   ports%qtop_mm=y%operational_ground%forcing%exfiltration-y%operational_ground%forcing%infiltration
   ports%pond_end_cm=y%operational_ground%phase%pond_liquid/10d0
  endif
  ! Predictor declares the known frozen numerical-view debt. It never grants
  ! admission; the actual native integrated rate replaces this below.
  ports%view_source_applied_mm=operational_view_source_mm
  operational_pond_input_error=huge(1d0);operational_pond_vapor_error=huge(1d0)
  if(actual_context.and.operational_actual_ports_ready)then
   operational_pond_input_error=operational_actual_ports%native_liquid_input_mm-operational_raw_liquid_mm
   ! Each source owner must match independently; cancelling Es/Ep errors
   ! cannot admit a soil/pool source substitution.
   operational_pond_vapor_error=max(abs(operational_actual_ports%reva_mm-ports%reva_mm), &
    abs(operational_actual_ports%epd_mm-ports%epd_mm))
   if(abs(operational_pond_input_error)<=PE_MASS_LIMIT.and.abs(operational_pond_vapor_error)<=PE_MASS_LIMIT)then
    ports=operational_actual_ports
    ports%pack_vapor_mm=operational_ground_information%pool_vapor_mm
    ports%soil_donor_c=r%root_donor_c(1)
    ports%native_water_admitted=.true.
   endif
  endif
  if(operational_ground_information%bare_soil.and..not.y%operational_ground%canonical_vapor_heat.and. &
   operational_ground_snapshot%pool%water%liquid==0.and.operational_ground_snapshot%pool%water%ice==0.and. &
   raw%rain+raw%snow+raw%material_liquid_in+raw%material_ice_in==0)then
   ! No material has yet been supplied by HeadCalc on the predictor. Do not
   ! turn the last REVA into a finite stock/capacity or invent a tiny pool.
   operational_phase_source_mm=0;operational_drain=0
   if(.not.ports%native_water_admitted)then
    available=.true.;return
   endif
   call trial_ground_pond_bare_interface(operational_pond_snapshot,operational_pool,ports, &
    y%operational_ground%target_c, &
    (y%ground_nonadvective_w_m2-y%g)*r%seconds,operational_pond_trial,status)
   if(status/=GP_OK)then
    write(*,*)'OPERATIONAL_POND_EMPTY_INTERFACE_REFUSAL',status,operational_clock, &
     ports%qtop_mm,ports%reva_mm,ports%epd_mm,ports%pond_end_cm
    return
   endif
   call observe_ground_pond_trial(operational_pond_trial,phase,projection,source,match,status, &
    operational_pond_source_error,operational_pond_view_error,identity, &
    view_source_error_mm=operational_view_source_error)
   if(status/=GP_OK)return
   operational_phase_source_mm=source;operational_pond_native_match=match
   operational_drain=max(0d0,-ports%qtop_mm)
   available=.true.;return
  endif
  call trial_ground_pond(operational_pond_snapshot,operational_pool,raw,ports,operational_pond_trial,status)
  if(status/=GP_OK)then
   write(*,*)'OPERATIONAL_POND_PHASE_TRIAL_REFUSAL',status,operational_clock, &
    ports%qtop_mm,ports%runoff_mm,ports%reva_mm,ports%epd_mm,ports%pack_vapor_mm
   return
  endif
  call observe_ground_pond_trial(operational_pond_trial,phase,projection,source,match,status, &
   operational_pond_source_error,operational_pond_view_error,identity, &
   view_source_error_mm=operational_view_source_error)
  if(status/=GP_OK)return
  mass_error=max(maxval(abs(phase%caloric%m1-operational_ground_candidate%caloric%m1)), &
   maxval(abs(phase%caloric%source_in-operational_ground_candidate%caloric%source_in)), &
   maxval(abs(phase%caloric%source_out-operational_ground_candidate%caloric%source_out)), &
   maxval(abs(phase%caloric%transfer-operational_ground_candidate%caloric%transfer)))
  energy_error=max(abs(sum(phase%ledger%u1)-sum(operational_ground_candidate%ledger%u1)), &
   maxval(abs(phase%caloric%heat-operational_ground_candidate%caloric%heat)))
  temperature_matches=abs(phase%candidate%water%temperature- &
   operational_ground_candidate%candidate%water%temperature)<=1d-8
  if(.not.temperature_matches)then
   if(mass_error<=PE_MASS_LIMIT.and.energy_error<=PE_ENERGY_LIMIT)then
    ! Only a native EXACT-zero M1 endpoint may make its temperature a gauge.
    ! Fresh FULL native gross phase/enthalpy/ports comparison remains binding;
    ! two positive endpoints retain the original absolute-temperature test.
    call compatible_exact_zero_end_phase(phase,operational_ground_candidate,zero_end_matches, &
     zero_mass_error,zero_energy_error)
    temperature_matches=zero_end_matches
   endif
  endif
  if(mass_error>PE_MASS_LIMIT.or.energy_error>PE_ENERGY_LIMIT.or..not.temperature_matches)then
   write(*,*)'OPERATIONAL_POND_CURRENT_PHASE_MISMATCH',mass_error,energy_error
   return
  endif
  operational_phase_source_mm=source
  operational_pond_native_match=match
  operational_drain=max(0d0,-ports%qtop_mm)
  available=.true.
 end subroutine
 logical function operational_b2_enabled()result(enabled)
  character(32)::value
  integer::status
  call get_environment_variable('SWAP_OPERATIONAL_B2',value,status=status)
  enabled=status==0.and.trim(value)=='1'
 end function
end module
