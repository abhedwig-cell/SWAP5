"""Preserve actual stock-schema IO, fresh ABI and original host refusal/cold evidence."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal

if __name__=='__main__':
    root=PREVIOUS.parent;seal.RAW=root/'pooled-stock-native';seal.NAME='SCIENCE03_POOLED_STOCK_NATIVE'
    seal.FOLDERS=('pooled-stock-native','pooled-stock-host','pooled-stock-host-preservation','pooled-stock-configuration')
    seal.PRIORS=('SCIENCE03_POOLED_CONTACT_PATH_EVIDENCE.zip','SCIENCE03_HISTORY_RESPONSE_CONTROLS_EVIDENCE.zip',
        'SCIENCE03_ARRIVAL_GROUP_RUNTIME_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-pooled-stock-native*','worker-science03-pooled-stock-host*','worker-science03-pooled-stock-configuration*')
    seal.RUNNERS=('*science03_pooled_stock*',)
    seal.run()
