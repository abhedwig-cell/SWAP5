"""Bounded native wet/saturated/draining epoch controls and independent kernels."""
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from science03_absorption_epoch import EpochModel,core
from science03_original_soil import Soil
from science03_contact_memory import encoded
from science03_coupled_path import Store,Policy,WorkLimit
from run_science03_common_contact_reference import SOILS
from run_science03_unified_contact import RAW as PREVIOUS
from run_science03_geometry import RES
from run_science03 import RECORD,COMPILER,command,sha

RAW=PREVIOUS.parent/'absorption-epoch';RAW.mkdir(exist_ok=True)


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-epoch-reference';folder.mkdir(exist_ok=False)
    native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text());library=Path(native['library'])
    assert sha(library)==native['library_sha256']
    source=Path(__file__).with_name('science03_epoch_reference.f90')
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    row=command([COMPILER,*flags,source,library,'-o',folder/'probe.exe'],folder)
    record=dict(command=row,source_sha256=sha(source),compiler_sha256=sha(COMPILER),flags=flags,
        native=native,executable=str(folder/'probe.exe'))
    (folder/'BUILD.json').write_text(json.dumps(record,indent=2));assert row['returncode']==0,row
    record['executable_sha256']=sha(folder/'probe.exe')
    (RAW/(opt+'-build.json')).write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))


def child(opt,seep):
    start=time.monotonic();label=opt+'-'+seep
    native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text())
    calibration=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    def owner():return EpochModel(Soil(native,1),calibration,seep)
    model=owner();store=Store(model);trace=[];refs=[]
    initial=model.native(store.state)
    store.commit(store.propose(1.3));boundary=model.native(store.state)
    assert store.state.activation_time is None and store.state.reference==0 and store.state.closed_reference>0
    closed=store.state.closed_reference
    fresh=owner();cold=Store(fresh,fresh.restore(boundary));second_cold=None
    times=(1.3000001,1.3000002,1.300001,1.30001,1.305,1.31,1.32)
    build_record=json.loads((RAW/(opt+'-build.json')).read_text())
    for i,end in enumerate(times):
        old=store.state;before=model.native(old);p=store.propose(end)
        if i in (0,1):
            cap=max(1,p.diagnostics['work_evaluations']//2)
            try:store.propose(end,Policy(max_evaluations=cap))
            except WorkLimit as exc:refusal=str(exc)
            else:raise AssertionError('Expected genuine active epoch work refusal')
            assert model.native(store.state)==before
            retry_time=old.time+(end-old.time)/2
            retry=store.propose(retry_time);direct_owner=owner()
            direct=Store(direct_owner,direct_owner.restore(before)).propose(retry_time)
            assert model.native(retry.state)==direct_owner.native(direct.state)
            store.reject(retry)
            try:store.commit(retry)
            except ValueError:pass
            else:raise AssertionError('Rejected epoch token replayed')
            assert model.native(store.state)==before
            (RAW/(label+'-refused-'+str(i)+'.bin')).write_bytes(before)
            (RAW/(label+'-retry-'+str(i)+'.bin')).write_bytes(model.native(retry.state))
            (RAW/(label+'-direct-'+str(i)+'.bin')).write_bytes(direct_owner.native(direct.state))
            trace_refusal=dict(cap=cap,failure=refusal,immutable=True,direct_smaller_retry_exact=True)
        else:trace_refusal=None
        if i in (0,1,6):
            input_path=RAW/(label+'-reference-'+str(i)+'.txt')
            input_path.write_text(' '.join(map(str,(old.matrix,old.macro,end-old.time,end-model.release,
                calibration['smax'],calibration['alpha'],calibration['factor'])))+'\n')
            env=dict(os.environ,PATH=str(Path(native['library']).parent)+os.pathsep+str(COMPILER.parent)+os.pathsep+os.environ.get('PATH',''),PYTHONDONTWRITEBYTECODE='1')
            t=time.monotonic();run=subprocess.run([build_record['executable'],str(input_path)],cwd=RAW,
                env=env,capture_output=True,text=True,timeout=20)
            record=dict(returncode=run.returncode,stdout=run.stdout,stderr=run.stderr,seconds=time.monotonic()-t)
            (RAW/(label+'-reference-'+str(i)+'.json')).write_text(json.dumps(record,indent=2)+'\n')
            assert run.returncode==0,record
            values=list(map(float,run.stdout.split()));assert len(values)==10 and values[-1]<=20000
            errors=[abs(a-b) for a,b in zip(values[1:6],(p.state.theta,p.state.matrix,p.state.macro,
                p.diagnostics['integrated_exchange'],p.diagnostics['integrated_boundary']))]
            assert max(errors)<2e-14 and abs(values[0]-p.state.head)<3e-8
            refs.append(dict(index=i,values=values,max_physical_difference=max(errors),head_difference=abs(values[0]-p.state.head),
                trapezoid_kink_amount_bound=values[7],work=values[-1]))
        store.commit(p);q=cold.propose(end);cold.commit(q)
        assert model.native(store.state)==fresh.native(cold.state)
        if second_cold is not None:
            q=second_cold.propose(end);second_cold.commit(q)
            assert model.native(store.state)==second_cold.model.native(second_cold.state)
        if i==0:
            snapshot=model.native(store.state);other=owner();second_cold=Store(other,other.restore(snapshot))
            (RAW/(label+'-active.bin')).write_bytes(snapshot)
        assert store.state.activation_time==1.3 and store.state.closed_reference==closed and store.state.reference==0.
        assert all(b.end<=1.3 for b in store.state.cohorts)
        trace.append(dict(state=asdict(store.state),info=p.diagnostics,refusal=trace_refusal))
    assert trace[0]['state']['level']-trace[0]['info']['spatial_crossing']>0
    assert trace[1]['state']['level']-trace[1]['info']['spatial_crossing']>0
    assert trace[-1]['state']['level']==trace[-1]['info']['spatial_crossing']
    # Actual closure witness, epoch timing and mandatory native fields are
    # independently validated even after recomputing the envelope checksum.
    final=model.native(store.state);mutations=[]
    for key in ('activation_time','closed_reference','reference'):
        document=json.loads(final[40:]);document['state'][key]+=.1
        body=encoded(document);bad=b'S3P00002'+hashlib.sha256(body).digest()+body
        try:model.restore(bad)
        except ValueError:mutations.append(key)
        else:raise AssertionError('Changed epoch state restored: '+key)
    for key in ('activation_time','closed_reference'):
        document=json.loads(final[40:]);del document['state'][key]
        body=encoded(document);bad=b'S3P00002'+hashlib.sha256(body).digest()+body
        try:model.restore(bad)
        except ValueError:mutations.append('missing '+key)
        else:raise AssertionError('Missing epoch state restored')
    old_payload=model.seed.native(core(model.restore(boundary),closed))
    try:model.restore(old_payload)
    except ValueError:pass
    else:raise AssertionError('Old one-way payload reinterpreted')
    # Native pre-saturation active profiles retain their own ordinary epoch.
    u=Store(owner());u.commit(u.propose(.5));snap=u.model.native(u.state)
    other=owner();v=Store(other,other.restore(snap));a=u.propose(.51);b=v.propose(.51)
    assert u.model.native(a.state)==other.native(b.state)
    for suffix,data in (('initial',initial),('boundary',boundary),('final',final),('unsaturated',snap)):
        (RAW/(label+'-'+suffix+'.bin')).write_bytes(data)
    report=dict(optimization=opt,seepage=seep,seconds=time.monotonic()-start,trace=trace,independent_fortran=refs,
        final=asdict(store.state),final_native_sha256=sha(RAW/(label+'-final.bin')),
        boundary_native_sha256=sha(RAW/(label+'-boundary.bin')),closed_theoretical_contribution=closed,
        explicit_forcing_jump_release=trace[0]['info']['release'],native_epoch_mutations_refused=mutations,
        own_warm_cold_before_and_after_activation_exact=True,active_fixed_work_rollback_retry_exact=True,
        old_codec_refused=True,initial_epoch_native_followup_exact=True,
        actual_absorption_winning_at_first_two_steps=True,drain_root_statuses=[r['info']['certificate']['status'] for r in trace],
        production_changed=False,original_periods_launched=0,
        scope='Original-layer1 process control, same finite matrix/pore stocks and wet history, initial certified saturation then explicit boundary jump at1.3 and certified receding static-capacity drainage. No arbitrary-prefix saturation, newly wet drainage birth, general release, overflow, topology or full-profile admission.')
    (RAW/(label+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('optimization','seepage','seconds','closed_theoretical_contribution','actual_absorption_winning_at_first_two_steps')}))


