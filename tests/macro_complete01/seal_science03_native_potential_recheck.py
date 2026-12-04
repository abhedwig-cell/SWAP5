"""Preserve actual same-state recheck refusal and the owning host boundary."""
import json
from pathlib import Path
from run_science03 import REPO
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    raw=PREVIOUS.parent/'native-potential-recheck'
    seal.RAW=raw;seal.NAME='SCIENCE03_NATIVE_POTENTIAL_RECHECK'
    seal.FOLDERS=('native-potential-recheck',)
    seal.PRIORS=('SCIENCE03_NATIVE_POTENTIAL_EVIDENCE.zip',*seal.PRIORS)
    resources=json.loads((REPO/'integration/macro-complete01/SCIENCE03_CURRENT_CURVE_RESOURCES.json').read_text())
    seal.WORKER_ROOTS={o:[Path(resources[o]['path'])] for o in ('O0','O2')}
    seal.WORKERS=('worker-potential-recheck-*',)
    seal.RUNNERS=('*science03_native_potential_recheck*',)
    seal.run()
