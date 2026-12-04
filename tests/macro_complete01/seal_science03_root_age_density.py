"""Preserve tiny native closure, actual point inputs and independent boxes."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'root-age-density';seal.NAME='SCIENCE03_ROOT_AGE_DENSITY'
    seal.FOLDERS=('root-age-density',)
    seal.PRIORS=('SCIENCE03_POOLED_BIRTH_POINT_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-root-age-density*',)
    seal.RUNNERS=('*science03_root_age_density*',)
    seal.run()
