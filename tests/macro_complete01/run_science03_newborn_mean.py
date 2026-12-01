"""Selected causal newborn paths and exact own history restoration."""
from dataclasses import asdict,replace
import json
import math
from pathlib import Path
import sys
import time
from science03_newborn_mean import Model
from science03_original_soil import Soil
from science03_coupled_path import Store,Policy,WorkLimit
from run_science03_common_contact_reference import SOILS,RAW as PREVIOUS
from run_science03 import RECORD,command,sha

RAW=PREVIOUS.parent/'newborn-mean';RAW.mkdir(exist_ok=True)


def child(opt,n,constant):
    begin=time.monotonic()
    soil=Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1)
    calibration=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    theta0=soil.evaluate(-100.)[0]
    def owner():return Model(calibration,theta0,soil.identity(),constant)
    model=owner();store=Store(model);end=.3;dt=end/n;initial=model.native(store.state)
    try:store.propose(end,Policy(max_evaluations=1))
    except WorkLimit as exc:refusal=str(exc)
    else:raise AssertionError('Expected real quadrature-budget refusal')
    assert model.native(store.state)==initial
    retry=store.propose(dt);direct=Store(owner()).propose(dt)
    assert model.native(retry.state)==model.native(direct.state)
    store.reject(retry);assert model.native(store.state)==initial
    try:store.commit(retry)
    except ValueError:pass
    else:raise AssertionError('Rejected newborn proposal replayed')
    trace=[];cold=None;checkpoint=None
    for k in range(1,n+1):
        proposal=store.propose(k*dt);info=store.commit(proposal)
        if cold is not None:
            q=cold.propose(k*dt);cold.commit(q)
            assert model.native(store.state)==cold.model.native(cold.state)
        if k==n//2:
            checkpoint=model.native(store.state);fresh=owner();cold=Store(fresh,fresh.restore(checkpoint))
        trace.append(dict(time=store.state.time,level=store.state.level,reference=store.state.reference,
                          certificate=info['certificate'],work=info['work_evaluations'],
                          matrix_potential_residual=info['matrix_potential_residual'],macro_residual=info['macro_residual'],
                          new_kernel=info['newborn_kernel'],endpoint_only_kernel=info['wrong_endpoint_only_kernel']))
    final=model.native(store.state);label=opt+'-N'+str(n)+'-'+('constant' if constant else 'variable')
    (RAW/(label+'.bin')).write_bytes(final);(RAW/(label+'-checkpoint.bin')).write_bytes(checkpoint)
    bad=replace(store.state,reference=store.state.reference+1e-5)
    try:model.native(bad)
    except ValueError:pass
    else:raise AssertionError('Inconsistent common reference accepted')
    wrong=Model(dict(calibration,smax=calibration['smax']*1.01),theta0,soil.identity(),constant)
    try:wrong.restore(checkpoint)
    except ValueError:pass
    else:raise AssertionError('Wrong newborn coefficients restored')
    analytic=None
    if constant:
        beta=model.gamma*model.initial_s0*math.sqrt(math.pi)/(2*model.area)
        erfcx=math.exp(beta*beta*end)*math.erfc(beta*math.sqrt(end))
        exact=model.inflow/model.area*(2*math.sqrt(end)/(beta*math.sqrt(math.pi))+(erfcx-1)/(beta*beta))
        analytic=dict(level=exact,error=abs(store.state.level-exact))
    result=dict(optimization=opt,n=n,constant=constant,seconds=time.monotonic()-begin,
                final=asdict(store.state),native_sha256=sha(RAW/(label+'.bin')),trace=trace,analytic=analytic,
                real_work_refusal=refusal,failed_owner_unchanged=True,direct_smaller_retry_exact=True,
                exact_own_cold_followup=True,rejected_replay_refused=True,wrong_counter_refused=True,wrong_coefficients_refused=True,
                scope='Pure absorption, initially dry rising contact, fixed rigid capacity .05 and fixed matrix fraction .95. Actual layer1 initial theta/Parlange birth SP or same-strength constant-SP analytical control. No dynamic geometry/Darcy/full field or production admission.')
    (RAW/(label+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('trace','final')}))


def assess(n,constant):
    label='-N'+str(n)+'-'+('constant' if constant else 'variable')
    rows=[json.loads((RAW/(opt+label+'.json')).read_text()) for opt in ('O0','O2')]
    assert rows[0]['final']==rows[1]['final'] and rows[0]['native_sha256']==rows[1]['native_sha256']
    assert all(x['certificate']['status']=='EXACTLY_ONE_ROOT' for r in rows for x in r['trace'])
    report=dict(status='CAUSAL_NEWBORN_COMMON_REFERENCE_VOLTERRA_PATH_QUALIFIED_SELECTED',n=n,constant=constant,
                implementation_sha256=sha(Path(__file__).with_name('science03_newborn_mean.py')),
                o0_o2_state_native_exact=True,exact_own_cold_followup=True,real_work_refusal_immutable=True,
                direct_smaller_retry_exact=True,wrong_counter_and_coefficients_refused=True,
                max_separate_stock_potential_residual=max(abs(x[key]) for r in rows for x in r['trace'] for key in ('matrix_potential_residual','macro_residual')),
                max_step_work=max(x['work'] for r in rows for x in r['trace']),seconds=[r['seconds'] for r in rows],route_cap=20,
                analytic=rows[0]['analytic'],final_level=rows[0]['final']['level'],final_reference=rows[0]['final']['reference'],
                maximum_endpoint_birth_kernel_bias=max(x['new_kernel']-x['endpoint_only_kernel'] for x in rows[0]['trace']),
                scope=rows[0]['scope'],production_changed=False,original_periods_launched=0,canonical_admission=False,full_macro_goal_achieved=False)
    (RECORD/('SCIENCE03_NEWBORN_N'+str(n)+'_'+('CONSTANT' if constant else 'VARIABLE')+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))


if __name__=='__main__':
    if sys.argv[1]=='child':child(sys.argv[2],int(sys.argv[3]),sys.argv[4]=='constant')
    elif sys.argv[1]=='assess':assess(int(sys.argv[2]),sys.argv[3]=='constant')
    else:
        result=command([sys.executable,'-B',Path(__file__).resolve(),'child',*sys.argv[1:]],RAW)
        (RAW/('-'.join(sys.argv[1:])+'-route.json')).write_text(json.dumps(result,indent=2)+'\n')
        assert result['returncode']==0,result
        print(result['stdout'])
