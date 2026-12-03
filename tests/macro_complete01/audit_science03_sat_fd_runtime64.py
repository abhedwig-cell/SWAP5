"""Own64progress with exact original prefix and genuine non-budget source refusal."""
import json,zlib
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory
ROOT=PREVIOUS.parent;RAW=ROOT/'sat-fd-runtime64'

def run():
    profiles={}
    for opt in ('O0','O2'):
        r=json.loads((RAW/(opt+'-result.json')).read_text());c=r['cases']['64-policy2'];folder=Path(c['folder'])
        assert c['final_sha256'] is None and all(x['returncode']!=0 and x['seconds']<20 for x in c['runs'])
        old=ROOT/'two-sided-refine64'/f'{opt}-native001/64-policy2/write'
        files={}
        for p in (folder/'write').glob('*.bin'):
            data=p.read_bytes();assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little')
            files[p.name]=sha(p)
            if not p.name.startswith('step001'):assert data==(folder/'read'/p.name).read_bytes()
        for k in range(1,12):assert files[f'step{k:03d}.bin']==sha(old/f'step{k:03d}.bin')
        point=json.loads((ROOT/'sat-fd-private'/(opt+'-result.json')).read_text())
        assert files['step012.bin']==sha(Path(point['folder'])/'candidate/result-owner.bin')
        assert files['step013.bin']==files['step014-before.bin']==files['step014-after.bin']==files['refusal-owner.bin']
        assert len(list((folder/'write').glob('step???.bin')))==13 and not (folder/'write/final.bin').exists()
        for trial in c['runs']:
            rows=[l.split() for l in trial['stdout'].splitlines() if l.lstrip().startswith('FMR_SOURCE')]
            assert rows[-1][1:4]==['10114','2','growing-young-derivative-bound']
        profiles[opt]=dict(native=files,accepted_steps=13,refused_step=14,
            refusal_source_work=10114,refusal_source_queries=2,inventory=inventory(c['runs']))
    assert profiles['O0']==profiles['O2']
    result=dict(status='INTEGRATED_64TRAJECTORY_PRESERVES_ORIGINAL11_ACCEPTS12_13_REFUSES14_YOUNG_BOUND_OWN_COLD_EXACT',profiles=profiles,
        scope='Same controlled original two-cell owner/end, explicit policy2, incumbent host/transaction/native. O0checked/trapped andO2same13accepted steps and14refusal. All original first11owners exact; newstep12ownerexact previously independently qualified private candidate. Actual own first-step native cold continuation exact through accepted13and refused14. Before/after native authority unchanged at every trial; rejected candidate absent.',
        result='Work optimization removes the originalstep12work refusal; no completed64endpoint is claimed. Step14refuses existing growing-young-derivative-bound after2sources at10114work, well below20000. Do not waive that bound or infer global root nonexistence/physical inconsistency. Same-family smaller-retry bound refusal also reproduced previously with original source route without SAT FDreuse.',
        inventory_scope='Independent stable-retention increment plus actual macro stocks minus literal external input for all valid full/half physical proposals in both own trajectories. Full independent source/cell qualification exists atstep12; no general full-history/time/grid/source oracle admission for later context inferred.',
        next='Diagnose the single exact original ownstep13native owner->14source-bound refusal with existing read-only young-bound diagnostics, physical source terms/history/rule, O0/O2and20seconds. Assess whether the derivative certificate is too weak or the source actually violates its assumed monotonicity before changing any physics or solver condition.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':run()
