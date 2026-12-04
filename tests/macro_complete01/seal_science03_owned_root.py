"""Preserve actual source-owned charts, open limits and old-policy preservation."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'owned-root-source';seal.NAME='SCIENCE03_OWNED_ROOT'
    seal.FOLDERS=('owned-root-source','pooled-birth-point-source','pooled-window-point-source','pooled-window-point-preservation')
    seal.PRIORS=('SCIENCE03_ROOT_AGE_DENSITY_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-owned-root-source*','worker-science03-pooled-birth-point-source*','worker-science03-pooled-window-point-source*','worker-science03-pooled-window-point-preservation*')
    seal.RUNNERS=('*science03_owned_root*','run_science03_pooled_point_source.py','run_science03_pooled_window_point.py','run_science03_pooled_window_preservation.py','run_science03_pooled_birth_point.py')
    seal.run()
