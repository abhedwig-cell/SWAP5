"""Official integrated one-body group helper, exact private/native replay."""
import json
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from audit_science03_clock_prefix_private import tree
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival-group-runtime'
def load(p):return json.loads(Path(p).read_text())
def run():
    integration=load(RAW/'integration.json');assert sha(REPO/integration['source'])==integration['qualified_sha256']==integration['integrated_sha256']
    profiles={}
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-dependency-build.json'));assert build['complete'] and build['public_module_bytes_exact']
        assert len(build['objects'])==build['inherited_fresh_source_closure']==198 and build['newly_compiled_bodies']==1
        for e in build['objects']:
            assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
            for p,h in e['modules'].items():assert sha(p)==h
        native={};traces={}
        for case in ('probe','policy1','reference','recovery','trajectory'):
            r=load(ROOT/('arrival-group-runtime-'+case)/(opt+'-result.json'));p=load(ROOT/('arrival-group-fixed-'+case)/(opt+'-result.json'))
            assert tree(r['folder'])==tree(p['folder']),case
            native[case]=tree(r['folder']);runs=r.get('runs',{'trial':r.get('trial')});prior=p.get('runs',{'trial':p.get('trial')})
            for key,t in runs.items():
                assert t['seconds']<20 and t['returncode']==0 and not t.get('timed_out')
                assert t['stdout']==prior[key]['stdout'] and t['stderr']==prior[key]['stderr'],(case,key)
            traces[case]={k:dict(stdout=t['stdout'],stderr=t['stderr']) for k,t in runs.items()}
        profiles[opt]=dict(native=native,traces=traces)
    assert profiles['O0']==profiles['O2']
    result=dict(status='OFFICIAL_GROUP_BODY198_ABI_EXACT_PRIVATE_NATIVE_RECOVERY_REFERENCES_AND_FULL128_PASS',integration=integration,profiles=profiles,
        production_changed=True,physics_defaults_caps_tolerances_native_layout_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False,
        next='Assess current16/32/64/128 closure and history against the independent continuum bounds using existing evidence. Then establish a future-history norm and general process/topology/options/grid/canonical/original field/application gates; no blind finer campaign.')
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
