"""Independent conservative interval check for the early native mixed-max response."""
import json,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from audit_science03_history_prefix_functional import B,rows,load
from run_science03_cold_material import PREVIOUS
from run_science03 import sha
RAW=PREVIOUS.parent/'history-frozen-early'

def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));values=[]
        for n,record in r['runs'].items():
            started=time.monotonic();t=record['trial'];work=0
            with localcontext() as ctx:
                ctx.prec=100
                base,epoch,M,C,T0=map(B,rows(t,'PREFIX_OWNER')[0])
                ts,tr,smax,alpha,height,diam,wall=map(B,rows(t,'PREFIX_CONFIG')[0])
                day,h,theta,wet,T=map(B,rows(t,'FROZEN_INPUT')[0]);dt=day-base
                assert dt==D(2)**-40
                candidate=rows(t,'FROZEN_CANDIDATE')[0];status=rows(t,'FROZEN_STATUS')[0]
                assert candidate[:2]==['T','1'] and B(candidate[4])==0 and status[:4]==['T','T','T','1']
                paid=int(status[5]);assert paid==int(candidate[2])+int(status[4])<=20000
                error=B(candidate[3]);frames=[list(map(B,f[3:])) for f in rows(t,'PREFIX_FRAME')]
                A=4*wall/diam*(1-C/height).sqrt()*smax/(ts-tr)**alpha;d=ts-theta
                dc=8*wall/diam**2*(B(.33)+(1-B(.33))*(1-(d/(ts-tr))**alpha))
                initial=frames[0];seed=A*(ts-initial[2])**alpha*initial[8]/M*(1-epoch).sqrt()
                phi_initial=A*(d+T+error)**alpha/(2*(day-epoch).sqrt());minimum_D=dc*(-h)
                assert phi_initial<minimum_D
                gap_upper=d+T+error-seed;assert gap_upper>0
                excess_upper=D(0)
                for ta,tb,th0,th1,c0,c1,l0,l1,wa,wb in frames:
                    work+=1;assert work<=20000
                    assert c0==c1==C and l0==l1==0 and wb>=wa and day>tb
                    if wb==wa:continue
                    speed=(wb-wa)/(tb-ta)
                    # max(Phi-D,0)<=Phi, Tbirth>=seed, exact affine age integral.
                    excess_upper+=A*gap_upper**alpha*speed*((day-ta).sqrt()-(day-tb).sqrt())
                exact_D=dc*wet*(wet/2-h)
                rate,dr,initial_excess,past_excess,young_excess,native_error=map(B,rows(t,'FROZEN_RATES')[0])
                guard=128*(D(2)**-52)*(abs(exact_D)+excess_upper)
                assert abs(dr-exact_D)<=guard and initial_excess==young_excess==0 and past_excess>0
                assert abs(rate-dr-past_excess)<=guard
                # The actual continuum wall integral is in [D,D+excess_upper].
                # The native midpoint +/- allowance must contain that independent interval.
                assert rate-native_error<=exact_D+guard
                assert rate+native_error>=exact_D+excess_upper-guard
                amount_error=dt*native_error;assert amount_error<D('2e-15')
                assert sha(Path(r['folder'])/n/'roundtrip.bin')==record['input_sha256']
                values.append(dict(steps=int(n),native_work=paid,independent_operations=work,
                    independent_darcy_rate=str(exact_D),independent_excess_upper=str(excess_upper),
                    native_midpoint_rate=str(rate),native_rate_allowance=str(native_error),
                    native_amount_allowance_cm=str(amount_error),whole_wall_phi_initial_upper=str(phi_initial),
                    whole_wall_darcy_lower=str(minimum_D)))
            assert t['seconds']<20 and time.monotonic()-started<20
        profiles[opt]=values
    assert profiles['O0']==profiles['O2']
    result=dict(status='CURRENT198_EARLY_MIXED_MAX_ENCLOSURE_CONTAINS_INDEPENDENT_WALL_INTERVAL_O0_O2',profiles=profiles,
        scope='Actual native candidate/GROW at t0+2^-40, fixed stocks/geometry and common matrix probe. Positive past excess is a bounded enclosure midpoint; its allowance is approximately the entire excess. It is not an accurate instantaneous flux observation.',
        mathematical_scope='Conditional Decimal100 with prior chronological monotonic-clock result, exact affine age-kernel integral and a binary64/libm guard. Initial material is strictly Darcy. All new-material excess is independently bounded above by its full Phi integral.',
        accurate_instantaneous_flux_qualified=False,coupled_future_validated=False,time_integrated_response_bound_validated=False,
        production_changed=False,model_period_invocations=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
    print([(p['steps'],p['native_work'],p['native_amount_allowance_cm']) for p in profiles['O0']])

if __name__=='__main__':run()
