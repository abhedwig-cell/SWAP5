"""Selected conservative held-open paths, with actual native hydraulic modules."""
from dataclasses import asdict,replace
import json
from pathlib import Path
import sys
import time
from science03_original_soil import Soil
from science03_held_geometry import Model,Equation
from science03_coupled_path import Store,Policy,WorkLimit
from science03_native_interval import I
from run_science03_geometry import RAW as BASE
from run_science03 import command,RECORD,sha

RAW=BASE/'held';RAW.mkdir(exist_ok=True)
SOILS=BASE.parent/'science03-native-coefficient-root'


def child(opt,n,smax):
    begin=time.monotonic()
    model=Model(Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1),smax)
    store=Store(model);initial=model.native(store.state);end=.1
    # Genuine fixed-work rejection and same failed owner smaller retry.
    try:store.propose(end,Policy(max_evaluations=1))
    except WorkLimit as exc:
        certificate=exc.certificate
        assert certificate['status']=='UNKNOWN'
    else:raise AssertionError('Expected genuine fixed-work rejection')
    assert model.native(store.state)==initial
    retry=store.propose(end/n)
    direct=Store(model).propose(end/n)
    assert model.native(retry.state)==model.native(direct.state)
    store.reject(retry)
    assert model.native(store.state)==initial
    try:store.commit(retry)
    except ValueError:pass
    else:raise AssertionError('Rejected proposal replayed')
    trace=[];cold=None;checkpoint=None
    for k in range(1,n+1):
        old=store.state;proposal=store.propose(end*k/n);info=store.commit(proposal)
        if cold is not None:
            q=cold.propose(end*k/n);cold.commit(q)
            assert model.native(cold.state)==model.native(store.state)
        if k==n//2:
            checkpoint=model.native(store.state)
            fresh=Model(Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1),smax)
            cold=Store(fresh,fresh.restore(checkpoint))
        # Independent finite-difference control of the new full residual AD.
        eq=Equation(model,old,end*k/n);h=store.state.head;eps=1e-4
        region='DRY' if h<-10.5 else ('POLYNOMIAL' if h<-10 else 'WET')
        exact,_=eq.evaluate(I(h),region,True)
        lo,_=eq.evaluate(I(h-eps),region);hi,_=eq.evaluate(I(h+eps),region)
        fd=(float(hi.v.lo)-float(lo.v.lo))/(2*eps)
        derivative=float((exact.d.lo+exact.d.hi)/2)
        assert abs(fd-derivative)<5e-6*max(abs(derivative),1e-10)
        trace.append(dict(state=asdict(store.state),info=info,fd_derivative=fd,
                          interval_derivative=exact.d.record()))
    assert model.native(store.state)!=initial
    altered=replace(store.state,reference=store.state.reference+1e-5)
    try:model.native(altered)
    except ValueError:pass
    else:raise AssertionError('Wrong theoretical history admitted')
    wrong=Model(model.soil,smax+.01)
    try:wrong.restore(checkpoint)
    except ValueError:pass
    else:raise AssertionError('Wrong physical restart admitted')
    label=opt+'-S'+str(smax)+'-N'+str(n)
    payload=model.native(store.state)
    (RAW/(label+'.bin')).write_bytes(payload)
    (RAW/(label+'-checkpoint.bin')).write_bytes(checkpoint)
    result=dict(optimization=opt,n=n,smax=smax,seconds=time.monotonic()-begin,
                final=asdict(store.state),native_sha256=sha(RAW/(label+'.bin')),trace=trace,
                real_work_refusal=certificate,failed_owner_unchanged=True,direct_smaller_retry_exact=True,
                rejected_proposal_replay_refused=True,cold_followup_exact=True,
                wrong_reference_refused=True,wrong_physics_refused=True,
                scope='One fully wet held-open unit-height cell, actual native layer1 hydraulics; source-normal-shrink capacity map, declared smax control. No field run, no general moving-contact or production admission.')
    (RAW/(label+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('trace','real_work_refusal','final')}))


def run(opt,n,smax):
    result=command([sys.executable,'-B',Path(__file__).resolve(),'child',opt,str(n),str(smax)],RAW)
    (RAW/(opt+'-S'+str(smax)+'-N'+str(n)+'-route.json')).write_text(json.dumps(result,indent=2)+'\n')
    assert result['returncode']==0,result
    print(result['stdout'])


def assess(n,smax):
    records=[json.loads((RAW/(opt+'-S'+str(smax)+'-N'+str(n)+'.json')).read_text()) for opt in ('O0','O2')]
    assert records[0]['final']==records[1]['final'] and records[0]['native_sha256']==records[1]['native_sha256']
    assert all(x['info']['certificate']['status']=='EXACTLY_ONE_ROOT' for r in records for x in r['trace'])
    record=dict(status='CONSERVATIVE_HELD_GEOMETRY_NATIVE_HISTORY_PATH_QUALIFIED_SELECTED',
                n=n,smax=smax,contract='SCIENCE03_HELD_GEOMETRY_CONTRACT.json',scope=records[0]['scope'],
                source_sha256=sha(Path(__file__).with_name('science03_held_geometry.py')),
                seconds=[r['seconds'] for r in records],route_cap=20,exact_o0_o2_state_and_native=True,
                exact_own_cold_followup=True,actual_work_refusal_immutable=True,direct_smaller_retry_exact=True,
                max_separate_stock_residual=max(abs(x['info'][key]) for r in records for x in r['trace'] for key in ('matrix_residual','macro_residual')),
                max_proof_boxes=max(x['info']['certificate']['boxes_used'] for r in records for x in r['trace']),
                initial_gamma=records[0]['final']['epochs'][0][1],final_gamma=records[0]['final']['epochs'][-1][1],
                final=records[0]['final'],production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False)
    (RECORD/('SCIENCE03_HELD_GEOMETRY_S'+str(smax)+'_N'+str(n)+'.json')).write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record))


if __name__=='__main__':
    if sys.argv[1]=='child':child(sys.argv[2],int(sys.argv[3]),float(sys.argv[4]))
    elif sys.argv[1]=='assess':assess(int(sys.argv[2]),float(sys.argv[3]))
    else:run(sys.argv[1],int(sys.argv[2]),float(sys.argv[3]))
