"""Read actual original input probes/laws and preimplementation frontend failures."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,subprocess,sys
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'app/hybrid_water'))
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from boundary_unit50_discovery_science import original_density
from tillage_weather54_materialize import PARENT
DATA='51808d6447ca04544dad1933f1c2da827a5a0a4f'
STEM='TILLAGE54_ORIGINAL_PULSED_RAIN_INPUTS_AND_FRONTEND_GAP_RAW_V1'
H=lambda raw:hashlib.sha256(raw).hexdigest()


def audit(proof=None):
 proof=proof or GitArchiveSource(R,DATA);records=[];density=0
 with ExitStack() as stack:
  a=Archive(proof,STEM,stack);assert a.record['sha256']=='86fdb990f6367d886510b27d1d0cf3cb9af40022853c42ca222827d3c51685ac'
  original=Archive(proof,'TILLAGE49_REAL_ORIGINAL_INTERIOR_DEPTH_COMPONENT_DISCOVERY_RAW_V1',stack)
  q=json.loads(a.get('evidence/tillage54-original-pulsed-inputs-v1/RESULT.json'));front=json.loads(a.get('evidence/TILLAGE54_INITIAL_SOURCE_INPUT_FRONTEND_DISCOVERY_V1.json'));fixture=json.loads(a.get('work/t54iv1/SOURCE.json'))
  assert q['accepted_original_component_initializations']==6 and q['original_dynamic_model_days']==q['compiler_executions']==0 and q['full_crop_RDSDOR_reader_exercised'] is False
  assert fixture['original_weather_and_rainfall_bytes_unchanged'] and fixture['original_weather_and_rainfall_dates_unchanged'] and fixture['calendar_start']=='2002-05-01'
  for row in q['records']:
   opt,mode=row['optimization'],row['mode'];prefix='evidence/tillage54-original-pulsed-inputs-v1/'+opt+'-'+mode
   for name,digest in row['input_inventory'].items():
    raw=a.get(prefix+'/'+name);assert H(raw)==digest and raw==a.get('work/t54iv1/'+mode+'/'+name)
   assert row['original_reader_accepted'] and row['original_returncode']==0 and not row['component_censored'] and row['actual_original_binary_producer']=='ff73aab35aaba5b43a6caad8d627e259248af1c9'
   before='work/tillage49-original-depth-discovery-'+opt+'-v1/'
   assert H(original.get(before+'depth49.exe'))==row['actual_original_binary_sha256'] and H(original.get(before+'BUILD.json'))==row['actual_original_BUILD_sha256']
   stdout=a.get(prefix+'/original.stdout');stderr=a.get(prefix+'/original.stderr');assert H(stdout)==row['stdout_sha256'] and H(stderr)==row['stderr_sha256']
   observed,checks=original_density(a,prefix,row['input_inventory']);assert observed==stdout and checks==row['original_density_observations']==35;density+=checks
   records.append(dict(optimization=opt,mode=mode,original_density_law_checks=checks,actual_original_binary_producer=row['actual_original_binary_producer'],actual_original_binary_sha256=row['actual_original_binary_sha256'],original_stdout_sha256=H(stdout)))
  assert len(front['current_frontend'])==3 and all(not row['accepted'] and row['error']=='Crop process/state combination is not implemented: grass.crp' for row in front['current_frontend'])
  # Retain this observed refusal at its real original source; do not ask a
  # later fixed frontend to reproduce the preimplementation failure.
  before=front['actual_observer'];assert not subprocess.check_output(['git','diff','--name-only',PARENT,before,'--','app','src','tools','reference'],cwd=R)
  assert len(front['original_constraints']['constraints'])==7 and front['original_constraints']['source_archive_sha256']=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
  for name in a.names:a.get(name)
 assert len(records)==6 and density==210
 return dict(status='SIX_ORIGINAL54_READSWAP_TILLAGE_INPUTS_210_DENSITY_LAWS_AND_THREE_REAL_PREIMPLEMENTATION_FRONTEND_REFUSALS_ARCHIVED_PASS',actual_data=proof.revision,original_contexts=records,original_density_law_checks=density,captured_parent_frontend_refusals=3,actual_preimplementation_frontend_source=before,original_procedural_prohibitions=7,original_initialization_scope='READSWAP_AND_TILLAGE_ONLY_NOT_FULL_CROP_RDSDOR_READER',full_crop_RDSDOR_reader_qualified=False,dynamic_composition_qualified=False,model_executions=0,compiler_executions=0,excluded_tillage9_model_periods=0)
