"""Preserve actual independent hyperbolic chart and original discriminator."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-hyperbolic';seal.NAME='SCIENCE03_POOLED_HYPERBOLIC'
    seal.FOLDERS=('pooled-hyperbolic',)
    seal.PRIORS=('SCIENCE03_POSITIVE_PROFILE_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=();seal.RUNNERS=('*science03_pooled_hyperbolic*',)
    seal.run()
