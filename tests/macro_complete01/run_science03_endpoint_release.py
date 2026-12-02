"""Bounded full/half first BE endpoint proposals, without native publication."""
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_endpoint_release import EndpointRelease
from run_science03_closed_fill_phase import setup,RAW as SOURCE
from run_science03 import sha

RAW=SOURCE.parent/'endpoint-release';RAW.mkdir(exist_ok=True)


def child(opt,denominator):
    begin=time.monotonic();parent,_=setup(opt);payload=(SOURCE/(opt+'-fill-direct.bin')).read_bytes();old=parent.restore(payload)
    used,tick=parent.reference.budget(20000);model=EndpointRelease(parent,old,old.time+1/denominator,tick)
    state,info=model.solve(used);assert parent.native(old)==payload
    result=dict(status='FIRST_COMMON_ENDPOINT_NUMERICAL_CANDIDATE_PENDING_INDEPENDENT_QUALIFICATION',
        optimization=opt,denominator=denominator,seconds=time.monotonic()-begin,state=state,info=info,
        source_native_sha256=sha(SOURCE/(opt+'-fill-direct.bin')),owner_unchanged=True,
        source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(__file__).with_name('science03_endpoint_release.py')),
        production_changed=False,native_commit_or_restart_claim=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(f'{opt}-{denominator}-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','optimization','denominator','seconds','state')}))
    print(json.dumps(dict(work=info['work'],matrix_residual=info['matrix_residual'],macro_residual=info['macro_residual'])))


if __name__=='__main__':
    if len(sys.argv)==3:child(sys.argv[1],int(sys.argv[2]))
    else:
        for denominator in (1024,2048):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(denominator)],capture_output=True,text=True,timeout=20)
                (RAW/(f'{opt}-{denominator}-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
