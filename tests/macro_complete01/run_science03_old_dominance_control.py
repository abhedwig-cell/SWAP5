"""Fresh independent counter estimate checks the conservative old-wall witness.

This is a separate verification route, never unpriced reference publication
inside the accepted potential-flux proposal.
"""
import json,time
from pathlib import Path
import mpmath as mp
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_pooled_reference import Oracle
RAW=PREVIOUS.parent/'newborn-max'
def run():
    mp.mp.dps=75;record=PREVIOUS.parent/'pooled-reference/O0-result.json';text=json.loads(record.read_text())['runs']['calibrated-8']['stdout'];o=Oracle(text)
    source=json.loads((RAW/'max-006.json').read_text());q=mp.mpf(4);value,error=o.full(q)
    assert value+error<mp.mpf(source['old_counter_upper'])
    result=dict(status='FRESH_ABSOLUTE_COUNTER_ESTIMATE_BELOW_CONSERVATIVE_HISTORY_BOUND',value=str(value),estimated_error=str(error),history_upper=source['old_counter_upper'],work=o.work,
        seconds=time.monotonic()-o.started,spatial_certificate=False,used_for_source_preparation=False,reference_published=False,
        source_sha256=sha(__file__),record_sha256=sha(record),scope='Independent verification estimate only; conservative episode proof establishes the bound.',full_macro_goal_achieved=False)
    assert o.work<=20000 and result['seconds']<20
    i=1
    while (RAW/f'old-bound-{i:03d}.json').exists():i+=1
    (RAW/f'old-bound-{i:03d}.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],result['work'],result['seconds'])
if __name__=='__main__':run()
