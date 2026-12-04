"""Keep exact original failed Linux artifact/API/HTTP bytes and readback repair."""
from pathlib import Path
import hashlib,json,os,subprocess
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');E=Path(__file__).parent;W=E.parent
H=lambda b:hashlib.sha256(b).hexdigest();g=lambda *a,**kw:subprocess.check_output(['git',*a],cwd=R,**kw)
head=g('rev-parse','HEAD').decode().strip();REF='refs/heads/codex/nomacro-process57-data01';OLD='1d4a12805b35638cbdec3fd8cd940dfc6c1c0760';assert g('rev-parse',REF).decode().strip()==OLD
files={p.name:p for p in E.glob('COEFFICIENT57_NEAREST_PORTABLE_*') if p.suffix in ('.json','.log')}
for opt in ('O0','O2'):
 path=E/('COEFFICIENT57_NEAREST_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1.json');q=json.loads(path.read_bytes());files[path.name]=path;whole=hashlib.sha256()
 for item in q['parts']:
  p=E/item['file'];raw=p.read_bytes();assert len(raw)==item['bytes'] and H(raw)==item['sha256'];whole.update(raw);files[p.name]=p
 assert whole.hexdigest()==q['sha256'] and q['actual_workflow_source']=='bc99d0dd1cd59047479eeeb8ffa5f4492ed6b2ca' and q['original_run_id']==47329560147
for name in ['COEFFICIENT57_DATA7_ACTUAL_GIT_READBACK_RECOVERY_V1.json','COEFFICIENT57_NEAREST_V3_PRIOR23_SOURCE_PRESERVATION_V1.json','coefficient57-nearest-original-http-ci-v1.py','coefficient57-nearest-original-artifact-capture-v1.py','coefficient57-retain-nearest-linux-failure-v8.py']:files[name]=E/name
record=dict(status='TWO_ORIGINAL_LINUX_NEAREST57_DAY115_FAILURE_ARTIFACTS_APIS_AND_HTTP_LOGS_RETAINED_NOT_QUALIFIED',actual_importer=head,original_source='bc99d0dd1cd59047479eeeb8ffa5f4492ed6b2ca',original_run_id=47329560147,original_last_accepted_day=114,original_failed_next_day=115,original_failure='Coefficient56 CDE stock inverse exhausted',original_roles_source_BUILD_or_native_bytes_rewritten=False,files={name:dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for name,p in files.items()},canonical_admission=False)
path=E/'COEFFICIENT57_NEAREST_LINUX_FAILURE_RETENTION_V8.json';assert not path.exists();path.write_text(json.dumps(record,indent=2)+'\n',encoding='utf8');files[path.name]=path
P='integration/f-ci/nomacro-complete01/';index=W/'t54final-index-v1/coefficient57-data8.index';assert not index.exists();env=dict(os.environ,GIT_INDEX_FILE=str(index));g('read-tree',head,env=env)
for entry in g('ls-tree','-r','-z',OLD,'--',P).split(b'\0'):
 if not entry:continue
 header,name=entry.split(b'\t',1);name=name.decode()
 if '/COEFFICIENT57_' in name or name.endswith(('/coefficient57-retain-portable-v4.py','/coefficient57-original-portable-artifact-capture-v1.py','/coefficient57-portable-original-http-ci-v1.py','/tillage46-exact-api-capture-v1.py')):
  mode,kind,oid=header.decode().split();assert kind=='blob';g('update-index','--add','--cacheinfo',mode,oid,name,env=env)
for name,path in sorted(files.items()):
 raw=path.read_bytes();oid=g('hash-object','-w','--stdin',input=raw).decode().strip();g('update-index','--add','--cacheinfo','100644',oid,P+name,env=env)
tree=g('write-tree',env=env).decode().strip();commit=g('commit-tree',tree,'-p',OLD,'-p',head,input=b'Retain genuine Linux nearest57 failed artifacts and original HTTP custody\n').decode().strip();g('update-ref',REF,commit,OLD)
for name,path in files.items():assert g('cat-file','blob',commit+':'+P+name)==path.read_bytes()
print(json.dumps(dict(commit=commit,ref=REF,files=len(files),retained_original_bytes=sum(p.stat().st_size for p in files.values()))),flush=True)
