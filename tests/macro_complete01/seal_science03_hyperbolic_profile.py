"""Preserve actual hyperbolic whole-source last-query censor and its roles."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'hyperbolic-positive-profile';seal.NAME='SCIENCE03_HYPERBOLIC_PROFILE'
    seal.FOLDERS=('hyperbolic-positive-profile',)
    seal.PRIORS=('SCIENCE03_NATIVE_HYPERBOLIC_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-hyperbolic-positive-profile*',)
    seal.RUNNERS=('*science03_hyperbolic_profile*',)
    seal.run()
