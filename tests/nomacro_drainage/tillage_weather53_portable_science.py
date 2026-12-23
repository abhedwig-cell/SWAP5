"""Read exact Ubuntu53 original artifacts and independently verify six contexts."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,io,json,subprocess,zipfile
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from tillage_weather53_source_snapshot import SCOPES
from tillage_weather53_archive_science import audit_context
R=Path(__file__).resolve().parents[2]
DATA='e70da7a85de8cd41998d46f97d4d46b4f0ac7759'
SOURCE='3667fda4903dbeea585e411869780a29058d2b75'
ROOT='/home/runner/work/_temp/tillage53/'
H=lambda raw:hashlib.sha256(raw).hexdigest()
EXPECTED={'O0':'2b9872aaf22e0cfd52470ec67b39886ab8246f3cd8c17a6f6839c10c2e9eb48c','O2':'89410770721732f656abe996d95c75acd25bd887305cb66850446478838a8e7a'}
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)

def indexed_source(store):
 record=json.loads(store.get('source/actual-producer-source-inventory.json'));raw=store.get('source/actual-producer-source.zip')
 assert record['actual_source']==SOURCE and record['actual_tree']==git('rev-parse',SOURCE+'^{tree}').decode().strip()
 assert (record['bytes'],record['sha256'])==(len(raw),H(raw)) and record['network_or_git_archive_executions']==0
 expected={}
 for entry in git('ls-tree','-r','-z',SOURCE,'--',*SCOPES).split(b'\0'):
  if entry:
   header,name=entry.split(b'\t',1);mode,kind,oid=header.decode().split();assert kind=='blob';expected[name.decode()]=(mode,oid)
 assert set(expected)==set(record['files'])
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==len(expected) and set(z.namelist())==set(expected)
  for name,(mode,oid) in expected.items():
   data=z.read(name);item=record['files'][name];assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==oid
   assert (item['mode'],item['indexed_git_blob'],item['bytes'],item['sha256'])==(mode,oid,len(data),H(data))
 return dict(actual_source=SOURCE,indexed_blobs=len(expected),exact_original_Git_blob_IDs_verified=True,network_or_git_archive_executions=0)

def audit(proof=None):
 proof=proof or GitArchiveSource(R,DATA);records=[];captures=[]
 with ExitStack() as stack:
  for opt in ['O0','O2']:
   store=Archive(proof,'TILLAGE53_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1',stack);assert store.record['sha256']==EXPECTED[opt]
   assert store.get('actual-source.txt').decode().strip()==SOURCE and store.get('actual-tree.txt').decode().strip()==git('rev-parse',SOURCE+'^{tree}').decode().strip()
   captures.append(indexed_source(store));portable=json.loads(store.get('PORTABLE.json'))
   assert portable['status']=='THREE_ACTUAL_PORTABLE_HOURLY_TILLAGE53_FULL35DAY_CONTEXTS_PHYSICAL_NATIVE_PUBLIC_AND_EARLY_PASS_NOT_ADMITTED'
   assert portable['actual_producer']==SOURCE and portable['optimization']==opt
   assert len(portable['commands'])==1 and portable['commands'][0]['returncode']==0 and portable['source_only_provider_model_executions']==0
   prepared=store.get('original-provider/PREPARED.json');assert H(prepared)==portable['actual_PREPARED_sha256']
   for name,digest in json.loads(prepared)['provider_files'].items():assert H(store.get('original-provider/'+name))==digest
   workflow='.github/workflows/nomacro-tillage-hourly53.yml'
   assert store.get('actual-workflow-path.txt').decode().strip()==workflow and store.get('actual-workflow.yml')==git('show',SOURCE+':'+workflow)
   def resolve(path):
    value=str(path).replace('\\','/').rstrip('/');assert value.startswith(ROOT),('Unmapped original Ubuntu53 path',value)
    return store.view(value[len(ROOT):])
   batch=json.loads(store.get('thermal-observations/RESULT.json'))
   assert batch['status']=='SELECTED_HOURLY53_TEMPERATURE_COHORT_LAWS_NONZERO_ROOT_NATIVE_PUBLIC_PASS_NOT_ADMITTED' and batch['actual_source']==SOURCE and batch['optimization']==opt and batch['selected_modes']==['constant','analytical','numerical']
   assert len(batch['contexts'])==3
   for c in batch['contexts']:
    root=ROOT+'thermal-observations/'+c['mode'];records.append(audit_context(c,resolve,root+'-public',[root+'-early-public',root+'-early-adopt'],SOURCE,SOURCE,opt,'Ubuntu'))
   for name in store.names:store.get(name)
 assert len(records)==6
 return dict(status='SIX_ORIGINAL_UBUNTU53_PHYSICAL_ROOT_THERMAL_NATIVE_PUBLIC_ARCHIVED_CONTEXTS_INDEPENDENT_PASS',actual_data=proof.revision,contexts=records,actual_source_captures=captures,actual_primary_days=210,exact_cold_windows=sum(v['root']['own_cold_windows'] for v in records),compiled_refusals=sum(v['compiled_refusals'] for v in records),genuine_compiled=sum(v['genuine_compiled'] for v in records),public_endpoints=sum(v['public_endpoints'] for v in records),early_refusals=sum(v['early_refusals'] for v in records),compiler_executions=0,model_executions=0,original_SOURCE_BUILD_or_native_rebound=False)
