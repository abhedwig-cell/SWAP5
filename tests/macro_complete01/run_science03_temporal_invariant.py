"""Actual full-budget temporal refusal, exact retry, version binding and cold step."""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_temporal_invariant import TemporalReleaseOwner,TemporalContinuedOwner,TemporalInadmissible,temporal_proof
from science03_active_release_native import ActiveReleaseOwner,ActiveSession
from science03_continued_active_native import ContinuedOwner,ContinuedSession
from science03_contact_memory import encoded
from run_science03_closed_fill_phase import setup,RAW as CLOSED
from run_science03_active_release_native import RAW as PREVIOUS_FIRST
from run_science03_continued_active_native import RAW as PREVIOUS_NEXT
from run_science03 import sha

RAW=PREVIOUS_NEXT.parent/'temporal-invariant';RAW.mkdir(exist_ok=True)


def reject(function):
    try:function()
    except ValueError as exc:return str(exc)
    raise AssertionError('Expected native/proposal refusal')


def child(opt,mode):
    begin=time.monotonic();parent,_=setup(opt);old=parent.restore((CLOSED/(opt+'-fill-direct.bin')).read_bytes())
    first=TemporalReleaseOwner(parent);continued=TemporalContinuedOwner(first);details={}
    if mode=='direct':
        session=ActiveSession(first,old);p=session.propose(old.time+1/2048);state=session.commit(p)
        legacy=ActiveReleaseOwner(parent).restore((PREVIOUS_FIRST/(opt+'-direct-2048.bin')).read_bytes())
        assert asdict(state)==asdict(legacy)
        (RAW/(opt+'-first.bin')).write_bytes(session.bytes());details['first_info']=p[1]
        next_session=ContinuedSession(continued,state);p=next_session.propose(state.time+1/2048);end=next_session.commit(p)
        legacy_next=ContinuedOwner(ActiveReleaseOwner(parent)).restore((PREVIOUS_NEXT/(opt+'-direct-2048.bin')).read_bytes())
        assert asdict(end)==asdict(legacy_next)
        (RAW/(opt+'-next.bin')).write_bytes(next_session.bytes());details['next_info']=p[1]
        details['all_physical_source_and_water_fields_exactly_unchanged']=True
        used,tick=first.reference.budget(20000);details['continuous_proof']=temporal_proof(parent,old,end.time,tick)
        details['independent_proof_assessment_work']=used[0]
    elif mode=='refusal':
        session=ActiveSession(first,old);before=session.bytes()
        try:session.propose(old.time+1/1024)
        except TemporalInadmissible as exc:
            details['real_full_budget_temporal_refusal']=dict(reason=str(exc),work=exc.work,trial_head=exc.trial_head,
                continuous_proof=exc.temporal_proof,rate_queries=exc.rate_queries,age_queries=exc.age_root_queries,active_progress=exc.active_progress)
            assert exc.work<=20000 and exc.rate_queries>0 and exc.active_progress['active_counter']>0
        else:raise AssertionError('Temporally incompatible full proposal accepted')
        assert session.bytes()==before;details['rollback_native_exact']=True
        p=session.propose(old.time+1/2048);session.commit(p)
        assert session.bytes()==(RAW/(opt+'-first.bin')).read_bytes();details['direct_smaller_retry_exact']=True
        next_session=ContinuedSession(continued,session.state);p=next_session.propose(session.state.time+1/2048);next_session.commit(p)
        assert next_session.bytes()==(RAW/(opt+'-next.bin')).read_bytes();details['retry_then_followup_exact']=True
        details['retry_info']=p[1]
    elif mode=='cold':
        state=first.restore((RAW/(opt+'-first.bin')).read_bytes());session=ContinuedSession(continued,state)
        p=session.propose(state.time+1/2048);end=session.commit(p)
        assert session.bytes()==(RAW/(opt+'-next.bin')).read_bytes()
        assert continued.restore(session.bytes())==end
        details.update(actual_cold_water_followup_exact=True,original_activation_preserved=end.activation_time==state.epoch.begin,info=p[1])
    elif mode=='native-controls':
        legacy=ActiveReleaseOwner(parent).restore((PREVIOUS_FIRST/(opt+'-direct-1024.bin')).read_bytes())
        body=encoded(dict(identity=first.identity(),state=asdict(legacy)))
        forged=first.tag+hashlib.sha256(body).digest()+body
        reason=reject(lambda:first.restore(forged));assert 'temporal' in reason.lower()
        details['large_path_cannot_be_published_via_reencoded_native']=reason
        details['foreign_first_codec_refused']=reject(lambda:first.restore((PREVIOUS_FIRST/(opt+'-direct-2048.bin')).read_bytes()))
        details['foreign_continued_codec_refused']=reject(lambda:continued.restore((PREVIOUS_NEXT/(opt+'-direct-2048.bin')).read_bytes()))
        data=(RAW/(opt+'-first.bin')).read_bytes();v=json.loads(data[40:]);v['identity'].pop('temporal_contract');body=encoded(v)
        changed=first.tag+hashlib.sha256(body).digest()+body
        details['missing_temporal_binding_refused']=reject(lambda:first.restore(changed))
        assert first.native(first.restore(data))==data
    else:raise ValueError(mode)
    result=dict(status='SELECTED_TEMPORAL_ADMISSIBILITY_CONTROL_PASSED',optimization=opt,mode=mode,seconds=time.monotonic()-begin,
        details=details,source_native_sha256=sha(CLOSED/(opt+'-fill-direct.bin')),source_sha256=sha(Path(__file__)),
        kernel_sha256=sha(Path(__file__).with_name('science03_temporal_invariant.py')),
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(opt+'-'+mode+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,mode=mode,seconds=result['seconds'],status=result['status'],
        refusal=details.get('real_full_budget_temporal_refusal'))))


if __name__=='__main__':
    if len(sys.argv)==3:child(*sys.argv[1:])
    else:
        for mode in ('direct','refusal','cold','native-controls'):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,mode],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+mode+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
