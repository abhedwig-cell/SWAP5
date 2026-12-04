"""Preserve original node2 clipped prefix and changed dependency surface."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'clipped-prefix-native';seal.NAME='SCIENCE03_CLIPPED_PREFIX_NATIVE'
    seal.FOLDERS=('clipped-prefix-native',)
    seal.PRIORS=('SCIENCE03_REVERSAL_NATIVE_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-clipped-prefix-native*','worker-science03-reversal-prefix-native*')
    seal.RUNNERS=('*science03_clipped_prefix*','science03_original_node_oracle.py','run_science03_reversal_prefix_native.py','science03_reversal_prefix_probe.f90')
    seal.run()
