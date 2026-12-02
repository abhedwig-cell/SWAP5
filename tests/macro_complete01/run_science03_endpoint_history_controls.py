"""Actual budget refusal, source-bound native cold steps and foreign controls."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from decimal import Decimal as D
from audit_science03_active_reference_error import gauss
from science03_coupled_path import WorkLimit
from science03_endpoint_history import EndpointOwner
from science03_flat_active_history import FlatOwner,FlatSession
from run_science03_closed_fill_phase import setup
from run_science03_endpoint_history import RAW
from run_science03_flat_time_refinement import RAW as LEGACY
from run_science03 import sha


def refused(call):
    try:call()
    except (ValueError,TypeError,KeyError,OverflowError,WorkLimit):return True
    return False


def child(opt,mode):
    begin=time.monotonic();parent,_=setup(opt);ns=32 if mode=='cold32' else 8
    owner=EndpointOwner(parent,None if ns==8 else gauss(ns));n=16 if ns==32 else 8;middle=n//2
    prefix=f'{opt}-{n}'+(f'-source{ns}' if ns!=8 else '')
    old=owner.restore((RAW/(prefix+f'-step{middle}.bin')).read_bytes());session=FlatSession(owner,old)
    target=old.epoch.begin+1/1024;details={}
    if mode.startswith('cold'):
        works=[]
        for step in range(middle+1,n+1):
            p=session.propose(old.epoch.begin+(target-old.epoch.begin)*step/n);session.commit(p);works.append(p[1]['work'])
        assert session.bytes()==(RAW/(prefix+f'-step{n}.bin')).read_bytes()
        details=dict(actual_fresh_process_remaining_water_steps_exact=True,remaining_steps=n-middle,
            complete_source_and_physical_history_exact=True,original_activation_preserved=session.state.epoch.begin==old.epoch.begin,work=works)
    elif mode=='transactions':
        before=session.bytes();end=old.epoch.begin+(target-old.epoch.begin)*(middle+1)/n
        try:session.propose(end,cap=1000)
        except WorkLimit as exc:
            assert exc.work==1001 and exc.rate_queries>0 and exc.age_queries>0
            details['real_budget_refusal']=dict(reason=str(exc),work=exc.work,rate_queries=exc.rate_queries,age_queries=exc.age_queries)
        else:raise AssertionError('Expected real source/contact work refusal')
        assert session.bytes()==before;details['rollback_native_exact']=True
        p=session.propose(end);assert session.bytes()==before
        foreign=FlatSession(owner,old);assert refused(lambda:foreign.commit(p))
        changed=list(p);changed[1]=dict(p[1],work=1);assert refused(lambda:session.commit(tuple(changed)))
        factor=owner.reference.seed.calibration['factor'];owner.reference.seed.calibration['factor']=factor+.01
        try:assert refused(lambda:session.commit(p))
        finally:owner.reference.seed.calibration['factor']=factor
        assert session.bytes()==before;session.commit(p);assert refused(lambda:session.commit(p))
        assert session.bytes()==(RAW/(prefix+f'-step{middle+1}.bin')).read_bytes()
        details.update(valid_retry_native_exact_to_direct=True,foreign_altered_changed_physics_and_consumed_refused=True,work=p[1]['work'])
    elif mode=='native':
        data=session.bytes()
        def forged(edit):
            v=json.loads(data[40:]);edit(v);body=json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=True).encode()
            return owner.tag+hashlib.sha256(body).digest()+body
        edits={
            'missing_activation':lambda v:v['state']['epoch'].pop('begin'),
            'changed_activation':lambda v:v['state']['epoch'].update(begin=old.epoch.begin-1e-4),
            'wrong_activation_theta':lambda v:v['state']['epoch'].update(theta_activation=old.theta),
            'zeroed_reference':lambda v:v['state']['epoch'].update(reference=0.),
            'nonfinite_reference':lambda v:v['state']['epoch'].update(reference=float('nan')),
            'missing_physical_history':lambda v:v['state'].pop('parent'),
            'changed_closed_total':lambda v:v['state']['parent']['closed'].update(theory=0.),
            'changed_birth_geometry':lambda v:v['state']['epoch']['births'][-1].update(right=old.macro/.05+1e-4),
            'changed_birth_time':lambda v:v['state']['epoch']['births'][-1].update(begin=old.time-1e-5),
            'changed_exchange':lambda v:v['state']['epoch']['births'][-1].update(exchange=1e-4),
            'changed_boundary':lambda v:v['state']['epoch']['births'][-1].update(boundary=1e-4),
            'removed_frames':lambda v:v['state']['epoch'].update(births=[]),
            'obsolete_per_frame_reference':lambda v:v['state']['epoch']['births'][-1].update(reference1=old.epoch.reference),
            'wrong_actual_water_time_rule':lambda v:v['identity'].update(actual_water_temporal_rule='Average linear path')}
        controls=[]
        for name,edit in edits.items():
            assert refused(lambda:owner.restore(forged(edit))),name;controls.append(name)
        assert refused(lambda:EndpointOwner(parent,gauss(16)).restore(data));controls.append('wrong_active_source_quadrature')
        assert refused(lambda:FlatOwner(parent).restore(data));controls.append('foreign_endpoint_format_to_integrated_owner')
        legacy=(LEGACY/(opt+'-8-step4.bin')).read_bytes();assert refused(lambda:owner.restore(legacy));controls.append('foreign_integrated_format_to_endpoint_owner')
        damaged=bytearray(data);damaged[-1]^=1;assert refused(lambda:owner.restore(bytes(damaged)));controls.append('damaged_checksum')
        assert owner.native(owner.restore(data))==data
        details=dict(native_roundtrip_exact=True,negative_controls=controls)
    elif mode=='reference':
        build=json.loads((RAW/(opt+'-reference-build.json')).read_text())
        assert sha(build['executable'])==build['executable_sha256']
        lines=(RAW/(opt+'-2-step2-reference-input.txt')).read_text().splitlines();controls={}
        for name in ('broken_chronology','nonmonotone_partial_clock','older_not_wholly_Darcy'):
            changed=list(lines)
            if name=='broken_chronology':
                row=changed[3].split();row[0]=str(D(row[0])+D('1e-8'));changed[3]=' '.join(row)
                expected='Raw chronological material continuity'
            elif name=='nonmonotone_partial_clock':
                ts=D(changed[0].split()[10]);row=changed[3].split();row[3]=str(ts-(ts-D(row[2]))/1000);changed[3]=' '.join(row)
                expected='Raw partial common clock monotonicity unresolved'
            else:
                row=changed[0].split();row[0]='1000';changed[0]=' '.join(row);expected='Endpoint previous material not wholly Darcy'
            path=RAW/(opt+'-negative-'+name+'-input.txt');path.write_text('\n'.join(changed)+'\n')
            r=subprocess.run([build['executable'],str(path)],capture_output=True,text=True,timeout=20)
            assert r.returncode!=0 and expected in r.stderr,(name,r.stdout,r.stderr)
            raw=dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,expected_reason=expected,input_sha256=sha(path))
            (RAW/(opt+'-negative-'+name+'-native.json')).write_text(json.dumps(raw,indent=2)+'\n')
            controls[name]=dict(refused=True,expected_reason=expected)
        details=dict(independent_assumption_negative_controls=controls)
    elif mode=='legacy':
        counts=[]
        for k,order in ((2,8),(4,8),(8,8),(16,8),(16,16),(16,32)):
            prior=FlatOwner(parent,None if order==8 else gauss(order));label=f'{opt}-{k}'+(f'-source{order}' if order!=8 else '')
            data=(LEGACY/(label+f'-step{k}.bin')).read_bytes();state=prior.restore(data)
            assert prior.native(state)==data;counts.append(dict(steps=k,source_nodes=order,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
        details=dict(original_integrated_boundary_owner_all_saved_histories_still_exact=True,contexts=counts)
    else:raise ValueError(mode)
    result=dict(status='SELECTED_ENDPOINT_HISTORY_CONTROL_PASSED',optimization=opt,mode=mode,seconds=time.monotonic()-begin,
        details=details,source_sha256=sha(Path(__file__)),owner_sha256=sha(Path(__file__).with_name('science03_endpoint_history.py')),
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(opt+'-'+mode+'-control.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','optimization','mode','seconds','details')}))


if __name__=='__main__':
    if len(sys.argv)==3:child(*sys.argv[1:])
    else:
        for mode in ('transactions','native','cold8','cold32','legacy','reference'):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,mode],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+mode+'-control-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
