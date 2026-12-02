"""Bounded selected phase closure, actual refusal and own cold continuation."""
from dataclasses import asdict,replace
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_closed_fill_phase import ClosedFillOwner,PhaseSession
from science03_coupled_path import WorkLimit
from science03_contact_memory import encoded
from science03_split_time_water import SplitTimeWater
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as SOURCE
from run_science03_partition_root import RAW as PREVIOUS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'closed-fill-phase';RAW.mkdir(exist_ok=True)


def setup(opt):
    case=json.loads((SOURCE/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    old=model.restore((SOURCE/(opt+'-final.bin')).read_bytes())
    return ClosedFillOwner(model),old


def reject(function):
    try:function()
    except (ValueError,TypeError,KeyError):return True
    raise AssertionError('Invalid native/proposal accepted')


def child(opt,mode):
    begin=time.monotonic();owner,old=setup(opt);session=PhaseSession(owner,old)
    details={}
    if mode.startswith('fill'):
        before=session.bytes()
        if mode=='fill-reject':
            try:session.propose(cap=19400)
            except WorkLimit as exc:
                details['real_budget_refusal']=dict(reason=str(exc),work=exc.work,stage=exc.phase_stage,progress=exc.contact_progress)
            else:raise AssertionError('Expected late active fill-budget refusal')
            assert session.bytes()==before;details['rollback_native_exact']=True
        proposal=session.propose();assert session.bytes()==before
        state=session.commit(proposal);info=proposal[1]
        assert reject(lambda:session.commit(proposal))
        data=session.bytes();(RAW/(opt+'-'+mode+'.bin')).write_bytes(data)
        assert owner.restore(data)==state
        if mode=='fill-reject':assert data==(RAW/(opt+'-fill-direct.bin')).read_bytes()
        details.update(work=info['work'],info=info,native_sha256=hashlib.sha256(data).hexdigest(),
            accepted_host_unchanged_before_commit=True,repeated_commit_rejected=True)
    else:
        data=(RAW/(opt+'-fill-direct.bin')).read_bytes();state=owner.restore(data);session=PhaseSession(owner,state)
        if mode=='saturated':
            before=session.bytes();large=state.time+1/1024
            try:session.propose(large,cap=180)
            except WorkLimit as exc:
                details['real_budget_refusal']=dict(reason=str(exc),work=exc.work,stage=exc.phase_stage,progress=exc.contact_progress)
            else:raise AssertionError('Expected active saturated trial budget refusal')
            assert before==session.bytes();details['rollback_native_exact']=True
            end=state.time+1/2048;p=session.propose(end);normal=session.commit(p)
            fresh_owner,_=setup(opt);fresh=PhaseSession(fresh_owner,fresh_owner.restore(data))
            direct=fresh.commit(fresh.propose(end))
            assert session.bytes()==fresh.bytes();details['direct_smaller_retry_exact']=True
            foreign=PhaseSession(owner,state);assert reject(lambda:foreign.commit(p))
            altered=list(p);altered[1]=dict(p[1],exchange=1.);assert reject(lambda:foreign.commit(tuple(altered)))
            # Independent path quadrature evaluates actual algebraic Darcy and
            # boundary at every point, rather than asserting J=-B again.
            from audit_science03_active_reference_error import gauss
            dt=normal.time-state.time;B=J=0.;used=[0]
            def tick():used[0]+=1
            for x,w in gauss(24):
                z=state.macro/.05+(normal.macro-state.macro)/.05*(x+1)/2
                _,b,j=owner.hydraulic(z,tick);B+=dt*w*b/2;J+=dt*w*j/2
            assert max(abs(B-p[1]['boundary']),abs(J-p[1]['exchange']))<2e-14
            details.update(info=p[1],independent_boundary=B,independent_Darcy=J,independent_quadrature_work=used[0],
                native_sha256=hashlib.sha256(session.bytes()).hexdigest(),foreign_and_altered_commit_rejected=True)
            (RAW/(opt+'-saturated-first.bin')).write_bytes(session.bytes())
            p2=session.propose(normal.time+1/2048);session.commit(p2)
            (RAW/(opt+'-saturated-second.bin')).write_bytes(session.bytes())
            details['second_info']=p2[1]
        elif mode=='cold':
            first=session.commit(session.propose(state.time+1/2048))
            assert session.bytes()==(RAW/(opt+'-saturated-first.bin')).read_bytes()
            session.commit(session.propose(first.time+1/2048))
            assert session.bytes()==(RAW/(opt+'-saturated-second.bin')).read_bytes()
            details['fresh_process_both_followups_native_exact']=True
            details['closed_epoch_unchanged']=session.state.closed==state.closed
            details['physical_wet_frames']=len(session.state.wet_saturated)
            details['inventories']={k:getattr(session.state,k) for k in ('matrix','macro','boundary','inflow','exchange')}
            checks=[]
            def forged(change):
                value=json.loads(data[40:]);change(value);body=encoded(value)
                return owner.tag+hashlib.sha256(body).digest()+body
            edits={
                'missing_closed_epoch':lambda v:v['state'].pop('closed'),
                'missing_phase':lambda v:v['state'].pop('phase'),
                'missing_active_reference':lambda v:v['state'].pop('active_reference'),
                'missing_active_epoch':lambda v:v['state'].pop('active_epoch'),
                'missing_theoretical_total':lambda v:v['state']['closed'].pop('theory'),
                'changed_theoretical_total':lambda v:v['state']['closed'].update(theory=state.closed.theory+1e-10),
                'false_active_epoch':lambda v:v['state'].update(active_epoch=state.time),
                'nonzero_active_reference':lambda v:v['state'].update(active_reference=1e-5),
                'changed_wet_birth':lambda v:v['state']['closed']['history']['future'][-1].update(begin=old.time+1e-5),
                'changed_exchange':lambda v:v['state'].update(exchange=state.exchange+1e-5),
                'changed_identity':lambda v:v['identity']['forcing'].update(inflow=.051),
                'wrong_phase':lambda v:v['state'].update(phase='ABSORBING'),
                'nonfinite_counter':lambda v:v['state']['closed'].update(theory=float('nan'))}
            for name,edit in edits.items():
                assert reject(lambda:owner.restore(forged(edit)));checks.append(name)
            assert reject(lambda:owner.restore((SOURCE/(opt+'-final.bin')).read_bytes()));checks.append('foreign_codec')
            damaged=bytearray(data);damaged[-1]^=1;assert reject(lambda:owner.restore(bytes(damaged)));checks.append('damaged_checksum')
            details['negative_native_controls']=checks
        else:raise ValueError(mode)
    result=dict(status='SELECTED_PHASE_CONTROL_PASSED',optimization=opt,mode=mode,seconds=time.monotonic()-begin,
        details=details,source_native_sha256=sha(SOURCE/(opt+'-final.bin')),source_sha256=sha(Path(__file__)),
        kernel_sha256=sha(Path(__file__).with_name('science03_closed_fill_phase.py')),
        production_changed=False,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(opt+'-'+mode+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,mode=mode,seconds=result['seconds'],status=result['status'],
        work=details.get('work'),refusal=details.get('real_budget_refusal'))))


if __name__=='__main__':
    if len(sys.argv)==3:child(*sys.argv[1:])
    else:
        for mode in ('fill-direct','fill-reject','saturated','cold'):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,mode],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+mode+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
