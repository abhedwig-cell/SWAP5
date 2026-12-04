"""Preserve strict later-entry partition against the original independent truth."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'after-entry-point-source';seal.NAME='SCIENCE03_AFTER_ENTRY_POINT'
    seal.FOLDERS=('after-entry-point-source',)
    seal.PRIORS=('SCIENCE03_OWNED_ROOT_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-after-entry-point-source*',)
    seal.RUNNERS=('*science03_after_entry_point*',)
    seal.run()
