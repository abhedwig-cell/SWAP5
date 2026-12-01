"""Fixed-prefix temporal refinement; each selected process route is bounded."""
from dataclasses import asdict
import json
import subprocess
import sys
import time
from run_science03_active_reference_cycle import RAW
from run_science03_common_contact_reference import SOILS
from run_science03 import RECORD
from science03_original_soil import Soil
from science03_active_reference_cycle import ActiveCycleModel
from science03_coupled_path import Store


def child(n):
    begin=time.monotonic()
    native=json.loads((SOILS/'soil-build-O2.json').read_text())
    calibration=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=ActiveCycleModel(Soil(native,1),calibration)
    prefix=model.restore((RAW/'O2-youngs-prefix.bin').read_bytes())
    store=Store(model,prefix);steps=[];events=[]
    for i in range(1,n+1):
        proposal=store.propose(.5+.5*i/n);store.commit(proposal)
        steps.append(proposal.diagnostics);events.extend(proposal.diagnostics['events'])
    result=dict(n=n,seconds=time.monotonic()-begin,final=asdict(store.state),events=events,steps=steps,
        scope='Temporal accuracy evidence for this fixed own process prefix only; spatial quadrature and field admission not inferred')
    assert len(events)==1
    (RAW/('refinement-'+str(n)+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(n=n,seconds=result['seconds'],event=events[0]['time'],macro=store.state.macro,closed_reference=store.state.closed_reference)))


if __name__=='__main__':
    if len(sys.argv)==2:child(int(sys.argv[1]))
    else:
        for n in (2,4,8,16,32,64):
            previous=RAW/('refinement-'+str(n)+'-route.json')
            if previous.exists() and json.loads(previous.read_text())['returncode']==0:
                continue
            t=time.monotonic()
            r=subprocess.run([sys.executable,'-B',__file__,str(n)],capture_output=True,text=True,timeout=20)
            (RAW/('refinement-'+str(n)+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True)
            if r.returncode:break
