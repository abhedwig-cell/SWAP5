"""Independent finite arithmetic/source comparisons for the explicit helper."""
import json
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import RECORD,sha
from run_science03_arrival_cold import sealed
from run_science03_cold_material import PREVIOUS
from audit_science03_past_enclosure20 import values
ROOT=PREVIOUS.parent

def load(p):return json.loads(Path(p).read_text())
def run():
    profiles={}
    for opt in ('O0','O2'):
        native=load(ROOT/'excess-enclosure-guards20'/(opt+'-result.json'))['native']
        assert native['returncode']==0 and native['seconds']<20
        t=native['stdout'].split();assert t[:3]==['EXCESS_ENCLOSURE_GUARDS_PASS','15','110']
        with localcontext() as ctx:
            ctx.prec=100;B=lambda v:D.from_float(float(v))
            tau=B(1e-6);span=tau;a=tau.sqrt();b=(tau+span).sqrt()
            truth=(B(1.1)-1)*span/(a+b)*2*b*B(.08)*(B(1e-5)+span)
            assert B(t[3])>=truth and B(t[5])>=B(t[4])
        candidate=load(ROOT/'guarded-past-enclosure20'/(opt+'-result.json'))
        original=json.loads(sealed('SCIENCE03_BIRTH_FOLLOWUP_EVIDENCE.zip',f'raw/past-enclosure20/original/{opt}-result.json'))
        assert len(candidate['objects'])==9
        assert candidate['macro_sha256']==original['macro_sha256']=='2e88dc1d276df39dfc0103bf48009f35db5b442b49a4b988942793411d76b310'
        rows=[]
        with localcontext() as ctx:
            ctx.prec=100;B=lambda v:D.from_float(float(v))
            for name in ('full','half'):
                rn=candidate['runs'][name]
                assert rn['returncode']==0 and rn['seconds']<20
                assert 'PAST_ENCLOSURE_BUDGET_ROLLBACK_PASS' in rn['stdout']
                assert int(rn['stdout'].split()[-1])<=20000
                for index,t in enumerate(values(rn),1):
                    old=values(original['runs'][name+str(index)])[0]
                    assert t[2:4]==['T','1'] and t[7]==old[7] and t[11]==old[11]
                    delta=abs(B(t[8])-B(old[8]));err=B(t[9]);dt=B(t[11])-B(1+7*2**-20)
                    assert delta<=err+B(old[9]) and dt*err<D('2e-15')
                    assert int(t[4])<int(old[4]) and B(t[10])>0
                    rows.append(dict(route=name,query=index,day=t[11],original_work=int(old[4]),new_work=int(t[4]),
                        rate=t[8],rate_error=t[9],original_rate=old[8],difference=str(delta),
                        integrated_error_cm=str(dt*err),reference_words_exact=True))
        profiles[opt]=dict(rows=rows,guard_stdout=native['stdout'],
            whole_units={k:int(r['stdout'].split()[-1]) for k,r in candidate['runs'].items()})
    assert profiles['O0']==profiles['O2']
    result=dict(status='EXPLICIT_ARITHMETIC_HELPER_AND_NATIVE_SOURCE_SEAM_PASS_COUPLED_RUNTIME_UNCHANGED',profiles=profiles,
        implementation='New mod_macropore_excess_enclosure is an explicit unused-by-runtime arithmetic primitive. Valid uniform ratio is a caller precondition, not established by this primitive. Stable span/(sqrt(tau)+sqrt(tau+span)) width, checked products/positive normalized weights, finite/sentinel/overflow/subnormal decline, fixed per-frame half-ceiling and atomic midpoint/error publication. Every scan/operation check charged.',
        controls='Two-source native guard unit15work exact source result,110aggregate work: exact/onebelow, direct after refusal, invalid certificate, huge sentinel, NaN ratio/speed/weights, subnormal/overflow, excessive allocation, ratio one and negative/unnormalized weights. O0checked/trapped and O2exact. IndependentDecimal100 fixed-case geometric upper check.',
        native_source='Fresh9source closure on actual430wordS7macro. Test-only private-body arrival shadow invokes the helper with explicit ratio_ready, completed-context presence and<=20000atom capacity. Existing production arrival module/default/FMR unchanged. Four captured queries, original native source and reference controls, source uncertainty, full unit budget/rollback/direct-retry all pass.',
        preparation_note='The first guarded builder declined an existing worker name, then exposed the missing helper ordering in the unchanged production-source dependency scan. Unique worker label and an explicit intrinsic-only module prelude fixed the source-unit build. Failed build receipts/source bytes preserved. No model run, physics change, extra query or numerical limit change was involved.',
        limitations='Finite scientific source seam, not a formal IEEE/libm certificate, coupled solver/receipt or event sign qualification. The physical ratio-valid and monotonicity assumptions remain owned by the source context; the primitive cannot validate an arbitrary asserted certificate. Outer uncertainty-separated adjacent signs, policy/receipt binding, same-state/mass/native temporal/grid and original applications remain open.',
        next='Implement an explicit opt-in source policy plus error-aware locator/receipt contract. Use genuine interval-separated signs; preserve/refuse uncertain signs rather than fabricate an adjacent bracket. Charge all original fallbacks to the same budget. Qualify native full16/32 controls before any longer or original field run.',
        automatic_integration_allowed=False,original_periods_launched=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (ROOT/'guarded-past-enclosure20'/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],profiles['O0']['whole_units'])

if __name__=='__main__':run()
