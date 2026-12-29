"""Import exact original Linux artifacts and HTTP custody, no model execution."""
from pathlib import Path
import hashlib,json,os,subprocess
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');E=Path(__file__).parent;W=E.parent
H=lambda b:hashlib.sha256(b).hexdigest();g=lambda *a,**kw:subprocess.check_output(['git',*a],cwd=R,**kw)
head=g('rev-parse','HEAD').decode().strip();REF='refs/heads/codex/nomacro-calendar58-data01';OLD='a567dd862bb0ef7e4faeee65e7885c2952d00ed8';assert g('rev-parse',REF).decode().strip()==OLD
assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
files={};archives=[]
for opt in ('O0','O2'):
 manifest=E/('COEFFICIENT58_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1.json');q=json.loads(manifest.read_bytes());whole=hashlib.sha256();count=0
 files[manifest.name]=manifest
 for item in q['parts']:
  path=E/item['file'];raw=path.read_bytes();assert H(raw)==item['sha256'] and len(raw)==item['bytes'];whole.update(raw);count+=len(raw);files[path.name]=path
 assert whole.hexdigest()==q['sha256'] and count==q['bytes'];archives.append(dict(manifest=manifest.name,sha256=q['sha256'],bytes=q['bytes'],artifact_id=q['artifact_id']))
for path in E.glob('COEFFICIENT58_PORTABLE_*'):
 assert path.suffix in ('.json','.log');files[path.name]=path
for name in ('coefficient58-retain-portable-v4.py','coefficient58-original-portable-artifact-capture-v1.py','coefficient58-portable-original-http-ci-v1.py'):
 path=E/name;assert path.is_file();files[name]=path
inventory={name:dict(bytes=path.stat().st_size,sha256=H(path.read_bytes())) for name,path in files.items()}
record=dict(status='EXACT_ORIGINAL_LINUX58_ARTIFACT_PARTS_HTTP_API_AND_LOGS_RETAINED_NOT_ADMISSION',actual_importer=head,original_source='42ccc8ca703f001e588fa4b2574b988f3404bf5e',original_run_id=47361725998,archives=archives,files=inventory,original_immutable_bytes_or_scientific_roles_rewritten=False,compiler_executions=0,model_executions=0)
path=E/'COEFFICIENT58_PORTABLE_RETENTION_V4.json';assert not path.exists();path.write_text(json.dumps(record,indent=2)+'\n',encoding='utf8');files[path.name]=path
P='integration/f-ci/nomacro-complete01/';index=W/'t54final-index-v1/coefficient58-data4.index';assert not index.exists();env=dict(os.environ,GIT_INDEX_FILE=str(index));g('read-tree',OLD,env=env)
for entry in g('ls-tree','-r','-z',OLD,'--',P).split(b'\0'):
 if not entry:continue
 header,name=entry.split(b'\t',1);name=name.decode()
 if '/COEFFICIENT58_' in name:
  mode,kind,oid=header.decode().split();assert kind=='blob';g('update-index','--add','--cacheinfo',mode,oid,name,env=env)
for name,path in sorted(files.items()):
 raw=path.read_bytes();oid=g('hash-object','-w','--stdin',input=raw).decode().strip();g('update-index','--add','--cacheinfo','100644',oid,P+name,env=env)
tree=g('write-tree',env=env).decode().strip();commit=g('commit-tree',tree,'-p',OLD,'-p',head,input=b'Retain genuine original Ubuntu calendar58 artifacts and HTTP source custody\n').decode().strip();g('update-ref',REF,commit,OLD)
for name,path in sorted(files.items()):assert g('cat-file','blob',commit+':'+P+name)==path.read_bytes()
assert g('rev-parse','HEAD').decode().strip()==head
print(json.dumps(dict(commit=commit,ref=REF,files=len(files),original_archives=archives)),flush=True)

subprocess.run(['git','-c','pack.threads=2','-c','pack.window=0','push','origin',REF+':'+REF],cwd=R,check=True,timeout=420)
