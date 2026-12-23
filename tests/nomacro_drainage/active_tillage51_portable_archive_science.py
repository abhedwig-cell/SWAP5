"""Original Ubuntu thermal51 source/provider/physics/native/public archive audit."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,io,json,subprocess,zipfile
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from active_tillage51_source_snapshot import SCOPES
from active_tillage51_cohort_archive_science import audit_cohort
R=Path(__file__).resolve().parents[2]
DATA='c5fd3f88993baa5bb1ba61af29d70ce9a8726082'
SOURCE='103c16199ec146d5e74c1947c8eec83770e5de63'
ROOT='/home/runner/work/_temp/tillage51/'
H=lambda raw:hashlib.sha256(raw).hexdigest()
EXPECTED={'O0':'b158350cd9488a6e593e87ab83376f28e989a067346397084b4c0ab4109e947a','O2':'0b1fb8d575875cf9b031d307cf426da03455b4afdec909d96177fa8b96a69ea7'}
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
  for opt in ('O0','O2'):
   store=Archive(proof,'TILLAGE51_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1',stack);assert store.record['sha256']==EXPECTED[opt]
   assert store.get('actual-source.txt').decode().strip()==SOURCE and store.get('actual-tree.txt').decode().strip()==git('rev-parse',SOURCE+'^{tree}').decode().strip()
   captures.append(indexed_source(store));portable=json.loads(store.get('PORTABLE.json'))
   assert portable['status']=='EIGHT_ACTUAL_PORTABLE_THERMAL_TILLAGE51_FULL35DAY_CONTEXTS_PHYSICAL_NATIVE_PUBLIC_AND_EARLY_PASS_NOT_ADMITTED'
   assert portable['actual_producer']==SOURCE and portable['optimization']==opt
   assert len(portable['commands'])==1 and portable['commands'][0]['returncode']==0 and portable['source_only_provider_model_executions']==0
   prepared=store.get('original-provider/PREPARED.json');assert H(prepared)==portable['actual_PREPARED_sha256']
   for name,digest in json.loads(prepared)['provider_files'].items():assert H(store.get('original-provider/'+name))==digest
   workflow='.github/workflows/nomacro-tillage-temperature51.yml'
   assert store.get('actual-workflow-path.txt').decode().strip()==workflow and store.get('actual-workflow.yml')==git('show',SOURCE+':'+workflow)
   def resolve(path):
    value=str(path).replace('\\','/').rstrip('/');assert value.startswith(ROOT),('Unmapped original Ubuntu51 path',value)
    return store.view(value[len(ROOT):])
   records.extend(audit_cohort(store,'thermal-observations',resolve,SOURCE,opt,'Ubuntu'))
   for name in store.names:store.get(name)
 assert len(records)==16 and sum(c['compiled_refusals'] for c in records)==216
 return dict(status='SIXTEEN_ORIGINAL_UBUNTU51_THERMAL_ORIGINAL_LAWS_SOURCE_NATIVE_PUBLIC_GIT_PASS',actual_data=proof.revision,source_captures=captures,contexts=records,actual_primary_days=560,exact_cold_windows=sum(len(c['science']['cold']) for c in records),compiled_refusals=216,genuine_compiled=32,public_endpoints=64,early_refusals=48,compiler_executions=0,model_executions=0,source_BUILD_native_rewritten=False)
