"""One own fill-duration search, including predictor work in the same budget."""
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_assembled_fill import AssembledFill
from science03_partition_clock_flux import PartitionClockFlux
from science03_coupled_path import WorkLimit
from science03_split_time_water import SplitTimeWater
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as SOURCE
from run_science03_fill_contact_partition import RAW as PREVIOUS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'partition-root';RAW.mkdir(exist_ok=True)


class CompleteContactFill(AssembledFill):
    accepted_flux_type=PartitionClockFlux


def child(opt,order,body_order=8):
    begin=time.monotonic();case=json.loads((SOURCE/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(SOURCE/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    used,tick=model.reference.budget(20000)
    try:
        probe=CompleteContactFill(model,old,tick);probe.tail_time_order=order;probe.body_time_order=body_order;event=probe.localize_complete(used)
        result=dict(status='OWN_DURATION_ROOT_NUMERICALLY_LOCALIZED_PHASE_NOT_ADMITTED' if event['full_residual_within_quota'] else 'OWN_DURATION_RESIDUAL_QUOTA_NOT_MET',event=event)
    except WorkLimit as exc:
        result=dict(status='REFUSED',reason=str(exc))
    assert model.native(old)==payload
    result.update(optimization=opt,tail_time_order=order,body_time_order=body_order,seconds=time.monotonic()-begin,work=used[0],host_native_unchanged=True,
        source_native_sha256=sha(SOURCE/(opt+'-final.bin')),source_sha256=sha(Path(__file__)),
        kernel_sha256=sha(Path(__file__).with_name('science03_assembled_fill.py')),
        partition_kernel_sha256=sha(Path(__file__).with_name('science03_partition_clock_flux.py')),
        scope='No prior duration, component result, flux or proof file is read by the proposal. Darcy root and an affine-clock pilot initialize the fully evaluated original nonlinear-clock envelope residual. One20kcounter includes pilot, history preparation, all continuous old guards, corner and every old/new query. No phase state committed.')
    label=f'{opt}-{order}'+(f'-body{body_order}' if body_order!=8 else '')
    (RAW/(label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result.get(k) for k in ('optimization','status','seconds','work','reason')}))
    if 'event' in result:print(json.dumps({k:event[k] for k in ('residual_cm','exchange_cm','interval_boxes','inventories')}))


if __name__=='__main__':
    if len(sys.argv) in (3,4):child(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)==4 else 8)
    else:
        for opt in ('O0','O2'):
            for order,body in ((16,12),):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(order),str(body)],capture_output=True,text=True,timeout=20)
                label=f'{opt}-{order}'+(f'-body{body}' if body!=8 else '')
                (RAW/(label+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
