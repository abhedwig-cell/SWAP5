"""One original fixed fill-duration proposal with all work actually shared."""
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_assembled_fill import AssembledFill
from science03_coupled_path import WorkLimit
from science03_split_time_water import SplitTimeWater
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as SOURCE
from run_science03_fill_contact_partition import RAW as PREVIOUS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'assembled-fill';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();case=json.loads((SOURCE/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(SOURCE/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    tau=json.loads((PREVIOUS/(opt+'-result.json')).read_text())['event']['duration']
    used,tick=model.reference.budget(20000)
    try:
        probe=AssembledFill(model,old,tick);event=probe.evaluate_complete(tau)
        result=dict(status='COMPLETE_FIXED_DURATION_FLUX_ASSEMBLED_ROOT_NOT_ADMITTED',event=event)
    except WorkLimit as exc:
        result=dict(status='REFUSED',reason=str(exc))
    assert model.native(old)==payload
    result.update(optimization=opt,seconds=time.monotonic()-begin,work=used[0],host_native_unchanged=True,
        source_native_sha256=sha(SOURCE/(opt+'-final.bin')),source_sha256=sha(Path(__file__)),
        kernel_sha256=sha(Path(__file__).with_name('science03_assembled_fill.py')),
        scope='No component result/flux/proof files are read by the proposal. Only the chosen fixed duration is supplied from the earlier discriminator. One20kcounter includes history preparation, all continuous old guards, analytic corner and every old/new quadrature query. No phase state committed.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result.get(k) for k in ('optimization','status','seconds','work','reason')}))
    if 'event' in result:print(json.dumps({k:event[k] for k in ('residual_cm','exchange_cm','interval_boxes','inventories')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
