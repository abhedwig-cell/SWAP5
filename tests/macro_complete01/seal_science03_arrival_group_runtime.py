"""Preserve official group body, source snapshot and exact native replay."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'arrival-group-runtime';seal.NAME='SCIENCE03_ARRIVAL_GROUP_RUNTIME'
    seal.FOLDERS=('arrival-group-runtime','arrival-group-runtime-probe','arrival-group-runtime-policy1','arrival-group-runtime-reference',
        'arrival-group-runtime-recovery','arrival-group-runtime-trajectory')
    seal.PRIORS=('SCIENCE03_ARRIVAL_GROUP_FIXED_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-arrival-group-runtime*',)
    seal.RUNNERS=('*science03_arrival_group_runtime*','run_science03_arrival_group_fixed_routes.py','run_science03_arrival28_linear_routes.py')
    seal.run()
