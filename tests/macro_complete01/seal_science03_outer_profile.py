"""Preserve independent higher-order discriminator and full max partition."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'outer-profile-discriminator';seal.NAME='SCIENCE03_OUTER_PROFILE'
    seal.FOLDERS=('outer-profile-discriminator',)
    seal.PRIORS=('SCIENCE03_CACHED_PROFILE_EVIDENCE.zip','SCIENCE03_POOLED_HYPERBOLIC_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=()
    seal.RUNNERS=('*science03_outer_profile*','*science03_outer_branches*','science03_hyperbolic_window_context.py')
    seal.run()
