"""Preserve actual typed curve, session ownership and source-feedback roles."""
import json
from pathlib import Path
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    raw=PREVIOUS.parent/'current-curve-native'
    seal.RAW=raw;seal.NAME='SCIENCE03_CURRENT_CURVE_NATIVE'
    seal.FOLDERS=('current-curve-native','native-curve-packet')
    seal.PRIORS=('SCIENCE03_REVERSAL_PUBLICATION_EVIDENCE.zip','SCIENCE03_CURRENT_GROUP_SERIES_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKER_ROOTS={opt:[Path(json.loads((raw/f'{opt}-result.json').read_text())['resource'])] for opt in ('O0','O2')}
    seal.WORKERS=('worker-*','bridge-*')
    seal.RUNNERS=('*science03_current_curve*','science03_native_curve_session.py','*science03_native_curve_packet*')
    seal.run()
