"""Seal actual complete factored-integral proof and negative budget evidence."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-factored-enclosure';seal.NAME='SCIENCE03_POOLED_FACTORED_ENCLOSURE'
    seal.FOLDERS=('pooled-factored-enclosure',)
    seal.PRIORS=('SCIENCE03_POOLED_TRANSFORM_CONTRACT_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=();seal.RUNNERS=('*science03_pooled_factored_enclosure*',)
    seal.run()
