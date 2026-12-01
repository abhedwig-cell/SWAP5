"""Real continuation refusal/retry and cold native second/third proposals."""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_original_soil import Soil
from science03_continuing_water import ContinuingWater
from science03_coupled_path import Store,Policy,WorkLimit


def cold(build_path,calibration_path,payload_path,anchor_hash,end):
    model=ContinuingWater(Soil(json.loads(Path(build_path).read_text()),1),
        json.loads(Path(calibration_path).read_text())['original_parlange'][0],anchor_hash)
    store=Store(model,model.restore(Path(payload_path).read_bytes()));p=store.propose(float(end));store.commit(p)
    print(json.dumps(dict(native_sha256=hashlib.sha256(model.native(store.state)).hexdigest(),state=asdict(store.state),info=p.diagnostics)))


def child(opt):
    from run_science03_continuing_water import RAW
    from run_science03_common_contact_reference import SOILS
    from run_science03 import RECORD,sha
    begin=time.monotonic();recorded=json.loads((RAW/(opt+'-result.json')).read_text());anchor_hash=recorded['anchor_sha256']
    build=SOILS/('soil-build-'+opt+'.json');calibration=RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json'
    def owner():return ContinuingWater(Soil(json.loads(build.read_text()),1),json.loads(calibration.read_text())['original_parlange'][0],anchor_hash)
    model=owner();first=(RAW/(opt+'-first.bin')).read_bytes();store=Store(model,model.restore(first))
    try:store.propose(.515625,Policy(max_evaluations=8000))
    except WorkLimit as exc:
        refusal=dict(reason=str(exc),work=getattr(exc,'work_evaluations',None),trace=getattr(exc,'root_trace',[]),cap=8000)
    else:raise AssertionError('Expected real continuation work refusal')
    assert refusal['work']==8001 and refusal['trace'] and model.native(store.state)==first and model.source_cache is None
    retry=store.propose(.51171875)
    direct_owner=owner();direct=Store(direct_owner,direct_owner.restore(first)).propose(.51171875)
    assert model.native(retry.state)==direct_owner.native(direct.state)
    store.reject(retry)
    try:store.commit(retry)
    except ValueError:pass
    else:raise AssertionError('Rejected continuing token replayed')
    assert model.native(store.state)==first
    (RAW/(opt+'-retry.bin')).write_bytes(model.native(retry.state));(RAW/(opt+'-direct.bin')).write_bytes(direct_owner.native(direct.state))
    cold_results=[]
    for label,path,end in (('second',RAW/(opt+'-first.bin'),'.515625'),('third',RAW/(opt+'-final.bin'),'.51953125')):
        r=subprocess.run([sys.executable,'-B',__file__,'--cold',str(build),str(calibration),str(path),anchor_hash,end],capture_output=True,text=True,timeout=20)
        observed=dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr)
        (RAW/(opt+'-cold-'+label+'.json')).write_text(json.dumps(observed,indent=2)+'\n');assert r.returncode==0,observed
        data=json.loads(r.stdout)
        if label=='second':
            assert data['state']==recorded['final'] and data['info']==recorded['info'] and data['native_sha256']==sha(RAW/(opt+'-final.bin'))
        else:
            warm=owner();warm_store=Store(warm,warm.restore((RAW/(opt+'-final.bin')).read_bytes()));p=warm_store.propose(float(end));warm_store.commit(p)
            assert data['state']==json.loads(json.dumps(asdict(warm_store.state))) and data['info']==p.diagnostics
            assert data['native_sha256']==hashlib.sha256(warm.native(warm_store.state)).hexdigest()
            (RAW/(opt+'-third.bin')).write_bytes(warm.native(warm_store.state))
        cold_results.append(data)
    result=dict(optimization=opt,seconds=time.monotonic()-begin,refusal=refusal,refused_native_exact=True,
        direct_smaller_retry_exact=True,rejected_token_refused=True,proposal_cache_cleared=True,
        retry_state=asdict(retry.state),retry_info=retry.diagnostics,own_cold_second_and_third_exact=True,
        third_state=cold_results[-1]['state'],third_info=cold_results[-1]['info'],source_sha256=sha(Path(__file__)),
        scope='Actual second step and short third own-native continuation; all frames retained with original nonlinear birth reference. No phase/full-field qualification.')
    (RAW/(opt+'-qualification.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,seconds=result['seconds'],retry_work=retry.diagnostics['work_evaluations'],third_work=cold_results[-1]['info']['work_evaluations'])))


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--cold':cold(*sys.argv[2:])
    elif len(sys.argv)==2:child(sys.argv[1])
    else:
        from run_science03_continuing_water import RAW
        for opt in ('O0','O2'):
            t=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-qualification-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
