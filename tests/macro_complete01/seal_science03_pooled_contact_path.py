"""Preserve native pooled contact paths, current-builder witness and prior versions."""
import json
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal

if __name__=='__main__':
    root=PREVIOUS.parent;raw=root/'pooled-contact-qualification';raw.mkdir(exist_ok=True)
    result=dict(status='POOLED_CONTACT_PATH_PRIMITIVE_QUALIFIED_DYNAMIC_RAW_FRAME_INCONSISTENCY_CONFIRMED_O0_O2',
        path=json.loads((root/'pooled-contact-path/audit.json').read_text()),
        native_candidate_witness=json.loads((root/'pooled-path-candidate/audit.json').read_text()),
        current198_runtime_integration=False,native_codec_added=False,production_default_changed=False,model_period_invocations=0,
        original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (raw/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    seal.RAW=raw;seal.NAME='SCIENCE03_POOLED_CONTACT_PATH'
    seal.FOLDERS=('pooled-contact-path','pooled-path-candidate','pooled-contact-qualification')
    seal.PRIORS=('SCIENCE03_HISTORY_RESPONSE_CONTROLS_EVIDENCE.zip','SCIENCE03_WATER_SUPPORTED_GEOMETRY_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-pooled-contact-path*','worker-science03-pooled-path-candidate*')
    seal.RUNNERS=('*science03_pooled*',)
    seal.run()
