"""Value-only kernel role for an error-aware target-reference consumer."""
import json,struct
from decimal import Decimal as D,localcontext
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'birth-value-kernel20'
def load(p):return json.loads(p.read_text())
def bits(v):return struct.pack('<d',float(v)).hex()
def run():
    fixture=load(RAW/'fixture.json');profiles={}
    for opt in ('O0','O2'):
        native=load(RAW/(opt+'-result.json'))['native'];assert native['returncode']==0 and native['seconds']<20
        lines=[l.split() for l in native['stdout'].splitlines() if l.strip()]
        builds=[t for t in lines if t[0]=='BIRTH_VALUE_BUILD'];points=[t for t in lines if t[0]=='BIRTH_VALUE_POINT']
        assert [list(map(int,t[1:6])) for t in builds]==[[25,428,2,5,84],[27,468,2,5,92],[29,508,2,5,100]]
        assert lines[-2:]==[['BIRTH_VALUE_BUDGET_GUARDS_PASS','508','3651'],['BIRTH_VALUE_KERNEL_PASS','3651']]
        expected={(c['frame'],float(p['day'])):p for c in fixture['cases'] for p in c['points']}
        assert len(points)==len(expected)==159
        rows=[];changed=0
        with localcontext() as ctx:
            ctx.prec=100;B=lambda v:D.from_float(float(v));epsilon=B(2**-52)
            for t in points:
                _,frame,day,value,error,work=t;p=expected[(int(frame),float(day))]
                assert abs(B(value)-D(p['binary_prefix_truth']))<=B(error)
                partial=D(p['partial']);rounded_partial=float(partial);composed=float(value)+rounded_partial
                allowance=B(error)+D(p['input_conversion_difference'])+abs(B(rounded_partial)-partial)+4*epsilon*B(composed)
                difference=abs(B(composed)-D(p['physical_truth']));assert difference<=allowance<D('2e-15')
                changed+=bits(composed)!=bits(p['raw'][0])
                rows.append(dict(frame=int(frame),day=day,prefix=value,prefix_error=error,work=int(work),
                    finite_composed_allowance=str(allowance),finite_composed_difference=str(difference)))
        profiles[opt]=dict(builds=builds,rows=rows,build_work=sum(int(t[2]) for t in builds),
            point_work=sum(r['work'] for r in rows),whole_native_work=3651,changed_reference_words=changed)
    assert profiles['O0']==profiles['O2']
    p=profiles['O0']
    result=dict(status='VALUE_ONLY_INTERVAL_KERNEL_ROLE_PASS_FOR_TARGET_ERROR_BANDS_NATIVE_CONTEXT_SOURCE_NOT_IMPLEMENTED',profiles=profiles,
        largest_finite_allowance=str(max(D(t['finite_composed_allowance']) for t in p['rows'])),
        scope='Same3fixed source fixtures and159frame/daypairs, one predetermined1e-15kernel allocation. Existing production value-only constructor degree2 and5recentroots;1404actualbuild+1230pointwork,3651wholeunit includingexact/onebelow/identity/horizon/endpointguards. O0checked/trapped/O2exact, independentDecimal100 value/composite checks. No separate kernel mean is requested or interpreted as a derivative of returned point values.',
        rationale='The error-aware cut certificate uses derivative bounds of the continuous physical target from the existing context, not a derivative of endpoint-shortcut returned values. A new past-birth point-reference role therefore need not request an unrelated kernel mean approximation. This does not authorize removing mean preparation from the existing future-horizon prefix used by young_H.',
        limitations='Highprecision-derived binary coefficient fixtures, not a native context-owned evaluator. Actual native atom binding/partial source/arithmetic and fullproposal cost remain unmeasured. Larger declared point errors and endpoint incoherence are explicit; only a target/error-band consumer is permissible without an additional coherent representation. No automatic dispatch, new source law, solver/state/default change or model completion.',
        next='Implement the explicit native context-owned past-birth reference seam using actual S7macro430words and native atoms, fresh partial source and full reported point uncertainty. Keep physical target derivative/crossing bounds separate, reconcile cut/node-map and outer arrival-root sign uncertainties, and qualify actual totalwork/native/science before runtime selection.',
        automatic_integration_allowed=False,full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],p['build_work'],p['point_work'],result['largest_finite_allowance'])
if __name__=='__main__':run()
