"""Actual active water followup, rollback/retry, cold continuation and own cycle."""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_continued_active_native import ContinuedOwner,ContinuedSession
from science03_active_release_native import ActiveReleaseOwner,ActiveSession
from science03_closed_fill_phase import PhaseSession
from science03_coupled_path import WorkLimit
from science03_contact_memory import encoded
from run_science03_active_release_native import RAW as SOURCE
from run_science03_closed_fill_phase import setup
from run_science03_active_continuation import RAW as PREVIOUS
from run_science03 import sha

RAW=PREVIOUS.parent/'continued-active-native';RAW.mkdir(exist_ok=True)


def refused(function):
    try:function()
    except (ValueError,TypeError,KeyError):return True
    raise AssertionError('Invalid native/proposal accepted')


def memory(owner,s):
    used,tick=owner.reference.budget(20000);owner.validate(s,tick)
    samples=[]
    for f in (0.,1e-6,.01,.25,.5,.75,1.):
        samples.append(dict(f=f,reference=owner.value_fraction(s,f,tick)))
    return dict(samples=samples,work=used[0],activation=s.activation_time,
        closed_reference=s.previous.parent.closed.theory,
        physical_previous_sha256=hashlib.sha256(encoded(asdict(s.previous))).hexdigest(),
        previous_saturated_physical_birth_frames=len(s.previous.parent.wet_saturated),
        nonlinear_midpoint_difference=owner.value_fraction(s,.5,tick)-(s.source.reference0+s.source.reference1)/2)


