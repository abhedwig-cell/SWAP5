"""First active epoch checkpoint, real refusal, smaller retry and cold memory."""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_active_release_native import ActiveReleaseOwner,ActiveSession
from science03_contact_memory import encoded
from science03_coupled_path import WorkLimit
from run_science03_closed_fill_phase import setup,RAW as SOURCE
from run_science03_integrated_release import RAW as PREVIOUS
from run_science03 import sha

RAW=PREVIOUS.parent/'active-release-native';RAW.mkdir(exist_ok=True)


def refused(function):
    try:function()
    except (ValueError,TypeError,KeyError):return True
    raise AssertionError('Invalid native/proposal accepted')


def memory(owner,s):
    used,tick=owner.reference.budget(20000);owner.validate(s,tick);b=s.epoch.births[0]
    samples=[]
    for f in (0.,1e-6,.01,.25,.5,.75,1.):
        t=b.begin+(b.end-b.begin)*f
        samples.append(dict(time=t,active_reference=owner.birth_reference(s,t,tick)))
    inherited=[];parent=s.parent
    for cohort in parent.closed.history.anchor.cohorts:
        x=(cohort.left+cohort.right)/2
        inherited.append(dict(physical_birth=cohort.born(x),physical_age=s.time-cohort.born(x),
            activation_age=s.time-s.epoch.begin,S0_activation=0.,Tbirth_active=0.))
    for frame in parent.closed.history.future:
        birth=frame.born((frame.left+frame.right)/2)
        inherited.append(dict(physical_birth=birth,physical_age=s.time-birth,activation_age=s.time-s.epoch.begin,S0_activation=0.,Tbirth_active=0.))
    return dict(samples=samples,inherited=inherited,closed_reference=parent.closed.theory,work=used[0])


def child(opt,mode):
    begin=time.monotonic();parent,_=setup(opt);old=parent.restore((SOURCE/(opt+'-fill-direct.bin')).read_bytes());owner=ActiveReleaseOwner(parent)
    details={}
    if mode=='cold':
        data=(RAW/(opt+'-direct-2048.bin')).read_bytes();state=owner.restore(data)
        assert owner.native(state)==data
        assert memory(owner,state)==json.loads((RAW/(opt+'-memory.json')).read_text())
        assert asdict(state.parent)==asdict(old)
        details.update(roundtrip_native_exact=True,fresh_process_complete_memory_exact=True,physical_parent_exact=True)
        def forged(edit):
            v=json.loads(data[40:]);edit(v);body=encoded(v)
            return owner.tag+hashlib.sha256(body).digest()+body
        edits={
            'missing_epoch':lambda v:v['state'].pop('epoch'),
            'missing_activation':lambda v:v['state']['epoch'].pop('begin'),
            'changed_activation':lambda v:v['state']['epoch'].update(begin=state.epoch.begin-1e-4),
            'wrong_activation_theta':lambda v:v['state']['epoch'].update(theta_activation=state.theta),
            'missing_active_reference':lambda v:v['state']['epoch'].pop('reference'),
            'zeroed_active_reference':lambda v:v['state']['epoch'].update(reference=0.),
            'revived_closed_reference':lambda v:v['state']['epoch'].update(reference=state.parent.closed.theory),
            'changed_current_birth':lambda v:v['state']['epoch']['births'][0].update(left=state.epoch.inherited_level-1e-4),
            'missing_physical_parent':lambda v:v['state'].pop('parent'),
            'changed_closed_total':lambda v:v['state']['parent']['closed'].update(theory=0.),
            'changed_physical_birth':lambda v:v['state']['parent']['closed']['history']['anchor']['cohorts'][0].update(begin=1e-4),
            'changed_boundary_ledger':lambda v:v['state'].update(boundary=state.boundary+1e-5),
            'changed_phase':lambda v:v['state'].update(phase='SATURATED'),
            'missing_phase':lambda v:v['state'].pop('phase')}
        checks=[]
        for name,edit in edits.items():
            changed=forged(edit);assert changed!=data,('Negative control must change bytes',name)
            assert refused(lambda:owner.restore(changed)),name
            checks.append(name)
        assert refused(lambda:owner.restore((SOURCE/(opt+'-fill-direct.bin')).read_bytes()));checks.append('foreign_codec')
        damaged=bytearray(data);damaged[-1]^=1;assert refused(lambda:owner.restore(bytes(damaged)));checks.append('damaged_checksum')
        details['negative_native_controls']=checks
        # A first-release codec must never silently open a second activation
        # when asked for active water continuation, which is not yet qualified.
        before=owner.native(state)
        try:owner.release(state,state.time+1/2048)
        except WorkLimit as exc:details['unqualified_continuation_refused_without_reset']=str(exc)
        else:raise AssertionError('Active epoch silently reset')
        assert owner.native(state)==before
    else:
        session=ActiveSession(owner,old);before=session.bytes();denominator=1024 if mode=='direct-1024' else 2048
        if mode=='reject':
            try:session.propose(old.time+1/1024,cap=1500)
            except WorkLimit as exc:
                details['real_active_refusal']=dict(reason=str(exc),work=exc.work,rate_queries=exc.rate_queries,
                    age_root_queries=exc.age_root_queries,active_progress=exc.active_progress)
                assert exc.rate_queries>0 and exc.active_progress['active_counter']>0
            else:raise AssertionError('Expected genuine active release refusal')
            assert session.bytes()==before;details['rollback_native_exact']=True
        p=session.propose(old.time+1/denominator);assert session.bytes()==before
        state=session.commit(p);data=session.bytes();info=p[1]
        assert refused(lambda:session.commit(p));foreign=ActiveSession(owner,old);assert refused(lambda:foreign.commit(p))
        altered=list(p);altered[1]=dict(p[1],work=1);assert refused(lambda:foreign.commit(tuple(altered)))
        details.update(info=info,native_sha256=hashlib.sha256(data).hexdigest(),proposal_atomicity_and_consumption_pass=True)
        (RAW/(opt+'-'+mode+'.bin')).write_bytes(data)
        assert owner.restore(data)==state
        expected=json.loads((PREVIOUS/(f'{opt}-24-16-{denominator}-result.json')).read_text())['state']
        assert all(getattr(state,k)==expected[k] for k in ('time','head','theta','matrix','macro','boundary','inflow','exchange'))
        assert state.epoch.reference==expected['active_reference'] and state.parent==old
        if mode=='direct-2048':(RAW/(opt+'-memory.json')).write_text(json.dumps(memory(owner,state),indent=2)+'\n')
        if mode=='reject':
            assert data==(RAW/(opt+'-direct-2048.bin')).read_bytes();details['direct_smaller_retry_exact']=True
    result=dict(status='SELECTED_FIRST_ACTIVE_NATIVE_CONTROL_PASSED',optimization=opt,mode=mode,seconds=time.monotonic()-begin,
        details=details,source_native_sha256=sha(SOURCE/(opt+'-fill-direct.bin')),source_sha256=sha(Path(__file__)),
        kernel_sha256=sha(Path(__file__).with_name('science03_active_release_native.py')),
        active_water_continuation_qualified=False,production_changed=False,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(opt+'-'+mode+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,mode=mode,seconds=result['seconds'],status=result['status'],
        work=details.get('info',{}).get('work'),refusal=details.get('real_active_refusal'))))


if __name__=='__main__':
    if len(sys.argv)==3:child(*sys.argv[1:])
    else:
        for mode in ('direct-1024','direct-2048','reject','cold'):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,mode],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+mode+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
