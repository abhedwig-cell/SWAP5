"""Weight the two independent point controls in their actual time rule.

This verifies two components of a sampled event; it does not admit that event
or claim convergence of either the outer time or old material quadrature.
"""
import json
import math
from pathlib import Path
from audit_science03_active_reference_error import gauss
from run_science03_new_contact_reference import RAW,PREVIOUS,SOURCE
from run_science03_stable_retention_fit import RAW as BUILDS,StableSoil
from run_science03 import RECORD,sha


def main():
    variants=[]
    for opt in ('O0','O2'):
        candidate=json.loads((PREVIOUS/(opt+'-result.json')).read_text())
        old=json.loads((SOURCE/(opt+'-final.bin')).read_bytes()[40:])['state']
        soil=StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1)
        c=soil.coefficients();a,ab=c[40],c[41];d0=.405-old['theta']
        cuts=sorted([0.,math.sqrt(.1),1.,math.sqrt(5.),math.sqrt(-old['head'])])
        weights=[]
        for left,right in zip(cuts,cuts[1:]):
            for node,w in gauss(4):
                s=(left+right)/2+(right-left)*node/2
                weights.append((s*s,candidate['event']['duration']*2*s*ab/(1-a*s*s)**2/d0*(right-left)*w/2))
        points=[]
        for index,row in enumerate(r for r in candidate['event']['rows'] if r['new_contact']['mode']=='COMPLETE_NEW_AGE_PARTITION'):
            matches=[weight for H,weight in weights if -H==row['head']]
            assert len(matches)==1
            weight=matches[0];coarse=json.loads((RAW/(f'{opt}-{index}-2e-12-result.json')).read_text())
            fine=json.loads((RAW/(f'{opt}-{index}-5e-13-result.json')).read_text())
            rate,estimated_error=fine['values'][:2]
            points.append(dict(index=index,head=row['head'],time_weight_days=weight,
                candidate_rate=row['new_excess'],independent_rate=rate,
                weighted_difference_cm=weight*(rate-row['new_excess']),
                weighted_independent_estimated_error_cm=weight*estimated_error,
                weighted_independent_refinement_difference_cm=weight*abs(rate-coarse['values'][0]),
                weighted_contact_omission_bound_cm=weight*float(row['new_contact']['rate_contact_error_upper']),
                coarse_result_sha256=sha(RAW/(f'{opt}-{index}-2e-12-result.json')),
                fine_result_sha256=sha(RAW/(f'{opt}-{index}-5e-13-result.json'))))
        difference=sum(abs(p['weighted_difference_cm']) for p in points)
        assert difference<2e-15
        variants.append(dict(optimization=opt,points=points,sum_absolute_weighted_difference_cm=difference,
            candidate_native_unchanged=candidate['host_native_unchanged'],candidate_work=candidate['work']))
    assert variants[0]['points']==[dict(p,coarse_result_sha256=variants[0]['points'][i]['coarse_result_sha256'],fine_result_sha256=variants[0]['points'][i]['fine_result_sha256']) for i,p in enumerate(variants[1]['points'])]
    result=dict(status='TWO_LATE_CONTACT_COMPONENT_CONTROLS_PASSED_EVENT_NOT_ADMITTED',variants=variants,
        independent_method='Separate Fortran real128 raw-history counter and adaptive positive-part integration, two requested tolerances, no assumed root count.',
        limitations=['Adaptive Simpson error is a numerical estimate, not a formal quadrature enclosure.',
            'Only the two late nodes of the fixed time-order-four rule are tested.',
            'Outer time and old material quadrature remain unqualified; no phase state or production change.'],
        source_sha256=sha(Path(__file__)))
    (RAW/'weighted-controls.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
