"""Bounded real-soil/history/saturation composition, retaining every interval audit."""
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
import time

from science03_original_soil import Soil
from science03_contact_memory import Parameters
from science03_saturation_event import Model
from science03_coupled_path import Store,Policy,WorkLimit
from run_science03_native_root import RAW as PARENT,OUT
from run_science03 import command

RAW=PARENT/'hybrid'


def run(opt,smax=.03,n=32):
    start=time.monotonic();RAW.mkdir(exist_ok=True)
    build=json.loads((PARENT/('soil-build-'+opt+'.json')).read_text());soil=Soil(build,1)
    p=Parameters(theta_s=soil.theta_s,theta_r=soil.theta_r,smax=smax)
    model=Model(p,initial_matrix=soil.evaluate(-100.)[0],lateral=.0001,vertical=.001,soil=soil)
    label=f'{opt}-s{smax}-n{n}';state=model.initial();states=[state];events=[];trace=[]
    for j in range(n):
        end=3*(j+1)/n
        try:state,info=model.advance(state,end)
        except Exception as error:
            record=dict(label=label,step=j,end=end,error=str(error),context=getattr(error,'context',{}),
                        certificate=getattr(error,'certificate',{}),before=asdict(states[-1]))
            (RAW/(label+'-REFUSAL.json')).write_text(json.dumps(record,indent=2));raise
        states.append(state);events+=info['events'];trace.append(dict(state=asdict(state),diagnostics=info,pressure=model.pressure(state)))
    assert len(events)==1 and state.phase=='SATURATED'
    (RAW/(label+'-trace.json')).write_text(json.dumps(trace,indent=2))
    (RAW/(label+'-final.bin')).write_bytes(model.native(state))
    first_sat=next(i for i,s in enumerate(states) if s.phase=='SATURATED')
    native_checks=[]
    for index in (first_sat-1,first_sat):
        accepted=states[index];checkpoint=model.native(accepted)
        warm=Store(model,accepted);cold=Store(model,model.restore(checkpoint))
        for i in range(index+1,min(n,index+2)+1):
            warm.commit(warm.propose(states[i].time));cold.commit(cold.propose(states[i].time))
            assert model.native(warm.state)==model.native(cold.state)
        for suffix,payload in [('checkpoint',checkpoint),('warm',model.native(warm.state)),('cold',model.native(cold.state))]:
            (RAW/f'{label}-native{index}-{suffix}.bin').write_bytes(payload)
        native_checks.append(dict(index=index,phase=accepted.phase,exact_payload=True))
    failed=Store(model);before=model.native(failed.state)
    try:failed.propose(.01,Policy(max_evaluations=1))
    except WorkLimit as error:refusal=str(error)
    else:raise AssertionError('Expected native hybrid work refusal')
    assert model.native(failed.state)==before
    refused=model.native(failed.state)
    failed.commit(failed.propose(.001));direct=Store(model);direct.commit(direct.propose(.001))
    assert model.native(failed.state)==model.native(direct.state)
    for suffix,payload in [('before',before),('refused',refused),('retry',model.native(failed.state)),('direct',model.native(direct.state))]:
        (RAW/f'{label}-{suffix}.bin').write_bytes(payload)
    certificates=[segment['native_certificate'] for point in trace for segment in point['diagnostics']['segments'] if 'native_certificate' in segment]
    assert all(c['status']=='EXACTLY_ONE_ROOT' and not c['unresolved'] for c in certificates)
    report=dict(label=label,optimization=opt,smax=smax,steps=n,end=asdict(state),events=events,native_checks=native_checks,
                certified_unsaturated_segments=len(certificates),union_proofs=sum(any(x['decision']=='ONE_ROOT_IVT_MONOTONE_UNION' for x in c['roots']) for c in certificates),
                max_boxes=max(c['boxes_used'] for c in certificates),real_work_refusal=refusal,same_failed_owner_retry_exact=True,
                source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=Path(__file__).resolve().parents[2],text=True).strip(),
                seconds=time.monotonic()-start)
    assert report['seconds']<20
    (RAW/(label+'-qualification.json')).write_text(json.dumps(report,indent=2))
    print(json.dumps({k:v for k,v in report.items() if k not in ('end','events')}))


def assess(smax=.03,n=32):
    a,b=[json.loads((RAW/f'{opt}-s{smax}-n{n}-qualification.json').read_text()) for opt in ('O0','O2')]
    assert a['end']==b['end'] and a['events']==b['events']
    left=RAW/f'O0-s{smax}-n{n}-final.bin';right=RAW/f'O2-s{smax}-n{n}-final.bin'
    assert left.read_bytes()==right.read_bytes()
    report=dict(scope='Actual native soil layer1, variable K/SorpFac, selected sorption history and continuous wall recruitment through explicit saturation and positive-pressure DAE. All unsaturated accepted segments require full-box real-equation certificates. No original application or full floating-point proof.',
                controls=[a,b],O0_O2_end_event_and_native_exact=True,all_warm_cold_and_actual_work_refusal_retry_exact=True,
                production_changes=False,original_model_periods_launched=0)
    (OUT/f'SCIENCE03_NATIVE_HYBRID_S{smax}_N{n}.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='controls'}))


if __name__=='__main__':
    if sys.argv[1]=='--worker':run(sys.argv[2],float(sys.argv[3]),int(sys.argv[4]))
    elif sys.argv[1]=='assess':assess(float(sys.argv[2]),int(sys.argv[3]))
    else:
        RAW.mkdir(exist_ok=True)
        try:
            result=command([sys.executable,'-B',Path(__file__).resolve(),'--worker',sys.argv[1],sys.argv[2],sys.argv[3]],RAW,timeout=20)
        except subprocess.TimeoutExpired as error:
            result=dict(returncode=124,seconds=20,status='CENSORED_20_SECONDS',stdout=str(error.stdout),stderr=str(error.stderr))
        (RAW/f'ROUTE-{sys.argv[1]}-{sys.argv[2]}-{sys.argv[3]}.json').write_text(json.dumps(result,indent=2))
        print(result['stdout']);print(result['stderr']);sys.exit(result['returncode'])
