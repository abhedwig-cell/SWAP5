"""Preserve actual native max certificates and all price/compile precursors."""
import json
from pathlib import Path
from run_science03 import REPO
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    raw=PREVIOUS.parent/'native-potential-partition'
    seal.RAW=raw;seal.NAME='SCIENCE03_NATIVE_PARTITION'
    seal.FOLDERS=('native-potential-partition',)
    seal.PRIORS=('SCIENCE03_CURVE_PROFILE_EVIDENCE.zip','SCIENCE03_CURVE_SOURCE_OWNER_EVIDENCE.zip',*seal.PRIORS)
    resources=json.loads((REPO/'integration/macro-complete01/SCIENCE03_CURRENT_CURVE_RESOURCES.json').read_text())
    seal.WORKER_ROOTS={o:[Path(resources[o]['path']),Path(json.loads((raw/f'{o}-compatibility.json').read_text())['new']['executable']).parent.parent] for o in ('O0','O2')}
    seal.WORKERS=('worker-native-potential-partition-*','worker-science03-reference-observation-cache-*')
    seal.RUNNERS=('*science03_native_partition*','science03_reference_cache_probe.f90','run_science03_reference_cache.py','science03_current_group_recurrence.py')
    seal.run()
