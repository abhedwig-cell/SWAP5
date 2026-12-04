"""Preserve actual paid profile/birth native observations and late refusal."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-factored-pair';seal.NAME='SCIENCE03_POOLED_FACTORED_PAIR'
    seal.FOLDERS=('pooled-factored-pair',)
    seal.PRIORS=('SCIENCE03_POOLED_NATIVE_FACTORED_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-pooled-factored-pair-*',);seal.RUNNERS=('*science03_pooled_factored_pair*',)
    seal.run()
