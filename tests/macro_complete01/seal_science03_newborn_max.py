"""Preserve one-ledger full selected potential source and independent roles."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'newborn-max';seal.NAME='SCIENCE03_NEWBORN_MAX'
    seal.FOLDERS=('newborn-max',)
    seal.PRIORS=('SCIENCE03_SMOOTH_OUTER_EVIDENCE.zip','SCIENCE03_CURRENT_GROUP_SERIES_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=()
    seal.RUNNERS=('*science03_newborn_max*','run_science03_newborn_nonlocal_control.py','run_science03_old_dominance_control.py')
    seal.run()
