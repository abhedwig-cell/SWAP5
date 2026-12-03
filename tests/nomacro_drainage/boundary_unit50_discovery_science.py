"""Original six reader initializations and two genuine zero-day numerical refusals."""
from contextlib import ExitStack
import hashlib,json,struct
from optional_selector33_archives import Archive
from active_tillage49_depths import depths
from active_tillage43 import table
from active_tillage47_control_science import source_identity
H=lambda raw:hashlib.sha256(raw).hexdigest()
ORIGINAL='TILLAGE50_ORIGINAL_INLINE_AND_PAIRED_BOUNDARY_INITIALIZATION_DISCOVERY_RAW_V1'
FIRST='TILLAGE50_FIRST_REAL_PAIRED9_CLOCK_REFUSAL_AND_INITIAL_COMPATIBILITY_INPUT_RAW_V1'
SECOND='TILLAGE50_CURRENT_INLINE_GROUNDWATER_PASS_AND_SECOND_PAIRED_CLOCK_REFUSAL_RAW_V1'
INLINE='TILLAGE50_WINDOWS_EIGHT_INLINE_CONTEXTS_NATIVE_PUBLIC_AND_TWELVE_BASE_PUBLIC_SEAMS_RAW_V1'


def original_density(store,prefix,inventory):
 for name,digest in inventory.items():assert H(store.get(prefix+'/'+name))==digest
 body=store.get(prefix+'/swap.swp').decode('cp1252');events=table(body,'DATE_TILLAGE');mapping=depths(table(body,'ISUBLAY'),events)
 stdout=store.get(prefix+'/original.stdout');lines=[v.split() for v in stdout.decode().splitlines()]
 assert b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in stdout
 init=next(v for v in lines if v and v[0]=='DEPTH49_INITIALIZED');assert (int(init[1]),int(init[2]),float(init[4]))==(mapping['maximum_horizon'],mapping['maximum_compartment'],mapping['maximum_depth'])
 observed=[v for v in lines if v and v[0]=='DEPTH49_GRID'];assert len(observed)==len(mapping['cells'])
 for row,(_,bottom,horizon) in zip(observed,mapping['cells']):assert int(row[2])==horizon and float(row[3])==-bottom
 event=-1;checks=0
 for row in lines:
  if not row:continue
  if row[0]=='DEPTH49_EVENT':event=int(row[1])-1
  elif row[0]=='DEPTH49_DENSITY':
   horizon=int(row[1]);before,target,after=map(float,row[2:]);intensity=float(events[event]['I_TILLAGE']);expected=before-intensity*(before-target) if horizon<=mapping['event_horizons'][event] else before
   assert abs(after-expected)<1e-12;checks+=1
 assert checks==35;return stdout,checks


