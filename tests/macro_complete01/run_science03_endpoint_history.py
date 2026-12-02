"""Same fixed endpoint with one common activation:1/2/4/8/16BE steps."""
import json
from pathlib import Path
import subprocess
import sys
import time
from audit_science03_active_reference_error import gauss
from science03_endpoint_history import EndpointOwner
from science03_flat_active_history import FlatSession
from science03_coupled_path import WorkLimit
from run_science03_endpoint_release import RAW as PREVIOUS
from run_science03_closed_fill_phase import setup,RAW as SOURCE
from run_science03 import sha

RAW=PREVIOUS.parent/'endpoint-history';RAW.mkdir(exist_ok=True)


def child(opt,n,ns=8):
    begin=time.monotonic();parent,_=setup(opt);payload=(SOURCE/(opt+'-fill-direct.bin')).read_bytes();old=parent.restore(payload)
    owner=EndpointOwner(parent,None if ns==8 else gauss(ns));session=FlatSession(owner,old);target=old.time+1/1024;trace=[]
    prefix=f'{opt}-{n}'+(f'-source{ns}' if ns!=8 else '')
    try:
        for step in range(1,n+1):
            before=session.bytes();end=old.time+(target-old.time)*step/n
            p=session.propose(end);assert session.bytes()==before;s=session.commit(p)
            data=session.bytes();assert owner.restore(data)==s
            path=RAW/(prefix+f'-step{step}.bin');path.write_bytes(data)
            trace.append(dict(step=step,time=s.time,head=s.head,matrix=s.matrix,macro=s.macro,boundary=s.boundary,
                inflow=s.inflow,exchange=s.exchange,reference=s.epoch.reference,info=p[1],native_sha256=sha(path)))
        endpoint=dict(time=s.time,head=s.head,theta=s.theta,matrix=s.matrix,macro=s.macro,boundary=s.boundary,
            inflow=s.inflow,exchange=s.exchange,active_reference=s.epoch.reference,activation_time=s.epoch.begin)
        result=dict(status='SELECTED_ENDPOINT_HISTORY_TRAJECTORY_PASSED_PENDING_INDEPENDENT_QUALIFICATION',endpoint=endpoint)
        if n==1 and ns==8:
            prior=json.loads((PREVIOUS/(opt+'-1024-result.json')).read_text())['state']
            result['first_physical_differences']={k:endpoint[k]-prior[k] for k in ('time','head','theta','matrix','macro','boundary','inflow','exchange')}
            assert max(map(abs,result['first_physical_differences'].values()))==0.
            result['canonical_raw_counter_minus_prepared_counter']=s.epoch.reference-prior['active_reference']
    except WorkLimit as exc:
        result=dict(status='REFUSED',reason=str(exc),failed_step=len(trace)+1,work=getattr(exc,'work',None),guard_margins=getattr(exc,'guard_margins',None))
    assert parent.native(old)==payload
    result.update(optimization=opt,steps=n,source_order=ns,target=target,trace=trace,seconds=time.monotonic()-begin,
        original_native_parent_unchanged=True,source_native_sha256=sha(SOURCE/(opt+'-fill-direct.bin')),
        source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(__file__).with_name('science03_endpoint_continuation.py')),
        owner_sha256=sha(Path(__file__).with_name('science03_endpoint_history.py')),
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(prefix+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result.get(k) for k in ('status','optimization','steps','source_order','seconds','endpoint','reason','failed_step','work','guard_margins')}))
    print(json.dumps(dict(proposal_work=[t['info']['work'] for t in trace])))


if __name__=='__main__':
    if len(sys.argv) in (3,4):child(sys.argv[1],*map(int,sys.argv[2:]))
    else:
        for n,ns in ((1,8),(2,8),(4,8),(8,8),(16,8),(16,16),(16,32)):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(n),str(ns)],capture_output=True,text=True,timeout=20)
                prefix=f'{opt}-{n}'+(f'-source{ns}' if ns!=8 else '')
                (RAW/(prefix+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
