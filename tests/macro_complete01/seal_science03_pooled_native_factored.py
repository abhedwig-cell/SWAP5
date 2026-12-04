"""Actual transformed native source, controls and incumbent postimage evidence."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-native-factored';seal.NAME='SCIENCE03_POOLED_NATIVE_FACTORED'
    seal.FOLDERS=('pooled-native-factored','pooled-factored-preservation')
    seal.PRIORS=('SCIENCE03_POOLED_NATIVE_ENDPOINT_ROOT_EVIDENCE.zip','SCIENCE03_POOLED_REFERENCE_PUBLICATION_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-pooled-native-factored-*','worker-science03-pooled-factored-preservation-*')
    seal.RUNNERS=('*science03_pooled_native_factored*','*science03_pooled_factored_preservation*','science03_pooled_factored_probe.f90')
    seal.run()
