"""Preserve actual selected-series derivation, controls and precursor findings."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'current-group-series';seal.NAME='SCIENCE03_CURRENT_GROUP_SERIES'
    seal.FOLDERS=('current-group-series',)
    seal.PRIORS=('SCIENCE03_OUTER_PROFILE_EVIDENCE.zip','SCIENCE03_CACHED_PROFILE_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=()
    seal.RUNNERS=('*science03_current_group_series*','run_science03_series_controls.py','science03_hyperbolic_window_context.py')
    seal.run()
