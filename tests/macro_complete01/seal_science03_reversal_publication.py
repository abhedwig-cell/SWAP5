"""Preserve actual native source clocks, atomic ownership and negative roles."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'reversal-publication';seal.NAME='SCIENCE03_REVERSAL_PUBLICATION'
    seal.FOLDERS=('reversal-publication','reversal-current-window')
    seal.PRIORS=('SCIENCE03_CLIPPED_PREFIX_NATIVE_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-reversal-publication*','worker-science03-reversal-current-window*')
    seal.RUNNERS=('*science03_reversal_publication*','*science03_reversal_current*','science03_original_node_oracle.py')
    seal.run()
