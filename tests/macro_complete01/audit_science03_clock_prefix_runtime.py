"""Official opaque-prefix integration/native equivalence to qualified private ABI."""
import json
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from audit_science03_clock_prefix_private import tree
ROOT=PREVIOUS.parent;RAW=ROOT/'clock-prefix-runtime'
def load(p):return json.loads(Path(p).read_text())
def model_stderr(t):return t['stderr'].split('Error termination. Backtrace:')[0]
def run():
    integration=load(RAW/'integration.json');profiles={}
    for row in integration['sources']:assert sha(REPO/row['source'])==row['qualified_sha256']==row['integrated_sha256']
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-dependency-build.json'));assert build['complete'] and build['public_module_bytes_exact']
        assert len(build['objects'])==build['inherited_fresh_source_closure']==198 and build['newly_compiled_bodies']==2
        for e in build['objects']:
            assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
            for p,h in e['modules'].items():assert sha(p)==h
        native={};traces={}
        for case in ('probe','reference','recovery','trajectory','policy1'):
            r=load(ROOT/('clock-prefix-runtime-'+case)/(opt+'-result.json'))
            p=load(ROOT/('clock-prefix-'+case)/(opt+'-result.json'))
            assert tree(r['folder'])==tree(p['folder']),case
            native[case]=tree(r['folder'])
            runs=r.get('runs',{'trial':r.get('trial')});prior=p.get('runs',{'trial':p.get('trial')})
            for key,t in runs.items():
                assert t['seconds']<20 and not t.get('timed_out')
                # Preserve raw backtraces, but compare model diagnostics before
                # the platform-dependent ASLR/source-path termination backtrace.
                assert t['stdout']==prior[key]['stdout'] and model_stderr(t)==model_stderr(prior[key]),(case,key)
            traces[case]={key:dict(returncode=t['returncode'],stdout=t['stdout'],stderr=model_stderr(t)) for key,t in runs.items()}
        profiles[opt]=dict(native=native,traces=traces)
    assert profiles['O0']==profiles['O2']
    result=dict(status='OFFICIAL_OPAQUE_PREFIX198_ABI_NATIVE_RECOVERY_REFERENCES_EXACT_ACCEPT27_REFUSE28',
        integration=integration,profiles=profiles,production_changed=True,original_periods_launched=0,
        physics_defaults_caps_tolerances_native_layout_changed=False,original_day66_root='UNKNOWN',full_macro_goal_achieved=False,
        next='Diagnose original test28 grown-prefix-contract refusal before Richards. Full migration gates remain open.')
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
