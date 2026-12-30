"""One proposal-only warm dry2/SAT -> dry1/CLEAR numerical composition.

Frozen copies only. No rejected physical object is published or cached.
Apply after the existing phase/mixed/one-sided patches, before geometry memo.
"""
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
        raise ValueError('warm double-sign anchor changed: ' + old[:80])
    return s.replace(old, new, 1)


def patch_shared(path):
    p = owned(path)
    s = p.read_text()
    if 'operational_warm_double_sign_retry' in s:
        raise ValueError('warm double-sign retry already installed')
    a = '  logical::operational_one_sided_fd=.false.\n'
    s = once(s, a, a + '  logical::operational_warm_double_sign_retry=.false.\n')
    a = '      return\n     endif\n    endif\n    if(topology/=0)then\n'
    s = once(s, a, '''      call retry_warm_double_sign_graph(r,y,topology,use_reference,use_frozen,point_only, &
       .not.base_probe%numerical_available,diagnostics_unit)
''' + a)
    owner = s.index('module mod_b2_shared_surface_energy\n')
    at = s.index('\nend module\n', owner)
    s = s[:at] + '\n' + HELPER + s[at:]
    p.write_text(s, newline='\n')


def patch_boundary(path):
    p = owned(path)
    s = p.read_text()
    a = '  current=r\n'
    s = once(s, a, a + '''  current%operational_warm_double_sign_retry=.false.
  if(present(proposal_context))current%operational_warm_double_sign_retry=proposal_context
''')
    p.write_text(s, newline='\n')


HELPER = ''' subroutine retry_warm_double_sign_graph(r,y,topology,use_reference,use_frozen,point_only,full_evaluated,unit)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(inout)::y
  integer,intent(in)::topology
  logical,intent(in)::use_reference,use_frozen,point_only,full_evaluated
  integer,optional,intent(in)::unit
  type(b2_surface_request_t)::request
  type(b2_surface_result_t)::candidate
  real(real64)::seed(5),t,chi,hc,tn,qs
  integer::status,wm,gm
  if(.not.r%operational_warm_double_sign_retry)return
  if(r%operational_actual_ground_ports.or.allocated(r%operational_observed_vapor_mm))return
  if(topology/=0.or.use_reference.or.use_frozen.or.point_only.or..not.full_evaluated)return
  if(.not.r%experimental_enabled.or..not.r%operational_combined_pond.or..not.r%caloric_mode)return
  if(r%dew_model/=1.or.r%saturation_model/=2.or..not.r%air_condensate_export.or.r%lai<=0)return
  if(y%produced.or.y%status/=B2_ENERGY_SOLVE.or.y%solver_reason/=7.or.y%solver_iterations<=0)return
  if(y%dry_condensation_branch/=2.or.y%air_condensation_branch/=2)return
  if(.not.all(ieee_is_finite(y%solver_last_x)).or..not.all(ieee_is_finite(y%solver_last_temperature)).or. &
   .not.all(ieee_is_finite(y%solver_last_residual)))return
  if(maxval(abs(y%solver_last_residual))>=1d-5)return
  if(any(y%solver_last_temperature<=0))return
  if(any(y%temperature/=y%solver_last_temperature))return
  if(.not.all(ieee_is_finite([y%mean_wet_fraction,y%dry_potential_vapor_mm,y%condensate_air_mm,y%node_q])))return
  if(y%mean_wet_fraction<0.or.y%mean_wet_fraction>=1)return
  if(y%dry_potential_vapor_mm<=0.or.y%condensate_air_mm>=0)return
  if(y%dry_condensate_liquid_mm/=0.or.y%dry_condensate_ice_mm/=0)return
  if(.not.allocated(r%operational_wet_context).or..not.allocated(r%operational_ground_context).or. &
   .not.allocated(r%air_phase_parameters))return
  if(.not.y%operational_wet%available.or..not.y%operational_ground%available)return
  if(.not.y%operational_wet%canopy%phase%produced.or..not.y%operational_ground%phase%produced)return
  if(.not.y%operational_wet%canopy%phase%ledger%admissible.or. &
   .not.y%operational_ground%phase%ledger%admissible)return
  if(y%operational_wet%canopy%phase%candidate%water%ice/=0.or. &
   y%operational_ground%phase%candidate%water%ice/=0.or. &
   y%operational_wet%canopy%phase%candidate%snow_ice/=0.or. &
   y%operational_ground%phase%candidate%snow_ice/=0)return
  wm=operational_wet_mode(r%operational_wet_context);gm=operational_ground_mode(r%operational_ground_context)
  if(wm<1.or.wm>2.or.gm<1.or.gm>2)return
  if(y%operational_wet%coordinate_mode/=wm.or.y%operational_ground%coordinate_mode/=gm)return
  call decode_operational_wet_coordinate(r%operational_wet_context,y%solver_last_x(1),t,chi,hc,status)
  if(status/=0)return
  if(chi/=0.or.t/=y%solver_last_temperature(1).or.t/=y%operational_wet%target_c.or. &
   chi/=y%operational_wet%target_ice_fraction)return
  call decode_operational_ground_coordinate(r%operational_ground_context,y%solver_last_x(3),t,chi,hc,status)
  if(status/=0)return
  if(chi/=0.or.t/=y%solver_last_temperature(3).or.t/=y%operational_ground%target_c.or. &
   chi/=y%operational_ground%target_ice_fraction)return
  call decode_b2_condensate_coordinate(r%air_phase_parameters,y%solver_last_x(2),t,chi,hc,status)
  if(status/=0)return
  if(chi/=0.or.t/=y%solver_last_temperature(2))return
  call decode_b2_condensate_coordinate(r%air_phase_parameters,y%solver_last_x(4),tn,chi,hc,status)
  if(status/=0)return
  if(chi/=0.or.tn/=y%solver_last_temperature(4))return
  qs=1000*node_qsat(r,tn)
  if(.not.ieee_is_finite(qs))return
  if(qs<=0.or.qs>=50)return
  if(y%node_q/=qs/1000)return
  ! x1/x3 remain the CURRENT encoded wet/ground point in the SAME charts.
  ! Dry1 and CLEAR coordinate2/4 are physical temperatures; SAT's raw x5
  ! was fixed and is not the native projected humidity, so encode it afresh.
  seed=y%solver_last_x;seed(2)=y%solver_last_temperature(2);seed(4)=tn;seed(5)=qs
  request=r
  request%operational_warm_double_sign_retry=.false.
  request%operational_current_wet_mixed_retry=.false.;request%operational_current_mixed_retry=.false.
  request%operational_material_coordinate_hint=.true.
  request%operational_constitutive_probes=.false.
  call trial_b2_shared_surface(request,candidate,initial_guess=seed, &
   dry_condensation_branch=1,air_condensation_branch=1, &
   reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
   opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.,diagnostics_unit=unit)
  write(6,*)'OPERATIONAL_PROPOSAL_WARM_DOUBLE_SIGN_RETRY',candidate%produced,candidate%status, &
   candidate%solver_reason,candidate%temperature,candidate%dry_potential_vapor_mm,candidate%condensate_air_mm
  if(candidate%produced)y=candidate
  ! Failure leaves the original refused FULL point unchanged. Only a fresh
  ! ordinary child that passed every native residual/sign/admission gate wins.
 end subroutine
'''
