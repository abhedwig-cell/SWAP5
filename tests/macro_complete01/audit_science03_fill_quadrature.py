"""Same fixed sampled event with two independently budgeted refinement grids.

Each pressure panel is an assessor, not a pooled accepted event proposal.
This compares quadrature resolutions, not independent equation implementations.
"""
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_split_time_water import SplitTimeWater
from science03_fill_duration_probe import FillProbe
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as PREVIOUS
from run_science03_fill_duration_probe import RAW as PROBE
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'fill-quadrature-refinement';RAW.mkdir(exist_ok=True)


def child(opt,level,panel):
    begin=time.monotonic();case=json.loads((PREVIOUS/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(PREVIOUS/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    tau=json.loads((PROBE/(opt+'-result.json')).read_text())['event']['duration']
    wall,new,order={1:(16,8,8),2:(24,12,10)}[level]
    used,tick=model.reference.budget(20000);probe=FillProbe(model,old,tick,wall,new,order)
    _,info=probe.evaluate(tau,panel)
    assert model.native(old)==payload
    result=dict(optimization=opt,level=level,panel=panel,seconds=time.monotonic()-begin,work=used[0],
        wall_order=wall,new_order=new,time_order=order,event_duration=tau,partial_excess=info['old_excess']+info['new_excess'],
        old_partial_excess=info['old_excess'],new_partial_excess=info['new_excess'],rows=info['rows'],
        Darcy_coefficient_check=probe.coefficient_check,host_native_unchanged=True,source_sha256=sha(Path(__file__)),
        kernel_sha256=sha(Path(__file__).with_name('science03_fill_duration_probe.py')),
        scope='One pressure panel at the unchanged fixed sampled duration. The shared whole-Darcy polynomial is not a partial integral or a separate balance. Only combined partial excesses may be compared; no root/phase/native admission.')
    (RAW/(f'{opt}-{level}-{panel}-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','level','panel','seconds','work','partial_excess')}))


if __name__=='__main__':
    if len(sys.argv)==4:child(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
    else:
        for opt in ('O0','O2'):
            for level in (1,2):
                for panel in (0,1,2,3):
                    begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(level),str(panel)],capture_output=True,text=True,timeout=20)
                    (RAW/(f'{opt}-{level}-{panel}-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                    print(r.stdout or r.stderr,flush=True);assert r.returncode==0
