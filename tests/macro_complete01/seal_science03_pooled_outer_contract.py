"""Preserve actual selected proof/source/input bytes, without native admission."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-outer-contract';seal.NAME='SCIENCE03_POOLED_OUTER_CONTRACT'
    seal.FOLDERS=('pooled-outer-contract',)
    seal.PRIORS=('SCIENCE03_POOLED_REFERENCE_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=()
    seal.RUNNERS=('*science03_pooled_outer*',)
    seal.run()
