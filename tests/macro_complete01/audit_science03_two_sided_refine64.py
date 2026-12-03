"""Preserve a genuine pre-event work refusal without claiming a completed refinement."""
import json
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory

RAW=PREVIOUS.parent/'two-sided-refine64'

def run():
    profiles={}
    for opt in ('O0','O2'):
        r=json.loads((RAW/(opt+'-refusal.json')).read_text());write,read=r['runs']
        for rn in (write,read):
            assert rn['returncode']!=0 and rn['seconds']<20
            tail=rn['stdout'].split(' REFINE_ADMISSION ')[-1]
            assert '20001' in tail and 'work-limit' in tail and '2 F F F' in tail
        folder=Path(r['folder'])/'64-policy2';files={}
        for p in (folder/'write').glob('*.bin'):
            if p.name.startswith('step001'):continue
            assert p.read_bytes()==(folder/'read'/p.name).read_bytes();files[p.name]=sha(p)
        assert files['refusal-owner.bin']==files['step012-before.bin']==files['step012-after.bin']==files['step011.bin']
        assert not (folder/'write/final.bin').exists() and not (folder/'read/final.bin').exists()
        profiles[opt]=dict(native_files=files,accepted_steps=11,refused_step=12,
            begin='1.0000052452087402',end='1.0000057220458984',work=20001,
            work_stage='work-limit',last_source_queries=14,inventory=inventory([write]),
            cold_scope='First-step own checkpoint read in a new process; steps2..11 and refused12exact. Failed candidate absent and accepted owner unchanged.')
    assert profiles['O0']==profiles['O2']
    result=dict(status='REFINE64_PRE_EVENT_STEP12_WORK_LIMIT_REFUSAL_AND_OWN_COLD_EXACT',profiles=profiles,
        scientific_result='No64step endpoint or convergence claim. Refusal occurs before contact closure, with46accepted history frames at step11. This is growing chronological source cost under the unchanged20000work limit, not a demonstrated failed saturation cut solver. No physical law, limit, tolerance, temporal policy or original field input changed.',
        next='Inspect the single refused step12 source/iteration accounting and original frozen-history reconstruction. Determine a bounded conservative reuse contract before changing numerical code; no parameter or solver campaign.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':run()
