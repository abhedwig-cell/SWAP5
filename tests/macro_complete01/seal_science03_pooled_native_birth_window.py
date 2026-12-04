"""Preserve actual native chart, controls, recipes and exact input bytes."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-native-birth-window';seal.NAME='SCIENCE03_POOLED_NATIVE_BIRTH_WINDOW'
    seal.FOLDERS=('pooled-native-birth-window',)
    seal.PRIORS=('SCIENCE03_POOLED_BIRTH_PULLBACK_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-pooled-native-birth-window*',)
    seal.RUNNERS=('*science03_pooled_native_birth_window*','science03_pooled_birth_window_probe.f90')
    seal.run()
