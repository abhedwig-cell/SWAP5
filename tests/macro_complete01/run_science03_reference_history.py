"""Bounded component-native reconstruction and material reference checks."""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_reference_history import ReferenceOwner
from science03_active_reference_cycle import ActiveCycleModel
from science03_absorption_epoch import core
from science03_original_soil import Soil
from science03_contact_memory import encoded
from science03_coupled_path import WorkLimit
from run_science03_active_reference_cycle import RAW as PREVIOUS
from run_science03_common_contact_reference import SOILS
from run_science03 import RECORD,sha,COMPILER,command
from run_science03_geometry import RES

RAW=PREVIOUS.parent/'reference-history';RAW.mkdir(exist_ok=True)


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-reference-history'
    source=Path(__file__).with_name('science03_reference_history_reference.f90')
    receipt=RAW/(opt+'-build.json')
    if folder.exists():
        value=json.loads(receipt.read_text())
        assert value['source_sha256']==sha(source) and value['compiler_sha256']==sha(COMPILER)
        assert value['executable_sha256']==sha(value['executable'])
        return
    folder.mkdir(exist_ok=False)
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    exe=folder/'reference.exe'
    row=command([COMPILER,*flags,source,'-o',exe],folder)
    result=dict(build=row,flags=flags,source_sha256=sha(source),compiler_sha256=sha(COMPILER),executable=str(exe))
    if row['returncode']==0:result['executable_sha256']=sha(exe)
    (RAW/(opt+'-build.json')).write_text(json.dumps(result,indent=2)+'\n')
    assert row['returncode']==0,row


def parameters(opt):
    soil=Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1)
    calibration=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    return soil,calibration


def cold(opt,path,anchor_hash):
    # No predecessor native payload, source run directory or retained owner
    # enters this fresh process. Only this component payload and normal model
    # parameters/native constitutive library are read.
    model=ReferenceOwner(*parameters(opt),anchor_hash)
    state=model.restore(Path(path).read_bytes());value,info=model.reference(state)
    births=[model.birth_reference(state,len(state.anchor.cohorts)+i,(f.left+f.right)/2)[0] for i,f in enumerate(state.future)]
    print(json.dumps(dict(native_sha256=hashlib.sha256(model.native(state)).hexdigest(),reference=value,births=births,info=info)))


