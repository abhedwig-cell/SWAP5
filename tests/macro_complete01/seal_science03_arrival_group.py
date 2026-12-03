"""Separate independent group contract, unit/pre-fix roles and fixed private admission."""
import sys
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    kind=sys.argv[1];root=PREVIOUS.parent
    if kind=='contract':
        seal.RAW=root/'arrival-group-contract';seal.NAME='SCIENCE03_ARRIVAL_GROUP_CONTRACT'
        seal.FOLDERS=('arrival-group-contract','arrival-group-coarse-context');seal.WORKERS=('worker-science03-arrival-group-coarse-context*',)
    elif kind=='unit':
        seal.RAW=root/'arrival-group-unit';seal.NAME='SCIENCE03_ARRIVAL_GROUP_UNIT'
        seal.FOLDERS=('arrival-group-private','arrival-group-probe','arrival-group-reference','arrival-group-recovery','arrival-group-trajectory','arrival-group-unit')
        seal.WORKERS=('worker-science03-arrival-group-private*','worker-science03-arrival-group-recovery*','worker-science03-arrival-group-trajectory*','worker-science03-arrival-group-unit*')
    elif kind=='fixed':
        seal.RAW=root/'arrival-group-fixed';seal.NAME='SCIENCE03_ARRIVAL_GROUP_FIXED'
        seal.FOLDERS=('arrival-group-fixed','arrival-group-fixed-probe','arrival-group-fixed-policy1','arrival-group-fixed-reference',
            'arrival-group-fixed-recovery','arrival-group-fixed-trajectory','arrival-group-live')
        seal.WORKERS=('worker-science03-arrival-group-fixed*','worker-science03-arrival-group-live*')
    else:raise ValueError(kind)
    seal.PRIORS=('SCIENCE03_ARRIVAL28_LINEAR_PRIVATE_EVIDENCE.zip','SCIENCE03_ARRIVAL28_SLOPE_CONTRACT_EVIDENCE.zip',
        'SCIENCE03_CLOCK_PREFIX_RUNTIME_EVIDENCE.zip',*seal.PRIORS)
    if kind!='contract':seal.PRIORS=('SCIENCE03_ARRIVAL_GROUP_CONTRACT_EVIDENCE.zip',*seal.PRIORS)
    if kind=='fixed':seal.PRIORS=('SCIENCE03_ARRIVAL_GROUP_UNIT_EVIDENCE.zip',*seal.PRIORS)
    seal.RUNNERS=('*science03_arrival_group*','run_science03_arrival28_linear_routes.py','run_science03_refinement128_diagnostic.py',
        'run_science03_refinement128_private_diagnostic.py','run_science03_refinement128_recovery.py','run_science03_refinement128.py',
        'run_science03_clock_prefix_policy1.py','run_science03_arrival15_policy_native.py')
    seal.run()
