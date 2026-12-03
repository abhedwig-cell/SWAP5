"""Preserve original26 contract separately from the fresh private ABI/progress."""
import sys
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    contract=sys.argv[1]=='contract';root=PREVIOUS.parent
    seal.RAW=root/('clock26-diagnostic' if contract else 'clock-prefix-private')
    seal.NAME='SCIENCE03_CLOCK26_CONTRACT' if contract else 'SCIENCE03_CLOCK_PREFIX_PRIVATE'
    seal.FOLDERS=('clock26-diagnostic',) if contract else ('clock-prefix-private','clock-prefix-probe','clock-prefix-diagnostic',
        'clock-prefix-ledgers','clock-prefix-reference','clock-prefix-recovery','clock-prefix-trajectory')
    seal.PRIORS=('SCIENCE03_BOUNDED_RUNTIME_EVIDENCE.zip','SCIENCE03_BOUNDED_POLICY_EVIDENCE.zip',
        'SCIENCE03_OLD_ENCLOSURE_PRIVATE_EVIDENCE.zip','SCIENCE03_REFINEMENT21_HALF_DIAGNOSTIC_EVIDENCE.zip',
        'SCIENCE03_REFINEMENT21_PRIVATE_EVIDENCE.zip','SCIENCE03_REFINEMENT128_RUNTIME_EVIDENCE.zip',*seal.PRIORS)
    if not contract:seal.PRIORS=('SCIENCE03_CLOCK26_CONTRACT_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-clock26*',) if contract else ('worker-science03-clock-prefix*',)
    seal.RUNNERS=('*science03_clock26*','run_science03_refinement128_diagnostic.py') if contract else ('*science03_clock_prefix*',
        'run_science03_bounded_policy_build.py','run_science03_refinement128_diagnostic.py','run_science03_refinement128_private_diagnostic.py')
    seal.run()
