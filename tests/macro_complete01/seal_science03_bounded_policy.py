"""Preserve fresh private ABI, explicit dispatch and incumbent/candidate controls."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'bounded-policy';seal.NAME='SCIENCE03_BOUNDED_POLICY'
    seal.FOLDERS=('bounded-policy','bounded-policy-reference','bounded-policy-trajectory','bounded-policy-recovery','bounded-policy-points','bounded-policy1')
    seal.PRIORS=('SCIENCE03_OLD_ENCLOSURE_PRIVATE_EVIDENCE.zip','SCIENCE03_REFINEMENT21_HALF_DIAGNOSTIC_EVIDENCE.zip',
        'SCIENCE03_REFINEMENT21_PRIVATE_EVIDENCE.zip','SCIENCE03_REFINEMENT128_RUNTIME_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-bounded-policy*',)
    seal.RUNNERS=('*science03_bounded_policy*',)
    seal.run()