def refine(opt,seep):
    begin=time.monotonic()
    native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text())
    calibration=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    rows=[]
    for n in (4,8,16,32):
        model=EpochModel(Soil(native,1),calibration,seep);store=Store(model)
        for end in (1.3,1.3000001,1.3000002):store.commit(store.propose(end))
        start=store.state.time;trace=[]
        for i in range(1,n+1):
            end=1.32 if i==n else start+(1.32-start)*i/n
            p=store.propose(end);store.commit(p)
            trace.append(dict(state=asdict(store.state),info=p.diagnostics))
        rows.append(dict(n=n,final=asdict(store.state),trace=trace,native_sha256=hashlib.sha256(model.native(store.state)).hexdigest()))
    changes=[]
    for a,b in zip(rows,rows[1:]):
        changes.append({k:abs(a['final'][k]-b['final'][k]) for k in ('head','matrix','macro','boundary')})
    for key in ('head','matrix','macro','boundary'):
        assert all(a[key]>b[key] for a,b in zip(changes,changes[1:])),(key,changes)
    result=dict(optimization=opt,seepage=seep,rows=rows,successive_changes=changes,seconds=time.monotonic()-begin,
        scope='Native receding-drain refinement after identical resolved activation prefix, same law and budgets. Decreasing differences are empirical convergence evidence, not a validated continuous-time error bound or full-cycle grid study.')
    (RAW/(opt+'-'+seep+'-refinement.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,seepage=seep,seconds=result['seconds'],successive_changes=changes)))


if __name__=='__main__':
    if sys.argv[1]=='build':build(sys.argv[2])
    elif sys.argv[1]=='child':child(sys.argv[2],sys.argv[3])
    elif sys.argv[1]=='refine-child':refine(sys.argv[2],sys.argv[3])
    else:
        mode='refine-child' if sys.argv[1]=='refine' else 'child'
        args=sys.argv[2:] if mode=='refine-child' else sys.argv[1:]
        row=command([sys.executable,'-B',Path(__file__).resolve(),mode,*args],RAW,20)
        (RAW/('-'.join(sys.argv[1:])+'-route.json')).write_text(json.dumps(row,indent=2)+'\n')
        print(json.dumps(row));assert row['returncode']==0
