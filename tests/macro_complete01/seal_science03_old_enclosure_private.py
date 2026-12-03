"""Preserve private progress, active rejection and failed incumbent reference gate."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'old-enclosure-private';seal.NAME='SCIENCE03_OLD_ENCLOSURE_PRIVATE'
    seal.FOLDERS=('refinement21-half-reference-diagnostic','old-enclosure-private','old-enclosure-cache','old-enclosure-diagnostic',
        'old-enclosure-points','old-enclosure-guards','old-enclosure-recovery','old-enclosure-trajectory','old-enclosure-reference',
        'old-enclosure-refusal26','old-enclosure-refusal26-retry')
    seal.PRIORS=('SCIENCE03_REFINEMENT21_HALF_DIAGNOSTIC_EVIDENCE.zip','SCIENCE03_REFINEMENT21_PRIVATE_EVIDENCE.zip',
        'SCIENCE03_REFINEMENT128_RUNTIME_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-old-enclosure*','worker-science03-refinement21-half-reference-diagnostic-frames')
    seal.RUNNERS=('*science03_old_enclosure*','run_science03_refinement21_private.py','run_science03_refinement128_recovery.py')
    seal.run()
