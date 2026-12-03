"""Preserve official opaque-prefix bodies, native controls and actual refusal28."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'clock-prefix-runtime';seal.NAME='SCIENCE03_CLOCK_PREFIX_RUNTIME'
    seal.FOLDERS=('clock-prefix-runtime','clock-prefix-runtime-probe','clock-prefix-runtime-policy1',
        'clock-prefix-runtime-reference','clock-prefix-runtime-recovery','clock-prefix-runtime-trajectory')
    seal.PRIORS=('SCIENCE03_CLOCK_PREFIX_BINDING_EVIDENCE.zip','SCIENCE03_CLOCK_PREFIX_PRIVATE_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-clock-prefix-runtime*',)
    seal.RUNNERS=('*science03_clock_prefix_runtime*','run_science03_clock_prefix_probe.py','run_science03_clock_prefix_policy1.py',
        'run_science03_arrival15_policy_native.py','run_science03_refinement128.py','run_science03_refinement128_recovery.py')
    seal.run()
