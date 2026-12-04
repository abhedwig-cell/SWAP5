"""Preserve actual reference observation reuse, interval truth and refusal roles."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'reference-observation-cache';seal.NAME='SCIENCE03_REFERENCE_CACHE'
    seal.FOLDERS=('reference-observation-cache',)
    seal.PRIORS=('SCIENCE03_NATIVE_HYPERBOLIC_EVIDENCE.zip','SCIENCE03_HYPERBOLIC_PROFILE_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-reference-observation-cache*',)
    seal.RUNNERS=('*science03_reference_cache*',)
    seal.run()
