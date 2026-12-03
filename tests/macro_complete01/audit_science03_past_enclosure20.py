"""Finite native enclosure comparison, budgets and source ownership controls."""
import json
from decimal import Decimal as D, localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
from run_science03 import sha
RAW=PREVIOUS.parent/'past-enclosure20'

def load(p):return json.loads(Path(p).read_text())
def values(run):return [t for l in run['stdout'].splitlines() if (t:=l.split()) and t[0]=='PAST_ENCLOSURE_VALUE']

def run():
    profiles={}
    for opt in ('O0','O2'):
        candidate=load(RAW/(opt+'-result.json'));original=load(RAW/'original'/(opt+'-result.json'))
        assert candidate['original_source'] is False and original['original_source'] is True
        assert candidate['macro_sha256']==original['macro_sha256']=='2e88dc1d276df39dfc0103bf48009f35db5b442b49a4b988942793411d76b310'
        # All eight actual module interfaces are unchanged by this private-body
        # experiment. This does not select or refresh any coupled FMR cache.
        cm={Path(p).name:d for p,d in candidate['modules'].items()}
        om={Path(p).name:d for p,d in original['modules'].items()}
        assert cm==om
        rows=[]
        with localcontext() as ctx:
            ctx.prec=100;B=lambda v:D.from_float(float(v))
            for name in ('full','half'):
                rn=candidate['runs'][name]
                assert rn['returncode']==0 and rn['seconds']<20
                assert 'PAST_ENCLOSURE_BUDGET_ROLLBACK_PASS' in rn['stdout']
                assert int(rn['stdout'].split()[-1])<=20000
                for index,t in enumerate(values(rn),1):
                    oldrun=original['runs'][name+str(index)];assert oldrun['returncode']==0 and oldrun['seconds']<20
                    old=values(oldrun)[0]
                    assert t[2:4]==old[2:4]==['T','1'] and t[7]==old[7] and t[11]==old[11]
                    assert int(old[5])<=20000
                    day=B(t[11]);dt=day-B(1+7*2**-20)
                    delta=abs(B(t[8])-B(old[8]));err=B(t[9]);old_error=B(old[9])
                    assert delta<=err+old_error
                    assert dt*err<D('2e-15')
                    # The true positivepart is not silently discarded. The
                    # selected midpoint bounds the original complete source.
                    assert B(t[10])>0 and abs(B(t[10])-B(old[10]))<=err+old_error
                    assert int(t[4])<int(old[4])
                    rows.append(dict(route=name,query=index,day=t[11],original_work=int(old[4]),new_work=int(t[4]),
                        original_rate=old[8],new_rate=t[8],rate_difference=str(delta),rate_error=t[9],
                        integrated_error_cm=str(dt*err),reference_words_exact=True))
        profiles[opt]=dict(rows=rows,public_modules_exact=True,
            whole_unit_work={k:int(r['stdout'].split()[-1]) for k,r in candidate['runs'].items()})
    assert profiles['O0']==profiles['O2']
    result=dict(status='TEST_ONLY_NATIVE_POSITIVE_EXCESS_INTERVAL_SOURCE_PASS_RUNTIME_NOT_SELECTED',profiles=profiles,
        method='The existing padded whole-support Phi/Darcy ratio R bounds Gplus by (R-1)plus*2uDdelta. Positive quadrature width and nodes lie in[a,b]. Monotone nonnegative2uDdelta yields upper B=(R-1)plus*v*(b-a)*sum(weights)/2*2bDdelta(b), with additional finite-operation padding. Use midpoint B/2 plus uncertainty B/2 only when dt*B<=1e-15/number_of_history_frames. Otherwise retain original source evaluation. This per-support allowance uses half the existing2e-15ceiling; original final source/error gate is unchanged.',
        scope='Actual430word S7macro anchor, production codec and eight-source native closure. Same four captured source questions. Original source newly completes each question independently within its original20000proposal work allowance, including context construction; this is not a continuation or a budget reset of the failed coupled proposal. Candidate two-query units and exact/onebelow/refusal/direct controls each stay below20000. O0checked/trapped and O2 are exact. No locator or FMR linked and no new field periods.',
        limitations='Finite comparison and existing conditional ratio certificate, not a formal IEEE/libm/global quadrature certificate. Test-only private-body source experiment; production unchanged. Need explicit finite ratio-valid flag, safe overflow/fallback guards, current-plus-birth source uncertainty audit, and signed outer arrival-root uncertainty handling before runtime selection. Approximate source words change and all future same-state/mass/native/full16/32 controls must be qualified explicitly.',
        runner_note='Initial post-run receipt serialization failed because a loop variable shadowed the original-source boolean. Actual compile/source/native partial records retained. Variable renamed; final units and required guards rerun. No numerical limits or inputs changed.',
        next='Choose a bounded-source contract with explicit interval/error, current-plus-birth uncertainty and outer sign decisions. Uncertain signs must refuse or invoke a separately charged original query within the same physical budget; never fabricate strict adjacent signs or broaden the event tolerance. Keep native/full-field qualification open.',
        automatic_integration_allowed=False,original_periods_launched=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],profiles['O0']['whole_unit_work'],max(D(r['integrated_error_cm']) for r in profiles['O0']['rows']))

if __name__=='__main__':run()
