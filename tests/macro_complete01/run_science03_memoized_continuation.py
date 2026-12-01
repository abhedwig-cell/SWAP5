"""Exact compatibility on second/third states and one selected fourth retry."""
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_original_soil import Soil
from science03_memoized_continuation import MemoizedWater
from science03_coupled_path import Store,WorkLimit
from run_science03_continuing_water import RAW as PREVIOUS
from run_science03_common_contact_reference import SOILS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'memoized-continuation';RAW.mkdir(exist_ok=True)


def child(opt,label):
    begin=time.monotonic();recorded=json.loads((PREVIOUS/(opt+'-result.json')).read_text())
    native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=MemoizedWater(Soil(native,1),cal,recorded['anchor_sha256'])
    source,end,target={'second':('first',.515625,'final'),'third':('final',.51953125,'third'),'fourth':('third',.5234375,None)}[label]
    payload=(PREVIOUS/(opt+'-'+source+'.bin')).read_bytes();old=model.restore(payload);store=Store(model,old)
    try:
        proposal=store.propose(end);store.commit(proposal)
        result=dict(status='ACCEPTED',final=asdict(store.state),info=proposal.diagnostics)
        value=model.native(store.state);(RAW/(opt+'-'+label+'.bin')).write_bytes(value)
        if target:
            assert value==(PREVIOUS/(opt+'-'+target+'.bin')).read_bytes()
            result['complete_native_exact_to_uncached']=True
    except WorkLimit as exc:
        result=dict(status='REFUSED',reason=str(exc),work=getattr(exc,'work_evaluations',None),
            trace=getattr(exc,'root_trace',[]),trial_head=getattr(exc,'trial_head',None),native_unchanged=model.native(store.state)==payload)
        assert result['native_unchanged'] and model.source_cache is None
    result.update(optimization=opt,label=label,seconds=time.monotonic()-begin,source_native_sha256=sha(PREVIOUS/(opt+'-'+source+'.bin')),
        source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(__file__).with_name('science03_memoized_continuation.py')),
        scope='Per immutable trial scalar-reference memoization only; identical physics/native identity and unchanged work/stock/time caps.')
    (RAW/(opt+'-'+label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result.get(k) for k in ('optimization','label','status','seconds','reason','work')}))
    if result['status']=='ACCEPTED':print(json.dumps(dict(work=result['info']['work_evaluations'],head=result['final']['head'])))


if __name__=='__main__':
    if len(sys.argv)==3:child(*sys.argv[1:])
    else:
        for opt in ('O0','O2'):
            for label in ('second','third','fourth'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,label],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+label+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
