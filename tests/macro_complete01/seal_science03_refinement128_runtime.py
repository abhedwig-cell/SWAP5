"""Preserve actual official bodies, current ABI, native regression and21 diagnosis."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'refinement128-runtime';seal.NAME='SCIENCE03_REFINEMENT128_RUNTIME'
    seal.FOLDERS=('refinement128-runtime','refinement128-runtime-recovery','refinement128-runtime-reference',
        'refinement128-runtime-trajectory','refinement21-diagnostic','refinement21-points')
    seal.PRIORS=('SCIENCE03_REFINEMENT128_RECOVERY_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-refinement128-runtime*','worker-science03-refinement21*')
    seal.RUNNERS=('*science03_refinement128*','*science03_refinement21*')
    seal.run()
