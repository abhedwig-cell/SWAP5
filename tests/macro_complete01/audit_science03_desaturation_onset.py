"""Independent drainage-onset limits selecting the absorption activation state.

Prescribed constant wet support with measured resupply, Darcy off. This is a
physical process discriminator, not a native full-cycle implementation test.
"""
import json
import math
import time
from run_science03 import RECORD
from run_science03_unified_phase import RAW as PREVIOUS

RAW=PREVIOUS.parent/'desaturation-onset'


def run():
    RAW.mkdir(exist_ok=True);start=time.monotonic()
    original=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange']
    assert all(r['alpha']>.5 for r in original)
    F=.95;Q=.01;wet_gamma=.4*math.sqrt(.95)*.6;moisture_range=.35
    cases=[]
    # Actual layer1 alpha plus one declared exact alpha1/2 control.
    for alpha,horizons in ((original[0]['alpha'],(1e-4,1e-6,1e-8)),(.5,(1e-4,))):
        L=wet_gamma*original[0]['smax']/(2*moisture_range**alpha);q=Q/F
        asymptotic=[]
        for horizon in horizons:
            lam=2*L*q**(alpha-1)*horizon**(alpha-.5)/F
            def rhs(v,x):
                if x<0:raise ValueError('Negative onset deficit')
                return 2*v-lam*x**alpha
            if alpha==.5:
                root=2/(lam/2+math.sqrt((lam/2)**2+4))
                reference=root*root
            else:
                x=0.;nref=1024;dv=1/nref
                for i in range(nref):
                    v=i*dv;a=rhs(v,x);b=rhs(v+dv/2,x+dv*a/2)
                    c=rhs(v+dv/2,x+dv*b/2);d=rhs(v+dv,x+dv*c)
                    x+=dv*(a+2*b+2*c+d)/6
                reference=x
                first=1-lam/(2*alpha+1)
                relative_remainder=abs(reference-first)/(lam/(2*alpha+1))
                asymptotic.append(relative_remainder)
            refinements=[]
            for n in (64,128,256):
                x=J=0.;work=0;dv=1/n
                for i in range(n):
                    v0=i*dv;v1=(i+1)*dv
                    target=x+(v1*v1-v0*v0);lo=0.;hi=target
                    for _ in range(64):
                        work+=1
                        if work>20000:raise RuntimeError('Onset root work limit')
                        value=(lo+hi)/2;r=value+dv*lam*value**alpha-target
                        if abs(r)<2e-16:break
                        if r>0:hi=value
                        else:lo=value
                    else:raise RuntimeError('Onset scalar iteration limit')
                    # The physical exchange is formed from the Philip kernel
                    # in u, independently of the matrix stock difference.
                    J+=F*q*horizon*dv*lam*value**alpha;x=value
                deficit=q*horizon*x;matrix=.95*.405-F*deficit;macro=.03
                matrix_residual=matrix-.95*.405+Q*horizon-J
                assert 0<deficit<q*horizon and matrix>0 and macro>0
                assert abs(matrix_residual)<2e-14
                refinements.append(dict(n=n,scaled_deficit=x,reference_error=abs(x-reference),
                    physical_deficit=deficit,exchange=J,withdrawal=Q*horizon,resupply=J,
                    matrix_residual=matrix_residual,work=work))
            errors=[r['reference_error'] for r in refinements]
            assert all(a>b for a,b in zip(errors,errors[1:]))
            cases.append(dict(alpha=alpha,horizon=horizon,lambda_scaled=lam,scaled_reference=reference,
                reference_kind='Exact similarity' if alpha==.5 else 'Independent transformed-time RK4,1024steps',refinements=refinements,
                relative_asymptotic_remainder=None if alpha==.5 else relative_remainder))
        if alpha>.5:assert all(a>b for a,b in zip(asymptotic,asymptotic[1:]))
    # Counterexample for reviving pre-saturation absorption history. A positive
    # ancestral T-Tbirth leaves positive Sact at exactly zero storage deficit.
    residual_history=.01
    spurious=original[0]['smax']*(residual_history/moisture_range)**original[0]['alpha']
    assert spurious>0
    raw=dict(cases=cases,original_parlange_exponents=[r['alpha'] for r in original],
        finite_onset_exponent=original[0]['alpha']-.5,
        pre_epoch_reference_counterexample=dict(theta_equals_theta_s=True,ancestral_reference_difference=residual_history,
            spurious_sorptivity_if_revived=spurious,new_activation_sorptivity=0.),
        actual_parameters=dict(F=F,Q=Q,wet_gamma=wet_gamma,smax=original[0]['smax'],range=moisture_range),
        seconds=time.monotonic()-start,production_changed=False,
        scope='Constant prescribed wet support, Darcy off, matrix withdrawal and measured exchange to an externally maintained wet reservoir. Matrix storage and kernel exchange independently checked; finite macropore evolution is not solved or qualified. No O0/O2 full-cycle or coupled native drainage claim.')
    assert raw['seconds']<20
    (RAW/'raw.json').write_text(json.dumps(raw,indent=2)+'\n')
    qualification=dict(status='DRAINAGE_ONSET_ACTIVATION_LIMITS_QUALIFIED_PROCESS_ONLY',
        contract='SCIENCE03_DESATURATION_MEMORY_CONTRACT.json',
        exact_half_exponent_control=True,actual_layer1_asymptotic_remainder_decreases=True,
        original_observed_exponents_all_above_half=True,matrix_stock_and_kernel_exchange_balance_pass=True,
        max_kernel_root_work=max(x['work'] for r in cases for x in r['refinements']),work_cap=20000,
        max_matrix_stock_residual=max(abs(x['matrix_residual']) for r in cases for x in r['refinements']),
        seconds=raw['seconds'],route_cap=20,compiled_o0_o2='NOT_CLAIMED: analytical/independent Python process-limit audit',
        next='Implement explicit activation epoch/active reference in the same cyclic owner; then qualify native-coupled release and whole phase cycle with O0/O2.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RECORD/'SCIENCE03_DESATURATION_ONSET_QUALIFICATION.json').write_text(json.dumps(qualification,indent=2)+'\n')
    print(json.dumps(qualification))


if __name__=='__main__':run()
