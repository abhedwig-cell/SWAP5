"""Pin selected independent outer-enclosure routes and their source identities."""
import json,sys
from pathlib import Path
from run_science03 import REPO,RECORD,command,sha
from run_science03_cold_material import PREVIOUS
from audit_science03_pooled_reference import RAW as REFERENCE
RAW=PREVIOUS.parent/'pooled-outer-contract';RAW.mkdir(exist_ok=True)
def load(p):return json.loads(Path(p).read_text())
def run():
    number=1
    while (RAW/f'capture-{number:03d}').exists():number+=1
    dest=RAW/f'capture-{number:03d}';dest.mkdir();sources={}
    for label in ('derive_science03_pooled_outer_enclosure.py','audit_science03_pooled_outer_disc.py','audit_science03_pooled_reference.py'):
        p=REPO/'tests/macro_complete01'/label;target=dest/label;target.write_bytes(p.read_bytes());sources[label]=dict(path=str(target),sha256=sha(target))
    source=REPO/'tests/macro_complete01/derive_science03_pooled_outer_enclosure.py';digest=sha(source)
    # Only this route changed its work-refusal implementation since its first
    # execution. The other exact final-source routes are adopted, not repeated.
    trial=command([sys.executable,'-B',source,'calibrated','4'],REPO)
    (dest/'terminal-route.json').write_text(json.dumps(trial,indent=2)+'\n')
    assert trial['returncode']==0 and trial['seconds']<20,trial
    selected=[]
    for mode,day,work,panels,expected in (
        ('calibrated','4',20000,256,'SELECTED_ANALYTIC_DISC_GAUSS_ENCLOSURE_PASS'),
        ('calibrated','2',20000,256,'SELECTED_ANALYTIC_DISC_GAUSS_ENCLOSURE_PASS'),
        ('cycle','4',20000,256,'SELECTED_ANALYTIC_DISC_GAUSS_ENCLOSURE_PASS'),
        ('calibrated','4',100,256,'REFUSED'),('calibrated','4',20000,32,'REFUSED')):
        matches=[]
        for p in (REFERENCE/'outer-enclosure').glob(f'{mode}-{day}-*.json'):
            r=load(p)
            if r.get('script_sha256')==digest and r.get('work_limit')==work and r.get('panel_limit')==panels:matches.append((p,r))
        assert matches,(mode,day,work,panels)
        p,r=matches[-1];assert r['status']==expected and r['seconds']<20
        if expected=='REFUSED':
            assert 'value' not in r and 'allowance' not in r
            if work<20000:assert r['reason']=='work limit' and r['work']==work+1
            else:assert r['reason']=='panel limit' and r['panels']==panels
        else:
            assert r['work']<=20000 and r['panels']<=256 and float(r['independent_error'])<=float(r['allowance'])<=2e-15
        target=dest/f'{mode}-{day}-w{work}-p{panels}.json';target.write_bytes(p.read_bytes())
        selected.append(dict(path=str(target),sha256=sha(target),result=r))
    complex_audit=REFERENCE/'outer-enclosure/complex-disc-audit.json';complex_result=load(complex_audit)
    assert complex_result['contract_script_sha256']==digest and complex_result['status']=='SELECTED_COMPLEX_CONTOUR_NORM_CONTROLS_PASS'
    (dest/complex_audit.name).write_bytes(complex_audit.read_bytes())
    native=REFERENCE/'O0-result.json';(dest/'native-input-owner.json').write_bytes(native.read_bytes())
    n=load(native)
    for key in ('calibrated-8','cycle-8'):
        p=Path(n['folder'])/key/'input-state.bin';assert sha(p)==n['runs'][key]['component_sha256']
        (dest/(key+'-input-state.bin')).write_bytes(p.read_bytes())
    assert sha(source)==digest
    result=dict(status='SELECTED_POOLED_OUTER_ANALYTIC_ENCLOSURE_CONTRACT_QUALIFIED_NATIVE_IMPLEMENTATION_PENDING',
        source_base_commit='1d7b575074',sources=sources,selected=selected,terminal_route=trial,complex_controls=complex_result,
        native_input_owner_sha256=sha(native),archive_owner='SCIENCE03_POOLED_REFERENCE_EVIDENCE.zip',
        precursor='First calibrated4 independent result has an earlier unretained orchestrator byte identity; its observations are not inherited. Final selected routes bind actual source snapshots. No original field periods repeated.',
        limits='Conditional mpmath complex-disc arithmetic, analytic fixed templates, exact ideal Gauss16 and positive tail envelopes. Not formal IEEE/libm proof. Independent proof/group work is not a native source/proposal cost or batched-reference guarantee.',
        current_native_rule_certified=False,full_column_native_budget_qualified=False,production_changed=False,
        original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
    print([(x['result']['mode'],x['result']['day'],x['result']['status'],x['result']['work'],x['result']['panels']) for x in selected])

if __name__=='__main__':run()
