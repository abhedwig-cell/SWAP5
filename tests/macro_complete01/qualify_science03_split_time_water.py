"""Seventh-state real refusal/retry and independent own-native process restart."""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_original_soil import Soil
from science03_split_time_water import SplitTimeWater
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from science03_coupled_path import Store,Policy,WorkLimit


def cold(build_path,calibration_path,payload_path,anchor_hash):
    model=SplitTimeWater(StableSoil(json.loads(Path(build_path).read_text()),1),
        json.loads(Path(calibration_path).read_text())['original_parlange'][0],anchor_hash)
    store=Store(model,model.restore(Path(payload_path).read_bytes()));p=store.propose(.53515625);store.commit(p)
    print(json.dumps(dict(native_sha256=hashlib.sha256(model.native(store.state)).hexdigest(),state=asdict(store.state),info=p.diagnostics)))


def child(opt):
    from run_science03_split_time_water import RAW
    from run_science03_continuing_water import RAW as PREVIOUS
    from run_science03_common_contact_reference import SOILS
    from run_science03 import RECORD,sha
    begin=time.monotonic();recorded=json.loads((PREVIOUS/(opt+'-result.json')).read_text());anchor_hash=recorded['anchor_sha256']
    build=BUILDS/(opt+'-build.json');calibration=RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json'
    def owner():return SplitTimeWater(StableSoil(json.loads(build.read_text()),1),json.loads(calibration.read_text())['original_parlange'][0],anchor_hash)
    model=owner();payload=(RAW/(opt+'-initial.bin')).read_bytes();store=Store(model,model.restore(payload))
    try:store.propose(.53515625,Policy(max_evaluations=7000))
    except WorkLimit as exc:
        refusal=dict(reason=str(exc),work=getattr(exc,'work_evaluations',None),trace=getattr(exc,'root_trace',[]),cap=7000)
    else:raise AssertionError('Expected real constitutive-time continuation refusal')
    assert refusal['work']==7001 and refusal['trace'] and model.native(store.state)==payload and model.source_cache is None
    retry=store.propose(.533203125);direct_owner=owner();direct_store=Store(direct_owner,direct_owner.restore(payload));direct=direct_store.propose(.533203125)
    assert model.native(retry.state)==direct_owner.native(direct.state)
    (RAW/(opt+'-retry.bin')).write_bytes(model.native(retry.state));(RAW/(opt+'-direct.bin')).write_bytes(direct_owner.native(direct.state))
    store.reject(retry)
    try:store.commit(retry)
    except ValueError:pass
    else:raise AssertionError('Rejected token replayed')
    assert model.native(store.state)==payload
    r=subprocess.run([sys.executable,'-B',__file__,'--cold',str(build),str(calibration),str(RAW/(opt+'-initial.bin')),anchor_hash],capture_output=True,text=True,timeout=20)
    observed=dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr)
    (RAW/(opt+'-cold-seventh.json')).write_text(json.dumps(observed,indent=2)+'\n');assert r.returncode==0,observed
    data=json.loads(r.stdout);warm=json.loads((RAW/(opt+'-result.json')).read_text())
    assert data['state']==warm['final'] and data['info']==warm['info'] and data['native_sha256']==sha(RAW/(opt+'-final.bin'))
    result=dict(optimization=opt,seconds=time.monotonic()-begin,refusal=refusal,refused_native_exact=True,
        direct_smaller_retry_exact=True,rejected_token_refused=True,proposal_cache_cleared=True,
        retry_state=asdict(retry.state),retry_info=retry.diagnostics,cold_own_seventh_exact=True,
        source_sha256=sha(Path(__file__)),scope='Exactly one constitutive-time seventh own step, real strict-subbudget rejection and retry; no new phase or full-field admission.')
    (RAW/(opt+'-qualification.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,seconds=result['seconds'],retry_work=retry.diagnostics['work_evaluations'])))


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--cold':cold(*sys.argv[2:])
    elif len(sys.argv)==2:child(sys.argv[1])
    else:
        from run_science03_split_time_water import RAW
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-qualification-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
