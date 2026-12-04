"""Import exact original Linux artifacts and HTTP custody, no model execution."""
from pathlib import Path
import hashlib,json,os,subprocess
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');E=Path(__file__).parent;W=E.parent
H=lambda b:hashlib.sha256(b).hexdigest();g=lambda *a,**kw:subprocess.check_output(['git',*a],cwd=R,**kw)
head=g('rev-parse','HEAD').decode().strip();REF='refs/heads/codex/nomacro-process57-data01';OLD='1cd245f8b74cf285f5805b6957cf59496ae7fd86';assert g('rev-parse',REF).decode().strip()==OLD
assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
files={};archives=[]
for opt in ('O0','O2'):
 manifest=E/('COEFFICIENT57_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1.json');q=json.loads(manifest.read_bytes());whole=hashlib.sha256();count=0
 files[manifest.name]=manifest
 for item in q['parts']:
  path=E/item['file'];raw=path.read_bytes();assert H(raw)==item['sha256'] and len(raw)==item['bytes'];whole.update(raw);count+=len(raw);files[path.name]=path
 assert whole.hexdigest()==q['sha256'] and count==q['bytes'];archives.append(dict(manifest=manifest.name,sha256=q['sha256'],bytes=q['bytes'],artifact_id=q['artifact_id']))
for path in E.glob('COEFFICIENT57_PORTABLE_*'):
 assert path.suffix in ('.json','.log');files[path.name]=path
for name in ('coefficient57-retain-portable-v4.py','coefficient57-original-portable-artifact-capture-v1.py','coefficient57-portable-original-http-ci-v1.py','tillage46-exact-api-capture-v1.py'):
 path=E/name;assert path.is_file();files[name]=path
inventory={name:dict(bytes=path.stat().st_size,sha256=H(path.read_bytes())) for name,path in files.items()}
record=dict(status='EXACT_ORIGINAL_LINUX57_ARTIFACT_PARTS_HTTP_API_AND_LOGS_RETAINED_NOT_ADMISSION',actual_importer=head,original_source='cddd04f4057b7fc8a2826460f0226e6b4aa272dc',original_run_id=47318241811,archives=archives,files=inventory,original_immutable_bytes_or_scientific_roles_rewritten=False,compiler_executions=0,model_executions=0)
path=E/'COEFFICIENT57_PORTABLE_RETENTION_V4.json';assert not path.exists();path.write_text(json.dumps(record,indent=2)+'\n',encoding='utf8');files[path.name]=path
P='integration/f-ci/nomacro-complete01/';index=W/'t54final-index-v1/coefficient57-data4.index';assert not index.exists();env=dict(os.environ,GIT_INDEX_FILE=str(index));g('read-tree',head,env=env)
for entry in g('ls-tree','-r','-z',OLD,'--',P).split(b'\0'):
 if not entry:continue
 header,name=entry.split(b'\t',1);name=name.decode()
 if '/COEFFICIENT57_' in name:
  mode,kind,oid=header.decode().split();assert kind=='blob';g('update-index','--add','--cacheinfo',mode,oid,name,env=env)
for name,path in sorted(files.items()):
 raw=path.read_bytes();oid=g('hash-object','-w','--stdin',input=raw).decode().strip();g('update-index','--add','--cacheinfo','100644',oid,P+name,env=env)
tree=g('write-tree',env=env).decode().strip();commit=g('commit-tree',tree,'-p',OLD,'-p',head,input=b'Retain genuine original Ubuntu process57 artifacts and HTTP source custody\n').decode().strip();g('update-ref',REF,commit,OLD)
for name,path in sorted(files.items()):assert g('show',commit+':'+P+name)==path.read_bytes()
assert g('rev-parse','HEAD').decode().strip()==head
print(json.dumps(dict(commit=commit,ref=REF,files=len(files),original_archives=archives)),flush=True)
