"""Actual own trajectory/native prefix, not an extrapolation from isolated trials."""
import json,zlib
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory
ROOT=PREVIOUS.parent;RAW=ROOT/'young14-box64'

def run():
    profiles={}
    for opt in ('O0','O2'):
        r=json.loads((RAW/(opt+'-result.json')).read_text());c=r['cases']['64-policy2'];folder=Path(c['folder'])
        old=json.loads((ROOT/'sat-fd-runtime64'/(opt+'-result.json')).read_text())['cases']['64-policy2']
        point=json.loads((ROOT/'young14-young-box'/(opt+'-result.json')).read_text())
        assert c['final_sha256'] is None and all(x['returncode']!=0 and x['seconds']<20 for x in c['runs'])
        files={}
        for p in (folder/'write').glob('*.bin'):
            data=p.read_bytes();assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little')
            files[p.name]=sha(p)
            if not p.name.startswith('step001'):assert data==(folder/'read'/p.name).read_bytes()
        for k in range(1,14):assert files[f'step{k:03d}.bin']==sha(Path(old['folder'])/'write'/f'step{k:03d}.bin')
        assert files['step014.bin']==point['result_owner_sha256']==files['step015-before.bin']==files['step015-after.bin']==files['refusal-owner.bin']
        assert len(list((folder/'write').glob('step???.bin')))==14 and not (folder/'write/final.bin').exists()
        for trial in c['runs']:
            last=[l.split() for l in trial['stdout'].splitlines() if l.lstrip().startswith('FMR_SOURCE')][-1]
            assert last[1:4]==['20001','0','grown-young-cut']
        profiles[opt]=dict(native=files,accepted_steps=14,refused_step=15,
            inventory=inventory(c['runs']),refusal='original arrival composition grown-young-cut work20001beforeRichards/sourceiteration')
    assert profiles['O0']==profiles['O2']
    result=dict(status='PRIVATE_OWN64_PRESERVES_ORIGINAL13_COMMITS14_REFUSES15_ARRIVAL_WORK_OWN_COLD_EXACT',profiles=profiles,
        scope='Original controlled initial two-cell context, same64stepfixedendpointandpolicy2. All original13accepted owners exact; own14fullnative owner exactly independently qualified isolated step14. Actual own first-step checkpoint cold trajectory reproduces every native file through accepted14and true15refusal. No completed64endpoint or global time convergence.',
        interpretation='The source integral/host acceptance at14is actual trajectory progress, with14sameasfresh13checkpointtrial. Remaining15failure is original arrival-sourceproducer work20001/grown-young-cut beforeRichards iteration, reproduced in same-process direct and own14cold continuation. It is not shown to be a missing native state or newly broken rollback. Do not waive strict arrival bracket/error proof or raise budget.',
        next='Preserve/qualify private source/body changes before integration. Diagnose exactly the own14->15arrival-source work and current-born contribution; derive a bounded positive young integral at the SAT target using the same clock/history law and strict source-error/bracket budget. Retain all original source policies, receipts, native and reference controls; no broad campaign.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':run()
