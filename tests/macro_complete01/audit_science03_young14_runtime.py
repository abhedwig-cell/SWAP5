"""Audit actual current production/native equivalence and unchanged limits."""
import json
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from prepare_science03_young14_runtime import RAW,LABEL

def load(p):return json.loads(Path(p).read_text())
def lines(run):return [l for l in run['stdout'].splitlines() if l.lstrip().startswith(('REFINE_ADMISSION','FMR_SOURCE','FMR_TRIAL','FMR_MACRO_FREE_CONTROL_PASS'))]
def run():
    integration=load(RAW/'integration.json');assert sha(REPO/LABEL)==integration['integrated_sha256']
    assert sha(RAW/'before-growing-runtime.f90')==integration['before_sha256']
    assert sha(RAW/'qualified-private.f90')==integration['qualified_private_sha256']
    rows=[];profiles=[]
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));assert len(r['runs'])==len(r['comparisons'])==17
        b=r['build'];assert b['complete'] and b['public_module_bytes_exact'] and len(b['objects'])==198
        for e in b['objects']:
            assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
            for p,h in e['modules'].items():assert sha(p)==h
        assert all(t['seconds']<20 for t in r['runs'].values())
        assert '17689' in r['runs']['retry-reject-retry']['stdout'] and 'work-limit' in r['runs']['retry-reject-retry']['stdout']
        assert '20001' in r['runs']['native-read']['stdout'] and 'grown-young-cut' in r['runs']['native-read']['stdout']
        private=load(PREVIOUS.parent/'young14-young-box'/(opt+'-result.json'))
        assert lines(r['runs']['candidate'])==lines(private['trial'])
        old=load(PREVIOUS.parent/'young14-box-recovery'/(opt+'-result.json'))
        for key in old['runs']:assert lines(r['runs'][key])==lines(old['runs'][key]),key
        tree={p.relative_to(Path(r['folder'])).as_posix():sha(p) for p in Path(r['folder']).rglob('*.bin')}
        assert tree['candidate/result-owner.bin']=='41276215807ad31c06eb5acc7922aa75ae274a25e65c4628d4fb7be24dc6c382'
        assert tree['native-write/checkpoint.bin']==tree['native-read/result-owner.bin']==tree['candidate/result-owner.bin']
        assert tree['retry-direct/result-owner.bin']==tree['retry-cold/result-owner.bin']==tree['retry-reject-retry/result-owner.bin']
        profiles.append(tree)
        rows.append(dict(optimization=opt,native_files=len(tree),routes=17,max_model_seconds=max(t['seconds'] for t in r['runs'].values()),
            candidate_owner_sha256=tree['candidate/result-owner.bin'],retry_owner_sha256=tree['retry-direct/result-owner.bin']))
    assert profiles[0]==profiles[1]
    result=dict(status='CURRENT198_ABI_YOUNG_INTERVAL_INTEGRATION_NATIVE_EQUIVALENCE_PASS',integration=integration,profiles=rows,
        all_native_files_exact_to_sealed_private_reference=True,O0_O2_native_bytes_exact=True,
        physical_work=[17691,15190,16381],physical_work_provenance='Same mathematical body and exact native/source diagnostics as sealed private full/halves; read-only peakwork capture in prior qualification.',
        true_cap_refusal=17689,cap=17688,smaller_retry_sameprocess_direct_cold='accepted exactnative',own14_cold15='exact genuine20001arrival refusal',
        comparison_harness_corrections='Initial comparisons included removed captured.macro.bin and different checkpoint placement. Both models completed; comparison code resumed actual preserved runs without repeating those model invocations.',
        limitations='Controlled two-cell fixture; original temporal tolerance1 unchanged, no global time/grid/IEEE certificate, no field-period or canonical admission.',
        source_error_and_inventory_oracle='Sealed private qualification retained; actual integrated native states/source work/result lines exact.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':run()
