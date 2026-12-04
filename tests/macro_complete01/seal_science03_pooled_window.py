"""Preserve actual chronological window sources, precursors and controls."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-reference-window';seal.NAME='SCIENCE03_POOLED_REFERENCE_WINDOW'
    seal.FOLDERS=('pooled-reference-window','pooled-window-point-preservation')
    seal.PRIORS=('SCIENCE03_POOLED_POINT_SOURCE_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-pooled-reference-window-*','worker-science03-pooled-window-point-preservation-*')
    seal.RUNNERS=('*science03_pooled_window*','*science03_pooled_reference_window*')
    seal.run()
