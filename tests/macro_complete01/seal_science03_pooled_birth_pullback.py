"""Seal actual independent source/input/identity/enclosure observations."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-birth-pullback';seal.NAME='SCIENCE03_POOLED_BIRTH_PULLBACK'
    seal.FOLDERS=('pooled-birth-pullback',)
    seal.PRIORS=('SCIENCE03_POOLED_WINDOW_POINT_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=();seal.RUNNERS=('*science03_pooled_birth_pullback*',)
    seal.run()
