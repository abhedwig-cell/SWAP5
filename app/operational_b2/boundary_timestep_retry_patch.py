"""Bounded SAME-S0 retries before any native water/heat/material commit.

Only the initial local atmospheric refusal is retried. Actual-water failures,
physical acceptance gates and the original native minimum dt remain intact.
Apply to an owned native_dispatch copy, not the live source.
"""
from pathlib import Path
import argparse


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(('boundary timestep anchor', old[:110], text.count(old)))
    return text.replace(old, new, 1)


def patch_dispatch(path):
    path = Path(path)
    if path.is_symlink() or path.is_junction() or path.stat().st_nlink != 1:
        raise ValueError('ordinary owned source copy required')
    if any((p / '.git').exists() for p in path.resolve().parents):
        raise ValueError('Git native source must not be patched')
    text = path.read_text()
    start = text.index('subroutine operational_b2_apply_trial()\n')
    end = text.index('\nend subroutine\n', start)
    block = text[start:end]
    block = once(block, 'subroutine operational_b2_apply_trial()\n',
                 'recursive subroutine operational_b2_apply_trial()\n')
    block = once(block, ' use variables,only:dt,t1900,tstart,h,theta,pond,spev,saev,cofred\n',
                 ' use variables,only:dt,dtmin,fldecdt,t1900,tstart,h,theta,pond,spev,saev,cofred\n')
    block = once(block, ' integer::u,ios,i,index,thermal_status\n', ''' integer::u,ios,i,index,thermal_status
 integer,save::boundary_dt_retries=0
 real(real64),save::boundary_dt_retry_clock=-huge(1d0)
 real(real64)::boundary_failed_dt
''')
    block = once(block, ' if(.not.operational_b2_enabled())return\n', ''' if(.not.operational_b2_enabled())return
 clock=(t1900-tstart)*86400d0
 if(clock/=boundary_dt_retry_clock)then
  boundary_dt_retry_clock=clock;boundary_dt_retries=0
 endif
''')
    refusal = '  error stop \'operationalB2 native local boundary unavailable\'\n'
    block = once(block, refusal, '''  ! No water/heat/material commit has occurred. The existing native
  ! TimeControl(5) reduces dt at this SAME clock; tentative daily S0 is rebuilt.
  if(boundary_dt_retries<16.and.dt>dtmin)then
   boundary_failed_dt=dt;boundary_dt_retries=boundary_dt_retries+1
   operational_pending=.false.;operational_trial_ready=.false.
   fldecdt=.true.
   call TimeControl(5)
   if(dt>=boundary_failed_dt)error stop 'operationalB2 native dt retry made no progress'
   write(6,*)'OPERATIONAL_UNCOMMITTED_BOUNDARY_DT_RETRY',clock,boundary_dt_retries,boundary_failed_dt,dt
   call operational_b2_apply_trial()
   return
  endif
'''+refusal)
    mode = '  write(u,\'(a)\')\'"water_corrector_hint":"CURRENT_INTERVAL_PRODUCED_COORDINATES",\'\n'
    block = once(block, mode, mode+
                 '  write(u,\'(a)\')\'"boundary_dt_policy":"BOUNDED_NATIVE_TIMECONTROL5_SAME_S0",\'\n')
    path.write_text(text[:start] + block + text[end:], newline='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('owned_dispatch_copy', type=Path)
    patch_dispatch(parser.parse_args().owned_dispatch_copy)
