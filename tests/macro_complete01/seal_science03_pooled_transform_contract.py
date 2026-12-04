"""Preserve failed coordinate bounds, actual sources and exact factor controls."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-transform-contract';seal.NAME='SCIENCE03_POOLED_TRANSFORM_CONTRACT'
    seal.FOLDERS=('pooled-transform-contract',)
    seal.PRIORS=('SCIENCE03_POOLED_REFERENCE_PUBLICATION_EVIDENCE.zip','SCIENCE03_POOLED_NATIVE_ENCLOSURE_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=()
    seal.RUNNERS=('*science03_pooled_transform*','*science03_pooled_root_factors*')
    seal.run()
