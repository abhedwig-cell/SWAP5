"""Bounded first full coupled step with the actual retained source context."""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_cut_aware_water import CutAwareWater
from science03_active_reference_cycle import ActiveCycleModel
from science03_absorption_epoch import core
from science03_original_soil import Soil
from science03_contact_memory import encoded
from science03_coupled_path import Store,WorkLimit
from run_science03_integrated_reference_candidate import AGE_RAW as PREVIOUS
from run_science03_common_contact_reference import SOILS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'cut-aware-water';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic()
    soil=Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1)
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    previous=ActiveCycleModel(soil,cal)
    original=PREVIOUS.parent/'active-reference-event'/(opt+'-youngs-prefix.bin')
    anchor=core(previous.restore(original.read_bytes()));anchor_hash=hashlib.sha256(encoded(asdict(anchor))).hexdigest()
    model=CutAwareWater(soil,cal,anchor_hash,anchor);store=Store(model);before=model.native(store.state)
    try:
        proposal=store.propose(.5078125);store.commit(proposal)
        result=dict(status='SELECTED_FULL_COUPLED_STEP_ACCEPTED',state=asdict(store.state),info=proposal.diagnostics,
            native_sha256=hashlib.sha256(model.native(store.state)).hexdigest())
        (RAW/(opt+'-final.bin')).write_bytes(model.native(store.state))
    except WorkLimit as exc:
        result=dict(status='REFUSED',reason=str(exc),unchanged_native=model.native(store.state)==before)
    (RAW/(opt+'-initial.bin')).write_bytes(before)
    result.update(optimization=opt,seconds=time.monotonic()-begin,anchor_sha256=anchor_hash,
        source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(__file__).with_name('science03_cut_aware_water.py')))
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','status','seconds')}))
    if result['status']=='REFUSED':print(result['reason'])
    else:print(json.dumps(dict(work=result['info']['work_evaluations'],trace=result['info']['root_trace'],structure=result['info']['structure'])))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            t=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
