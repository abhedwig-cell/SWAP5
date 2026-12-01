"""One fixed next-step gate from the qualified fifth native state, O0/O2."""
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_original_soil import Soil
from science03_prepared_history import PreparedHistoryWater
from science03_coupled_path import Store,WorkLimit
from science03_native_interval import I
from run_science03_prepared_history import RAW as PREVIOUS
from run_science03_common_contact_reference import SOILS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'prepared-retention-gate';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();recorded=json.loads((PREVIOUS/(opt+'-result.json')).read_text())
    native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=PreparedHistoryWater(Soil(native,1),cal,recorded['anchor_sha256'])
    payload=(PREVIOUS/(opt+'-final.bin')).read_bytes();old=model.restore(payload);store=Store(model,old)
    end=.53125;dt=end-old.time
    maximum_theta=I(old.theta)+I(dt)*(I(.05)+I(.001)*(I(.5)-old.head))/.95
    try:
        proposal=store.propose(end);store.commit(proposal)
        result=dict(status='ACCEPTED',final=asdict(store.state),info=proposal.diagnostics)
        (RAW/(opt+'-sixth.bin')).write_bytes(model.native(store.state))
    except WorkLimit as exc:
        result=dict(status='REFUSED',reason=str(exc),work=getattr(exc,'work_evaluations',None),
            trace=getattr(exc,'root_trace',[]),trial_head=getattr(exc,'trial_head',None),native_unchanged=model.native(store.state)==payload)
        assert result['native_unchanged'] and model.source_cache is None
    result.update(optimization=opt,seconds=time.monotonic()-begin,old=asdict(old),end=end,
        source_native_sha256=sha(PREVIOUS/(opt+'-final.bin')),native_retention_seam_head=model.dry_head,
        native_retention_seam_theta=model.dry_theta,inventory_only_upper_theta=maximum_theta.record(),
        source_sha256=sha(Path(__file__)),scope='Exactly one selected next step from the qualified fifth own state. No parameter/solver search and no field period.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result.get(k) for k in ('optimization','status','seconds','reason','work','trace','native_retention_seam_head')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
