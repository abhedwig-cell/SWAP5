"""Fresh complete flux evaluation of the transported own duration root.

This checks duration transport without borrowing its assessor work for the
root proposal. The flux implementation is shared, so this is not an independent
equation oracle or a native phase/restart qualification.
"""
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
from run_science03_assembled_root import RAW as ROOT
from run_science03 import RECORD,sha

RAW=ROOT.parent/'assembled-root-direct';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();case=json.loads((SOURCE/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(SOURCE/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    root_path=ROOT/(opt+'-16-body12-result.json');root=json.loads(root_path.read_text())['event']
    used,tick=model.reference.budget(20000)
    try:
        probe=AssembledFill(model,old,tick);probe.tail_time_order=16;probe.body_time_order=12
        event=probe.evaluate_complete(root['duration'])
        included=root['exchange_cm'][0]<=event['exchange_cm'][0]<=event['exchange_cm'][1]<=root['exchange_cm'][1]
        passed=included and max(map(abs,event['residual_cm']))<=2e-15
        result=dict(status='DIRECT_FLUX_CONFIRMS_TRANSPORTED_OWN_ROOT' if passed else 'DIRECT_CONTROL_FAILED',
            event=event,direct_exchange_within_transported_interval=included,root_exchange_cm=root['exchange_cm'])
    except WorkLimit as exc:
        result=dict(status='REFUSED',reason=str(exc))
    assert model.native(old)==payload
    result.update(optimization=opt,seconds=time.monotonic()-begin,work=used[0],host_native_unchanged=True,
        source_native_sha256=sha(SOURCE/(opt+'-final.bin')),root_result_sha256=sha(root_path),source_sha256=sha(Path(__file__)),
        scope='Fresh full evaluation at the own root, same kernel, separately budgeted assessor. No accepted flux or proof values reused. Direct source work is not pooled into the actual root proposal; no independent-code or native phase admission.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result.get(k) for k in ('optimization','status','seconds','work','reason','direct_exchange_within_transported_interval')}))
    if 'event' in result:print(json.dumps(result['event']['residual_cm']))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
