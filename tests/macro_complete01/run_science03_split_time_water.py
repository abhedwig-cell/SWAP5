"""One fixed seventh water step after explicit complete-state codec migration."""
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_original_soil import Soil
from science03_prepared_history import PreparedHistoryWater
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from science03_split_time_water import SplitTimeWater
from science03_coupled_path import Store,WorkLimit
from run_science03_prepared_retention_gate import RAW as PREVIOUS
from run_science03_continuing_water import RAW as ANCHOR
from run_science03_common_contact_reference import SOILS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'split-time-water';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    anchor_hash=json.loads((ANCHOR/(opt+'-result.json')).read_text())['anchor_sha256']
    previous=PreparedHistoryWater(Soil(native,1),cal,anchor_hash);input_path=PREVIOUS/(opt+'-sixth.bin')
    old=previous.restore(input_path.read_bytes());model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,anchor_hash)
    # Explicit codec migration: physical/history fields remain exactly identical.
    model.validate(old);payload=model.native(old);cold=model.restore(payload)
    assert asdict(cold)==asdict(old) and model.native(cold)==payload
    (RAW/(opt+'-initial.bin')).write_bytes(payload)
    for decoder,foreign in ((previous,payload),(model,input_path.read_bytes())):
        try:decoder.restore(foreign)
        except ValueError:pass
        else:raise AssertionError('Changed preparation codec silently imported')
    store=Store(model,cold)
    try:
        p=store.propose(.53515625);store.commit(p)
        result=dict(status='SEVENTH_OWN_STEP_ACCEPTED',final=asdict(store.state),info=p.diagnostics)
        (RAW/(opt+'-final.bin')).write_bytes(model.native(store.state))
    except WorkLimit as exc:
        result=dict(status='REFUSED',reason=str(exc),work=getattr(exc,'work_evaluations',None),
            trace=getattr(exc,'root_trace',[]),trial_head=getattr(exc,'trial_head',None),unchanged_native=model.native(store.state)==payload)
        assert result['unchanged_native'] and model.source_cache is None
    result.update(optimization=opt,seconds=time.monotonic()-begin,anchor_sha256=anchor_hash,
        explicit_codec_migration_physical_and_history_exact=True,foreign_codecs_refused_both_directions=True,
        source_native_sha256=sha(input_path),source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(__file__).with_name('science03_split_time_water.py')),
        scope='Seventh selected static/growing unsaturated own step across the retention seam; prepared completed source sum, full original nonlinear birth maps and current new source law retained. No phase/production admission.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result.get(k) for k in ('optimization','status','seconds','reason','work','trace')}))
    if result['status']=='SEVENTH_OWN_STEP_ACCEPTED':print(json.dumps(dict(head=result['final']['head'],work=result['info']['work_evaluations'],source=result['info']['source_preparation'])))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
