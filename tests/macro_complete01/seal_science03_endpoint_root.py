"""Keep the new small native expression's exact sources/objects/controls."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-native-endpoint-root';seal.NAME='SCIENCE03_POOLED_NATIVE_ENDPOINT_ROOT'
    seal.FOLDERS=('pooled-native-endpoint-root',)
    seal.PRIORS=('SCIENCE03_POOLED_FACTORED_ENCLOSURE_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-endpoint-root-*',);seal.RUNNERS=('*science03_endpoint_root*',)
    seal.run()
