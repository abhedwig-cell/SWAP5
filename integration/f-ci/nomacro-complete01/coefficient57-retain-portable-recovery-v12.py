"""Import exact successful portable recovery, retaining mixed true producers."""
from pathlib import Path
import hashlib,json,os,subprocess
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');E=Path(__file__).parent;W=E.parent
H=lambda b:hashlib.sha256(b).hexdigest();g=lambda *a,**kw:subprocess.check_output(['git',*a],cwd=R,**kw)
head=g('rev-parse','HEAD').decode().strip();REF='refs/heads/codex/nomacro-process57-data01';OLD='038850a03e0a806b3cf6823b54c932c8e1abd2fb';assert g('rev-parse',REF).decode().strip()==OLD
files={p.name:p for p in E.glob('COEFFICIENT57_NEAREST_RECOVERY_PORTABLE_*') if p.suffix in ('.json','.log')};archives=[]
for opt in ('O0','O2'):
 path=E/('COEFFICIENT57_NEAREST_RECOVERY_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1.json');q=json.loads(path.read_bytes());files[path.name]=path;whole=hashlib.sha256()
 for item in q['parts']:
  p=E/item['file'];raw=p.read_bytes();assert len(raw)==item['bytes'] and H(raw)==item['sha256'];whole.update(raw);files[p.name]=p
 assert whole.hexdigest()==q['sha256'] and q['actual_workflow_source']=='97cdbddb4b02ee0c11f51ac7aca8ea4cd87cd70f' and q['original_run_id']==47335841793;archives.append(dict(manifest=path.name,bytes=q['bytes'],sha256=q['sha256'],artifact_id=q['artifact_id']))
for name in ['coefficient57-nearest-recovery-original-http-v1.py','coefficient57-nearest-recovery-original-artifact-v1.py','coefficient57-retain-portable-recovery-v12.py']:files[name]=E/name
record=dict(status='BOTH_ORIGINAL_UBUNTU_V4_OBSERVER_RECOVERY_ARTIFACT_API_HTTP_BYTES_RETAINED_NOT_CANONICAL_ADMISSION',actual_importer=head,original_workflow_source='97cdbddb4b02ee0c11f51ac7aca8ea4cd87cd70f',original_run_id=47335841793,retained_implicit_model_producer='d63b6355e4a21b8355dd734d2e775a9a03083d43',new_explicit_model_producer='97cdbddb4b02ee0c11f51ac7aca8ea4cd87cd70f',completed_primary_periods_reexecuted=0,archives=archives,files={name:dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for name,p in files.items()},original_roles_SOURCE_BUILD_or_native_bytes_rewritten=False,canonical_admission=False)
path=E/'COEFFICIENT57_EXTENDED_PORTABLE_RETENTION_V12.json';assert not path.exists();path.write_text(json.dumps(record,indent=2)+'\n',encoding='utf8');files[path.name]=path
P='integration/f-ci/nomacro-complete01/';index=W/'t54final-index-v1/coefficient57-data12.index';assert not index.exists();env=dict(os.environ,GIT_INDEX_FILE=str(index));g('read-tree',head,env=env)
for entry in g('ls-tree','-r','-z',OLD,'--',P).split(b'\0'):
 if not entry:continue
 header,name=entry.split(b'\t',1);name=name.decode()
 if '/COEFFICIENT57_' in name or name.endswith(('/coefficient57-retain-portable-v4.py','/coefficient57-original-portable-artifact-capture-v1.py','/coefficient57-portable-original-http-ci-v1.py','/tillage46-exact-api-capture-v1.py')):
  mode,kind,oid=header.decode().split();assert kind=='blob';g('update-index','--add','--cacheinfo',mode,oid,name,env=env)
for name,path in sorted(files.items()):
 raw=path.read_bytes();oid=g('hash-object','-w','--stdin',input=raw).decode().strip();g('update-index','--add','--cacheinfo','100644',oid,P+name,env=env)
tree=g('write-tree',env=env).decode().strip();commit=g('commit-tree',tree,'-p',OLD,'-p',head,input=b'Retain exact successful portable v4 recovery with original model identities\n').decode().strip();g('update-ref',REF,commit,OLD)
for name,path in files.items():assert g('cat-file','blob',commit+':'+P+name)==path.read_bytes()
print(json.dumps(dict(commit=commit,ref=REF,files=len(files),archives=archives)),flush=True)
