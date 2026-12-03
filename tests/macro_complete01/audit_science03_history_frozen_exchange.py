"""Independent endpoint wall dominance and response-difference checks, no native advance."""
import json,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from audit_science03_history_prefix_functional import B,rows,load
from run_science03_cold_material import PREVIOUS
import derive_science03_history_response_bound as stored
from run_science03 import sha

RAW=PREVIOUS.parent/'history-frozen-exchange'

def run():
    try:
        functional=stored.evidence('SCIENCE03_HISTORY_PREFIX_FUNCTIONAL_EVIDENCE.zip','qualification.json')
        contract=load(stored.RECORD/'SCIENCE03_HISTORY_RESPONSE_CONTRACT.json');profiles={}
        for opt in ('O0','O2'):
            r=load(RAW/(opt+'-result.json'));values=[]
            for record,measure in zip(r['runs'].values(),functional['profiles'][opt]['measures']):
                started=time.monotonic();trial=record['trial']
                with localcontext() as ctx:
                    ctx.prec=100
                    base,epoch,M,C,T0=map(B,rows(trial,'PREFIX_OWNER')[0])
                    ts,tr,smax,alpha,height,diam,wall=map(B,rows(trial,'PREFIX_CONFIG')[0])
                    day,h,theta,wet,T=map(B,rows(trial,'FROZEN_INPUT')[0]);H=day-base
                    candidate=rows(trial,'FROZEN_CANDIDATE')[0];status=rows(trial,'FROZEN_STATUS')[0]
                    assert candidate[:2]==['T','1'] and B(candidate[4])==0
                    error=B(candidate[3]);assert abs(T-D(measure['curve'][-1]['value']))<=error+D('1e-75')
                    assert status[:4]==['T','T','F','1']
                    paid=int(status[5]);assert paid==int(candidate[2])+int(status[4])<=20000
                    frames=rows(trial,'PREFIX_FRAME');first=list(map(B,frames[0][3:]));w0=first[8]
                    A=4*wall/diam*(1-C/height).sqrt()*smax/(ts-tr)**alpha
                    d=ts-theta;dc=8*wall/diam**2*(B(.33)+(1-B(.33))*(1-(d/(ts-tr))**alpha))
                    seed=A*(ts-first[2])**alpha*w0/M*(1-epoch).sqrt()
                    # Previously established positive chronological clock implies
                    # every new-material birth reference is at least this seed.
                    initial_phi_upper=A*(d+T+error)**alpha/(2*(day-epoch).sqrt())
                    new_phi_upper=A*(d+T+error-seed)**alpha/(2*H.sqrt())
                    darcy_lower=dc*(-h)
                    assert max(initial_phi_upper,new_phi_upper)<darcy_lower
                    exact=dc*wet*(wet/2-h)
                    rates=list(map(B,rows(trial,'FROZEN_RATES')[0]));guard=128*(D(2)**-52)*abs(exact)
                    assert abs(rates[0]-exact)<=guard and rates[0]==rates[1] and rates[2:]==[0,0,0,0]
                    assert sha(Path(r['folder'])/str(measure['steps'])/'roundtrip.bin')==record['input_sha256']
                    values.append(dict(steps=measure['steps'],native_work=paid,horizon_days=str(H),native_rate=str(rates[0]),
                        exact_darcy_wall_rate=str(exact),rate_roundoff_guard=str(guard),initial_phi_upper=str(initial_phi_upper),
                        new_phi_upper=str(new_phi_upper),whole_wall_darcy_lower=str(darcy_lower)))
                assert trial['seconds']<20 and time.monotonic()-started<20
            comparisons=[]
            for a,b,bound in zip(values,values[1:],contract['profiles'][opt]):
                with localcontext() as ctx:
                    ctx.prec=100;H=D(a['horizon_days']);observed=H*abs(D(a['native_rate'])-D(b['native_rate']))
                    guard=H*(D(a['rate_roundoff_guard'])+D(b['rate_roundoff_guard']))
                    geometry=D(bound['endpoint_response_component_amount_bounds_cm']['geometry_head_darcy'])
                    assert abs(observed-geometry)<=guard
                    assert observed<=D(bound['endpoint_response_amount_bound_cm'])+guard
                    comparisons.append(dict(from_steps=a['steps'],to_steps=b['steps'],endpoint_native_amount_difference_cm=str(observed),
                        conditional_roundoff_guard_cm=str(guard),candidate_endpoint_bound_cm=bound['endpoint_response_amount_bound_cm']))
            profiles[opt]=dict(profiles=values,comparisons=comparisons)
        assert profiles['O0']==profiles['O2']
        result=dict(status='CURRENT198_NATIVE_FROZEN_ENDPOINT_WHOLE_WALL_DARCY_AND_PAIRED_RESPONSE_CONTROLS_PASS_O0_O2',profiles=profiles,
            scope='One existing future endpoint per actual native prefix. Candidate builder preserves macro stocks and geometry, common matrix constitutive probe only. Independent strict Phi upper versus whole-wall Darcy lower proves the max branch at this endpoint.',
            current198_growing_runtime_endpoint_validated=True,time_integrated_response_bound_validated=False,
            early_time_mixed_max_integral_validated=False,coupled_future_validated=False,production_changed=False,model_period_invocations=0,
            original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
        (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
        print([(p['steps'],p['native_work']) for p in profiles['O0']['profiles']])
    finally:
        for archive in stored.opened.values():archive.close()

if __name__=='__main__':run()
