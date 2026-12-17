"""One proposal-only inverse ground chart trial; native operators unchanged."""
from pathlib import Path

def owned(path):
    p = Path(path)
    if p.is_symlink() or p.stat().st_nlink != 1:
        raise ValueError('independent frozen source required')
    for parent in p.parents:
        if (parent / '.git').exists() or parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)():
            raise ValueError('repository/linked ancestor refused')
    return p

def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError('ground liquid chart anchor changed: ' + old[:80])
    return s.replace(old, new, 1)

def patch_shared(path):
    p = owned(path);s = p.read_text()
    if 'operational_ground_mixed_liquid_retry' in s:
        raise ValueError('ground inverse chart already installed')
    a = '  logical::operational_one_sided_fd=.false.\n'
    s = once(s, a, a + '  logical::operational_ground_mixed_liquid_retry=.false.\n')
    a = '     y%status=B2_ENERGY_SOLVE;call failed(3);return\n'
    s = once(s, a, '''     if(ground_column_zero)then
      call retry_current_ground_liquid_chart(r,x,base,dry_branch,air_branch,topology, &
       use_reference,use_frozen,point_only,.not.base_probe%numerical_available,retry,diagnostics_unit)
      if(retry%produced)then
       y=retry;return
      endif
     endif
''' + a)
    helper = HELPER.replace('  ! OPTIONAL_DISABLE_WARM_DOUBLE\n',
        '  request%operational_warm_double_sign_retry=.false.\n'
        if 'operational_warm_double_sign_retry=.false.' in s else '')
    at = s.index('\nend module\n', s.index('module mod_b2_shared_surface_energy\n'))
    s = s[:at] + '\n' + helper + s[at:]
    p.write_text(s, newline='\n')

def patch_boundary(path):
    p = owned(path);s = p.read_text();a = '  current=r\n'
    s = once(s, a, a + '''  ! INITIAL has no observed water ports yet; explicit NEXT also remains
  ! unadmitted. Observed ACTUAL never receives this numerical chart retry.
  current%operational_ground_mixed_liquid_retry=(.not.actual_context).or.(.not.operational_actual_ports_ready)
''')
    p.write_text(s, newline='\n')

