"""One fixed original sixth-to-seventh span at1,2,4own time steps."""
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_split_time_water import SplitTimeWater
from science03_coupled_path import Store
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as PREVIOUS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'split-time-convergence';RAW.mkdir(exist_ok=True)


def child(opt,count):
    begin=time.monotonic();case=json.loads((PREVIOUS/(opt+'-result.json')).read_text())
    build=json.loads((BUILDS/(opt+'-build.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(build,1),cal,case['anchor_sha256'])
    payload=(PREVIOUS/(opt+'-initial.bin')).read_bytes();initial=model.restore(payload);store=Store(model,initial)
    rows=[];end=.53515625
    for i in range(1,count+1):
        proposal=store.propose(initial.time+(end-initial.time)*i/count);store.commit(proposal)
        rows.append(dict(state=asdict(store.state),info=proposal.diagnostics))
        assert proposal.diagnostics['work_evaluations']<=20000
    native=model.native(store.state);(RAW/(opt+'-'+str(count)+'-final.bin')).write_bytes(native)
    if count==1:assert native==(PREVIOUS/(opt+'-final.bin')).read_bytes()
    result=dict(optimization=opt,steps=count,seconds=time.monotonic()-begin,initial_native_sha256=sha(PREVIOUS/(opt+'-initial.bin')),
        rows=rows,final=asdict(store.state),max_step_work=max(r['info']['work_evaluations'] for r in rows),
        sum_step_work=sum(r['info']['work_evaluations'] for r in rows),
        separate_final_external_inventory=store.state.matrix+store.state.macro-initial.matrix-initial.macro-.05*(end-initial.time)-(store.state.boundary-initial.boundary),
        source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(__file__).with_name('science03_split_time_water.py')),
        scope='Conditional time refinement of the same selected physical span from the retained sixth own checkpoint. Each row is a real separate20kproposal; no aggregate-work single-proposal or full-prefix/spatial/field convergence claim.')
    assert abs(result['separate_final_external_inventory'])<2e-14
    (RAW/(opt+'-'+str(count)+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','steps','seconds','max_step_work','sum_step_work')}))


if __name__=='__main__':
    if len(sys.argv)==3:child(sys.argv[1],int(sys.argv[2]))
    else:
        for opt in ('O0','O2'):
            for count in (1,2,4):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(count)],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+str(count)+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
