"""Preserve complete selected newborn source proof, censors and controls."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'smooth-outer';seal.NAME='SCIENCE03_SMOOTH_OUTER'
    seal.FOLDERS=('smooth-outer',)
    seal.PRIORS=('SCIENCE03_CURRENT_GROUP_SERIES_EVIDENCE.zip','SCIENCE03_OUTER_PROFILE_EVIDENCE.zip','SCIENCE03_CACHED_PROFILE_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=()
    seal.RUNNERS=('*science03_smooth_outer*','science03_current_group_recurrence.py','science03_current_group_polynomial.py','science03_current_group_series.py',
        'run_science03_recurrence_controls.py','run_science03_polynomial_controls.py','run_science03_outer_contour_controls.py')
    seal.run()
