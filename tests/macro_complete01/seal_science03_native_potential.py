"""Preserve complete native potential, actual refusals and default controls."""
import json
from pathlib import Path
from run_science03 import REPO
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    raw=PREVIOUS.parent/'native-complete-potential'
    seal.RAW=raw;seal.NAME='SCIENCE03_NATIVE_POTENTIAL'
    seal.FOLDERS=('native-complete-potential',)
    seal.PRIORS=('SCIENCE03_NATIVE_PARTITION_EVIDENCE.zip',*seal.PRIORS)
    resources=json.loads((REPO/'integration/macro-complete01/SCIENCE03_CURRENT_CURVE_RESOURCES.json').read_text())
    seal.WORKER_ROOTS={o:[Path(resources[o]['path']),Path(json.loads((raw/f'{o}-default-source.json').read_text())['new']['executable']).parent.parent] for o in ('O0','O2')}
    seal.WORKERS=('worker-native-complete-potential-*','potential-default-*','worker-science03-reference-observation-cache-*')
    seal.RUNNERS=('*science03_native_potential*','run_science03_potential_default_curve.py','science03_reference_cache_probe.f90','run_science03_reference_cache.py')
    seal.run()
