"""Bounded own-native resaturation composition and independent process references."""
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from science03_resaturation_cycle import CycleModel
from science03_absorption_epoch import EpochModel
from science03_original_soil import Soil
from science03_contact_memory import encoded
from science03_coupled_path import Store,Policy,WorkLimit
from run_science03_common_contact_reference import SOILS
from run_science03_absorption_epoch import RAW as PREVIOUS
from run_science03_geometry import RES
from run_science03 import RECORD,COMPILER,command,sha

RAW=PREVIOUS.parent/'resaturation-cycle';RAW.mkdir(exist_ok=True)


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-resaturation-reference';folder.mkdir(exist_ok=False)
    native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text());library=Path(native['library'])
    assert sha(library)==native['library_sha256']
    original=Path(__file__).with_name('science03_epoch_reference.f90')
    text=original.read_text()
    changes=(('weight,bound','weight,bound,hb'),
             ('read(10,*)oldm,oldw,dt,age,smax,alpha,factor','read(10,*)oldm,oldw,dt,age,smax,alpha,factor,hb'),
             ('.001d0*(-100d0-h)','.001d0*(hb-h)'))
    for before,after in changes:
        assert text.count(before)==1;text=text.replace(before,after)
    kernel=folder/'native-rewet-reference.f90';kernel.write_text(text)
    tail=Path(__file__).with_name('science03_resaturation_reference.f90')
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    logs=[]
    for name,source,links in (('kernel',kernel,[library]),('tail',tail,[])):
        row=command([COMPILER,*flags,source,*links,'-o',folder/(name+'.exe')],folder)
        logs.append(row);(folder/'BUILD.json').write_text(json.dumps(logs,indent=2));assert row['returncode']==0,row
    result=dict(optimization=opt,build=logs,flags=flags,native=native,compiler_sha256=sha(COMPILER),
        kernel_template_sha256=sha(original),kernel_generated_sha256=sha(kernel),tail_source_sha256=sha(tail),
        source_change='Existing independent native/trapezoidal reference with Hb supplied explicitly; all other source statements literal.',
        kernel=str(folder/'kernel.exe'),tail=str(folder/'tail.exe'),
        kernel_sha256=sha(folder/'kernel.exe'),tail_sha256=sha(folder/'tail.exe'))
    (RAW/(opt+'-build.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,seconds=sum(x['seconds'] for x in logs),kernel_sha256=result['kernel_sha256'],tail_sha256=result['tail_sha256'])))


def child(opt,seep):
    begin=time.monotonic();label=opt+'-'+seep
    native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text())
    calibration=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    def owner():return CycleModel(Soil(native,1),calibration,seep)
    model=owner();store=Store(model);trace=[];snapshots={};refs=[]
    for end in (1.3,1.3000001,1.3000002,1.300001,1.30001,1.305,1.31,1.32):
        p=store.propose(end);store.commit(p)
        trace.append(dict(state=asdict(store.state),info=p.diagnostics))
        if end==1.31:snapshots['before_return']=model.native(store.state)
    previous=EpochModel(Soil(native,1),calibration,seep)
    old_payload=(PREVIOUS/(label+'-final.bin')).read_bytes()
    assert asdict(store.state)==asdict(previous.restore(old_payload))
    # Foreign forcing/codecs refuse even though the earlier physical prefix
    # was independently observed to be identical.
    try:model.restore(old_payload)
    except ValueError:pass
    else:raise AssertionError('Changed-forcing old epoch payload restored')
    before=model.native(store.state)
    fresh=owner();cold=Store(fresh,fresh.restore(before))
    snapshots['return']=before
    build_record=json.loads((RAW/(opt+'-build.json')).read_text())
    def reference(kind,values,index):
        path=RAW/(label+'-'+kind+'-'+str(index)+'.txt');path.write_text(' '.join(map(str,values))+'\n')
        env=dict(os.environ,PATH=str(Path(native['library']).parent)+os.pathsep+str(COMPILER.parent)+os.pathsep+os.environ.get('PATH',''),PYTHONDONTWRITEBYTECODE='1')
        t=time.monotonic();r=subprocess.run([build_record[kind],str(path)],cwd=RAW,env=env,capture_output=True,text=True,timeout=20)
        record=dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t)
        (RAW/(label+'-'+kind+'-'+str(index)+'.json')).write_text(json.dumps(record,indent=2)+'\n');assert r.returncode==0,record
        return list(map(float,r.stdout.split()))
    checkpoint_cold=None
    for index,end in enumerate((1.320001,1.33,1.34)):
        old=store.state;before=model.native(old);p=store.propose(end)
        cap=max(1,p.diagnostics['work_evaluations']//2)
        try:store.propose(end,Policy(max_evaluations=cap))
        except WorkLimit as exc:failure=str(exc)
        else:raise AssertionError('Expected genuine cycle work refusal')
        assert model.native(store.state)==before
        retry_time=old.time+(end-old.time)/2
        retry=store.propose(retry_time);direct_owner=owner()
        direct=Store(direct_owner,direct_owner.restore(before)).propose(retry_time)
        assert model.native(retry.state)==direct_owner.native(direct.state)
        store.reject(retry)
        try:store.commit(retry)
        except ValueError:pass
        else:raise AssertionError('Rejected cycle token replayed')
        assert model.native(store.state)==before
        for suffix,data in (('refused',before),('retry',model.native(retry.state)),('direct',direct_owner.native(direct.state))):
            (RAW/(label+'-'+suffix+'-'+str(index)+'.bin')).write_bytes(data)
        if index==0:
            values=reference('kernel',(old.matrix,old.macro,end-old.time,end-model.release,
                calibration['smax'],calibration['alpha'],calibration['factor'],.5),index)
            assert len(values)==10 and values[-1]<=20000
            physical=max(abs(a-b) for a,b in zip(values[1:6],(p.state.theta,p.state.matrix,p.state.macro,
                p.diagnostics['integrated_exchange'],p.diagnostics['integrated_boundary'])))
            assert physical<2e-14 and abs(values[0]-p.state.head)<3e-8
            refs.append(dict(kind='actual_native_and_pointwise_trapezoid',values=values,max_physical_difference=physical))
        if index==1:
            assert len(p.diagnostics['events'])==1
            values=reference('tail',(1 if seep=='youngs' else 2,model.seed.Ksat,.001,.05,0.,.95*.405,
                old.matrix,old.macro,end-old.time),index)
            assert len(values)==6
            duration=p.diagnostics['events'][0]['time']-old.time
            physical=max(abs(a-b) for a,b in zip((values[1],values[2],values[4],values[5]),
                (p.state.matrix,p.state.macro,p.diagnostics['integrated_exchange'],p.diagnostics['integrated_boundary'])))
            assert physical<2e-14 and abs(duration-values[0])<2e-12 and abs(values[3]-p.state.head)<2e-12
            refs.append(dict(kind='real128_cubic_event_and_saturated_polynomial',values=values,
                max_physical_difference=physical,duration_difference=abs(duration-values[0]),head_difference=abs(values[3]-p.state.head)))
        store.commit(p);q=cold.propose(end);cold.commit(q)
        assert model.native(store.state)==fresh.native(cold.state)
        if checkpoint_cold is not None:
            q=checkpoint_cold.propose(end);checkpoint_cold.commit(q)
            assert model.native(store.state)==checkpoint_cold.model.native(checkpoint_cold.state)
        other=owner();checkpoint_cold=Store(other,other.restore(model.native(store.state)))
        snapshots['after_'+str(index)]=model.native(store.state)
        trace.append(dict(state=asdict(store.state),info=p.diagnostics,refusal=dict(cap=cap,failure=failure,
            immutable=True,direct_smaller_retry_exact=True,replay_refused=True)))
    assert store.state.activation_time is None and store.state.reference==0.
    assert store.state.closed_reference==trace[7]['state']['closed_reference']
    assert any(b.begin>model.return_time and b.theta0==b.theta1==.405 for b in store.state.cohorts)
    final=model.native(store.state);mutations=[]
    for key,value in (('activation_time',1.3),('closed_reference',store.state.closed_reference+.1),('reference',.1)):
        d=json.loads(final[40:]);d['state'][key]=value;body=encoded(d)
        try:model.restore(model.native_tag+hashlib.sha256(body).digest()+body)
        except ValueError:mutations.append(key)
        else:raise AssertionError('Changed resaturated epoch state restored')
    other=owner();other.return_time+=.01
    try:other.restore(final)
    except ValueError:pass
    else:raise AssertionError('Changed return forcing restored')
    for suffix,data in snapshots.items():(RAW/(label+'-'+suffix+'.bin')).write_bytes(data)
    report=dict(optimization=opt,seepage=seep,seconds=time.monotonic()-begin,trace=trace,independent_references=refs,
        final=asdict(store.state),final_native_sha256=hashlib.sha256(final).hexdigest(),
        old_qualified_prefix_physical_state_exact=True,old_changed_forcing_payload_refused=True,
        own_native_before_and_after_resaturation_exact=True,three_actual_work_refusals_rollback_retry_exact=True,
        saturated_new_births_have_zero_active_reference=True,closed_reference_preserved=True,
        epoch_mutations_refused=mutations,changed_forcing_native_refused=True,
        production_changed=False,original_periods_launched=0,
        scope='Same-owner specified wet/saturated/draining/resaturated native control. General active-reference/new-birth saturation, repeated arbitrary events and full-profile topology/admission remain open.')
    (RAW/(label+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('optimization','seepage','seconds','old_qualified_prefix_physical_state_exact','own_native_before_and_after_resaturation_exact')}))


if __name__=='__main__':
    if sys.argv[1]=='build':build(sys.argv[2])
    elif sys.argv[1]=='child':child(sys.argv[2],sys.argv[3])
    else:
        row=command([sys.executable,'-B',Path(__file__).resolve(),'child',*sys.argv[1:]],RAW,20)
        (RAW/('-'.join(sys.argv[1:])+'-route.json')).write_text(json.dumps(row,indent=2)+'\n')
        print(json.dumps(row));assert row['returncode']==0