HELPER = ''' subroutine retry_current_ground_liquid_chart(r,coordinate,base,dry_branch,air_branch,topology, &
  use_reference,use_frozen,point_only,full_evaluated,y,unit)
  type(b2_surface_request_t),intent(in)::r
  real(real64),intent(in)::coordinate(5)
  type(b2_surface_result_t),intent(in)::base
  integer,intent(in)::dry_branch,air_branch,topology
  logical,intent(in)::use_reference,use_frozen,point_only,full_evaluated
  type(b2_surface_result_t),intent(out)::y
  integer,optional,intent(in)::unit
  type(b2_surface_request_t)::request
  type(b2_surface_result_t)::point
  real(real64)::seed(5),t,chi,hc,hv,soil_seed
  integer::i,status
  y=b2_surface_result_t()
  if(.not.r%operational_ground_mixed_liquid_retry)return
  if(topology/=0.or.use_reference.or.use_frozen.or.point_only.or..not.full_evaluated)return
  if(r%operational_actual_ground_ports.or.allocated(r%operational_observed_vapor_mm))return
  if(.not.ieee_is_finite(r%operational_native_runoff_mm))return
  if(r%operational_native_runoff_mm/=0)return
  if(.not.r%experimental_enabled.or..not.r%caloric_mode.or..not.r%operational_combined_pond)return
  if(r%lai<=0.or.r%rain_mm/=0.or.r%hydraulic%ponding_depth/=0)return
  if(.not.allocated(r%operational_ground_context).or..not.allocated(r%operational_wet_context).or. &
   .not.allocated(r%air_phase_parameters))return
  if(operational_ground_mode(r%operational_ground_context)/=2)return
  if(operational_wet_mode(r%operational_wet_context)<1)return
  if(base%status/=B2_ENERGY_OK.or..not.all(ieee_is_finite(coordinate)).or. &
   .not.all(ieee_is_finite(base%residual)))return
  if(.not.full_ground(base).or..not.full_wet(base))return
  if(base%temperature(3)/=0.or.base%operational_ground%coordinate_mode/=2)return
  if(base%operational_ground%target_c/=0.or.base%operational_ground%target_ice_fraction<=0.or. &
   base%operational_ground%target_ice_fraction>=1)return
  if(.not.allocated(base%operational_ground%phase%caloric%m0))return
  if(.not.allocated(base%operational_ground%phase%caloric%m1))return
  if(any(base%operational_ground%phase%caloric%m0/=0))return
  if(sum(base%operational_ground%phase%caloric%m1)<=0)return
  if(.not.deposition_only(base))return
  if(base%operational_ground%phase%runoff/=0.or.base%operational_ground%phase%infiltration/=0)return
  call decode_operational_ground_coordinate(r%operational_ground_context,coordinate(3),t,chi,hc,status)
  if(status/=0)return
  if(t/=0.or.chi/=base%operational_ground%target_ice_fraction)return
  ! Two FULL native endpoint observations, never admitted Shared results.
  request=r;request%operational_constitutive_probes=.false.
  request%operational_ground_mixed_liquid_retry=.false.
  request%operational_current_mixed_retry=.false.;request%operational_current_wet_mixed_retry=.false.
  ! OPTIONAL_DISABLE_WARM_DOUBLE
  request%operational_material_coordinate_hint=.true.
  request%operational_jacobian_available=.false.
  do i=0,1
   call observe_b2_condensate_enthalpy(r%air_phase_parameters,0d0,real(i,real64),hc,hv,status)
   if(status/=0)return
   seed=coordinate;seed(3)=hc/B2_LIQUID_CP
   call decode_operational_ground_coordinate(request%operational_ground_context,seed(3),t,chi,hc,status)
   if(status/=0)return
   if(t/=0.or.chi/=real(i,real64))return
   call trial_b2_shared_surface(request,point,initial_guess=seed, &
    dry_condensation_branch=dry_branch,air_condensation_branch=air_branch, &
    reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
    opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.,operational_point_certificate=.true.)
   if(point%status/=B2_ENERGY_SOLVE.or.point%solver_reason/=30)return
   if(.not.full_ground(point).or..not.full_wet(point))return
   if(.not.deposition_only(point))return
   if(point%temperature(3)/=0.or.any(point%temperature/=base%temperature).or.point%node_q/=base%node_q)return
   if(point%operational_ground%forcing%vapor_export/=base%operational_ground%forcing%vapor_export)return
   if(point%soil_mm/=base%soil_mm.or.point%g/=base%g.or. &
    point%ground_nonadvective_w_m2/=base%ground_nonadvective_w_m2)return
   if(.not.ieee_is_finite(point%residual(3)).or.point%residual(3)<=1d-5)return
  enddo
  ! The immutable original owner supplies a numerical temperature seed.
  ! No old or trial inventory/stream/heat is copied into a physical result.
  call select_operational_ground_mode(request%operational_ground_context,1)
  call seed_operational_ground_coordinate(request%operational_ground_context,soil_seed,status)
  if(status/=0.or..not.ieee_is_finite(soil_seed))return
  if(soil_seed<=0)return
  call decode_operational_ground_coordinate(request%operational_ground_context,soil_seed,t,chi,hc,status)
  if(status/=0)return
  if(t/=soil_seed.or.chi/=0)return
  seed=coordinate;seed(3)=soil_seed
  call trial_b2_shared_surface(request,y,initial_guess=seed, &
   dry_condensation_branch=dry_branch,air_condensation_branch=air_branch, &
   reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
   opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.,diagnostics_unit=unit)
  write(6,*)'OPERATIONAL_CURRENT_GROUND_LIQUID_CHART_RETRY',y%produced,y%status,y%solver_reason,y%temperature
 contains
  logical function full_ground(v)result(ok)
   type(b2_surface_result_t),intent(in)::v
   ok=v%operational_ground%available.and.v%operational_ground%phase%produced.and. &
    v%operational_ground%phase%ledger%admissible
  end function
  logical function full_wet(v)result(ok)
   type(b2_surface_result_t),intent(in)::v
   ok=v%operational_wet%available.and.v%operational_wet%canopy%phase%produced.and. &
    v%operational_wet%canopy%phase%ledger%admissible
  end function
  logical function deposition_only(v)result(ok)
   type(b2_surface_result_t),intent(in)::v
   ok=.false.
   if(.not.all(ieee_is_finite([v%operational_ground%forcing%rain,v%operational_ground%forcing%snow, &
    v%operational_ground%forcing%material_liquid_in,v%operational_ground%forcing%material_ice_in, &
    v%operational_ground%forcing%infiltration,v%operational_ground%forcing%exfiltration, &
    v%operational_ground%forcing%vapor_export])))return
   if(any([v%operational_ground%forcing%rain,v%operational_ground%forcing%snow, &
    v%operational_ground%forcing%material_liquid_in,v%operational_ground%forcing%material_ice_in, &
    v%operational_ground%forcing%infiltration,v%operational_ground%forcing%exfiltration]/=0))return
   if(v%operational_wet%canopy%liquid_throughfall/=0.or.v%operational_wet%canopy%ice_throughfall/=0.or. &
    v%operational_wet%canopy%snow_ice_throughfall/=0)return
   ok=v%operational_ground%forcing%vapor_export<0
  end function
 end subroutine
'''
