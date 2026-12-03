"""Six original ReadSWAP/tillage-only initializations; retain sixteen input failures."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'app/hybrid_water'))
from optional_selector33_archives import Archive
from boundary_unit50_discovery_science import original_density
H=lambda raw:hashlib.sha256(raw).hexdigest()
STEMS={'TILLAGE53_ORIGINAL_HOURLY_READER_INPUTS_FAILURES_AND_ZERO_DAY_ACCEPTANCE_RAW_V1':'fee6c27910fe849bac7e12750bff2a21d5d0da4b8d754f81a1b4da9762fd19fb','TILLAGE53_ORIGINAL_HOURLY_READER_FIVE_ADDITIONAL_ZERO_DAY_ACCEPTANCES_RAW_V2':'1ef402322d1d44209a84fd034d7e1bbdef31389e16e7eed1124c9de3f26abe17'}


def audit(proof):
 accepted=[];failures=[];density=0
 with ExitStack() as stack:
  producer=Archive(proof,'TILLAGE49_REAL_ORIGINAL_INTERIOR_DEPTH_COMPONENT_DISCOVERY_RAW_V1',stack)
  for stem,digest in STEMS.items():
   store=Archive(proof,stem,stack);assert store.record['sha256']==digest
   for name in sorted(store.names):
    if not name.startswith('evidence/') or not name.endswith('/RESULT.json'):continue
    q=json.loads(store.get(name));assert q['original_dynamic_model_days']==q['compiler_executions']==0
    for c in q['records']:
     opt,mode=c['optimization'],c['mode'];prefix=name[:-len('/RESULT.json')]+'/'+opt+'-'+mode
     for filename,digest in c['input_inventory'].items():assert H(store.get(prefix+'/'+filename))==digest
     stdout,stderr=store.get(prefix+'/original.stdout'),store.get(prefix+'/original.stderr')
     assert H(stdout)==c['stdout_sha256'] and H(stderr)==c['stderr_sha256'] and c['actual_original_binary_producer']=='ff73aab35aaba5b43a6caad8d627e259248af1c9'
     original='work/tillage49-original-depth-discovery-'+opt+'-v1/'
     assert H(producer.get(original+'depth49.exe'))==c['actual_original_binary_sha256'] and H(producer.get(original+'BUILD.json'))==c['actual_original_BUILD_sha256']
     if c['original_reader_accepted']:
      observed,checks=original_density(store,prefix,c['input_inventory']);assert c['original_returncode']==0 and observed==stdout and checks==c['original_density_observations']==35
      density+=checks;accepted.append(dict(optimization=opt,mode=mode,original_density_checks=checks,archive=stem,prefix=prefix))
     else:
      error=store.get(prefix+'/swap.err');assert error and c['original_density_observations']==0 and b'DEPTH49_INITIALIZED' not in stdout and b'DEPTH49_DENSITY ' not in stdout
      failures.append(dict(optimization=opt,mode=mode,archive=stem,prefix=prefix,original_returncode=c['original_returncode'],original_swap_err_sha256=H(error),original_stdout_sha256=H(stdout),positive_initialization=False))
   for name in store.names:store.get(name)
 assert len(accepted)==6 and len(failures)==16 and density==210 and {(v['optimization'],v['mode']) for v in accepted}=={(o,m) for o in ['O0','O2'] for m in ['constant','analytical','numerical']}
 return dict(status='SIX_ORIGINAL_READSWAP_TILLAGE_INITIALIZATIONS_210_DENSITY_LAWS_SIXTEEN_INPUT_FAILURES_PRESERVED_PASS',accepted=accepted,failures=failures,original_density_observations=density,original_initialization_scope='READSWAP_AND_TILLAGE_ONLY_NOT_FULL_CROP_RDSDOR_READER',original_dynamic_model_days=0,compiler_executions=0,model_executions=0,synthetic_software_inputs_not_historical_calibration=True)
