"""Limit numerical Newton trials at native condensed-phase chart knees.

Owned, already-probed/chord-patched Shared copies only. No material state,
physical equation, raw merit test, iteration cap or admission limit changes.
"""
from pathlib import Path
import argparse


def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(('phase event anchor', old[:110], s.count(old)))
    return s.replace(old, new, 1)


def patch_shared(path):
    path = Path(path)
    if path.is_symlink() or path.is_junction() or path.stat().st_nlink != 1:
        raise ValueError('ordinary owned source copy required')
    if any((p / '.git').exists() for p in path.resolve().parents):
        raise ValueError('Git native source must not be patched')
    s = path.read_text()
    if 'operational_chord_linear' not in s:
        raise ValueError('bounded chord generator must precede phase events')
    s = once(s, '  integer::regime_reason\n', '''  integer::regime_reason
  logical::phase_event_ready,phase_event_active(5)
  integer::phase_event_j,phase_event_k,phase_event_coordinate,phase_event_status
  real(real64)::phase_event_edges(2),phase_event_h,phase_event_hv,phase_event_scale,phase_event_value
''')
    s = once(s, '  chord_enabled=.false.;chord_jready=.false.;chord_have_base=.false.\n',
        '  chord_enabled=.false.;chord_jready=.false.;chord_have_base=.false.\n'+
        '  phase_event_ready=.false.;phase_event_edges=0\n')
    old = '   scale=1;chord_line_ok=.false.\n   do back=1,20\n'
    s = once(s, old, '''   scale=1;chord_line_ok=.false.;phase_event_coordinate=0;phase_event_value=0
   if(r%operational_constitutive_probes.and.r%operational_chord_newton.and..not.use_reference.and. &
    allocated(r%operational_ground_context).and.allocated(r%air_phase_parameters))then
    if(.not.phase_event_ready)then
     call observe_b2_condensate_enthalpy(r%air_phase_parameters,0d0,1d0, &
      phase_event_h,phase_event_hv,phase_event_status)
     if(phase_event_status==0)then
      phase_event_edges=[phase_event_h/B2_LIQUID_CP,0d0];phase_event_ready=.true.
     endif
    endif
    phase_event_active=.false.
    phase_event_active(3)=operational_ground_mode(r%operational_ground_context)==2
    if(allocated(r%operational_wet_context)) &
     phase_event_active(1)=operational_wet_mode(r%operational_wet_context)==2
    phase_event_active(2)=r%dew_model==1.and.r%lai>0.and.dry_branch==2
    phase_event_active(4)=air_branch==2
    if(phase_event_ready)then
     do phase_event_j=1,4
      if(.not.phase_event_active(phase_event_j).or.delta(phase_event_j)==0)cycle
      do phase_event_k=1,2
       phase_event_scale=(phase_event_edges(phase_event_k)-x(phase_event_j))/delta(phase_event_j)
       if(phase_event_scale>0.and.phase_event_scale<=scale)then
        scale=phase_event_scale;phase_event_coordinate=phase_event_j
        ! One machine spacing in this normalized coordinate chooses the new
        ! numerical chart. The CURRENT native operator computes every stock.
        phase_event_value=phase_event_edges(phase_event_k)+sign( &
         spacing(max(1d0,abs(phase_event_edges(phase_event_k)))),delta(phase_event_j))
       endif
      enddo
     enddo
    endif
   endif
   if(chord_try.and.scale<1)then
    ! A phase-event trial uses fresh current derivatives, not a lagged matrix.
    chord_try=.false.;chord_jready=.false.;cycle operational_chord_linear
   endif
   if(present(diagnostics_unit).and.phase_event_coordinate>0) &
    write(diagnostics_unit,*)'OPERATIONAL_PHASE_EVENT_NUMERICAL_STEP',phase_event_coordinate,scale,phase_event_value
   do back=1,20
''')
    s = once(s, '    xp=x+scale*delta\n    call project_fixed(xp)\n',
        '    xp=x+scale*delta\n'+
        '    if(back==1.and.phase_event_coordinate>0)xp(phase_event_coordinate)=phase_event_value\n'+
        '    call project_fixed(xp)\n')
    path.write_text(s, newline='\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('owned_shared_copy', type=Path)
    patch_shared(p.parse_args().owned_shared_copy)
