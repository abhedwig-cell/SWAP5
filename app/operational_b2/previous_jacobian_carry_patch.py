"""Preserve a valid numerical J on a zero-work CURRENT-base warm start.

Apply after immutable previous_jacobian_patch; no admission/physical cache.
"""
from pathlib import Path
import argparse

def patch_shared(path):
 p=Path(path)
 if p.is_symlink() or p.is_junction() or p.stat().st_nlink!=1:raise ValueError('ordinary owned source copy required')
 if any((a/'.git').exists() for a in p.resolve().parents):raise ValueError('Git native source must not be patched')
 s=p.read_text()
 anchor='''   if(chord_enabled.and.r%operational_previous_jacobian.and.norm<1d-5) &
    call operational_chord_key(r,base,base_probe,fixed,dry_branch,air_branch,topology,previous_finalkey,previous_finalvalid)
'''
 if s.count(anchor)!=1 or 'OPERATIONAL_PREVIOUS_J_ZERO_WORK_CARRY' in s:raise ValueError('unknown/repeated carry anchor')
 s=s.replace(anchor,anchor+'''   ! A zero-work solve never enters BEFORE_FD. CURRENT key/physical residual
   ! were evaluated above; only carry numerical metadata, never a result.
   if(previous_pending.and.norm<1d-5)then
    previous_pending=.false.
    if(previous_finalvalid.and.all(previous_finalkey==r%operational_jacobian_key).and. &
     all(ieee_is_finite(r%operational_jacobian)))then
     ! OPERATIONAL_PREVIOUS_J_ZERO_WORK_CARRY
     previous_jraw=r%operational_jacobian;previous_jkey=previous_finalkey;previous_jvalid=.true.
    endif
   endif
''',1)
 p.write_text(s,newline='\n')

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('owned_shared_copy',type=Path);patch_shared(p.parse_args().owned_shared_copy)