def child(opt,mode):
    begin=time.monotonic();parent,unsaturated=setup(opt);first=ActiveReleaseOwner(parent);owner=ContinuedOwner(first)
    old=first.restore((SOURCE/(opt+'-direct-2048.bin')).read_bytes());details={}
    if mode=='cycle':
        phase=PhaseSession(parent,unsaturated);p=phase.propose();filled=phase.commit(p)
        trace=[dict(phase='fill',time=filled.time,work=p[1]['work'],head=filled.head,closed_reference=filled.closed.theory)]
        details['initial_native_sha256']=hashlib.sha256(parent.water.native(unsaturated)).hexdigest()
        for _ in range(2):
            p=phase.propose(phase.state.time+1/2048);state=phase.commit(p)
            trace.append(dict(phase='saturated',time=state.time,work=p[1]['work'],head=state.head,exchange=p[1]['exchange'],closed_reference=state.closed.theory))
        active=ActiveSession(first,phase.state);p=active.propose(active.state.time+1/2048);old=active.commit(p)
        trace.append(dict(phase='new_activation',time=old.time,work=p[1]['work'],head=old.head,active_reference=old.epoch.reference,activation_time=old.epoch.begin))
        (RAW/(opt+'-cycle-first-active.bin')).write_bytes(first.native(old))
        session=ContinuedSession(owner,old);p=session.propose(old.time+1/2048);state=session.commit(p)
        trace.append(dict(phase='same_activation_continuation',time=state.time,work=p[1]['work'],head=state.head,active_reference=state.active_reference,activation_time=state.activation_time))
        assert state.activation_time==old.epoch.begin and len(state.previous.parent.wet_saturated)==2
        assert state.previous.parent.closed==filled.closed
        details.update(trace=trace,all_proposals_within20k=all(t['work']<=20000 for t in trace),
            closed_history_unchanged=True,positive_saturated_followups=2,original_activation_preserved=True,
            memory=memory(owner,state),followup_info=p[1])
        (RAW/(opt+'-cycle.bin')).write_bytes(session.bytes())
        (RAW/(opt+'-cycle-memory.json')).write_text(json.dumps(details['memory'],indent=2)+'\n')
    elif mode=='cycle-cold':
        old=first.restore((RAW/(opt+'-cycle-first-active.bin')).read_bytes());session=ContinuedSession(owner,old)
        p=session.propose(old.time+1/2048);state=session.commit(p)
        assert session.bytes()==(RAW/(opt+'-cycle.bin')).read_bytes()
        assert memory(owner,state)==json.loads((RAW/(opt+'-cycle-memory.json')).read_text())
        details.update(actual_cycle_cold_water_followup_exact=True,all_source_and_physical_memory_exact=True,info=p[1])
    else:
        denominator=2048 if mode=='direct-2048' else 4096
        session=ContinuedSession(owner,old);before=session.bytes()
        if mode=='reject':
            try:session.propose(old.time+1/2048,cap=2000)
            except WorkLimit as exc:
                details['real_continuation_refusal']=dict(reason=str(exc),work=exc.work,rate_queries=exc.rate_queries,
                    age_queries=exc.age_queries,active_progress=exc.active_progress)
                assert exc.rate_queries>0 and exc.active_progress['existing_reference']>0
            else:raise AssertionError('Expected genuine active continuation refusal')
            assert session.bytes()==before;details['rollback_native_exact']=True
        p=session.propose(old.time+1/denominator);assert session.bytes()==before
        state=session.commit(p);data=session.bytes();assert refused(lambda:session.commit(p))
        foreign=ContinuedSession(owner,old);assert refused(lambda:foreign.commit(p))
        altered=list(p);altered[1]=dict(p[1],work=1);assert refused(lambda:foreign.commit(tuple(altered)))
        assert owner.restore(data)==state
        expected=json.loads((PREVIOUS/(f'{opt}-24-16-{denominator}-result.json')).read_text())['state']
        assert all(getattr(state,k)==expected[k] for k in ('time','head','theta','matrix','macro','boundary','inflow','exchange','activation_time','active_reference'))
        assert state.previous==old
        details.update(info=p[1],native_sha256=hashlib.sha256(data).hexdigest(),previous_physical_state_unchanged=True,
            original_activation_preserved=state.activation_time==old.epoch.begin,proposal_atomicity_and_consumption_pass=True)
        if mode in ('direct-2048','direct-4096'):
            (RAW/(opt+'-'+mode+'.bin')).write_bytes(data)
            (RAW/(opt+'-'+mode+'-memory.json')).write_text(json.dumps(memory(owner,state),indent=2)+'\n')
        if mode=='reject':
            assert data==(RAW/(opt+'-direct-4096.bin')).read_bytes();details['direct_smaller_retry_exact']=True
        if mode=='cold':
            assert data==(RAW/(opt+'-direct-4096.bin')).read_bytes()
            assert memory(owner,state)==json.loads((RAW/(opt+'-direct-4096-memory.json')).read_text())
            details['actual_fresh_process_cold_water_followup_exact']=True
            def forged(edit):
                v=json.loads(data[40:]);edit(v);body=encoded(v)
                return owner.tag+hashlib.sha256(body).digest()+body
            edits={
                'missing_activation':lambda v:v['state'].pop('activation_time'),
                'reset_activation':lambda v:v['state'].update(activation_time=old.time),
                'zero_active_counter':lambda v:v['state'].update(active_reference=0.),
                'changed_source_counter':lambda v:v['state']['source'].update(reference1=0.),
                'reset_source_birth_reference':lambda v:v['state']['source'].update(reference0=0.),
                'changed_source_birth':lambda v:v['state']['source'].update(begin=old.time-1e-5),
                'changed_geometry':lambda v:v['state']['source'].update(left=old.macro/.05-1e-5),
                'missing_previous_physical_history':lambda v:v['state'].pop('previous'),
                'revived_closed_reference':lambda v:v['state'].update(active_reference=old.parent.closed.theory),
                'changed_closed_history':lambda v:v['state']['previous']['parent']['closed'].update(theory=0.),
                'changed_boundary_ledger':lambda v:v['state'].update(boundary=state.boundary+1e-5),
                'changed_phase':lambda v:v['state'].update(phase='SATURATED'),
                'missing_phase':lambda v:v['state'].pop('phase')}
            controls=[]
            for name,edit in edits.items():
                changed=forged(edit);assert changed!=data;assert refused(lambda:owner.restore(changed)),name;controls.append(name)
            assert refused(lambda:owner.restore(before));controls.append('foreign_first_active_codec')
            damaged=bytearray(data);damaged[-1]^=1;assert refused(lambda:owner.restore(bytes(damaged)));controls.append('damaged_checksum')
            details['negative_native_controls']=controls
    result=dict(status='SELECTED_ACTUAL_CONTINUED_ACTIVE_NATIVE_CONTROL_PASSED',optimization=opt,mode=mode,seconds=time.monotonic()-begin,
        details=details,source_native_sha256=sha(SOURCE/(opt+'-direct-2048.bin')),source_sha256=sha(Path(__file__)),
        kernel_sha256=sha(Path(__file__).with_name('science03_continued_active_native.py')),
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(opt+'-'+mode+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,mode=mode,seconds=result['seconds'],status=result['status'],
        work=details.get('info',{}).get('work'),refusal=details.get('real_continuation_refusal'),trace=details.get('trace'))))


if __name__=='__main__':
    if len(sys.argv)==3:child(*sys.argv[1:])
    else:
        for mode in ('direct-2048','direct-4096','reject','cold','cycle','cycle-cold'):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,mode],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+mode+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
