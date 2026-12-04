"""Preserve actual native hyperbolic source, guards and independent truth links."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'native-hyperbolic';seal.NAME='SCIENCE03_NATIVE_HYPERBOLIC'
    seal.FOLDERS=('native-hyperbolic',)
    seal.PRIORS=('SCIENCE03_POOLED_HYPERBOLIC_EVIDENCE.zip','SCIENCE03_POSITIVE_PROFILE_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-native-hyperbolic*',)
    seal.RUNNERS=('*science03_native_hyperbolic*','*science03_hyperbolic*')
    seal.run()
