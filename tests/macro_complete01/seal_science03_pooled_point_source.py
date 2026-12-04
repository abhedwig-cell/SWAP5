"""Actual point source, first refusals, arithmetic/ABI source and native bytes."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-point-source';seal.NAME='SCIENCE03_POOLED_POINT_SOURCE'
    seal.FOLDERS=('pooled-point-source','material-point-law')
    seal.PRIORS=('SCIENCE03_POOLED_REFERENCE_TIME_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-pooled-point-source-*','worker-science03-material-point-law-*')
    seal.RUNNERS=('*science03_pooled_point_source*','*science03_material_point_law*')
    seal.run()
