"""Read existing current16/32/64/128 outputs; no additional native/model invocation."""
import json
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RECORD=REPO/'integration/macro-complete01';B=lambda x:D.from_float(float(x))
def load(p):return json.loads(Path(p).read_text())
def endpoint(trial):
    rows=[l.split() for l in trial['stdout'].splitlines() if l.split()]
    states=[l for l in rows if l[0]=='ARRIVAL_FMR_STATE'];closed={tuple(l[1:]) for l in rows if l[0]=='ARRIVAL_FMR_CLOSED' and l[1]=='1'}
    assert states and len(closed)==1;closed=next(iter(closed));state=states[-1]
    assert B(state[1])==B(1+2**-15)
    return dict(arrival=str(B(closed[3])),closed_reference=str(B(closed[4])),final_pressure=[str(B(x)) for x in state[2:4]],final_macro_stock=[str(B(x)) for x in state[4:6]])
def run():
    continuum=RECORD/'SCIENCE03_REFINEMENT64_ASSESSMENT.json'
    profiles={};inputs=[dict(path=str(continuum),sha256=sha(continuum))];bounds=load(continuum)['continuum_padded_arrival_interval_days']
    for opt in ('O0','O2'):
        refpath=ROOT/'arrival-group-runtime-reference'/(opt+'-result.json');path=ROOT/'arrival-group-runtime-trajectory'/(opt+'-result.json')
        ref=load(refpath);fine=load(path);data={}
        for p in (refpath,path):inputs.append(dict(path=str(p),sha256=sha(p)))
        cases=[(16,ref['runs']['reference-16-policy2-write'],ref['cases']['reference-16-policy2']['final_sha256']),
            (32,ref['runs']['reference-32-policy2-write'],ref['cases']['reference-32-policy2']['final_sha256']),
            (64,ref['runs']['prefix64-64-policy2-write'],ref['cases']['prefix64-64-policy2']['final_sha256']),
            (128,fine['runs']['write'],fine['final_sha256'])]
        with localcontext() as c:
            c.prec=100;lo,hi=map(D,bounds)
            for n,t,h in cases:
                assert t['returncode']==0 and t['seconds']<20
                x=endpoint(t);elapsed=D(x['arrival'])-1;assert elapsed>hi
                x.update(steps=n,dt_days=str(D(2)**-15/n),elapsed=str(elapsed),distance_above_continuum_upper=str(elapsed-hi),final_native_sha256=h)
                data[str(n)]=x
            differences=[]
            for a,b in ((16,32),(32,64),(64,128)):
                x,y=data[str(a)],data[str(b)]
                delta=D(y['arrival'])-D(x['arrival']);assert delta<0
                differences.append(dict(from_steps=a,to_steps=b,arrival_change_days=str(delta),
                    closed_reference_change=str(D(y['closed_reference'])-D(x['closed_reference'])),
                    final_pressure_changes=[str(D(v)-D(u)) for u,v in zip(x['final_pressure'],y['final_pressure'])]))
            orders=[]
            for x,y in zip(differences,differences[1:]):
                ratio=abs(D(x['arrival_change_days'])/D(y['arrival_change_days']));orders.append(str(ratio.ln()/D(2).ln()))
            extrapolated=D(data['128']['elapsed'])+D(differences[-1]['arrival_change_days'])
            profiles[opt]=dict(meshes=data,differences=differences,observed_orders=orders,
                assumed_first_order_richardson_elapsed=str(extrapolated),richardson_inside_comparison_interval=lo<=extrapolated<=hi)
    assert profiles['O0']==profiles['O2']
    backend=REPO/'src/runtime/mod_fmr_serialized_reference_backend.f90';text=backend.read_text(encoding='utf-8');start=text.index('  real(real64) function fmr_macropore_physical_temporal_error(');end=text.index('  end function fmr_macropore_physical_temporal_error',start)
    body=text[start:end];assert 'f%common_reference-h%common_reference' in body and 'closed_epochs' not in body and 'frames' not in body and 'patches' not in body
    result=dict(status='CURRENT16_32_64_128_CLOSURE_PROGRESS_MEASURED_HISTORY_AND_CONTINUUM_ADMISSION_STILL_OPEN',profiles=profiles,
        input_records=inputs,continuum_padded_arrival_interval_days=bounds,temporal_metric_source_sha256=sha(backend),
        interpretation='Four fixed meshes show decreasing closure delay and near-first-order successive differences.128still lies above the independent continuum arrival interval. A first-order Richardson extrapolation inside that interval is supporting evidence, not proof of global error/asymptotic order. Near-identical saturated endpoint states do not qualify pre-event history.',
        metric_scope='Current source explicitly includes only a necessary common-reference moment for active history and checks physics/source/time/activation identity. It does not claim a full future-history norm and omits raw distributions and closed epoch records from the continuous error contribution. The tiny original28 temporal indicator cannot certify the closure/history functional.',
        next='Use existing accepted pre-arrival checkpoints at common physical times to define/measure a functional future-history/source error before another mesh. No blind256 campaign, tolerance/cap/physics/default change or field period. General process/topology/options/grid/canonical/originalday65/66/full481/finalcold/independent applications remain open.',
        record_correction='The previous final_theta field label described ARRIVAL_FMR_STATE columns containing macro stock. Renamed final_macro_stock; no numerical value, time/order/inventory result or production behavior changes.',
        model_invocations=0,production_changed=False,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RECORD/'SCIENCE03_REFINEMENT128_ASSESSMENT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status']);print('128 above upper',profiles['O0']['meshes']['128']['distance_above_continuum_upper']);print('orders',profiles['O0']['observed_orders'])
if __name__=='__main__':run()
