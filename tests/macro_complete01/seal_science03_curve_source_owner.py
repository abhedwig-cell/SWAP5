"""Preserve actual source-owner postimage and default-route compatibility."""
import json
from pathlib import Path
from run_science03 import REPO
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    raw=PREVIOUS.parent/'curve-source-owner'
    seal.RAW=raw;seal.NAME='SCIENCE03_CURVE_SOURCE_OWNER'
    seal.FOLDERS=('curve-source-owner',)
    seal.PRIORS=('SCIENCE03_CURRENT_CURVE_NATIVE_EVIDENCE.zip',*seal.PRIORS)
    resources=json.loads((REPO/'integration/macro-complete01/SCIENCE03_CURRENT_CURVE_RESOURCES.json').read_text())
    seal.WORKER_ROOTS={o:[Path(resources[o]['path']),Path(json.loads((raw/f'{o}-compatibility.json').read_text())['new']['executable']).parent.parent] for o in ('O0','O2')}
    seal.WORKERS=('worker-curve-source-owner-*','worker-science03-reference-observation-cache-*')
    seal.RUNNERS=('*science03_curve_source_owner*','science03_reference_cache_probe.f90','run_science03_reference_cache.py','science03_original_node_oracle.py')
    seal.run()
