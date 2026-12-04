"""Horner/stable windows against the accepted same-physics reference proof."""
import json,time
from pathlib import Path
import mpmath as mp
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from science03_current_group_polynomial import CurrentGroupPolynomial
RAW=PREVIOUS.parent/'smooth-outer';RAW.mkdir(exist_ok=True)
def run():
    mp.mp.dps=75;started=time.monotonic();native=json.loads((PREVIOUS.parent/'cached-positive-profile/O0-result.json').read_text());data=Path(native['input']).read_bytes()
    record=PREVIOUS.parent/'pooled-reference/O0-result.json';text=json.loads(record.read_text())['runs']['calibrated-8']['stdout']
    s=CurrentGroupPolynomial(data,text);prior=json.loads((PREVIOUS.parent/'current-group-series/selected-003.json').read_text());observations=[]
    for t in prior['cases']:
        s.o.pay();v,e=s.evaluate_delta(mp.mpf(t['delta']));difference=abs(v-mp.mpf(t['value']))
        assert difference<=e+mp.mpf(t['allowance'])
        if t['label']=='tiny-literal-root':assert 0<e<v
        observations.append(dict(label=t['label'],value=str(v),allowance=str(e),difference=str(difference),work=s.o.work))
    result=dict(status='SELECTED_HORNER_WINDOWS_AND_PAID_CACHE_PASS',preparation_work=s.preparation_work,work=s.o.work,seconds=time.monotonic()-started,
        observations=observations,source_sha256=sha(__file__),base_sha256=sha(Path(__file__).with_name('science03_current_group_series.py')),component_sha256=sha(Path(__file__).with_name('science03_current_group_polynomial.py')),
        input_sha256=sha(native['input']),record_sha256=sha(record),full_macro_goal_achieved=False)
    assert result['work']<=20000 and result['seconds']<20
    i=1
    while (RAW/f'polynomial-{i:03d}.json').exists():i+=1
    (RAW/f'polynomial-{i:03d}.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],result['preparation_work'],result['work'])
if __name__=='__main__':run()
