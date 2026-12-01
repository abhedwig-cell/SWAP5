"""Actual budget refusal/direct retry and cold water-native qualification."""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_original_soil import Soil
from science03_cut_aware_water import CutAwareWater
from science03_coupled_path import Store,Policy,WorkLimit
from science03_contact_memory import encoded


def cold(build_path,calibration_path,payload_path,anchor_hash,end):
    soil=Soil(json.loads(Path(build_path).read_text()),1)
    cal=json.loads(Path(calibration_path).read_text())['original_parlange'][0]
    model=CutAwareWater(soil,cal,anchor_hash)
    store=Store(model,model.restore(Path(payload_path).read_bytes()))
    p=store.propose(float(end));store.commit(p)
    print(json.dumps(dict(native_sha256=hashlib.sha256(model.native(store.state)).hexdigest(),
        state=asdict(store.state),info=p.diagnostics)))


def child(opt):
    from run_science03_cut_aware_water import RAW
    from run_science03_common_contact_reference import SOILS
    from run_science03 import RECORD,sha
    begin=time.monotonic()
    build=SOILS/('soil-build-'+opt+'.json');calibration=RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json'
    def owner():return CutAwareWater(Soil(json.loads(build.read_text()),1),json.loads(calibration.read_text())['original_parlange'][0],anchor_hash)
    recorded=json.loads((RAW/(opt+'-result.json')).read_text());anchor_hash=recorded['anchor_sha256']
    model=owner();initial=(RAW/(opt+'-initial.bin')).read_bytes();store=Store(model,model.restore(initial))
    try:store.propose(.5078125,Policy(max_evaluations=10000))
    except WorkLimit as exc:
        refusal=dict(reason=str(exc),work=getattr(exc,'work_evaluations',None),trial_head=getattr(exc,'trial_head',None),
            root_trace=getattr(exc,'root_trace',[]),cap=10000)
    else:raise AssertionError('Expected genuine coupled proposal work refusal')
    assert refusal['work']==10001 and refusal['root_trace'] and model.native(store.state)==initial
    retry=store.propose(.50390625)
    direct_owner=owner();direct_store=Store(direct_owner,direct_owner.restore(initial));direct=direct_store.propose(.50390625)
    assert model.native(retry.state)==direct_owner.native(direct.state)
    retry_native=model.native(retry.state)
    store.reject(retry)
    try:store.commit(retry)
    except ValueError:pass
    else:raise AssertionError('Rejected proposal token replayed')
    assert model.native(store.state)==initial
    next_try=store.propose(.50390625);assert model.native(next_try.state)==retry_native
    store.commit(next_try)
    assert model.native(store.state)==retry_native
    (RAW/(opt+'-retry.bin')).write_bytes(retry_native)
    (RAW/(opt+'-direct.bin')).write_bytes(direct_owner.native(direct.state))
    final=model.restore((RAW/(opt+'-final.bin')).read_bytes())
    assert hashlib.sha256(model.native(final)).hexdigest()==recorded['native_sha256']
    r=subprocess.run([sys.executable,'-B',__file__,'--cold',str(build),str(calibration),str(RAW/(opt+'-initial.bin')),anchor_hash,'.5078125'],capture_output=True,text=True,timeout=20)
    cold_result=dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr)
    (RAW/(opt+'-cold.json')).write_text(json.dumps(cold_result,indent=2)+'\n');assert r.returncode==0,cold_result
    observed=json.loads(r.stdout)
    assert observed['native_sha256']==recorded['native_sha256'] and observed['state']==recorded['state'] and observed['info']==recorded['info']
    mutations=[];payload=model.native(final)
    for label in ('head','stock','boundary','reference','history','cache'):
        data=json.loads(payload[40:])
        if label=='head':data['state']['head']+=.01
        elif label=='stock':data['state']['macro']+=1e-6
        elif label=='boundary':data['state']['boundary']+=1e-6
        elif label=='reference':data['state']['reference']+=1e-6
        elif label=='history':data['state']['history']['future'][0]['reference_law']='LINEAR_ENDPOINTS'
        else:data['state']['cache']=0.
        body=encoded(data);forged=model.tag+hashlib.sha256(body).digest()+body
        try:model.restore(forged)
        except ValueError:mutations.append(label)
        else:raise AssertionError('Malformed coupled native accepted: '+label)
    try:model.advance(final,final.time+.001)
    except WorkLimit as exc:continuation=str(exc)
    else:raise AssertionError('Unqualified committed-source continuation admitted')
    result=dict(optimization=opt,seconds=time.monotonic()-begin,refusal=refusal,
        refused_state_native_exact=True,direct_smaller_retry_native_exact=True,rejected_token_refused=True,
        retry_state=asdict(store.state),retry_info=next_try.diagnostics,post_accept_native_roundtrip_exact=True,
        cold_initial_native_step_exact=True,malformed_native_refused=mutations,continuation_gate=continuation,
        source_sha256=sha(Path(__file__)),scope='Selected first coupled proposal and its own initial/final water native; later committed-source continuation explicitly refused, not qualified.')
    (RAW/(opt+'-qualification.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,seconds=result['seconds'],retry_work=next_try.diagnostics['work_evaluations'],refused_work=refusal['work'])))


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--cold':cold(*sys.argv[2:])
    elif len(sys.argv)==2:child(sys.argv[1])
    else:
        from run_science03_cut_aware_water import RAW
        for opt in ('O0','O2'):
            t=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-qualification-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
