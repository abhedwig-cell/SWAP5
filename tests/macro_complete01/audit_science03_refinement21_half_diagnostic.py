"""Read-only full/half provenance and exact old-reference cold-miss cost."""
import json
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement21-half-reference-diagnostic'
def load(p):return json.loads(Path(p).read_text())
def tree(folder):return {p.name:sha(p) for p in Path(folder).glob('*.bin') if not p.name.startswith('point-')}
def run():
    profiles={}
    for opt in ('O0','O2'):
        prior=load(ROOT/'refinement21-private'/(opt+'-result.json'));r=load(RAW/(opt+'-result.json'))
        first=load(ROOT/'refinement21-half-diagnostic'/(opt+'-result.json'))
        assert r['trial']['seconds']<20 and first['trial']['seconds']<20
        assert r['trial']['returncode']==first['trial']['returncode']==0
        assert r['trial']['stdout']==first['trial']['stdout']==prior['trial']['stdout']
        assert tree(r['folder'])==tree(first['folder'])==tree(prior['folder'])
        captures={p.name:sha(p) for p in Path(r['folder']).glob('point-*.macro.bin')}
        assert captures=={p.name:sha(p) for p in Path(first['folder']).glob('point-*.macro.bin')}
        lines=[l.split() for l in r['trial']['stderr'].splitlines()];groups=[]
        for line in lines:
            if not line:continue
            if line[0]=='REFINE21_CONFIGURED':groups.append(dict(configured=line,providers=[],batch=[],refined=[],old=[]))
            elif line[0]=='REFINE128_PROVIDER':groups[-1]['providers'].append(line)
            elif line[0]=='REFINE21_PAST_BATCH':groups[-1]['batch'].append(line)
            elif line[0]=='REFINE21_REFINED_OLD':groups[-1]['refined'].append(line)
            elif line[0]=='REFINE21_OLD_PATH':groups[-1]['old'].append(line)
        assert len(groups)==3 and [len(g['providers']) for g in groups]==[9,9,7]
        assert all(p[4]=='T' for g in groups[:2] for p in g['providers'])
        final=groups[-1]
        assert final['configured'][1:3]==['1.0000048875808716','1.0000050067901611']
        assert [int(l[4]) for l in final['batch']]==[8452,88,88,88,88]
        assert all(l[5:7]==['T','1'] for l in final['batch'])
        assert all(float(l[4])<0 for l in final['refined'])
        assert final['providers'][-1][1:8]==['6','1','19993','F','781','0','0']
        assert final['providers'][-1][8]=='past-support-integral'
        profiles[opt]=dict(native=tree(r['folder']),groups=groups,captured_points=captures)
    assert profiles['O0']==profiles['O2']
    result=dict(status='PRIVATE21_SECONDHALF_OLD_REFERENCE_COLD_BATCH8452_VERSUS88_AND_TRUE_ROLLBACK_DIAGNOSED',profiles=profiles,
        findings='Shadow traces preserve all original private stdout/native owners. Same full/half1finish; half2same true refusal. First2half2sourcepoints pass uniform oldDarcy sufficientproof. Subsequent points fail it; fresh past-beginbatch8452work then4validhits88work, refined oldDarcy margin remains negative; existing bounded past-support integration follows. Last source refuses during past-support-integral with781kernelwork and0birthqueries. Coldbatch work exceeds later batch by8364, no budget pooling/reset/raise.',
        limits='Positive past-source midpoint from a conservative enclosure is not independently established exact positive physical excess. No final failed-oldsource candidate is captured by the pre-young hook; its h/interval/builder/proof cost is traced but literal fullcandidate capture would require a separate pre-old hook. No accepted21 or complete128claim.',
        next='Bounded next contract: determine whether the existing supported global-clock cohort zero/excess enclosures can prove the entire old contribution before cold per-birth-begin refinement, with accumulated original source-amount error gate, inherited support handled, scratch-only tentative publication and original charged fallback on unsupported/wide cases. Establish same-point source/error/owner containment and physical/rollback/native qualification before any integration. Do not treat negative sufficient-proof margin as a new physical discontinuity.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
