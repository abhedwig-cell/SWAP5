"""One original active checkpoint, bounded continuation flux/root controls."""
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_active_continuation import ActiveContinuation
from science03_active_release_native import ActiveReleaseOwner
from science03_coupled_path import WorkLimit
from run_science03_active_release_native import RAW as SOURCE
from run_science03_closed_fill_phase import setup
from run_science03 import sha

RAW=SOURCE.parent/'active-continuation';RAW.mkdir(exist_ok=True)


def child(opt,time_order,age_order,denominator):
    begin=time.monotonic();parent,_=setup(opt);owner=ActiveReleaseOwner(parent)
    payload=(SOURCE/(opt+'-direct-2048.bin')).read_bytes();old=owner.restore(payload);used,tick=owner.reference.budget(20000)
    try:
        model=ActiveContinuation(owner,old,old.time+1/denominator,tick,time_order,age_order);state,info=model.solve(used)
        result=dict(status='SELECTED_ACTIVE_CONTINUATION_NUMERICAL_ROOT_AND_FLUX_INTERVAL_PASSED',state=state,info=info)
    except WorkLimit as exc:
        result=dict(status='REFUSED',reason=str(exc))
        if 'model' in locals():result['evaluations']=model.evaluations
    assert owner.native(old)==payload
    result.update(optimization=opt,time_order=time_order,age_order=age_order,denominator=denominator,
        seconds=time.monotonic()-begin,work=used[0],host_native_unchanged=True,
        source_native_sha256=sha(SOURCE/(opt+'-direct-2048.bin')),source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(__file__).with_name('science03_active_continuation.py')),
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    label=f'{opt}-{time_order}-{age_order}-{denominator}';(RAW/(label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result.get(k) for k in ('optimization','time_order','age_order','denominator','seconds','work','status','reason')}))
    if 'state' in result:print(json.dumps(dict(head=state['head'],active_reference=state['active_reference'],residual_cm=info['flux']['residual_cm'],matrix_residual=info['matrix_residual'],macro_residual=info['macro_residual'],excess_cm=info['flux']['excess_cm'])))


if __name__=='__main__':
    if len(sys.argv)==5:child(sys.argv[1],*map(int,sys.argv[2:]))
    else:
        for denominator in (2048,4096):
            for time_order,age_order in ((12,8),(16,12),(24,16)):
                for opt in ('O0','O2'):
                    begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(time_order),str(age_order),str(denominator)],capture_output=True,text=True,timeout=20)
                    label=f'{opt}-{time_order}-{age_order}-{denominator}';(RAW/(label+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                    print(r.stdout or r.stderr,flush=True);assert r.returncode==0
