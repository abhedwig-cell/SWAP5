"""Four genuine original thermal initializations and two missing-input failures."""
from contextlib import ExitStack
import hashlib,json
from optional_selector33_archives import Archive
from boundary_unit50_discovery_science import original_density
H=lambda raw:hashlib.sha256(raw).hexdigest()
STEM='TILLAGE51_ORIGINAL_CONSTANT_ANALYTICAL_READER_DISCOVERY_AND_MISSING_INPUT_FAILURES_RAW_V1'

def audit(proof):
    accepted=[];missing=[];density=0
    with ExitStack() as stack:
        store=Archive(proof,STEM,stack)
        assert store.record['sha256']=='b3e32c5de3b7491c9fa7df1f9df112473cd483c031e821428e606297b71d0f70'
        producer=Archive(proof,'TILLAGE49_REAL_ORIGINAL_INTERIOR_DEPTH_COMPONENT_DISCOVERY_RAW_V1',stack)
        for root,version in [('tillage51-original-temperature-input-discovery-v1',1),('tillage51-original-analytical-input-discovery-v2',2)]:
            q=json.loads(store.get('evidence/'+root+'/RESULT.json'))
            assert q['original_dynamic_model_days']==q['compiler_executions']==0
            for c in q['records']:
                opt=c['optimization'];mode=c['mode'] if version==1 else 'analytical-original1-with-retained-four-parameters'
                label=opt+'-'+mode if version==1 else opt
                prefix='evidence/'+root+'/'+label
                for name,digest in c['input_inventory'].items():assert H(store.get(prefix+'/'+name))==digest
                stdout=store.get(prefix+'/original.stdout');stderr=store.get(prefix+'/original.stderr')
                assert H(stdout)==c['stdout_sha256'] and H(stderr)==c['stderr_sha256']
                assert c['actual_original_binary_producer']=='ff73aab35aaba5b43a6caad8d627e259248af1c9'
                original='work/tillage49-original-depth-discovery-'+opt+'-v1/'
                assert H(producer.get(original+'depth49.exe'))==c['actual_original_binary_sha256']
                assert H(producer.get(original+'BUILD.json'))==c['actual_original_BUILD_sha256']
                if c['original_reader_accepted']:
                    observed,checks=original_density(store,prefix,c['input_inventory'])
                    assert c['original_returncode']==0 and observed==stdout and checks==35
                    density+=checks;accepted.append(dict(optimization=opt,mode=mode,original_density_checks=checks))
                else:
                    assert version==1 and c['mode']=='analytical-original1'
                    error=store.get(prefix+'/swap.err')
                    assert b'VARIABLE TAMPLI' in error.upper() and b'FATAL EXECUTION ERROR IN RDDATA' in error.upper()
                    assert b'DEPTH49_INITIALIZED' not in stdout and b'DEPTH49_DENSITY ' not in stdout
                    missing.append(dict(optimization=opt,role='ORIGINAL_REQUIRED_TAMPLI_MISSING_INPUT_REFUSAL',original_returncode=c['original_returncode'],original_swap_err_sha256=H(error),positive_initialization=False))
        for name in store.names:store.get(name)
    assert len(accepted)==4 and len(missing)==2 and density==140
    return dict(status='FOUR_GENUINE_ORIGINAL_THERMAL_INITIALIZATIONS_140_DENSITY_LAWS_TWO_MISSING_INPUT_REFUSALS_PASS',accepted=accepted,missing=missing,original_dynamic_model_days=0,original_density_observations=density,compiler_executions=0,model_executions=0,synthetic_software_inputs_not_historical_calibration=True)
