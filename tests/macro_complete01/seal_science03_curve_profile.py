"""Preserve full native sample cost and the failed outer-admission control."""
import json
from pathlib import Path
from run_science03 import REPO
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    raw=PREVIOUS.parent/'curve-source-profile'
    seal.RAW=raw;seal.NAME='SCIENCE03_CURVE_PROFILE'
    seal.FOLDERS=('curve-source-profile',)
    seal.PRIORS=('SCIENCE03_CURVE_SOURCE_OWNER_EVIDENCE.zip','SCIENCE03_CACHED_PROFILE_EVIDENCE.zip',*seal.PRIORS)
    resources=json.loads((REPO/'integration/macro-complete01/SCIENCE03_CURRENT_CURVE_RESOURCES.json').read_text())
    seal.WORKER_ROOTS={o:[Path(resources[o]['path'])] for o in ('O0','O2')}
    seal.WORKERS=('worker-curve-profile-*',)
    seal.RUNNERS=('*science03_curve_profile*',)
    seal.run()