def child(opt):
    begin=time.monotonic();soil,cal=parameters(opt)
    previous=ActiveCycleModel(soil,cal)
    prefix_payload=(PREVIOUS/(opt+'-youngs-prefix.bin')).read_bytes()
    anchor=core(previous.restore(prefix_payload))
    anchor_hash=hashlib.sha256(encoded(asdict(anchor))).hexdigest()
    owner=ReferenceOwner(soil,cal,anchor_hash);state=owner.initial(anchor)
    initial=owner.native(state)
    step=json.loads((PREVIOUS/'refinement-64.json').read_text())['steps'][0]['segments'][0]
    end=step['end'];dt=end-anchor.time
    head=.5-step['integrated_boundary']/(dt*.001)
    theta=soil.evaluate(head)[0];level=step['path_segments'][-1]['z1']
    first,info=owner.extend_prescribed(state,end,theta,level)
    before=owner.native(first)
    actual,_=owner.reference(first)
    diagnostic=json.loads((PREVIOUS.parent/'active-reference-path-defect'/(opt+'-64-result.json')).read_text())
    expected=diagnostic['rows'][0]['reference']
    assert abs(actual-expected)<2e-15,(actual,expected)
    frames=[]
    for f in (.1,.4,.7,1.):
        frame=first.future[0];x=frame.left+(frame.right-frame.left)*f
        value,_=owner.birth_reference(first,len(anchor.cohorts),x)
        direct,_=owner.reference(first,frame.born(x))
        assert value==direct
        linear=anchor.reference+f*(actual-anchor.reference)
        frames.append(dict(fraction=f,reference=value,linear_reference=linear,difference=value-linear))
    assert max(abs(x['difference']) for x in frames)>1e-8
    # The next extension is another prescribed growing path, not a water solve.
    end2=end+dt/2;theta2=theta+(theta-anchor.theta)/2;level2=level+(level-anchor.level)/2
    try:owner.extend_prescribed(first,end2,theta2,level2,cap=20)
    except WorkLimit as exc:failure=str(exc)
    else:raise AssertionError('Expected material source work refusal')
    assert owner.native(first)==before
    smaller,smaller_info=owner.extend_prescribed(first,end+dt/4,theta+(theta-anchor.theta)/4,level+(level-anchor.level)/4)
    fresh=ReferenceOwner(*parameters(opt),anchor_hash)
    smaller_direct,_=fresh.extend_prescribed(fresh.restore(before),end+dt/4,theta+(theta-anchor.theta)/4,level+(level-anchor.level)/4)
    assert owner.native(smaller)==fresh.native(smaller_direct)
    final,final_info=owner.extend_prescribed(first,end2,theta2,level2)
    payload=owner.native(final);path=RAW/(opt+'-final.bin');path.write_bytes(payload)
    query_times=[anchor.time,(anchor.time+end)/2,end,(end+end2)/2,end2]
    input_rows=[(anchor.time,anchor.reference,.95,owner.gamma,owner.seed.smax,owner.seed.alpha,owner.seed.range),
                (len(anchor.cohorts),len(final.future),len(query_times))]
    input_rows+=list(owner.nodes)
    input_rows+=[tuple(asdict(f).values()) for f in anchor.cohorts]
    input_rows+=[(f.begin,f.end,f.theta0,f.theta1,f.left,f.right) for f in final.future]
    input_rows+=[(t,) for t in query_times]
    input_path=RAW/(opt+'-reference-input.txt')
    input_path.write_text('\n'.join(' '.join(map(str,row)) for row in input_rows)+'\n')
    build_record=json.loads((RAW/(opt+'-build.json')).read_text())
    assert sha(build_record['executable'])==build_record['executable_sha256']
    rr=subprocess.run([build_record['executable'],str(input_path)],capture_output=True,text=True,timeout=20)
    independent=dict(returncode=rr.returncode,stdout=rr.stdout,stderr=rr.stderr)
    (RAW/(opt+'-reference.json')).write_text(json.dumps(independent,indent=2)+'\n')
    assert rr.returncode==0,independent
    observed_reference=[list(map(float,row.split())) for row in rr.stdout.splitlines()]
    assert len(observed_reference)==len(query_times)
    independent['rows']=observed_reference
    independent['max_difference']=max(abs(row[1]-owner.reference(final,t)[0]) for row,t in zip(observed_reference,query_times))
    assert independent['max_difference']<2e-15 and max(row[2] for row in observed_reference)<=20000
    (RAW/(opt+'-anchor.bin')).write_bytes(initial);(RAW/(opt+'-first.bin')).write_bytes(before)
    (RAW/(opt+'-smaller.bin')).write_bytes(owner.native(smaller))
    # Future reference at an already represented birth is independent of later
    # frames; no hidden previous-owner cache or recursive native object exists.
    for row in frames:
        frame=final.future[0];x=frame.left+(frame.right-frame.left)*row['fraction']
        assert owner.birth_reference(final,len(anchor.cohorts),x)[0]==row['reference']
    try:owner.restore(prefix_payload)
    except ValueError:pass
    else:raise AssertionError('Foreign complete-water native accepted')
    mutations=[]
    for label in ('anchor','law','support','missing_history','unknown_cache'):
        d=json.loads(payload[40:])
        if label=='anchor':d['state']['anchor']['reference']+=1e-7
        elif label=='law':d['state']['future'][0]['reference_law']='LINEAR_ENDPOINTS'
        elif label=='support':d['state']['future'][1]['left']+=1e-5
        elif label=='missing_history':d['state']['future']=d['state']['future'][1:]
        else:d['state']['reference_cache']=0.
        body=encoded(d);forged=owner.tag+hashlib.sha256(body).digest()+body
        try:owner.restore(forged)
        except ValueError:mutations.append(label)
        else:raise AssertionError('Altered history accepted: '+label)
    t=time.monotonic()
    r=subprocess.run([sys.executable,'-B',__file__,'--cold',opt,str(path),anchor_hash],capture_output=True,text=True,timeout=20)
    cold_result=dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t)
    (RAW/(opt+'-cold.json')).write_text(json.dumps(cold_result,indent=2)+'\n')
    assert r.returncode==0,cold_result
    observed=json.loads(r.stdout)
    expected_births=[owner.birth_reference(final,len(anchor.cohorts)+i,(f.left+f.right)/2)[0] for i,f in enumerate(final.future)]
    assert observed['native_sha256']==sha(path) and observed['reference']==owner.reference(final)[0] and observed['births']==expected_births
    result=dict(optimization=opt,seconds=time.monotonic()-begin,anchor_sha256=anchor_hash,
        first_reference=actual,independent_prescribed_path_reference=expected,reference_difference=abs(actual-expected),
        nonlinear_birth_samples=frames,final=asdict(final),final_reference=owner.reference(final)[0],
        first_info=info,final_info=final_info,smaller_info=smaller_info,
        independent_real128=independent,
        actual_work_refusal=dict(cap=20,failure=failure,unchanged_native=True),
        direct_smaller_prescribed_path_native_exact=True,cold_process_native_and_reference_exact=True,
        future_birth_references_unchanged_by_later_frame=True,foreign_water_codec_refused=True,mutations_refused=mutations,
        final_native_sha256=sha(path),source_sha256=sha(Path(__file__)),component_sha256=sha(Path(__file__).with_name('science03_reference_history.py')),
        scope='Reference/material component only: prescribed paths and native reconstruction; no accepted water step, physical event or full trajectory claim.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,seconds=result['seconds'],reference=actual,max_birth_nonlinearity=max(abs(x['difference']) for x in frames))))


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--cold':cold(*sys.argv[2:])
    elif len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            build(opt)
            t=time.monotonic()
            r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True)
            assert r.returncode==0
