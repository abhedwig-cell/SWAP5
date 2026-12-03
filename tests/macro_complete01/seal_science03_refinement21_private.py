"""Seal private enclosure progress and unchanged accepted-owner rejection."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'refinement21-private';seal.NAME='SCIENCE03_REFINEMENT21_PRIVATE'
    seal.FOLDERS=('refinement21-private','refinement21-private-cache','refinement21-private-points','refinement21-private-diagnostic')
    seal.PRIORS=('SCIENCE03_REFINEMENT128_RUNTIME_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-refinement21-private*',)
    seal.RUNNERS=('*science03_refinement21*','run_science03_refinement128_private_diagnostic.py')
    seal.run()
