"""One CURRENT-coordinate mixed-chart retry for a finite-canopy/CLEAR phase gap.

Frozen copies only, after material/probe/phase/endpoint hooks, before geometry
memo. Default OFF. No failed receipt is admitted or used as a physical base.
"""
from pathlib import Path


def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(('current mixed chart anchor', old[:110], s.count(old)))
    return s.replace(old, new, 1)


def owned(path):
    p = Path(path)
    if p.is_symlink() or p.is_junction() or p.stat().st_nlink != 1:
        raise ValueError('ordinary owned source copy required')
    if any((a / '.git').exists() for a in p.resolve().parents):
        raise ValueError('Git native source must not be patched')
    return p


def patch_shared(path):
    p = owned(path)
    s = p.read_text()
    if 'operational_material_coordinate_hint=.false.' not in s:
        raise ValueError('explicit current material-coordinate API required')
    s = once(s, ' type,public::b2_surface_request_t\n',
             ' type,public::b2_surface_request_t\n'
             '  logical::operational_current_wet_mixed_retry=.false.\n')
    anchor = '    y=b2_surface_result_t();y%status=B2_ENERGY_SOLVE;call failed(4);return\n'
    s = once(s, anchor, '''    if(.not.point_only.and.r%operational_current_wet_mixed_retry)then
     call retry_current_wet_mixed_chart(r,x,xp,dry_branch,air_branch,retry,diagnostics_unit)
     if(retry%produced)then
      y=retry;y%solver_attempt=15;return
     endif
    endif
    y=b2_surface_result_t();y%status=B2_ENERGY_SOLVE;call failed(4);return
''')
    helper = HELPER.replace('  ! OPTIONAL_CLEAR_JACOBIAN\n',
                           '  request%operational_jacobian_available=.false.\n'
                           if 'operational_previous_jacobian=.false.' in s else '')
    if 'operational_current_mixed_retry=.false.' in s:
        helper=helper.replace('  ! CROSS_CHART_GUARD\n','  request%operational_current_mixed_retry=.false.\n')
        s=s.replace('  ! OPTIONAL_DISABLE_WET_RETRY\n','  request%operational_current_wet_mixed_retry=.false.\n')
    else:
        helper=helper.replace('  ! CROSS_CHART_GUARD\n','')
    end = s.index('\nend module\n', s.index('module mod_b2_shared_surface_energy\n'))
    s = s[:end] + '\n' + helper + s[end:]
    p.write_text(s, newline='\n')


def patch_boundary(path):
    p = owned(path)
    s = p.read_text()
    s = once(s, '  current=r\n', '  current=r\n  current%operational_current_wet_mixed_retry=.true.\n')
    p.write_text(s, newline='\n')


HELPER = ''' subroutine retry_current_wet_mixed_chart(r,coordinate,crossing,dry_branch,air_branch,y,unit)
  type(b2_surface_request_t),intent(in)::r
  real(real64),intent(in)::coordinate(5),crossing(5)
  integer,intent(in)::dry_branch,air_branch
  type(b2_surface_result_t),intent(out)::y
  integer,optional,intent(in)::unit
  type(b2_surface_request_t)::request
  type(b2_surface_result_t)::point,other
  real(real64)::seed(5),hc,hv
  integer::status
  y=b2_surface_result_t()
  if(.not.r%operational_current_wet_mixed_retry)return
  ! Finite-canopy CLEAR graph only; no ground/dry/air chart conversion.
  if(r%lai<=0.or.r%cover<=0.or.air_branch/=1)return
  if(dry_branch/=1.and.dry_branch/=2)return
  if(.not.allocated(r%operational_wet_context).or..not.allocated(r%air_phase_parameters))return
  if(.not.operational_wet_has_material(r%operational_wet_context))return
  if(operational_wet_mode(r%operational_wet_context)/=1)return
  if(.not.all(ieee_is_finite(coordinate)).or..not.all(ieee_is_finite(crossing)))return
  if(.not.((coordinate(1)>=0.and.crossing(1)<0).or.(coordinate(1)<0.and.crossing(1)>=0)))return
  request=r
  request%operational_current_wet_mixed_retry=.false. ! Inherited by every child/retry.
  ! CROSS_CHART_GUARD
  request%operational_constitutive_probes=.false.
  request%operational_material_coordinate_hint=.true.
  ! FULL native observations on SAME immutable S0/forcing. Never admission.
  call trial_b2_shared_surface(request,point,initial_guess=coordinate, &
   dry_condensation_branch=dry_branch,air_condensation_branch=air_branch, &
   reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
   opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.,operational_point_certificate=.true.)
  call trial_b2_shared_surface(request,other,initial_guess=crossing, &
   dry_condensation_branch=dry_branch,air_condensation_branch=air_branch, &
   reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
   opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.,operational_point_certificate=.true.)
  if(.not.point%operational_wet%available.or..not.other%operational_wet%available)return
  if(.not.point%operational_wet%canopy%phase%produced.or..not.other%operational_wet%canopy%phase%produced)return
  if(.not.point%operational_wet%canopy%phase%ledger%admissible.or..not.other%operational_wet%canopy%phase%ledger%admissible)return
  if(.not.allocated(point%operational_wet%canopy%phase%caloric%m1).or. &
   .not.allocated(other%operational_wet%canopy%phase%caloric%m1))return
  if(sum(point%operational_wet%canopy%phase%caloric%m1)<=0.or.sum(other%operational_wet%canopy%phase%caloric%m1)<=0)return
  if(.not.((point%residual(1)<0.and.other%residual(1)>0).or. &
   (point%residual(1)>0.and.other%residual(1)<0)))return
  request=r;request%operational_current_wet_mixed_retry=.false.
  ! CROSS_CHART_GUARD
  request%operational_material_coordinate_hint=.true.
  ! OPTIONAL_CLEAR_JACOBIAN
  call select_operational_wet_mode(request%operational_wet_context,2)
  call observe_b2_condensate_enthalpy(r%air_phase_parameters,0d0,.5d0,hc,hv,status)
  if(status/=0)return
  seed=coordinate;seed(1)=hc/B2_LIQUID_CP
  ! ONLY numerical coordinate1 changes. CURRENT ground/air/node/dry coordinates,
  ! all physical providers/stocks/ports and strict native sign gates remain.
  call trial_b2_shared_surface(request,y,initial_guess=seed, &
   dry_condensation_branch=dry_branch,air_condensation_branch=air_branch, &
   reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
   opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.,diagnostics_unit=unit)
  write(6,*)'OPERATIONAL_CURRENT_MIXED_WET_RETRY',y%produced,y%status,y%solver_reason, &
   y%temperature,y%node_q
 end subroutine
'''