def audit(proof):
 contexts=[];refusals=[];density=0
 with ExitStack() as stack:
  original=Archive(proof,ORIGINAL,stack);first=Archive(proof,FIRST,stack);second=Archive(proof,SECOND,stack);inline=Archive(proof,INLINE,stack)
  producer=Archive(proof,'TILLAGE49_REAL_ORIGINAL_INTERIOR_DEPTH_COMPONENT_DISCOVERY_RAW_V1',stack)
  q=json.loads(original.get('evidence/tillage50-original-inline-boundary-v1/RESULT.json'));assert len(q['contexts'])==4 and q['original_dynamic_model_days']==q['compiler_executions']==0 and q['original_executable_producer']=='ff73aab35aaba5b43a6caad8d627e259248af1c9'
  for c in q['contexts']:
   opt=c['optimization'];prefix='evidence/tillage50-original-inline-boundary-v1/'+opt+'-'+c['role'];stdout,checks=original_density(original,prefix,c['input_inventory']);assert H(stdout)==c['stdout_sha256'];density+=checks
   source='work/tillage49-original-depth-discovery-'+opt+'-v1/'
   assert H(producer.get(source+'depth49.exe'))==c['original_executable_sha256'] and H(producer.get(source+'BUILD.json'))==c['original_BUILD_sha256']
   contexts.append(dict(optimization=opt,role=c['role'],original_density_checks=checks,actual_original_binary_producer=q['original_executable_producer']))
  named=json.loads(inline.get('evidence/tillage50-original-named-paired-reader-v1/RESULT.json'));assert len(named['records'])==2 and named['original_dynamic_model_days']==named['compiler_executions']==0
  for c in named['records']:
   opt=c['optimization'];prefix='evidence/tillage50-original-named-paired-reader-v1/'+opt;stdout,checks=original_density(inline,prefix,c['input_inventory']);assert H(stdout)==c['stdout_sha256'];density+=checks
   previous=original.get('evidence/tillage50-original-inline-boundary-v1/'+opt+'-inline-synthetic-paired9/original.stdout')
   rows=lambda raw:[line.split() for line in raw.splitlines() if line.startswith(b'DEPTH49_DENSITY ')]
   assert rows(stdout)==rows(previous);source='work/tillage49-original-depth-discovery-'+opt+'-v1/'
   assert H(producer.get(source+'depth49.exe'))==c['actual_original_binary_sha256'] and H(producer.get(source+'BUILD.json'))==c['actual_original_BUILD_sha256']
   contexts.append(dict(optimization=opt,role='named-synthetic-paired9',original_density_checks=checks,exact_to_original_inline=True))
  for store,label,build,input_store,input_prefix in [(first,'tillage50-first-paired-O0-v1','t50p0v1',original,'evidence/tillage50-original-inline-boundary-v1/O0-inline-synthetic-paired9/'),(second,'tillage50-hydrostatic-paired-O0-v2','t50p0v2',first,'evidence/tillage50-initially-hydrostatic-paired9-input-v1/')]:
   prefix='evidence/'+label+'/p/';raw=store.get(prefix+'RESULT.json');q=json.loads(raw);bundle='work/'+build+'/b/';meta_raw=store.get(bundle+'BUILD.json');meta=json.loads(meta_raw)
   assert q['status']=='FAILED_FOCUSED_ORIGINAL_DEPTH49_PREFIX_NOT_QUALIFIED' and q['actual_binary_producer_source']=='baf1c4e57ca96ba2643dbdf33c07ae13621e3aab' and H(meta_raw)==q['actual_BUILD_sha256']
   source_identity(meta,q['actual_binary_producer_source']);assert dict(q['input_inventory'])==meta['inputs']
   for name,digest in meta['inputs'].items():assert H(input_store.get(input_prefix+name))==digest
   for name,digest in meta['identity']['donor_generated'].items():assert H(store.get(bundle+name))==digest
   for role,digest in meta['executable_sha256'].items():assert H(store.get(bundle+'day_'+role+'.exe'))==digest
   assert store.get(prefix+'trajectory/daily.jsonl')==b'' and b'ERROR STOP Implicit original retry reached clock resolution' in store.get(prefix+'trajectory/original/donor.stderr')
   assert not any(n.startswith(prefix+'trajectory/accepted-column-') for n in store.names)
   refusals.append(dict(profile=label,actual_binary_producer=q['actual_binary_producer_source'],actual_BUILD_sha256=H(meta_raw),accepted_primary_days=0,published_native_checkpoints=0,numerical_refusal='CLOCK_RESOLUTION',positive_dynamic_qualification=False,private_state_after_process_exit_claimed=False))
  for store in [original,first,second,inline]:
   for name in store.names:store.get(name)
 assert len(contexts)==6 and density==210 and len(refusals)==2
 return dict(status='SIX_ORIGINAL_READER_INITIALIZATIONS_210_INDEPENDENT_DENSITY_LAWS_AND_TWO_ZERO_DAY_PAIRED_CLOCK_REFUSALS_PRESERVED_PASS',original_contexts=contexts,original_density_observations=density,numerical_refusals=refusals,active_tillage_paired9_positive_dynamic_qualification=False,original_dynamic_model_days=0,compiler_executions=0,model_executions=0,synthetic_software_inputs_not_historical_field_calibration=True,original_SOURCE_BUILD_or_native_rebound=False)
