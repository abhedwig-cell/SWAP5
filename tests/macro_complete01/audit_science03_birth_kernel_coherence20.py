"""Reject interpreting independent value/mean approximations as one point curve."""
import json
from decimal import Decimal as D,localcontext
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'birth-kernel-coherence20'
def load(p):return json.loads(p.read_text())
def run():
    fixture=load(RAW/'fixture.json');profiles={}
    for opt in ('O0','O2'):
        native=load(RAW/(opt+'-result.json'))['native']
        assert native['returncode']==0 and native['seconds']<20
        lines=[l.split() for l in native['stdout'].splitlines() if l.strip()]
        assert lines[-1]==['BIRTH_COHERENCE_STUDY_PASS','3792']
        witnesses=[t for t in lines if t[0]=='BIRTH_COHERENCE'];assert len(witnesses)==6
        rows=[]
        with localcontext() as ctx:
            ctx.prec=100;B=lambda v:D.from_float(float(v))
            for t in witnesses:
                _,frame,side,left,right,vleft,vright,eleft,eright,apparent,mean,emean=t
                case=next(c for c in fixture['cases'] if c['frame']==int(frame));begin=B(case['begin'])
                left=B(left);right=B(right);lag=right-left;assert lag>0
                true_left=sum(B(w)*(B(a)+left-begin).sqrt() for a,w in case['atoms'])
                true_right=sum(B(w)*(B(a)+right-begin).sqrt() for a,w in case['atoms'])
                true_mean=sum(B(w)/((B(a)+left-begin).sqrt()+(B(a)+right-begin).sqrt()) for a,w in case['atoms'])
                assert abs(B(vleft)-true_left)<=B(eleft) and abs(B(vright)-true_right)<=B(eright)
                assert abs(B(mean)-true_mean)<=B(emean)
                returned_mean=(B(vright)-B(vleft))/lag
                assert abs(returned_mean-B(mean))>B(emean)
                assert abs(returned_mean-B(mean))<=(B(eleft)+B(eright))/lag+B(emean)
                rows.append(dict(frame=int(frame),side=int(side),lag=str(lag),point_secant=str(returned_mean),
                    independent_mean=str(true_mean),reported_mean=mean,reported_mean_error=emean,
                    left_error=eleft,right_error=eright,point_values_within_bounds=True,mean_within_bound=True,
                    direct_point_derivative_inference_refused=True))
        assert all(D(r['point_secant'])<0 for r in rows if r['side']==2)
        profiles[opt]=dict(rows=rows,work=3792)
    assert profiles['O0']==profiles['O2']
    result=dict(status='INDIVIDUAL_KERNEL_VALUE_MEAN_BOUNDS_PASS_DIRECT_POINT_CURVE_MONOTONICITY_INFERENCE_REJECTED',profiles=profiles,
        finding='At exact frame endpoints the generic kernel returns stored positive-root sums, while immediately adjacent points use the bounded polynomial/recent-root approximation. All six point pairs and separate means satisfy their own independent Decimal100 envelopes. The secant of returned point values is nevertheless roughly0.2to0.36ornegative, while the separately approximated true mean is about1.3e-5. Its mean allowance does not bound that secant. This is not a failure of either stated primitive contract.',
        consequence='A new birth-clock consumer must not interpret the separate kernel mean as a derivative/divided difference of returned endpoint-shortcut point values, or assume those values are monotone. Either construct and qualify one coherent representation with endpoint/roundoff handling, or treat queries as intervals around the continuous target and use the explicitly derived error-band/cut/node-map certificate. The conditional cut derivation concerns the target and bounded evaluations; it did not assume continuity of the returned floating point sequence.',
        next='Prefer the minimal error-aware reference seam: preserve the existing continuous physical target and its context-owned derivative bounds, report actual point uncertainty, and never substitute kernel-mean bounds for point-function derivatives. Reconcile all cut and outer arrival-root sign uncertainties before runtime selection. Native actual-atom/partial arithmetic binding and full source/solver/native qualification remain open.',
        source_error_propagation='CONDITIONAL_TARGET_CUT_BOUND_DERIVED_NATIVE_VALUE_ERROR_AND_OUTER_ROOT_BINDING_OPEN',
        automatic_integration_allowed=False,full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
