"""Targeted2/4/8step original-law trajectories to one fixed physical endpoint."""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_flat_active_history import FlatOwner,FlatSession
from audit_science03_active_reference_error import gauss
from science03_coupled_path import WorkLimit
from science03_temporal_invariant import TemporalReleaseOwner,TemporalContinuedOwner
from run_science03_closed_fill_phase import setup,RAW as SOURCE
from run_science03_temporal_invariant import RAW as PREVIOUS
from run_science03 import sha

RAW=PREVIOUS.parent/'flat-time-refinement';RAW.mkdir(exist_ok=True)


def child(opt,n,source_order=8):
    begin=time.monotonic();parent,_=setup(opt);payload=(SOURCE/(opt+'-fill-direct.bin')).read_bytes();old=parent.restore(payload)
    owner=FlatOwner(parent,None if source_order==8 else gauss(source_order));session=FlatSession(owner,old);target=old.time+1/1024;trace=[]
    prefix=f'{opt}-{n}'+(f'-source{source_order}' if source_order!=8 else '')
    try:
        for step in range(1,n+1):
            before=session.bytes();end=old.time+(target-old.time)*step/n
            p=session.propose(end);assert session.bytes()==before;state=session.commit(p)
            data=session.bytes();assert owner.restore(data)==state
            (RAW/(prefix+f'-step{step}.bin')).write_bytes(data)
            entry=dict(step=step,time=state.time,head=state.head,matrix=state.matrix,macro=state.macro,
                boundary=state.boundary,exchange=state.exchange,reference=state.epoch.reference,work=p[1]['work'],info=p[1],
                native_sha256=hashlib.sha256(data).hexdigest())
            trace.append(entry)
        result=dict(status='FLAT_ORIGINAL_LAW_TIME_TRAJECTORY_PASSED_PENDING_INDEPENDENT_QUALIFICATION',trace=trace)
        if n==2:
            legacy_owner=TemporalContinuedOwner(TemporalReleaseOwner(parent));legacy=legacy_owner.restore((PREVIOUS/(opt+'-next.bin')).read_bytes())
            changes={k:getattr(session.state,k)-getattr(legacy,k) for k in ('time','head','theta','matrix','macro','boundary','inflow','exchange')}
            assert max(map(abs,changes.values()))<2e-14
            result['legacy_two_step_physical_differences']=changes
            result['canonical_counter_difference_from_recentered_counter']=session.state.epoch.reference-legacy.active_reference
        result['endpoint']=dict(time=session.state.time,head=session.state.head,theta=session.state.theta,matrix=session.state.matrix,
            macro=session.state.macro,boundary=session.state.boundary,inflow=session.state.inflow,exchange=session.state.exchange,
            active_reference=session.state.epoch.reference,activation_time=session.state.epoch.begin)
    except WorkLimit as exc:
        result=dict(status='REFUSED',reason=str(exc),trace=trace,failed_step=len(trace)+1,work=getattr(exc,'work',None),
            guard_margins=getattr(exc,'guard_margins',None))
    assert parent.native(old)==payload
    result.update(optimization=opt,steps=n,source_order=source_order,target=target,seconds=time.monotonic()-begin,host_initial_native_unchanged=True,
        source_native_sha256=sha(SOURCE/(opt+'-fill-direct.bin')),source_sha256=sha(Path(__file__)),
        owner_sha256=sha(Path(__file__).with_name('science03_flat_active_history.py')),
        kernel_sha256=sha(Path(__file__).with_name('science03_general_active_continuation.py')),
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(prefix+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result.get(k) for k in ('optimization','steps','source_order','seconds','status','reason','failed_step','endpoint')}))
    print(json.dumps(dict(work=[t['work'] for t in trace],guard_margins=result.get('guard_margins'))))


if __name__=='__main__':
    if len(sys.argv) in (3,4):child(sys.argv[1],*map(int,sys.argv[2:]))
    else:
        for n in (2,4,8):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(n)],capture_output=True,text=True,timeout=20)
                (RAW/(f'{opt}-{n}-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
