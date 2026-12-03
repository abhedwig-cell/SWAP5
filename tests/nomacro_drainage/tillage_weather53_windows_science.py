"""Six actual Windows hourly/root contexts, retaining both genuine producers."""
from contextlib import ExitStack
from pathlib import Path
import json
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from tillage_weather53_archive_science import audit_context
from tillage_weather53_constructor_bridge import audit as constructor_inverse
R=Path(__file__).resolve().parents[2]
DATA='1273bcf0f981d676374b0dd2e6869828428e125f'
W='C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600'
EXPECTED={
 'TILLAGE53_ACTIVE_ROOT_INPUT_STRICT_BALANCE_FAILURES_AND_TIGHT_CENSORS_RAW_V5':'c710e78483d79958d2165dc10429f10f421f37bc8fd1c62de3ad9636a625b078',
 'TILLAGE53_WINDOWS_CONSTANT_ACTIVE_ROOT_POND_POLICY_NATIVE_PUBLIC_AND_OBSERVER_FAILURES_RAW_V6':'1bde97de30f050e58a11d4a36ebec185e4082e313a428f1a4455bec6150d05c0',
 'TILLAGE53_WINDOWS_ANALYTICAL_NUMERICAL_ACTIVE_ROOT_SELECTED_COHORTS_RAW_V7':'d099505e86d7a1ec279fbc5f746a06debd87a1c1dcfa0dd2d8ad13878c80659f'}


def audit(proof=None):
 proof=proof or GitArchiveSource(R,DATA);records=[];bridge=constructor_inverse()
 with ExitStack() as stack:
  stores={stem:Archive(proof,stem,stack) for stem in EXPECTED}
  for stem,store in stores.items():assert store.record['sha256']==EXPECTED[stem]
  def member(name):
   matches=[store for store in stores.values() if name in store.names];assert matches,('Unmapped retained53 member',name)
   raw=matches[0].get(name)
   for store in matches[1:]:assert store.get(name)==raw
   return matches[0].view(name)
  def resolve(path):
   value=str(path).replace('\\','/').rstrip('/')
   for prefix,target in [(W+'/evidence/','evidence/'),(W+'/','work/')]:
    if value.startswith(prefix):
     name=target+value[len(prefix):];matches=[store for store in stores.values() if name+'/RESULT.json' in store.names or name+'/BUILD.json' in store.names or name+'/swap.swp' in store.names or name in store.names]
     assert len(matches)==1,('Ambiguous or missing archived Windows53 location',name,len(matches));return matches[0].view(name)
   raise AssertionError('Unmapped original Windows53 path '+value)
  for opt,tag in [('O0','0'),('O2','2')]:
   batch=json.loads(member('evidence/t53x'+tag+'-v1/RESULT.json').read_bytes());source='3667fda4903dbeea585e411869780a29058d2b75'
   assert batch['status']=='SELECTED_HOURLY53_TEMPERATURE_COHORT_LAWS_NONZERO_ROOT_NATIVE_PUBLIC_PASS_NOT_ADMITTED' and batch['actual_source']==source and batch['selected_modes']==['analytical','numerical']
   for c in batch['contexts']:
    root=W+'/evidence/t53x'+tag+'-v1/'+c['mode'];records.append(audit_context(c,resolve,root+'-public',[root+'-early-public',root+'-early-adopt'],source,source,opt,'Windows'))
  corrected=json.loads(member('evidence/TILLAGE53_POND_WINDOWS_CORRECTED_READERS_V1.json').read_bytes())
  for opt,tag in [('O0','0'),('O2','2')]:
   row=next(v for v in corrected['contexts'] if v['optimization']==opt);out=W+'/evidence/t53p'+tag+'public-controls-v2';controls=json.loads(member('evidence/t53p'+tag+'public-controls-v2/RESULT.json').read_bytes())
   assert controls['status']=='FIXED_HOURLY53_PUBLIC_CONSTRUCTOR_EARLY_ROOT_TILLAGE_REFUSALS_AND_TRANSACTIONS_PASS'
   c=dict(mode='constant',actual_profile=W+'/evidence/t53p'+tag+'f1',actual_bundle=W+'/t53p'+tag+'v1/b',tillage=row['tillage'],temperature=row['temperature'],root=row['root'],compiled=controls['inherited_actual_compiled_controls'],public=controls['public'],early=controls['early'])
   records.append(audit_context(c,resolve,out+'/public',[out+'/early-public',out+'/early-adopt'],'a023a8936ff4d88429f4fc18d80426de291937fe','1190346894e7c5e47afec812df1a5553a74c694f',opt,'Windows'))
 assert len(records)==6
 return dict(status='SIX_WINDOWS53_ORIGINAL_PHYSICAL_ROOT_THERMAL_NATIVE_PUBLIC_ARCHIVED_CONTEXTS_INDEPENDENT_PASS',actual_data=proof.revision,contexts=records,constructor_only_inverse=bridge,actual_primary_days=210,exact_cold_windows=sum(v['root']['own_cold_windows'] for v in records),compiled_refusals=sum(v['compiled_refusals'] for v in records),genuine_compiled=sum(v['genuine_compiled'] for v in records),public_endpoints=sum(v['public_endpoints'] for v in records),early_refusals=sum(v['early_refusals'] for v in records),model_executions=0,compiler_executions=0,original_SOURCE_BUILD_or_native_rebound=False)
