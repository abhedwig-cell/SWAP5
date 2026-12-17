"""Bounded cold dry/AIR search composition on CURRENT native phase charts.

Apply after the existing dry/AIR hooks and cold_air_branch_retry_patch, before
private Shared probes. material_coordinate_hint_patch is required. The warm
block is literal. Only decoded coordinates seed a copied CURRENT request;
no refused physical receipt is returned. Original full gates remain mandatory.
"""
from pathlib import Path


def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(('cold dry/AIR anchor', old[:110], s.count(old)))
    return s.replace(old, new, 1)


def patch_shared(path):
    path = Path(path)
    if path.is_symlink() or path.is_junction() or path.stat().st_nlink != 1:
        raise ValueError('ordinary owned source copy required')
    if any((p/'.git').exists() for p in path.resolve().parents):
        raise ValueError('Git native source must not be patched')
    s = path.read_text()
    if 'OPERATIONAL_COLD_CLEAR_NUMERICAL_SEED' not in s:
        raise ValueError('cold AIR hook must precede cold dry composition')
    if 'operational_material_coordinate_hint=.false.' not in s:
        raise ValueError('current material-coordinate hint API required')
    s = once(s, '  type(b2_surface_request_t)::opposite_request\n',
             '  type(b2_surface_request_t)::opposite_request,cold_opposite_request\n'
             '  real(real64)::cold_dry_h,cold_dry_hv\n  integer::cold_dry_status\n')
    old = '''         if(candidate%produced)then
          y=candidate;y%solver_attempt=10
          return
         endif
        endif
       endif
      endif
      return
'''
    # Replace only the outer return, not the existing successful warm return.
    new = old[:-len('      return\n')] + COLD + '      return\n'
    s = once(s, old, new)
    path.write_text(s, newline='\n')


COLD = '''      ! Independent cold search: leave the original warm route literal.
      if(allocated(r%operational_wet_context).and.allocated(r%operational_ground_context).and. &
       allocated(r%air_phase_parameters))then
       if(enable_opposite_retry.and.dry_branch==2.and.(air_branch==1.or.air_branch==2).and. &
        .not.all(base%temperature>0).and. &
        (base%dry_potential_vapor_mm>0.or.base%mean_wet_fraction==1).and. &
        base%dry_condensate_liquid_mm==0.and.base%dry_condensate_ice_mm==0.and. &
        base%operational_wet%available.and.base%operational_ground%available)then
        if(operational_wet_mode(r%operational_wet_context)>=1.and. &
         operational_ground_mode(r%operational_ground_context)>=1)then
         cold_opposite_request=r
         cold_opposite_request%operational_material_coordinate_hint=.true.
         call select_operational_wet_mode(cold_opposite_request%operational_wet_context,2)
         call select_operational_ground_mode(cold_opposite_request%operational_ground_context,2)
         branch_seed=x
         ! Dry1 is physical T; SAT-air coordinate4 remains its CURRENT raw h.
         branch_seed(2)=base%temperature(2);branch_seed(5)=1000*base%node_q
         call observe_b2_condensate_enthalpy(r%air_phase_parameters,base%temperature(1), &
          base%operational_wet%target_ice_fraction,cold_dry_h,cold_dry_hv,cold_dry_status)
         if(cold_dry_status==0)then
          branch_seed(1)=cold_dry_h/B2_LIQUID_CP
          call observe_b2_condensate_enthalpy(r%air_phase_parameters,base%temperature(3), &
           base%operational_ground%target_ice_fraction,cold_dry_h,cold_dry_hv,cold_dry_status)
         endif
         if(cold_dry_status==0)then
          branch_seed(3)=cold_dry_h/B2_LIQUID_CP
          call trial_b2_shared_surface(cold_opposite_request,candidate,initial_guess=branch_seed, &
           dry_condensation_branch=1,air_condensation_branch=air_branch, &
           reduced_search_enabled=.false.,clear_regime_retry=(air_branch==2),dry_complementarity_retry=.false., &
           opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.,diagnostics_unit=diagnostics_unit)
          write(6,*)'OPERATIONAL_COLD_OPPOSITE_DRY_RESEED',candidate%produced,candidate%status, &
           candidate%solver_reason,candidate%temperature,candidate%dry_potential_vapor_mm
          if(candidate%produced)then
           y=candidate;y%solver_attempt=12
           return
          endif
         endif
        endif
       endif
      endif
'''
