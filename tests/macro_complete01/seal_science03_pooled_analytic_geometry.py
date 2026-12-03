"""Preserve actual analytic Gamma and current selected native reference evidence."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-analytic-geometry';seal.NAME='SCIENCE03_POOLED_ANALYTIC_GEOMETRY'
    seal.FOLDERS=('pooled-analytic-geometry',)
    seal.PRIORS=('SCIENCE03_POOLED_REFERENCE_EVIDENCE.zip','SCIENCE03_POOLED_OUTER_CONTRACT_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-pooled-reference*','worker-science03-pooled-geometry-integral*')
    seal.RUNNERS=('*science03_pooled_analytic_geometry*','*science03_pooled_geometry_integral*')
    seal.run()
