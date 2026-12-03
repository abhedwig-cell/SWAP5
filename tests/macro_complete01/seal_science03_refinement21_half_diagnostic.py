"""Preserve both exact read-only secondhalf traces and their original roles."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'refinement21-half-reference-diagnostic';seal.NAME='SCIENCE03_REFINEMENT21_HALF_DIAGNOSTIC'
    seal.FOLDERS=('refinement21-half-diagnostic','refinement21-half-reference-diagnostic')
    seal.PRIORS=('SCIENCE03_REFINEMENT21_PRIVATE_EVIDENCE.zip','SCIENCE03_REFINEMENT128_RUNTIME_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-refinement21-half*',)
    seal.RUNNERS=('*science03_refinement21_half*','run_science03_refinement128_diagnostic.py')
    seal.run()
