"""Preserve complete selected-cell cost and genuine uncached/budget negatives."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'cached-positive-profile';seal.NAME='SCIENCE03_CACHED_PROFILE'
    seal.FOLDERS=('cached-positive-profile',)
    seal.PRIORS=('SCIENCE03_REFERENCE_CACHE_EVIDENCE.zip','SCIENCE03_HYPERBOLIC_PROFILE_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-cached-positive-profile*',)
    seal.RUNNERS=('*science03_cached_profile*',)
    seal.run()
