"""Conditional cut-dependent positive-rule sensitivity on completed requests.

This derives a discrete quadrature perturbation bound, not continuum accuracy
or a validated IEEE/libm certificate. No runtime source/guard is changed.
"""
import json,math
from decimal import Decimal as D,localcontext
from run_science03_arrival_cold import sealed
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'birth-kernel-study20'
def load(p):return json.loads(p.read_text())
def run():
    fixture=load(RAW/'fixture.json');kernel=load(RAW/'sensitivity.json')
    capture=json.loads(sealed('SCIENCE03_ARRIVAL_EIGHT_VALUES_EVIDENCE.zip','cost/O0/record.json'))
    cost=json.loads(sealed('SCIENCE03_ARRIVAL_EIGHT_COST_EVIDENCE.zip','qualification.json'))['audit']['profiles']['O0']
    base=json.loads(sealed('SCIENCE03_INCREMENTAL_INTEGRATED_EVIDENCE.zip','raw/integrated32/O0-result.json'))
    input_text=sealed('SCIENCE03_INCREMENTAL_INTEGRATED_EVIDENCE.zip','raw/integrated32/O0-input.txt').decode().splitlines()
    table={}
    for line in base['runs'][0]['stdout'].splitlines():
        t=line.split()
        if t and t[0]=='ARRIVAL_FMR_FRAME' and t[2]=='1':table[int(t[1])]=list(map(float,t[4:]))
    inputs={};outputs={}
    for r in capture['runs']+capture['retry_runs']:
        for line in r['stderr'].splitlines():
            t=line.split()
            if not t:continue
            if t[0]=='ARRIVAL8_INPUT':inputs[float(t[3])]=t
            if t[0]=='ARRIVAL8_GROWN_SOURCE' and t[5]=='T':outputs[float(t[2])]=t
    cases=[]
    with localcontext() as ctx:
        ctx.prec=100;B=lambda v:D.from_float(float(v));epsilon=B(2**-52);alpha=B(.7873493975544719)
        power=lambda z:(z.ln()*alpha).exp() if z else D(0)
        gamma=D(4)/B(10)*(1-B(.05)).sqrt()
        A=gamma*B(2.129973435840454)/power(B(.405)-B(.055))
        nq=int(input_text[10]);assert nq==24
        sum_weights=sum(B(line.split()[1])/2 for line in input_text[11:11+nq])
        assert abs(sum_weights-1)<32*nq*epsilon
        for route in ('full','half'):
            for t in cost[route]['ARRIVAL8_CROSSING']:
                _,day,idx,work,old_margin,clock_upper,clock_lower=t
                day_float=float(day)
                if day_float not in outputs:continue
                idx=int(idx);source=outputs[day_float];p=inputs[day_float]
                begin,end,_,_,_,_,wet0,wet1=map(B,table[idx])
                now=B(day);origin=B(p[2]);newwet=B(p[4]);kh=B(p[5]);shape=B(p[6]);Tnow=B(source[8])
                Dcoef=8*shape*kh/B(10)**2
                tau=now-end;a=tau.sqrt();b=(now-begin).sqrt();width=b-a
                speed=(wet1-wet0)/(end-begin);base_gap=newwet-wet1
                assert min(tau,width,speed,Dcoef)>0 and base_gap>=0
                frame=next(c for c in fixture['cases'] if c['frame']==idx)
                left=next(q for q in frame['points'] if B(q['day'])==begin)
                right=next(q for q in frame['points'] if B(q['day'])==end)
                birth_left=D(left['physical_truth']);birth_right=D(right['physical_truth'])
                # Conditional on the original reference ceiling and existing
                # elementary/library evaluation allowances. These ceilings
                # are not enlarged by this study.
                current_error=B(2e-15)+128*epsilon*abs(Tnow)
                birth_error=B(2e-15)
                time_error=B(clock_upper)*8*epsilon*max(D(1),abs(now))
                reference_error=current_error+birth_error+time_error
                gap_min=Tnow-current_error-birth_right
                gap_max=Tnow+current_error-birth_left
                safe_gap=gap_min-reference_error
                assert safe_gap>0
                lower=B(clock_lower)-current_error/tau
                upper=B(clock_upper)+D(kernel['envelopes'][str(idx)]['derivative_error'])
                assert lower>0
                ratio=max(D(1),base_gap/(speed*tau))*(1+256*epsilon)
                margin=2-ratio*max(D(0),2*alpha*upper/lower-1)
                assert margin>0
                positive_max=A*power(gap_max+reference_error)
                darcy_max=2*b*Dcoef*(base_gap+speed*(b*b-tau))
                evaluation_error=128*epsilon*(positive_max+darcy_max)
                value_error=A*alpha*power(safe_gap)/safe_gap*reference_error+evaluation_error
                lipschitz=2*b*A*alpha*power(safe_gap)/safe_gap*upper+2*Dcoef*(base_gap+speed*(3*b*b-tau))
                spacing=B(math.ulp(float(b)))
                band=value_error+B(2e-20)+8*spacing*lipschitz
                slope=2*Dcoef*speed*tau*margin-2*b*alpha*upper*band/safe_gap
                assert slope>0
                cut_shift=min(width,2*band/slope+16*spacing)
                rate_bound=speed*sum_weights*(2*width*value_error+cut_shift*(positive_max+width*lipschitz))
                quadrature_roundoff=(128*nq*epsilon*speed*width*positive_max+
                    speed*sum_weights*width*lipschitz*8*epsilon*b)
                integrated=(now-origin)*(rate_bound+quadrature_roundoff)
                assert integrated<D('2e-15')
                cases.append(dict(route=route,day=day,frame=idx,minimum_gap=str(safe_gap),
                    reference_error_ceiling=str(reference_error),G_error=str(value_error),crossing_margin=str(margin),
                    band_slope_lower=str(slope),cut_shift_bound=str(cut_shift),support_width=str(width),
                    rate_difference_bound=str(rate_bound+quadrature_roundoff),integrated_difference_bound_cm=str(integrated)))
    # Exact rational polynomial counterexample: positivity of a quadrature
    # rule alone does not remove its moving-cut/node-map sensitivity.
    with localcontext() as ctx:
        ctx.prec=100;K=D(1600);delta=D('1e-8');cut=D(1)+delta;horizon=D('1.0001')
        G=lambda u:1-u+K*u*u*(1-u)*(1-u)
        perturbation=-G(cut);assert perturbation>0
        before=G(D('.5'));after=cut*(G(cut/2)+perturbation)
        observed=abs(after-before);incorrect_bound=horizon*perturbation
        slope_upper=-1+2*K*horizon*(horizon-1)*(2*horizon-1)
        assert slope_upper<0 and G(horizon)+perturbation<0
        M=1+K/16+perturbation;L=1+2*K*horizon*(2*horizon-1)
        correct_bound=incorrect_bound+delta*(M+horizon*L)
        assert observed>incorrect_bound and observed<=correct_bound
        negative=dict(kind='EXACT_POLYNOMIAL_POSITIVE_MIDPOINT_RULE_NOT_A_MODEL_ROUTE',
            function='G(u)=1-u+1600*u^2*(1-u)^2',old_cut='1',new_cut=str(cut),
            constant_perturbation=str(perturbation),observed_rule_difference=str(observed),
            rejected_fixed_domain_only_bound=str(incorrect_bound),cut_and_node_map_bound=str(correct_bound),
            uniqueness='G>=1-u>=0 on[0,1]; derivative is strictly negative on[1,1.0001] by the displayed rational upper bound. G+perturbation has exact zero atnew_cut. No iterative root search or SWAP model invocation.',
            derivative_upper_on_root_interval=str(slope_upper),
            limitation='Generic positive-rule counterexample. It is not the physical SWAP source, not a24point application test and not a continuum quadrature failure claim.')
    assert len(cases)==3
    totals={}
    for case in cases:totals[case['route']]=totals.get(case['route'],D(0))+D(case['integrated_difference_bound_cm'])
    assert all(v<D('2e-15') for v in totals.values())
    result=dict(status='CONDITIONAL_CUT_DEPENDENT_POSITIVE_QUADRATURE_BOUND_FINITE_COMPLETED_REQUESTS_BELOW_CELL_CEILING',cases=cases,negative_control=negative,
        totals_cm={k:str(v) for k,v in totals.items()},
        definitions='G(u)=A*gap(u)^alpha-2uD*(base+v*(u^2-tau)), a=sqrt(tau), b=sqrt(now-framebegin), h=b-a. Clock derivative upper U and lower gap/u^2 scale L give margin m=2-rho*max(0,2alphaU/L-1). In |G|<=E, Gprime<=-2Dv*tau*m+2b*alpha*U*E/gap_min. Positive band slope kappa therefore bounds displacement of clipped roots from perturbed evaluations.',
        derivation=['For two evaluators each within E of the same continuous G, accepted cut residual <=r or bracket width <=8ulp gives cut separation delta<=min(h,2(E+r+8ulp*L_G)/kappa+16ulp). This includes clipped empty/full positive support; positive band slope forbids a second passage through the uncertainty band.',
            'For positive quadrature weights nu with sum S, Q(c,G)=v(c-a)sum nu*max(G(a+(c-a)t),0). Positive-part is1-Lipschitz. Fixed-cut evaluator perturbation contributes <=2vS*h*E. Moving the cut contributes <=vS*delta*(M+h*L_G), using the product and node-map Lipschitz bounds. This bounds change of the frozen positive rule; it does not prove continuum quadrature accuracy.',
            'Use M>=sup Gplus and L_G>=sup abs(Gprime) over[a,b], including source uncertainties and strict positive lower gap. Add actual evaluator and final positive accumulation floating allowances separately. All quantities must be finite/outward conservative in an admitted implementation.'],
        scope='Three affected temporal supports of the two actually completed source requests. Captured physical inputs/clock bounds and independently reconstructed endpoint references. Existing2e-15reference ceilings, conservative library/basic-operation128eps assumption and24point positive rule; conditional finite Decimal100 evaluation, no new model/native runs or changed numerical limits.',
        limitations='Not a production or formal IEEE/libm certificate. It assumes the captured clock/source envelopes, future reference evaluator error ceiling, fresh partial-source arithmetic and elementary evaluation allowances hold. Native prepared-atom binding and the actual new evaluator are not implemented. Partial budget-failed source requests and later locator requests are not qualified here. Source/Richards/phase/mass/native/temporal/grid/application gates remain mandatory.',
        next='Implement only an explicit context-owned native birth-interval evaluator. Verify actual atom/partial arithmetic, report value and derivative envelopes, and compute this cut-dependent error allowance from actual bounds before any runtime selection. Reconcile strict-Darcy source uncertainty as a sum of current and birth errors; never reuse an insufficient old envelope. Preserve original query/rate/cell thresholds and budget.',
        automatic_integration_allowed=False,full_macro_goal_achieved=False)
    (RAW/'cut-bound.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],result['totals_cm'])
if __name__=='__main__':run()
