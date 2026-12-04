"""Preserve actual whole-source fixed-budget censor and source-cost diagnosis."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'positive-source-profile';seal.NAME='SCIENCE03_POSITIVE_PROFILE'
    seal.FOLDERS=('positive-source-profile',)
    seal.PRIORS=('SCIENCE03_AFTER_ENTRY_POINT_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-positive-source-profile*',)
    seal.RUNNERS=('*science03_positive_profile*',)
    seal.run()
