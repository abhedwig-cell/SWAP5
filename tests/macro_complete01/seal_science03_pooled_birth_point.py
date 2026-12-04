"""Preserve actual source-owned birth chart and exact old policies."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-birth-point-source';seal.NAME='SCIENCE03_POOLED_BIRTH_POINT'
    seal.FOLDERS=('pooled-birth-point-source','pooled-window-point-source','pooled-window-point-preservation')
    seal.PRIORS=('SCIENCE03_POOLED_NATIVE_BIRTH_WINDOW_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-pooled-birth-point-source*','worker-science03-pooled-window-point-source*','worker-science03-pooled-window-point-preservation*')
    seal.RUNNERS=('*science03_pooled_birth_point*','run_science03_pooled_window_point.py','run_science03_pooled_window_preservation.py','run_science03_pooled_point_source.py')
    seal.run()
