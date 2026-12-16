"""Bounded opposite-dry numerical seed on the owned operational Shared copy.

Apply after phase_callback_patch and ground_callback_patch. Only a converged,
warm, wrong-sign condensation branch with pure-temperature wet/ground contexts
is eligible. Its raw coordinates seed the SAME complete current operator on
the evaporating branch. No candidate from the refused graph is admitted.
"""
from pathlib import Path
import argparse


ANCHOR = '''      y=base;y%status=B2_ENERGY_SOLVE;y%solver_reason=7;y%solver_last_x=x
      y%solver_last_residual=base%residual;y%solver_last_temperature=base%temperature;y%solver_iterations=it
      return
'''

REPLACEMENT = '''      y=base;y%status=B2_ENERGY_SOLVE;y%solver_reason=7;y%solver_last_x=x
      y%solver_last_residual=base%residual;y%solver_last_temperature=base%temperature;y%solver_iterations=it
      ! A converged but positive-gradient dry2 graph is NOT physical admission.
      ! Its CURRENT coordinates can still seed the opposite complete graph.
      ! Keep this first recovery strictly warm and pure-T for both material
      ! contexts: automatic mixed-mode seeding would otherwise replace raw eta.
      if(allocated(r%operational_wet_context).and.allocated(r%operational_ground_context))then
       if(enable_opposite_retry.and.dry_branch==2.and.(air_branch==1.or.air_branch==2).and. &
        all(base%temperature>0).and.base%dry_potential_vapor_mm>0.and.base%mean_wet_fraction<1.and. &
        base%dry_condensate_liquid_mm==0.and.base%dry_condensate_ice_mm==0)then
        if(operational_wet_mode(r%operational_wet_context)==1.and. &
         operational_ground_mode(r%operational_ground_context)==1)then
         branch_seed=x;branch_seed(2)=base%temperature(2)
         call trial_b2_shared_surface(r,candidate,initial_guess=branch_seed, &
          dry_condensation_branch=1,air_condensation_branch=air_branch, &
          reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
          opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.,diagnostics_unit=diagnostics_unit)
         write(6,*)'OPERATIONAL_WARM_OPPOSITE_DRY_RESEED',candidate%produced,candidate%status, &
          candidate%solver_reason,candidate%temperature,candidate%dry_potential_vapor_mm
         if(candidate%produced)then
          y=candidate;y%solver_attempt=10
          return
         endif
        endif
       endif
      endif
      return
'''


def patch_shared(path):
    path = Path(path)
    text = path.read_text()
    if text.count(ANCHOR) != 1:
        raise ValueError(('warm opposite-dry patch anchor', text.count(ANCHOR)))
    if 'use mod_operational_b2_ground_callback' not in text:
        raise ValueError('Operational wet/ground callback copies must be installed first')
    path.write_text(text.replace(ANCHOR, REPLACEMENT, 1), newline='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('shared', type=Path)
    patch_shared(parser.parse_args().shared)
