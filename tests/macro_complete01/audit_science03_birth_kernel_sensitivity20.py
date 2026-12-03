"""Finite sensitivity of captured crossing inequalities; no source admission."""
import json
from decimal import Decimal as D,localcontext
from run_science03_cold_material import PREVIOUS
from run_science03_arrival_cold import sealed
RAW=PREVIOUS.parent/'birth-kernel-study20'
def load(p):return json.loads(p.read_text())
def run():
    fixture=load(RAW/'fixture.json');audit=load(RAW/'audit.json')
    cost=json.loads(sealed('SCIENCE03_ARRIVAL_EIGHT_COST_EVIDENCE.zip','qualification.json'))['audit']['profiles']['O0']
    envelopes={};sensitivity=[]
    with localcontext() as ctx:
        ctx.prec=100;B=lambda v:D.from_float(float(v));epsilon=B(2**-52);alpha=B(.7873493975544719)
        for case,build in zip(fixture['cases'],audit['profiles']['O0']['builds']):
            assert case['frame']==int(build[1])
            span=B(case['end'])-B(case['begin']);value_conversion=D(0);derivative_conversion=D(0)
            for (age,weight),(a,w) in zip(case['unrounded_atoms'],case['atoms']):
                age=D(age);weight=D(weight);a=B(a);w=B(w);minimum=min(age,a)
                assert minimum>0 and min(weight,w)>0
                # Positive square-root identities/MVT give uniform bounds
                # throughout 0<=elapsed<=span, including exact endpoints.
                value_conversion+=abs(w-weight)*(max(age,a)+span).sqrt()+weight*abs(a-age)/(age.sqrt()+a.sqrt())
                derivative_conversion+=abs(w-weight)/(2*minimum.sqrt())+weight*abs(a-age)/(4*minimum*minimum.sqrt())
            value_error=B(build[6])+value_conversion
            derivative_error=B(build[7])+derivative_conversion
            envelopes[case['frame']]=dict(value_conversion=str(value_conversion),derivative_conversion=str(derivative_conversion),
                value_error=str(value_error),derivative_error=str(derivative_error),span=str(span),frame_end=case['end'])
        for label in ('full','half'):
            for t in cost[label]['ARRIVAL8_CROSSING']:
                _,day,frame,work,margin,upper,lower=t;frame=int(frame)
                e=envelopes[frame];tau=B(day)-B(e['frame_end']);assert tau>0
                margin=B(margin);upper=B(upper);lower=B(lower)
                denominator=2*alpha*upper/lower-1;assert denominator>0
                # Reconstruct the coefficient of the captured inequality,
                # with a deliberately outward finite roundoff pad. This is
                # conditional sensitivity, not a new native guard.
                ratio=(2-margin)/denominator*(1+256*epsilon)
                allowance=D(e['value_error'])+B(2e-15)
                stressed_lower=lower-allowance/tau
                stressed_upper=upper+D(e['derivative_error'])
                assert stressed_lower>0
                stressed_margin=2-ratio*max(D(0),2*alpha*stressed_upper/stressed_lower-1)
                assert stressed_margin>0
                sensitivity.append(dict(route=label,day=day,frame=frame,original_margin=str(margin),
                    inferred_ratio=str(ratio),stress_reference_allowance=str(allowance),
                    stressed_clock_lower=str(stressed_lower),stressed_clock_upper=str(stressed_upper),
                    stressed_margin=str(stressed_margin)))
    result=dict(status='CAPTURED_CROSSING_INEQUALITIES_REMAIN_POSITIVE_UNDER_INTERVAL_KERNEL_FIXTURE_STRESS',
        envelopes=envelopes,sensitivity=sensitivity,min_stressed_margin=str(min(D(t['stressed_margin']) for t in sensitivity)),
        scope='Uniform real-function conversion envelopes from exact positive square-root identities/MVT, added to existing production kernel value/divided-difference allowances. Six captured crossing inequalities stay positive when the clock lower scale is reduced by (kernel envelope+original2e-15reference ceiling)/minimum age and the upper derivative is enlarged by the kernel derivative envelope. Ratio reconstructed from captured native margin/clock words with explicit finite256eps outward pad; conditional finite sensitivity only.',
        limitations='This is not a new production crossing certificate. The fixture atoms are highprecision-derived binary inputs; native prepared-atom and fresh partial-source arithmetic remain unbound. The added2e-15 is a conservative stress, not an accepted enlarged reference tolerance. Uncertainty of source currentclock, partial-source derivatives, time rounding, cut displacement and cut-dependent quadrature must be reconciled in the actual operator. Positive captured inequalities do not prove root existence, one crossing for all regimes, conservation or application qualification.',
        next='Derive and qualify the positive-part/cut-dependent quadrature error for the actual declared source uncertainty before implementing/selecting a fast birth-reference source operator. Preserve original query/rate/cell/mass guards and budget; no automatic use of this stress calculation.',
        automatic_integration_allowed=False,full_macro_goal_achieved=False)
    (RAW/'sensitivity.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],len(sensitivity),result['min_stressed_margin'])
if __name__=='__main__':run()
