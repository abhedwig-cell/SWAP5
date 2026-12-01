"""One fixed late-time panel refinement with complete new-contact handling.

One panel is an independent assessor, never a pooled admitted event proposal.
"""
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_split_time_water import SplitTimeWater
from science03_fill_contact_partition import PartitionProbe
from science03_coupled_path import WorkLimit
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as SOURCE
from run_science03_fill_contact_partition import RAW as PREVIOUS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'partition-time-panel';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();case=json.loads((SOURCE/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(SOURCE/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    tau=json.loads((PREVIOUS/(opt+'-result.json')).read_text())['event']['duration']
    used,tick=model.reference.budget(20000);probe=PartitionProbe(model,old,tick,time_order=8)
    try:
        _,event=probe.evaluate(tau,panel=0)
        result=dict(status='SELECTED_TIME_PANEL_EVALUATED_NOT_ADMITTED',event=event)
    except WorkLimit as exc:
        result=dict(status='REFUSED',reason=str(exc))
    assert model.native(old)==payload
    result.update(optimization=opt,seconds=time.monotonic()-begin,work=used[0],host_native_unchanged=True,
        pressure_panel=[0.,.1],time_order=8,old_material_order=8,
        source_native_sha256=sha(SOURCE/(opt+'-final.bin')),source_sha256=sha(Path(__file__)),
        scope='Fixed event duration and one original pressure panel. All new age supports classified or explicitly bounded. Outer time and old material quadrature remain diagnostic.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result.get(k) for k in ('optimization','status','seconds','work','reason')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
