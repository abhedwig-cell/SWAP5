"""Qualify the selected common-reference receding-contact owner."""
from dataclasses import asdict
import json
import math
from pathlib import Path
import sys
import time
from science03_original_soil import Soil
from science03_common_contact import Model,Equation
from science03_native_interval import I
from science03_coupled_path import Store,Policy,WorkLimit
from run_science03_common_contact_reference import RAW as REFERENCE,SOILS
from run_science03 import RECORD,command,sha

RAW=REFERENCE.parent/'common-contact';RAW.mkdir(exist_ok=True)


def child(opt,n,pure):
    begin=time.monotonic()
    calibration=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    def owner():return Model(Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1),calibration,pure)
    model=owner();store=Store(model);initial=model.native(store.state)
    qualification=json.loads((RECORD/'SCIENCE03_COMMON_CONTACT_REFERENCE_QUALIFICATION.json').read_text())
    end=qualification['selected_unsaturated_implicit_end'];dt=end/n
    try:store.propose(end,Policy(max_evaluations=1))
    except WorkLimit as exc:
        refusal=exc.certificate;assert refusal['status']=='UNKNOWN'
    else:raise AssertionError('Expected genuine fixed-work UNKNOWN')
    assert model.native(store.state)==initial
    retry=store.propose(dt);direct=Store(owner()).propose(dt)
    assert model.native(retry.state)==model.native(direct.state)
    store.reject(retry);assert model.native(store.state)==initial
    try:store.commit(retry)
    except ValueError:pass
    else:raise AssertionError('Rejected proposal replayed')
    trace=[];cold=None;checkpoint=None
    for k in range(1,n+1):
        old=store.state;proposal=store.propose(k*dt);info=store.commit(proposal)
        if cold is not None:
            q=cold.propose(k*dt);cold.commit(q)
            assert model.native(store.state)==cold.model.native(cold.state)
        if k==n//2:
            checkpoint=model.native(store.state);fresh=owner();cold=Store(fresh,fresh.restore(checkpoint))
        h=store.state.head;eq=Equation(model,old,k*dt);eps=1e-4
        region='DRY' if h<-10.5 else ('POLYNOMIAL' if h<-10 else 'WET')
        ad,_=eq.evaluate(I(h),region,True)
        left,_=eq.evaluate(I(h-eps),region);right,_=eq.evaluate(I(h+eps),region)
        fd=(float(right.v.lo)-float(left.v.lo))/(2*eps)
        derivative=float((ad.d.lo+ad.d.hi)/2)
        assert abs(fd-derivative)<5e-6*max(abs(derivative),1e-10)
        trace.append(dict(state=asdict(store.state),info=info,fd_derivative=fd,ad_derivative=ad.d.record()))
    assert store.state.level<1 and trace[0]['state']['level']==1
    # A true own native continuation from the partial-contact side too.
    partial=model.native(store.state);fresh=owner();restored=fresh.restore(partial)
    warm=Store(model,store.state);cold_partial=Store(fresh,restored)
    a=warm.propose(end+dt/4);b=cold_partial.propose(end+dt/4)
    warm.commit(a);cold_partial.commit(b)
    assert model.native(warm.state)==fresh.native(cold_partial.state)
    assert set(asdict(store.state))==set(asdict(model.initial())) # no epoch/cohort growth
    label=opt+'-N'+str(n)+'-'+('pure' if pure else 'actual')
    (RAW/(label+'.bin')).write_bytes(partial)
    (RAW/(label+'-checkpoint.bin')).write_bytes(checkpoint)
    source=json.loads((REFERENCE/'O2.json').read_text())[-1]['final']
    if pure:
        w0=model.initial_macro;S0=model.s0;u=math.sqrt(end)
        ust=(math.sqrt(.95)-math.sqrt(1-w0))/(.2*S0)
        expected=.05*math.exp(-.4*math.sqrt(.95)*S0/.05*(u-ust))
        assert u>ust
    else:expected=source['macro']
    result=dict(optimization=opt,n=n,pure=pure,seconds=time.monotonic()-begin,scope='One uniform original layer1 wet event, corrected common mean reference, actual measured Parlange and original K/SorpFac bases; held-open to receding partial-wall transition. No field run, saturation/rewetting or production admission.',
                final=asdict(store.state),trace=trace,refusal=refusal,native_sha256=sha(RAW/(label+'.bin')),
                actual_failed_owner_unchanged=True,direct_smaller_retry_exact=True,rejected_replay_refused=True,
                held_side_native_continuation_exact=True,partial_side_native_continuation_exact=True,
                constant_state_scalar_fields=len(asdict(store.state)),macro_reference_error=abs(store.state.macro-expected))
    (RAW/(label+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('trace','refusal','final')}))


def assess(n,pure):
    label='-N'+str(n)+'-'+('pure' if pure else 'actual')
    records=[json.loads((RAW/(opt+label+'.json')).read_text()) for opt in ('O0','O2')]
    assert records[0]['final']==records[1]['final'] and records[0]['native_sha256']==records[1]['native_sha256']
    report=dict(status='COMMON_REFERENCE_SPACE_TIME_RECEDING_CONTACT_OWNER_QUALIFIED_SELECTED',n=n,pure=pure,
                implementation_sha256=sha(Path(__file__).with_name('science03_common_contact.py')),
                o0_o2_state_and_native_exact=True,held_and_partial_cold_continuation_exact=True,
                real_fixed_work_unknown_immutable=True,direct_smaller_retry_exact=True,
                separate_water_residual_max=max(abs(x['info'][key]) for r in records for x in r['trace'] for key in ('matrix_residual','macro_residual')),
                max_proof_boxes=max(x['info']['certificate']['boxes_used'] for r in records for x in r['trace']),
                seconds=[r['seconds'] for r in records],route_cap=20,macro_reference_error=records[0]['macro_reference_error'],
                final=records[0]['final'],constant_native_scalar_fields=records[0]['constant_state_scalar_fields'],
                production_changed=False,original_periods_launched=0,canonical_admission=False,full_macro_goal_achieved=False)
    (RECORD/('SCIENCE03_COMMON_CONTACT_N'+str(n)+'_'+('PURE' if pure else 'ACTUAL')+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))


if __name__=='__main__':
    if sys.argv[1]=='child':child(sys.argv[2],int(sys.argv[3]),sys.argv[4]=='pure')
    elif sys.argv[1]=='assess':assess(int(sys.argv[2]),sys.argv[3]=='pure')
    else:
        result=command([sys.executable,'-B',Path(__file__).resolve(),'child',*sys.argv[1:]],RAW)
        (RAW/('-'.join(sys.argv[1:])+'-route.json')).write_text(json.dumps(result,indent=2)+'\n')
        assert result['returncode']==0,result
        print(result['stdout'])
