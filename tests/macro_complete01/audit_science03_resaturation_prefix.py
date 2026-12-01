"""Read-only next saturation proof from the actual own drained epoch prefix.

New explicit boundary experiment Hb=.5,R=0; does not restore an old payload
under changed forcing or commit a post-event state in the previous codec.
"""
import json
from pathlib import Path
import zipfile
from science03_original_soil import Soil
from science03_absorption_epoch import EpochModel
from science03_native_interval import I,decimal
from science03_coupled_path import WorkLimit
from run_science03_common_contact_reference import SOILS
from run_science03_absorption_epoch import RAW
from run_science03 import RECORD,sha


def prove(model,old,budget=256,tick=lambda:None):
    if not(old.activation_time is not None and old.reference==0 and .385<old.theta<.405
           and old.capacity==.05 and all(b.end<=old.activation_time for b in old.cohorts)):
        raise ValueError('Resaturation proof requires zero active theory and old receding wet support')
    D=decimal(.95*.405)-decimal(old.matrix);V=decimal(.001*.5)
    E=decimal(model.seed.E);C=decimal(.05);W=decimal(old.macro)
    if not(0<D<W and V>0 and E>0):raise ValueError('Resaturation storage/ray domain')
    trace=[];queries=0
    def evaluate(t):
        nonlocal queries
        queries+=1
        if queries>budget:raise WorkLimit('Next saturation interval query cap')
        tick()
        water=I(W-D)+I(V)*t
        result=I(D)-I(V)*t-I(E)*t*water*water/(2*I(C)*I(C))
        trace.append(dict(duration=str(t),residual=result.record()))
        return result
    lo=decimal(0);hi=(I(D)/I(V)).hi
    assert evaluate(lo).lo>0 and evaluate(hi).hi<0
    for _ in range(64):
        mid=(lo+hi)/2;r=evaluate(mid)
        if r.lo>0:lo=mid
        elif r.hi<0:hi=mid
        else:raise WorkLimit('Next saturation interval sign unresolved')
        if hi-lo<decimal('1e-14'):break
    else:raise WorkLimit('Next saturation localization bound')
    dt=float((lo+hi)/2);water=old.macro-float(D)+dt*float(V);z=water/.05
    amount=dt*model.seed.E*z*z/2
    rm=.95*.405-old.matrix-dt*float(V)-amount
    rw=water-old.macro+amount
    assert 0<water<old.macro and max(abs(rm),abs(rw))<2e-14
    return dict(status='EXACTLY_ONE_RESATURATION_ROOT_REAL_REACTIVATED_RECEDING_PREFIX',
        duration_bracket=[str(lo),str(hi)],event_time=old.time+dt,queries=queries,budget=budget,
        interval_sign_trace=trace,matrix_deficit=str(D),old_water=old.macro,event_water=water,
        event_left_head=0.,prospective_saturated_right_head=model.seed.pressure(z),
        integrated_exchange=amount,integrated_boundary=dt*float(V),matrix_residual=rm,macro_residual=rw,
        closed_reference_retained=old.closed_reference,active_theoretical_increment=0.,
        proof='On0<=tau<=D/V, w=Wold-D+V*tau is positive and<=Wold. C stays static while theta rises from its actual prefix value to theta_s. Wet support recedes, every surviving absorption S0 is0, and T_active stays0; hence Phi(theta_s)=0. F=D-V*tau-E*tau*w^2/(2*C^2) is continuous and strictly decreasing: Fprime=-V-E*(w^2+2*tau*V*w)/(2*C^2)<0. Outward strict endpoint signs give exactly one root. The linear-theta path first reaches theta_s at its endpoint.',
        scope='Actual own native drained prefix, new explicit boundary experiment Hb=.5,R=0. Frozen real coefficient event equation, not an IEEE/libm proof, continuous-time accuracy bound, changed-forcing native restore or full next-cycle admission.',
        accepted_state_committed=False)


def run():
    calibration=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    receipt=json.loads((RECORD/'SCIENCE03_ABSORPTION_EPOCH_PRESERVATION.json').read_text())
    assert sha(RECORD/receipt['archive'])==receipt['sha256']
    rows=[]
    with zipfile.ZipFile(RECORD/receipt['archive']) as z:
        manifest=json.loads(z.read('MANIFEST.json'))
        for opt in ('O0','O2'):
            for seep in ('youngs','ernst'):
                model=EpochModel(Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1),calibration,seep)
                path=RAW/(opt+'-'+seep+'-final.bin');payload=path.read_bytes()
                item=next(x for x in manifest['files'] if x['path']=='raw/'+path.name)
                assert sha(path)==item['sha256'] and z.read(item['member'])==payload
                old=model.restore(payload);before=model.native(old)
                try:prove(model,old,budget=1)
                except WorkLimit:pass
                else:raise AssertionError('Expected genuine interval query refusal')
                proof=prove(model,old);assert model.native(old)==before
                rows.append(dict(optimization=opt,seepage=seep,input_native_sha256=sha(path),proof=proof,
                    accepted_native_unchanged=True,one_query_budget_refused=True))
    for seep in ('youngs','ernst'):
        a,b=[r for r in rows if r['seepage']==seep];assert a['proof']==b['proof']
    result=dict(status='OWN_DRAINED_PREFIX_NEXT_SATURATION_DURATION_PROVEN_SELECTED',rows=rows,
        source_native_archive=receipt,production_changed=False,original_periods_launched=0,
        next='Compose this event and restored positive-boundary saturated tail in the same epoch owner with its own typed identity/native history; retain current active-prefix proofs and unchanged ledgers.',
        original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False)
    (RECORD/'SCIENCE03_RESATURATION_PREFIX_PROOF.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(status=result['status'],cases=len(rows),duration_brackets=[r['proof']['duration_bracket'] for r in rows])))


if __name__=='__main__':run()
