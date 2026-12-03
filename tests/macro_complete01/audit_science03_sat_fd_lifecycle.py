"""Actual constitutive increment sensitivity and public reconfiguration lifecycle."""
import json
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'sat-fd-lifecycle'

def run():
    profiles={}
    for opt in ('O0','O2'):
        r=json.loads((RAW/(opt+'-result.json')).read_text());assert Path(r['folder']).name==opt+'-003'
        assert r['public_module_bytes_exact']
        controls={}
        for mode,trial in r['runs'].items():
            assert trial['returncode']==0 and trial['seconds']<20
            assert 'work-limit' in trial['stdout'] and 'SAT_FD_REUSE ' not in trial['stderr']
            out=Path(r['folder'])/mode
            assert (out/'step012-before.bin').read_bytes()==(out/'step012-after.bin').read_bytes()==(out/'refusal-owner.bin').read_bytes()
            if mode=='negative-increment':
                rows=[l.split() for l in trial['stderr'].splitlines() if l.lstrip().startswith('SAT_FD_STORAGE_INCREMENT_REJECT')]
                assert len(rows)==4 and all(v[1:3]!=v[3:5] and v[1]==v[3] and v[2]!=v[4] for v in rows)
            else:
                rows=[l.split() for l in trial['stderr'].splitlines() if l.lstrip().startswith('SAT_FD_ACTUAL_RECONFIGURE')]
                assert len(rows)==1 and rows[0][1:8]==['T','T','F','F','F','T','T'] and int(rows[0][8])==1745
            controls[mode]=dict(rows=rows,refusal_sha256=sha(out/'refusal-owner.bin'))
        profiles[opt]=controls
    assert profiles['O0']==profiles['O2']
    result=dict(status='PRIVATE_SAT_FD_CONSTITUTIVE_INCREMENT_AND_ACTUAL_RECONFIGURATION_LIFECYCLE_GUARDS_PASS',profiles=profiles,
        increment='Test-only constitutive wrapper delegates original complete theta/K tuple unchanged and base storage increment unchanged, but supplies a different perturbed SAT storage increment. All4columns refuse reuse at actual computed increment comparison; original provider/request/candidate intact, charged full-source fallback and genuine work refusal retained.',
        lifecycle='Existing public configure is called on a provider copied while it has a genuinely fresh valid candidate. New workspace initialization clears has_candidate; actual public coupling correctly refuses without a new rate evaluation. Original live candidate remains byte-value exact. All1745newsetup work plus control guard charged to same original proposal. O0checked/trapped and O2identical.',
        negative_harness='Initial worker-name collision before compilation and reentrant test-coupling call are retained as failed harness attempts. O0correctly refused a nonrecursive procedure reentry; O2uncheckedinitial result not admitted. Actual lifecycle control now executes at original branch entry outside any active coupling call, no production recursion/ABI change.',
        next='Integrate only the proven private SAT FD helper into the incumbent owned material provider; verify complete current198source ABI/module identity and actual original16/32preservation, then select original same64trajectory/cold without cap changes.',
        production_implemented=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':run()
