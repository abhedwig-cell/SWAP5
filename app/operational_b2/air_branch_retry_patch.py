"""Seed current CLEAR graph from a converged, refused warm SAT graph.

Owned source copies only. Apply after operational wet/ground/dry hooks, before
the numerical-probe solver generator. No condensate is clipped or admitted.
"""
from pathlib import Path
import argparse

ANCHOR = '''      y=base;y%status=B2_ENERGY_SOLVE;y%solver_reason=9;y%solver_iterations=it
      y%solver_last_x=x;y%solver_last_residual=base%residual;y%solver_last_temperature=base%temperature
      return
'''
REPLACEMENT = '''      y=base;y%status=B2_ENERGY_SOLVE;y%solver_reason=9;y%solver_iterations=it
      y%solver_last_x=x;y%solver_last_residual=base%residual;y%solver_last_temperature=base%temperature
      ! Converged SAT with C<=0 is still REFUSED. Its decoded warm point can
      ! seed the SAME current CLEAR equations; no air-water source is clipped.
      if(allocated(r%operational_ground_context))then
       clear_seed_ready=operational_ground_mode(r%operational_ground_context)>=1
       if(allocated(r%operational_wet_context))then
        clear_seed_ready=clear_seed_ready.and.operational_wet_mode(r%operational_wet_context)>=1
       elseif(r%lai/=0)then
        clear_seed_ready=.false.
       endif
       write(6,*)'OPERATIONAL_AIR_SIGN_REFUSAL_POINT',dry_branch,base%condensate_air_mm, &
        base%mean_wet_fraction,base%temperature,clear_seed_ready
       if(enable_clear_retry.and.clear_seed_ready.and.all(base%temperature>0))then
        clear_request=r
        call select_operational_ground_mode(clear_request%operational_ground_context,1)
        if(allocated(clear_request%operational_wet_context)) &
         call select_operational_wet_mode(clear_request%operational_wet_context,1)
        branch_seed=x;branch_seed(1:4)=base%temperature
        ! SAT evaluation overwrites its LOCAL humidity, not the solver's raw
        ! fixed x5. Reconstruct the actual current SAT point with its owner.
        branch_seed(5)=1000*node_qsat(r,base%temperature(4))
        ! For warm dry2 the condensate coordinate is liquid Cp*T/Cp; preserve
        ! the selected dry graph. CLEAR node coordinate4 is physical T.
        call trial_b2_shared_surface(clear_request,candidate,initial_guess=branch_seed, &
         dry_condensation_branch=dry_branch,air_condensation_branch=1, &
         reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
         opposite_dry_branch_retry=.true.,saturated_regime_retry=.false.,diagnostics_unit=diagnostics_unit)
        write(6,*)'OPERATIONAL_WARM_CLEAR_AIR_RESEED',candidate%produced,candidate%status, &
         candidate%solver_reason,candidate%temperature,candidate%condensate_air_mm
        if(candidate%produced)then
         y=candidate;y%solver_attempt=11
         return
        endif
       endif
      endif
      return
'''


def patch_shared(path):
    path = Path(path)
    text = path.read_text()
    if 'use mod_operational_b2_ground_callback' not in text:
        raise ValueError('Operational callback generators must be installed first')
    if text.count(ANCHOR) != 1:
        raise ValueError(('warm CLEAR retry anchor', text.count(ANCHOR)))
    decl = '  integer::regime_reason\n'
    if text.count(decl) != 1:
        raise ValueError(('warm CLEAR declaration anchor', text.count(decl)))
    text = text.replace(decl, decl + '  type(b2_surface_request_t)::clear_request\n  logical::clear_seed_ready\n', 1)
    path.write_text(text.replace(ANCHOR, REPLACEMENT, 1), newline='\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('shared', type=Path)
    patch_shared(p.parse_args().shared)
