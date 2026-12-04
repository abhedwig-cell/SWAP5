"""Fresh prefix enclosure plus independently integrated original histories."""
import json,time,traceback
from pathlib import Path
import mpmath as mp
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from science03_current_group_recurrence import CurrentGroupRecurrence
from science03_prefix_reversal import evaluate_prefix_reversal
from audit_science03_pooled_reference import Oracle
RAW=PREVIOUS.parent/'prefix-reversal';RAW.mkdir(exist_ok=True)
def run():
    mp.mp.dps=75;started=time.monotonic();native=json.loads((PREVIOUS.parent/'cached-positive-profile/O0-result.json').read_text());input=Path(native['input']);data=input.read_bytes()
    record=PREVIOUS.parent/'pooled-reference/O0-result.json';text=json.loads(record.read_text())['runs']['calibrated-8']['stdout'];s=CurrentGroupRecurrence(data,text)
    i=1
    while (RAW/f'prefix-{i:03d}.json').exists():i+=1
    out=RAW/f'prefix-{i:03d}.json';result=dict(status='PREPARED',input_sha256=sha(input),record_sha256=sha(record),source_sha256=sha(__file__),component_sha256=sha(Path(__file__).with_name('science03_prefix_reversal.py')),full_macro_goal_achieved=False)
    out.write_text(json.dumps(result,indent=2)+'\n')
    try:
        prefix=evaluate_prefix_reversal(s,data);result['prefix']=prefix
        oracle=Oracle(text);v,e=oracle.full(mp.mpf(3))
        for _ in range(oracle.work):s.o.pay()
        assert abs(mp.mpf(prefix['value'])-v)<=mp.mpf(prefix['allowance'])+e
        result.update(status='PREFIX_REVERSAL_AND_FRESH_ORIGINAL_ORACLE_PASS',oracle=dict(value=str(v),estimated_error=str(e),work=oracle.work),difference=str(abs(mp.mpf(prefix['value'])-v)),work=s.o.work,seconds=time.monotonic()-started)
        assert s.o.work<=20000 and result['seconds']<20
    except Exception as exc:result.update(status='REFUSED',reason=str(exc),traceback=traceback.format_exc(),work=s.o.work,seconds=time.monotonic()-started)
    out.write_text(json.dumps(result,indent=2)+'\n')
    for name in ('derive_science03_prefix_reversal.py','science03_prefix_reversal.py'):
        p=Path(__file__).with_name(name);(RAW/('source-'+sha(p)+'.py')).write_bytes(p.read_bytes())
    print(json.dumps({k:result[k] for k in ('status','work','seconds')}))
    if result['status']=='REFUSED':print(result['traceback'])
if __name__=='__main__':run()
