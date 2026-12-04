"""Preserve native typed history, full selected prefix and one-budget packet."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'reversal-prefix-native';seal.NAME='SCIENCE03_REVERSAL_NATIVE'
    seal.FOLDERS=('reversal-history','reversal-prefix-native','native-prefix-packet')
    seal.PRIORS=('SCIENCE03_PREFIX_REVERSAL_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-reversal-history*','worker-science03-reversal-prefix-native*')
    seal.RUNNERS=('*science03_reversal_history*','*science03_reversal_prefix_native*','*science03_reversal_prefix_probe*',
        '*science03_reversal_native*','*science03_native_prefix_packet*')
    seal.run()
