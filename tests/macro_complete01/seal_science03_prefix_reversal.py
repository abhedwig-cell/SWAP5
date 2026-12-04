"""Preserve actual prefix/prepared reference, native kernel and precursor roles."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'prefix-reversal';seal.NAME='SCIENCE03_PREFIX_REVERSAL'
    seal.FOLDERS=('prefix-reversal','potential-reference')
    seal.PRIORS=('SCIENCE03_NEWBORN_MAX_EVIDENCE.zip','SCIENCE03_SMOOTH_OUTER_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-reversal-kernel*',)
    seal.RUNNERS=('*science03_prefix_reversal*','derive_science03_potential_reference.py','*science03_reversal_kernel*')
    seal.run()
