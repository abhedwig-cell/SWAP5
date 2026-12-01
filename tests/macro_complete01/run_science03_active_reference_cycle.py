"""One bounded selected route per native optimization and seepage option."""
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_active_reference_cycle import ActiveCycleModel
from science03_resaturation_cycle import CycleModel
from science03_original_soil import Soil
from science03_coupled_path import Store,Policy,WorkLimit
from run_science03_common_contact_reference import SOILS
from run_science03_absorption_epoch import RAW as PREVIOUS
from run_science03 import RECORD,sha,COMPILER,command
from run_science03_geometry import RES
from science03_common_contact import GAUSS

RAW=PREVIOUS.parent/'active-reference-event'
RAW.mkdir(exist_ok=True)


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-active-reference'
    folder.mkdir(exist_ok=False)
    source=Path(__file__).with_name('science03_active_reference_root.f90')
    exe=folder/'reference.exe'
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    row=command([COMPILER,*flags,source,'-o',exe],folder)
    result=dict(build=row,flags=flags,source_sha256=sha(source),compiler_sha256=sha(COMPILER),executable=str(exe))
    if row['returncode']==0:result['executable_sha256']=sha(exe)
    (RAW/(opt+'-build.json')).write_text(json.dumps(result,indent=2)+'\n')
    assert row['returncode']==0,row


def child(opt,seep):
    begin=time.monotonic();label=opt+'-'+seep
    native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text())
    calibration=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    def owner():return ActiveCycleModel(Soil(native,1),calibration,seep)
    model=owner();store=Store(model)
    prefix=store.propose(.5);store.commit(prefix)
    previous=CycleModel(Soil(native,1),calibration,seep)
    control=Store(previous);control.commit(control.propose(.5))
    assert asdict(store.state)==asdict(control.state)
    foreign=previous.native(control.state)
    try:model.restore(foreign)
    except ValueError:pass
    else:raise AssertionError('Previous native format admitted')
    before=model.native(store.state);(RAW/(label+'-prefix.bin')).write_bytes(before)
    old=store.state
    proposal=store.propose(.9)
    assert len(proposal.diagnostics['events'])==1
    assert proposal.state.head>0 and proposal.state.reference==0
    assert proposal.state.closed_reference>old.reference
    assert len(proposal.state.cohorts)>len(old.cohorts)
    event=proposal.diagnostics['events'][0]
    assert event['certificate']['status']=='EXACTLY_ONE_ROOT'
    rows=[(old.time,old.theta,old.matrix,old.macro,old.reference,.05,.001,model.seed.E,
           model.gamma,model.seed.smax,model.seed.alpha,model.seed.range),(len(old.cohorts),.8)]
    rows+=list(GAUSS)
    rows+=[tuple(asdict(b).values()) for b in old.cohorts]
    input_path=RAW/(label+'-reference-input.txt')
    input_path.write_text('\n'.join(' '.join(map(str,row)) for row in rows)+'\n')
    build_record=json.loads((RAW/(opt+'-build.json')).read_text())
    assert sha(build_record['executable'])==build_record['executable_sha256']
    rr=subprocess.run([build_record['executable'],str(input_path)],capture_output=True,text=True,timeout=20)
    reference=dict(returncode=rr.returncode,stdout=rr.stdout,stderr=rr.stderr)
    (RAW/(label+'-reference.json')).write_text(json.dumps(reference,indent=2)+'\n')
    assert rr.returncode==0,reference
    values=list(map(float,rr.stdout.split()));assert len(values)==6 and values[-1]<=20000
    left=proposal.diagnostics['segments'][0]
    difference=max(abs(values[2]-event['reference_at_closure']),abs(values[3]-left['integrated_exchange']))
    assert difference<2e-14 and abs(values[0]-(event['time']-old.time))<2e-12,(values,event)
    reference.update(values=values,max_reference_exchange_difference=difference,
                     duration_difference=abs(values[0]-(event['time']-old.time)))
    # Refusal cap passes the interval-certificate stage and enters actual
    # event localization; this is a real exhausted proposal, not token rejection.
    cap=proposal.diagnostics['work_evaluations']-10
    try:store.propose(.9,Policy(max_evaluations=cap))
    except WorkLimit as exc:failure=str(exc)
    else:raise AssertionError('Expected genuine active-reference refusal')
    assert model.native(store.state)==before
    retry_time=.65
    retry=store.propose(retry_time)
    fresh=owner();direct=Store(fresh,fresh.restore(before)).propose(retry_time)
    assert model.native(retry.state)==fresh.native(direct.state)
    store.reject(retry)
    try:store.commit(retry)
    except ValueError:pass
    else:raise AssertionError('Rejected token replayed')
    assert model.native(store.state)==before
    cold_owner=owner();cold=Store(cold_owner,cold_owner.restore(before))
    cold_p=cold.propose(.9);cold.commit(cold_p)
    store.commit(proposal)
    assert model.native(store.state)==cold_owner.native(cold.state)
    after=model.native(store.state);(RAW/(label+'-saturated.bin')).write_bytes(after)
    tail_owner=owner();tail=Store(tail_owner,tail_owner.restore(after))
    p=store.propose(1.0);q=tail.propose(1.0);store.commit(p);tail.commit(q)
    assert model.native(store.state)==tail_owner.native(tail.state)
    for suffix,data in (('retry',model.native(retry.state)),('direct',fresh.native(direct.state)),('final',model.native(store.state))):
        (RAW/(label+'-'+suffix+'.bin')).write_bytes(data)
    result=dict(optimization=opt,seepage=seep,seconds=time.monotonic()-begin,
        prefix=asdict(old),proposal=asdict(proposal.state),diagnostics=proposal.diagnostics,
        retry=asdict(retry.state),retry_diagnostics=retry.diagnostics,
        tail=asdict(store.state),tail_diagnostics=p.diagnostics,
        refusal=dict(cap=cap,failure=failure,unchanged_native=True),
        independent_real128=reference,
        native_cold=True,direct_smaller_retry_equal=True,foreign_codec_refused=True,
        source_hashes={p.name:sha(p) for p in (Path(__file__),Path(__file__).with_name('science03_active_reference_event.py'),Path(__file__).with_name('science03_active_reference_cycle.py'))},
        scope='Selected process prefix, actual native O0/O2 soil; no full field-period or continuous-integral accuracy admission')
    (RAW/(label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(route=label,seconds=result['seconds'],event_time=event['time'],work=proposal.diagnostics['work_evaluations'])))


if __name__=='__main__':
    if len(sys.argv)==3:child(*sys.argv[1:])
    else:
        for opt in ('O0','O2'):
            build(opt)
            for seep in ('youngs','ernst'):
                t=time.monotonic()
                r=subprocess.run([sys.executable,'-B',__file__,opt,seep],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+seep+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True)
                assert r.returncode==0
