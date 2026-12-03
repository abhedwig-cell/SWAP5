"""Preserve full-support failure/correction and official integration identities."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'bounded-runtime';seal.NAME='SCIENCE03_BOUNDED_RUNTIME'
    seal.FOLDERS=('young-cut-guards','young-cut-fixed','bounded-runtime','bounded-runtime-reference','bounded-runtime-recovery',
        'bounded-runtime-trajectory','bounded-runtime-refusal26','bounded-runtime-controls')
    seal.PRIORS=('SCIENCE03_BOUNDED_POLICY_EVIDENCE.zip','SCIENCE03_OLD_ENCLOSURE_PRIVATE_EVIDENCE.zip',
        'SCIENCE03_REFINEMENT21_HALF_DIAGNOSTIC_EVIDENCE.zip','SCIENCE03_REFINEMENT21_PRIVATE_EVIDENCE.zip',
        'SCIENCE03_REFINEMENT128_RUNTIME_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-young-cut-*','worker-science03-bounded-runtime*')
    seal.RUNNERS=('*science03_bounded_runtime*','*science03_young_cut*','science03_refinement21_cut_enclosure.inc','run_science03_arrival15_policy_native.py')
    seal.run()
