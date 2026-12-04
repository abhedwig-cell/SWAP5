"""Actual correlated window-owner source, native controls and old-policy proof."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-window-point-source';seal.NAME='SCIENCE03_POOLED_WINDOW_POINT'
    seal.FOLDERS=('pooled-window-point-source','pooled-window-point-preservation')
    seal.PRIORS=('SCIENCE03_POOLED_REFERENCE_WINDOW_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-pooled-window-point-source-*','worker-science03-pooled-window-point-preservation-*')
    seal.RUNNERS=('*science03_pooled_window_point*',)
    seal.run()
