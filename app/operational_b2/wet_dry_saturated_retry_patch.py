"""One current-coordinate dry2/CLEAR supersaturation -> dry2/SAT child.

Frozen copies only, after wet_mixed_current_seed_patch (f884) and the existing
one-sided-FD generator. No physical input, phase law, or acceptance gate changes.
"""
from pathlib import Path


HELPER = ''' subroutine retry_current_wet_dry_sat_graph(r,y,unit)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(inout)::y
  integer,optional,intent(in)::unit
  type(b2_surface_request_t)::request
  type(b2_surface_result_t)::candidate
  real(real64)::seed(5),t,chi,hc,hv,tn
  integer::status
  ! Only the converged FULL dry2/CLEAR supersaturation refusal. The existing
  ! native convergence/sign/phase operators remain the sole authority.
  if(y%produced.or.y%status/=B2_ENERGY_DOMAIN.or.y%solver_reason/=8.or.y%solver_iterations<=0)return
  if(y%dry_condensation_branch/=2.or.y%air_condensation_branch/=1)return
  if(.not.r%air_condensate_export.or.r%dew_model/=1)return
  if(.not.allocated(r%air_phase_parameters).or..not.allocated(r%operational_wet_context))return
  if(operational_wet_mode(r%operational_wet_context)/=2)return
  if(.not.all(ieee_is_finite(y%solver_last_x)).or..not.all(ieee_is_finite(y%solver_last_temperature)).or. &
   .not.all(ieee_is_finite(y%solver_last_residual)))return
  ! Literal bound of the original norm<1d-5 block which issues reason8.
  if(maxval(abs(y%solver_last_residual))>=1d-5)return
  if(.not.y%operational_wet%available.or..not.y%operational_wet%canopy%phase%produced)return
  if(.not.y%operational_wet%canopy%phase%ledger%admissible)return
  call decode_operational_wet_coordinate(r%operational_wet_context,y%solver_last_x(1),t,chi,hc,status)
  if(status/=0)return
  if(t/=y%solver_last_temperature(1))return
  call decode_b2_condensate_coordinate(r%air_phase_parameters,y%solver_last_x(2),t,chi,hc,status)
  if(status/=0)return
  if(t/=y%solver_last_temperature(2))return
  t=y%solver_last_x(3)
  if(allocated(r%operational_ground_context))then
   if(.not.y%operational_ground%available.or..not.y%operational_ground%phase%produced)return
   if(.not.y%operational_ground%phase%ledger%admissible)return
   call decode_operational_ground_coordinate(r%operational_ground_context,y%solver_last_x(3),t,chi,hc,status)
   if(status/=0)return
  elseif(r%ground_phase_active)then
   return
  endif
  if(t/=y%solver_last_temperature(3))return
  tn=y%solver_last_temperature(4)
  if(tn/=y%solver_last_x(4))return ! CLEAR physical temperature, not SAT enthalpy.
  if(y%solver_last_x(5)<=0.or.y%solver_last_x(5)>=50)return
  if(.not.ieee_is_finite(y%node_q))return
  if(y%node_q/=y%solver_last_x(5)/1000)return
  hv=node_qsat(r,tn)
  if(.not.ieee_is_finite(hv))return
  if(y%node_q<=hv+1d-8)return ! Literal original CLEAR reason8 predicate.
  call observe_b2_condensate_enthalpy(r%air_phase_parameters,tn,merge(1d0,0d0,tn<0),hc,hv,status)
  if(status/=0)return
  seed=y%solver_last_x
  seed(4)=hc/B2_LIQUID_CP
  seed(5)=1000*node_qsat(r,tn) ! Native SAT evaluate owns q and derives C_air.
  if(.not.all(ieee_is_finite(seed)).or.seed(5)<=0.or.seed(5)>=50)return
  request=r
  request%operational_current_wet_mixed_retry=.false.
  request%operational_current_mixed_retry=.false.
  request%operational_material_coordinate_hint=.true.
  request%operational_constitutive_probes=.false.
  call trial_b2_shared_surface(request,candidate,initial_guess=seed, &
   dry_condensation_branch=2,air_condensation_branch=2, &
   reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
   opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.,diagnostics_unit=unit)
  write(6,*)'OPERATIONAL_CURRENT_WET_DRY2_SAT_RETRY',candidate%produced,candidate%status,candidate%solver_reason, &
   candidate%temperature,candidate%condensate_air_mm
  if(candidate%produced)y=candidate
  ! Failure leaves the original refused object and every immutable input intact.
 end subroutine
'''


def patch_shared(path):
    path = Path(path)
    if path.is_symlink() or path.stat().st_nlink != 1:
        raise ValueError('target must be an independent owned frozen copy')
    for parent in [path.parent, *path.parents]:
        if parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)():
            raise ValueError('linked ancestor refused')
        if (parent / '.git').exists():
            raise ValueError('repository target refused')
    text = path.read_text()
    if 'subroutine retry_current_wet_dry_sat_graph(' in text:
        raise ValueError('saturated retry already installed')
    start = text.index(' subroutine retry_current_wet_dry_graph(')
    end = text.index(' end subroutine', start) + len(' end subroutine')
    body = text[start:end]
    anchor = '  if(candidate%produced)y=candidate\n'
    if body.count(anchor) != 1:
        raise ValueError('dry2 publication anchor changed')
    body = body.replace(anchor, '  if(.not.candidate%produced)call retry_current_wet_dry_sat_graph(request,candidate,unit)\n' + anchor)
    path.write_text(text[:start] + body + '\n' + HELPER + text[end:])
