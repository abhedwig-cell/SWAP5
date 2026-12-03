"""Finite kernel/reference feasibility, not a coupled source error certificate."""
import json,struct
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'birth-kernel-study20'
def load(p):return json.loads(Path(p).read_text())
def bits(v):return struct.pack('<d',float(v)).hex()
def run():
    fixture=load(RAW/'fixture.json');profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));native=r['native']
        assert native['returncode']==0 and native['seconds']<20
        lines=[l.split() for l in native['stdout'].splitlines() if l.strip()]
        builds=[t for t in lines if t[0]=='BIRTH_KERNEL_BUILD']
        pointrows=[t for t in lines if t[0]=='BIRTH_KERNEL_POINT']
        assert [list(map(int,t[1:6])) for t in builds]==[[25,1122,3,5,84],[27,1226,3,5,92],[29,1330,3,5,100]]
        assert lines[-1]==['BIRTH_KERNEL_STUDY_PASS','9153']
        assert lines[-2]==['BIRTH_KERNEL_BUDGET_GUARDS_PASS','1330','9153']
        rows=[];changed=0
        with localcontext() as ctx:
            ctx.prec=100;B=lambda v:D.from_float(float(v));epsilon=B(2**-52)
            expected={(c['frame'],float(p['day'])):p for c in fixture['cases'] for p in c['points']}
            assert len(pointrows)==len(expected)==159
            for t in pointrows:
                frame=int(t[1]);q=float(t[2]);p=expected[(frame,q)]
                prefix=B(t[3]);error=B(t[4]);derivative=B(t[6]);derivative_error=B(t[7])
                prefix_difference=abs(prefix-D(p['binary_prefix_truth']))
                derivative_difference=abs(derivative-D(p['binary_derivative']))
                assert prefix_difference<=error and derivative_difference<=derivative_error
                partial=D(p['partial']);rounded_partial=float(partial)
                composed=float(t[3])+rounded_partial
                # This is an independently composed test value. It is not a
                # native partial-source evaluator or a production allowance.
                allowance=error+D(p['input_conversion_difference'])+abs(B(rounded_partial)-partial)+4*epsilon*B(composed)
                difference=abs(B(composed)-D(p['physical_truth']));assert difference<=allowance
                changed+=bits(composed)!=bits(p['raw'][0])
                rows.append(dict(frame=frame,day=q,prefix=t[3],prefix_error=t[4],prefix_difference=str(prefix_difference),
                    derivative=t[6],derivative_error=t[7],derivative_difference=str(derivative_difference),
                    composed=composed,composed_difference=str(difference),finite_composed_allowance=str(allowance),
                    original_raw_error=p['raw'][1],point_work=int(t[5]),derivative_work=int(t[8])))
        profiles[opt]=dict(builds=builds,rows=rows,changed_reference_words=changed,
            build_work=sum(int(t[2]) for t in builds),point_work=sum(x['point_work'] for x in rows),
            diagnostic_derivative_work=sum(x['derivative_work'] for x in rows),whole_native_work=9153)
    assert profiles['O0']==profiles['O2']
    p=profiles['O0']
    result=dict(status='ACTUAL_POSITIVE_ROOT_KERNEL_FIXTURES_VALUE_AND_DERIVATIVE_ENVELOPES_PASS_INTERVAL_COMPOSITION_NOT_ADMITTED',profiles=profiles,
        largest_finite_composed_difference=str(max(D(t['composed_difference']) for t in p['rows'])),
        largest_finite_composed_allowance=str(max(D(t['finite_composed_allowance']) for t in p['rows'])),
        scope='Three highprecision-derived binary kernel fixtures from original S7 temporal frames25/27/29, with all157 captured valid birth days and159 actual frame/day pairs. Real production agecache degree3/recent5 kernels: exact measured source/coefficient/query work, finite independent Decimal100 value and derivative envelopes, actual exact/onebelow construction budgets and identity/horizon/endpoint guards, O0checked/trapped/O2exact. The partial affine source is reconstructed in Python/highprecision, not timed or qualified as a new native production operator. No production source/interface/solver/state/default changes.',
        limitations='Reference words do change and interval allowances are larger than original raw allowances. Binary fixture atoms are rounded highprecision coefficients, not claimed native prepared-atom words. Finite composite error bounds explicitly include measured input conversion and partial rounding, but are not a uniform physical-source/cut/quadrature/IEEE certificate. Preparation of native context atoms, partial source cost, locator reuse, accepted states and whole proposal performance remain unmeasured. No claim of eighthstep completion or relaxation of existing criteria.',
        next='Use these measured source/derivative envelopes to derive uniform propagation through old-gap positivity, crossing uniqueness and cut-dependent positive quadrature. Then implement only an explicit context-owned interval reference seam with native atom/arithmetic binding and fresh partial source; qualify source errors/actual totalwork before selecting it automatically. Preserve all physical/native/budget gates and original16endpoint/32 controls; no broader solver campaign.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],p['build_work'],p['point_work'],p['diagnostic_derivative_work'],p['changed_reference_words'])
    print(result['largest_finite_composed_difference'],result['largest_finite_composed_allowance'])
if __name__=='__main__':run()
