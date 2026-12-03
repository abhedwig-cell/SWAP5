"""Preserve literal word/negative binding and new-ABI policy1 evidence."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'clock-prefix-binding'
    seal.NAME='SCIENCE03_CLOCK_PREFIX_BINDING'
    seal.FOLDERS=('clock-prefix-binding','clock-prefix-policy1')
    seal.PRIORS=('SCIENCE03_CLOCK_PREFIX_PRIVATE_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-clock-prefix-binding*','worker-science03-clock-prefix-policy1*')
    seal.RUNNERS=('*science03_clock_prefix_binding*','run_science03_clock_prefix_policy1.py')
    seal.run()
