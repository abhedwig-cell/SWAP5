"""Independent immutable base-unit budgets, physical pairs and public native bytes."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,json,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from active_tillage48_host_archives import Layers
from active_tillage47_control_science import checkpoint
from historical_tspack_archive_science import ledger
from initial_profile_age_ledger import read as age_ledger
from boundary_unit50_materialize import BASE,INLINE,EXPECTED
R=Path(__file__).resolve().parents[2];DATA='3de031ee49df49d2d426f008ed97c7d9b3fadd73'
W='C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600'
H=lambda raw:hashlib.sha256(raw).hexdigest()


def audit(proof=None):
 proof=proof or GitArchiveSource(R,DATA);records=[];pairs=[]
 physical=lambda rows:[{k:v for k,v in row.items() if k not in ('column','revision')} for row in rows]
 with ExitStack() as stack:
  stores=[Archive(proof,stem,stack) for stem in [BASE,INLINE]];layers=Layers(stores)
  for store,stem in zip(stores,[BASE,INLINE]):assert store.record['sha256']==EXPECTED[stem]
  def resolve(path):
   value=str(path).replace('\\','/').rstrip('/')
   for prefix,target in [(W+'/evidence/','evidence/'),(W+'/','work/')]:
    if value.startswith(prefix):return layers.view(target+value[len(prefix):])
   raise AssertionError('Unmapped actual Windows50 base path '+value)
  summary=json.loads(layers.get('evidence/TILLAGE50_BASE_WINDOWS_CURRENT_SCIENCE_V1.json'))
  public=json.loads(layers.get('evidence/tillage50-base-public-seams-v1/RESULT.json'));assert public['status']=='TWELVE_CURRENT_BASE_PUBLIC_TRANSACTION_AND_FOREIGN_INPUT_BINDING_SEAMS_PASS_NOT_ADMITTED'
  assert len(summary['observations'])==len(public['contexts'])==12
  lookup={}
  for index,item in enumerate(summary['observations']):
   profile=resolve(item['profile']);raw=(profile/'RESULT.json').read_bytes();q=json.loads(raw);bundle=resolve(q['build_root']);meta_raw=(bundle/'BUILD.json').read_bytes();meta=json.loads(meta_raw)
   assert H(raw)==item['original_RESULT_sha256'] and H(meta_raw)==q['actual_BUILD_sha256']==item['actual_BUILD_sha256']
   assert q['status']=='BOUNDARY_UNIT50_THREE_DAY_PHYSICAL_DECIMAL_BUDGET_EXACT_NATIVE_OWN_COLD_AND_USER_OUTPUT_PASS_NOT_ADMITTED'
   assert q['actual_binary_producer_source']==item['actual_binary_producer']
   fields=[(meta['identity'][key],'app/hybrid_water/'+name) for key,name in [('host','daily_host.py'),('driver','main.f90'),('adapter','donor_adapter.f90')]]+[(digest,name) for name,digest in meta['identity']['kernel_sources']]
   for digest,name in fields:
    body=subprocess.check_output(['git','show',item['actual_binary_producer']+':'+name],cwd=R)
    assert digest in (H(body),H(body.replace(b'\n',b'\r\n')))
   for key in ['donor_flags','kernel_flags']:assert all(flag in meta['identity'][key] for flag in ['-'+item['optimization'],'-ffp-contract=off'])
   inputs=resolve(q['input_root']);assert dict(q['input_inventory'])==meta['inputs']
   for name,digest in meta['inputs'].items():assert H((inputs/name).read_bytes())==digest
   for name,digest in meta['identity']['donor_generated'].items():assert H((bundle/name).read_bytes())==digest
   for role,digest in meta['executable_sha256'].items():assert H((bundle/('day_'+role+'.exe')).read_bytes())==digest
   full=resolve(q['reused_actual_warm_profile']['path'])/'trajectory' if q.get('reused_actual_warm_profile') else profile/'trajectory'
   _,water=ledger((full/'daily.jsonl').read_bytes(),0,3,item['kind']=='cde');assert water==item['independent_budget']
   rows=[json.loads(line) for line in (full/'daily.jsonl').read_bytes().splitlines()];cold=[json.loads(line) for line in (profile/'own-1/daily.jsonl').read_bytes().splitlines()]
   assert physical(cold)==physical(rows[1:]);assert len(cold)==2 and len(rows)==3
   extra={}
   if item['kind']=='age':
    stdout=(full/'original/donor.stdout').read_bytes().decode();initial=next(tuple(map(float,line.split()[1:])) for line in stdout.splitlines() if line.startswith('HYBRID_AGE_CUMULATIVE '));extra['independent_AGE']=age_ledger(rows,initial);assert extra['independent_AGE']==item['independent_AGE']
   actual,_=checkpoint((profile/'own-1/accepted-column-1-day-3.zip').read_bytes());warm,_=checkpoint((full/'accepted-column-1-day-3.zip').read_bytes())
   assert all(actual[name]==warm[name] for name in ['macro.bin','result.end'])
   endpoint=public['contexts'][index];assert (endpoint['optimization'],endpoint['kind'],endpoint['mode'])==(item['optimization'],item['kind'],item['mode'])
   assert endpoint['exact_discard_replay_accept_disk_recovery'] and endpoint['foreign_actual_input_binding_refused_before_model'] and endpoint['model_launch_attempts_before_refusal']==0
   pub=layers.view('evidence/tillage50-base-public-seams-v1/c'+str(index))
   for folder,day in [('external/trial-1',2),('external/trial-2',2),('external',2),('recovered/trial-1',3)]:
    files,manifest=checkpoint((pub/folder/('accepted-column-1-day-'+str(day)+'.zip')).read_bytes());expected,_=checkpoint((full/('accepted-column-1-day-'+str(day)+'.zip')).read_bytes())
    assert all(files[name]==expected[name] for name in ['macro.bin','result.end'])
    assert {k:v for k,v in manifest['binding'].items() if k!='external_daily'}==meta['binding']
    if folder=='external':assert manifest['binding']['external_daily']['coupling_id']=='paired50-input-unit'
    else:assert 'external_daily' not in manifest['binding']
   lookup[(item['optimization'],item['kind'],item['mode'])]=rows
   records.append(dict(optimization=item['optimization'],kind=item['kind'],mode=item['mode'],actual_binary_producer=item['actual_binary_producer'],actual_BUILD_sha256=H(meta_raw),independent_budget=water,complete_native_own_cold_and_four_public_endpoints_exact=True,foreign_input_binding_refused_before_model=True,**extra))
  for opt in ['O0','O2']:
   for kind in ['water','cde','age']:
    assert physical(lookup[(opt,kind,'bbc')])==physical(lookup[(opt,kind,'inline')]);pairs.append(dict(optimization=opt,kind=kind,all_physical_fields_exact=True,days=3))
  for store in stores:
   for name in store.names:store.get(name)
 return dict(status='TWELVE_WINDOWS50_BASE_CONTEXTS_SIX_EXACT_PAIRS_INDEPENDENT_LEDGERS_NATIVE_COLD_AND_PUBLIC_BYTES_PASS',actual_data=proof.revision,contexts=records,pairs=pairs,actual_primary_days=36,exact_cold_windows=12,public_endpoints=48,early_binding_refusals=12,model_executions=0,compiler_executions=0,original_SOURCE_BUILD_or_native_rebound=False)
