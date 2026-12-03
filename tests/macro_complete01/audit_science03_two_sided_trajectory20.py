"""Fixed-endpoint native identity and independent inventory; no convergence claim."""
import json,zlib
from decimal import Decimal as D
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import endpoint,inventory

RAW=PREVIOUS.parent/'two-sided-trajectory20'

def load(p):return json.loads(Path(p).read_text())

def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));old=load(PREVIOUS.parent/'incremental-integrated20'/(opt+'-result.json'))
        cases={}
        for key,c in r['cases'].items():
            assert all(x['returncode']==0 and x['seconds']<20 for x in c['runs'])
            folder=Path(c['folder']);files={}
            for p in folder.rglob('*.bin'):
                data=p.read_bytes();assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little')
                files[p.relative_to(folder).as_posix()]=sha(p)
            for k in range(2,c['steps']+1):assert files[f'write/step{k:03d}.bin']==files[f'read/step{k:03d}.bin']
            assert files['write/final.bin']==files['read/final.bin']==c['final_sha256']
            for p in folder.rglob('step*-before.bin'):assert p.read_bytes()==p.with_name(p.name.replace('-before','-after')).read_bytes()
            cases[key]=dict(endpoint=endpoint(c),files=files,inventory=inventory(c['runs']))
        assert cases['16-policy0']==cases['16-policy2']
        assert r['cases']['16-policy0']['final_sha256']=='20f0b7493650f8e966c3ad1b422c4465d0fa77f9040c738419df731f1734fd72'
        prefix={}
        for k in range(1,8):
            p=Path(old['folder'])/'write'/f'step{k:03d}.bin'
            assert sha(p)==cases['32-policy2']['files'][f'write/step{k:03d}.bin']
            prefix[p.name]=sha(p)
        a=cases['16-policy2']['endpoint'];b=cases['32-policy2']['endpoint']
        changes={k:str(D(b[k])-D(a[k])) for k in ('closed_day','closed_reference')}
        for k in ('pressure','water'):changes[k]=[str(D(v)-D(u)) for u,v in zip(a[k],b[k])]
        profiles[opt]=dict(cases=cases,original_first7_exact=prefix,successive_differences=changes)
    assert profiles['O0']==profiles['O2']
    result=dict(status='DEFAULT16_EXACT_CANDIDATE16_32_OWN_TRAJECTORIES_AND_COLD_PASS_TIME_CONVERGENCE_OPEN',profiles=profiles,
        scope='Original controlled two-cell initial owner and fixed endpoint1+2^-15days. Every committed full-native file and own first-step new-process cold continuation agrees across O0/O2. Candidate16 exactly preserves default16. Candidate32 first7owners exactly preserve accepted original32prefix; the previously refused S7event is now accepted without changing source law, caps or default selection.',
        inventory_scope='Independent Decimal80 stable-retention increment plus actual macro stocks minus literal external input for every valid full/half physical proposal. Whole per-cell/source ledgers for the same S7event separately qualified in two-sided-fmr20; no independent new per-cell source oracle for every pre-event history in this trajectory.',
        temporal_scope='Closure shifts by about-1.9617977021e-7days from16to32 while final pressure/stocks nearly coincide. This is measured history sensitivity, not a temporal-order or continuum-limit certificate. The16closure is still outside the previous independent continuum upper bound. Full future-history norm, grid and physical process qualification remain open.',
        next='Select one64step refinement of the same controlled initial owner/end under identical caps, retain a genuine refusal if encountered; then compare closure and history against the independent continuum bounds. Do not infer convergence from endpoint stock equality.',
        max_work_per_physical_proposal=20000,route_seconds=20,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status']);print(json.dumps(profiles['O0']['successive_differences']))

if __name__=='__main__':run()
