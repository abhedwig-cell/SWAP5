"""Retain clock intervals, time-modulus controls, native source and late retry."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-reference-time';seal.NAME='SCIENCE03_POOLED_REFERENCE_TIME'
    seal.FOLDERS=('pooled-reference-time',)
    seal.PRIORS=('SCIENCE03_POOLED_FACTORED_PAIR_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-pooled-reference-time-*',);seal.RUNNERS=('*science03_pooled_reference_time*',)
    seal.run()
