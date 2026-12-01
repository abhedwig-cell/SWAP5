"""One fixed original growth-side fill-duration localization, O0/O2."""
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_split_time_water import SplitTimeWater
from science03_fill_contact_partition import PartitionProbe as FillProbe
from science03_coupled_path import WorkLimit
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as PREVIOUS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'fill-contact-partition';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();case=json.loads((PREVIOUS/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(PREVIOUS/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    used,tick=model.reference.budget(20000);probe=FillProbe(model,old,tick)
    try:
        event,trace=probe.localize(used)
        result=dict(status='SAMPLED_EVENT_DURATION_LOCALIZED_NOT_ADMITTED',event=event,trace=trace)
    except WorkLimit as exc:
        result=dict(status='REFUSED',reason=str(exc),trace=getattr(exc,'root_trace',[]),trial_duration=getattr(exc,'trial_duration',None))
    assert model.native(old)==payload
    result.update(optimization=opt,seconds=time.monotonic()-begin,work=used[0],host_native_unchanged=True,
        Darcy_coefficients=probe.Darcy_coefficients,Darcy_coefficient_check=probe.coefficient_check,
        oracle=probe.oracle.record(),source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(__file__).with_name('science03_fill_contact_partition.py')),
        source_native_sha256=sha(PREVIOUS/(opt+'-final.bin')),
        scope='Fixed positive wall/time quadrature discriminator only. No spatial/contact-cut or flow quadrature convergence is inferred; no event or saturated native state is committed.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result.get(k) for k in ('optimization','status','seconds','work','reason','trace')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
