"""Flat history cold continuation, actual refusal and source-bound transactions."""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from audit_science03_active_reference_error import gauss
from science03_flat_active_history import FlatOwner,FlatSession
from science03_coupled_path import WorkLimit
from science03_temporal_invariant import TemporalInadmissible
from run_science03_flat_time_refinement import RAW
from run_science03_closed_fill_phase import setup
from run_science03 import sha


def refused(function):
    try:function()
    except (ValueError,TypeError,KeyError):return True
    raise AssertionError('Invalid native/proposal accepted')


def child(opt,mode):
    begin=time.monotonic();parent,_=setup(opt);source_order=32 if mode=='cold32' else 8
    owner=FlatOwner(parent,None if source_order==8 else gauss(source_order))
    n=16 if source_order==32 else 8;middle=n//2
    prefix=f'{opt}-{n}'+(f'-source{source_order}' if source_order!=8 else '')
    source_path=RAW/(prefix+f'-step{middle}.bin');old=owner.restore(source_path.read_bytes());session=FlatSession(owner,old)
    target=old.epoch.begin+1/1024;details={}
    if mode=='temporal':
        initial=old.parent;session=FlatSession(owner,initial);before=session.bytes()
        try:session.propose(initial.time+1/1024)
        except TemporalInadmissible as exc:
            details['real_normal_budget_temporal_refusal']=dict(reason=str(exc),work=exc.work,trial_head=exc.trial_head,proof=exc.temporal_proof)
        else:raise AssertionError('Incompatible flat large time path accepted')
        assert session.bytes()==before;details['rollback_native_exact']=True
        p=session.propose(initial.time+1/2048);session.commit(p)
        assert session.bytes()==(RAW/(opt+'-2-step1.bin')).read_bytes()
        details['direct_smaller_retry_exact']=True
    elif mode.startswith('cold'):
        works=[]
        for step in range(middle+1,n+1):
            p=session.propose(old.epoch.begin+(target-old.epoch.begin)*step/n);session.commit(p);works.append(p[1]['work'])
        expected=(RAW/(prefix+f'-step{n}.bin')).read_bytes()
        assert session.bytes()==expected and owner.restore(expected)==session.state
        details=dict(actual_fresh_process_remaining_water_steps_exact=True,remaining_steps=n-middle,work=works,
            all_physical_and_source_history_exact=True,original_activation_preserved=session.state.epoch.begin==old.epoch.begin)
    elif mode=='transactions':
        before=session.bytes();end=old.epoch.begin+(target-old.epoch.begin)*(middle+1)/n
        try:session.propose(end,cap=2000)
        except WorkLimit as exc:
            details['real_refusal']=dict(reason=str(exc),work=exc.work,rate_queries=exc.rate_queries,age_queries=exc.age_queries)
        else:raise AssertionError('Expected actual work-budget refusal')
        assert session.bytes()==before;details['rollback_native_exact']=True
        p=session.propose(end);assert session.bytes()==before
        foreign=FlatSession(owner,old);assert refused(lambda:foreign.commit(p))
        altered=list(p);altered[1]=dict(p[1],work=1);assert refused(lambda:foreign.commit(tuple(altered)))
        original_factor=owner.reference.seed.calibration['factor']
        owner.reference.seed.calibration['factor']=original_factor+.01
        try:assert refused(lambda:session.commit(p))
        finally:owner.reference.seed.calibration['factor']=original_factor
        assert session.bytes()==before
        state=session.commit(p);assert refused(lambda:session.commit(p))
        assert session.bytes()==(RAW/(prefix+f'-step{middle+1}.bin')).read_bytes()
        details.update(work=p[1]['work'],foreign_altered_changed_physics_and_consumed_proposals_refused=True,
            accepted_native_exact=True)
    elif mode=='native':
        data=session.bytes();v=json.loads(data[40:])
        def forged(edit):
            value=json.loads(data[40:]);edit(value);body=json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=True).encode()
            return owner.tag+hashlib.sha256(body).digest()+body
        edits={
            'missing_activation':lambda v:v['state']['epoch'].pop('begin'),
            'changed_activation':lambda v:v['state']['epoch'].update(begin=old.epoch.begin-1e-4),
            'wrong_activation_theta':lambda v:v['state']['epoch'].update(theta_activation=old.theta),
            'zeroed_reference':lambda v:v['state']['epoch'].update(reference=0.),
            'nonfinite_reference':lambda v:v['state']['epoch'].update(reference=float('nan')),
            'missing_physical_history':lambda v:v['state'].pop('parent'),
            'changed_closed_total':lambda v:v['state']['parent']['closed'].update(theory=0.),
            'changed_birth_theta':lambda v:v['state']['epoch']['births'][-1].update(theta0=.405),
            'changed_birth_geometry':lambda v:v['state']['epoch']['births'][-1].update(right=old.macro/.05+1e-4),
            'changed_birth_time':lambda v:v['state']['epoch']['births'][-1].update(begin=old.time-1e-5),
            'changed_exchange':lambda v:v['state']['epoch']['births'][-1].update(exchange=1e-4),
            'removed_frames':lambda v:v['state']['epoch'].update(births=[]),
            'obsolete_cached_reference_field':lambda v:v['state']['epoch']['births'][-1].update(reference1=old.epoch.reference),
            'missing_phase':lambda v:v['state'].pop('phase')}
        controls=[]
        for name,edit in edits.items():
            changed=forged(edit);assert changed!=data;assert refused(lambda:owner.restore(changed)),name;controls.append(name)
        wrong=FlatOwner(parent,gauss(16));assert refused(lambda:wrong.restore(data));controls.append('wrong_active_source_quadrature')
        damaged=bytearray(data);damaged[-1]^=1;assert refused(lambda:owner.restore(bytes(damaged)));controls.append('damaged_checksum')
        assert owner.native(owner.restore(data))==data
        details=dict(negative_controls=controls,native_roundtrip_exact=True)
    else:raise ValueError(mode)
    result=dict(status='FLAT_HISTORY_CONTROL_PASSED',optimization=opt,mode=mode,seconds=time.monotonic()-begin,
        details=details,source_native_sha256=sha(source_path),source_sha256=sha(Path(__file__)),
        owner_sha256=sha(Path(__file__).with_name('science03_flat_active_history.py')),
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(opt+'-'+mode+'-control.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','mode','seconds','status','details')}))


if __name__=='__main__':
    if len(sys.argv)==3:child(*sys.argv[1:])
    else:
        for mode in ('temporal','transactions','native','cold8','cold32'):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,mode],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+mode+'-control-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
