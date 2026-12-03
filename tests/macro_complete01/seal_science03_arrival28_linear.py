"""Preserve conditional envelope contract and separately non-admissible private route."""
import sys
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    contract=sys.argv[1]=='contract';root=PREVIOUS.parent
    seal.RAW=root/('arrival28-slope-contract' if contract else 'arrival28-linear-private')
    seal.NAME='SCIENCE03_ARRIVAL28_SLOPE_CONTRACT' if contract else 'SCIENCE03_ARRIVAL28_LINEAR_PRIVATE'
    seal.FOLDERS=('arrival28-slope-contract',) if contract else ('arrival28-linear-private','arrival28-linear-probe',
        'arrival28-linear-reference','arrival28-linear-recovery','arrival28-linear-trajectory')
    seal.PRIORS=('SCIENCE03_ARRIVAL28_DIAGNOSTIC_EVIDENCE.zip','SCIENCE03_CLOCK_PREFIX_RUNTIME_EVIDENCE.zip',*seal.PRIORS)
    if not contract:seal.PRIORS=('SCIENCE03_ARRIVAL28_SLOPE_CONTRACT_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-arrival28-slope-contract*',) if contract else ('worker-science03-arrival28-linear*',)
    seal.RUNNERS=('*science03_arrival28*','run_science03_refinement128_diagnostic.py','run_science03_refinement128.py',
        'run_science03_refinement128_recovery.py','run_science03_arrival15_policy_native.py')
    seal.run()
