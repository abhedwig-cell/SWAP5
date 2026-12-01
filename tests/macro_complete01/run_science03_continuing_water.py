"""One actual own continuation and its initial-physics compatibility control."""
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_original_soil import Soil
from science03_cut_aware_water import CutAwareWater
from science03_continuing_water import ContinuingWater
from science03_coupled_path import Store,WorkLimit
from science03_contact_memory import encoded
from run_science03_cut_aware_water import RAW as PREVIOUS
from run_science03_common_contact_reference import SOILS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'continuing-water';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    recorded=json.loads((PREVIOUS/(opt+'-result.json')).read_text());anchor_hash=recorded['anchor_sha256']
    previous=CutAwareWater(Soil(native,1),cal,anchor_hash)
    initial=previous.restore((PREVIOUS/(opt+'-initial.bin')).read_bytes())
    model=ContinuingWater(Soil(native,1),cal,anchor_hash,initial.history.anchor);store=Store(model)
    p=store.propose(.5078125);store.commit(p)
    assert encoded(asdict(store.state))==encoded(recorded['state'])
    (RAW/(opt+'-first.bin')).write_bytes(model.native(store.state))
    first=asdict(store.state);first_info=p.diagnostics;before=model.native(store.state)
    try:
        p=store.propose(.515625);store.commit(p)
        result=dict(status='SECOND_REAL_CONTINUATION_ACCEPTED',final=asdict(store.state),info=p.diagnostics)
        (RAW/(opt+'-final.bin')).write_bytes(model.native(store.state))
    except WorkLimit as exc:
        result=dict(status='REFUSED',reason=str(exc),work=getattr(exc,'work_evaluations',None),
            root_trace=getattr(exc,'root_trace',[]),trial_head=getattr(exc,'trial_head',None),unchanged_native=model.native(store.state)==before)
    result.update(optimization=opt,seconds=time.monotonic()-begin,first=first,first_info=first_info,first_physical_state_exact=True,
        anchor_sha256=anchor_hash,source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(__file__).with_name('science03_continuing_water.py')))
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','status','seconds')}))
    if result['status']=='REFUSED':print(json.dumps({k:result[k] for k in ('reason','work','root_trace')}))
    else:print(json.dumps(dict(work=result['info']['work_evaluations'],trace=result['info']['root_trace'],source=result['info']['source_preparation'])))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            t=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
