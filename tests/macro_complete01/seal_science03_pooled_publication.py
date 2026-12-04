"""Preserve actual atomic publication code, late refusal and own native bytes."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-reference-publication';seal.NAME='SCIENCE03_POOLED_REFERENCE_PUBLICATION'
    seal.FOLDERS=('pooled-reference-publication',)
    seal.PRIORS=('SCIENCE03_POOLED_NATIVE_ENCLOSURE_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-pooled-publication*',)
    seal.RUNNERS=('*science03_pooled_publication*',)
    seal.run()
