"""Compare all41 coefficients and all33 windows with original convolution."""
import json,time
from pathlib import Path
import mpmath as mp
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from science03_current_group_series import CurrentGroupSeries
from science03_current_group_recurrence import CurrentGroupRecurrence
RAW=PREVIOUS.parent/'smooth-outer'
def run():
    mp.mp.dps=75;started=time.monotonic();native=json.loads((PREVIOUS.parent/'cached-positive-profile/O0-result.json').read_text());data=Path(native['input']).read_bytes()
    record=PREVIOUS.parent/'pooled-reference/O0-result.json';text=json.loads(record.read_text())['runs']['calibrated-8']['stdout']
    old=CurrentGroupSeries(data,text);s=CurrentGroupRecurrence(data,text,20000-old.o.work);checks=[]
    for d in range(2):
        for n,(p,ref) in enumerate(zip(s.new[d]['p'],old.new[d]['p'])):
            s.o.pay();s.o.pay();difference=abs(p.c-ref.c);assert difference<=p.r+ref.r
            checks.append(dict(domain=d+1,n=n,difference=str(difference),allowance=str(p.r+ref.r)))
    prior=json.loads((PREVIOUS.parent/'current-group-series/selected-003.json').read_text());observations=[]
    for t in prior['cases']:
        s.o.pay();v,e=s.evaluate_delta(mp.mpf(t['delta']));difference=abs(v-mp.mpf(t['value']))
        assert difference<=e+mp.mpf(t['allowance'])
        if t['label']=='tiny-literal-root':assert 0<e<v
        observations.append(dict(label=t['label'],value=str(v),allowance=str(e),difference=str(difference),combined_work=old.o.work+s.o.work))
    result=dict(status='ALL41_ODE_COEFFICIENTS_AND33_WINDOWS_MATCH_ORIGINAL_ENCLOSURES',original_preparation=old.o.work,recurrence_preparation=s.preparation_work,
        combined_work=old.o.work+s.o.work,seconds=time.monotonic()-started,coefficient_checks=checks,windows=observations,
        source_sha256=sha(__file__),input_sha256=sha(native['input']),record_sha256=sha(record),base_sha256=sha(Path(__file__).with_name('science03_current_group_series.py')),component_sha256=sha(Path(__file__).with_name('science03_current_group_recurrence.py')),full_macro_goal_achieved=False)
    assert result['combined_work']<=20000 and result['seconds']<20
    i=1
    while (RAW/f'recurrence-{i:03d}.json').exists():i+=1
    (RAW/f'recurrence-{i:03d}.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],result['recurrence_preparation'],result['combined_work'])
if __name__=='__main__':run()
