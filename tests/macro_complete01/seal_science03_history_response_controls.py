"""Preserve actual point and current-runtime response controls, including driver failures."""
import json
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal

if __name__=='__main__':
    root=PREVIOUS.parent;raw=root/'history-response-controls';raw.mkdir(exist_ok=True)
    records={name:json.loads((root/folder/'audit.json').read_text()) for name,folder in (
        ('point_primitive','history-point-response'),('native_endpoint','history-frozen-exchange'),('native_early_enclosure','history-frozen-early'))}
    result=dict(status='NATIVE_HISTORY_POINT_ENDPOINT_AND_EARLY_ENCLOSURE_CONTROLS_QUALIFIED_IN_RESTRICTED_SCOPE_O0_O2',
        controls=records,production_changed=False,model_period_invocations=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False,
        scalar_temporal_metric_added=False,history_compression_promoted=False,coupled_future_validated=False,
        whole_window_integrated_response_bound_validated=False,
        next='Generalize the error contract to new wet material and physical state variation before changing an acceptance metric. Qualify process/topology/options/grid contracts; do not launch blind finer-mesh or field campaigns.')
    (raw/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    seal.RAW=raw;seal.NAME='SCIENCE03_HISTORY_RESPONSE_CONTROLS'
    seal.FOLDERS=('history-response-controls','history-point-response','history-frozen-exchange','history-frozen-early')
    seal.PRIORS=('SCIENCE03_HISTORY_PREFIX_FUNCTIONAL_EVIDENCE.zip','SCIENCE03_HISTORY_BIRTH_TRANSPORT_EVIDENCE.zip',
        'SCIENCE03_ARRIVAL_GROUP_RUNTIME_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-history-point-response*','worker-science03-history-frozen-exchange*','worker-science03-history-frozen-early*')
    seal.RUNNERS=('*science03_history_*','derive_science03_history_response_bound.py')
    seal.run()
