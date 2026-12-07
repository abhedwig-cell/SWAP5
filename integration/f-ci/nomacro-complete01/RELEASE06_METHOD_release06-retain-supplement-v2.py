"""Append exact supplementary observations without replacing RAW_V1 roles."""
from pathlib import Path
import hashlib,io,json,os,subprocess,zipfile
E=Path(__file__).parent;W=E.parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
P='integration/f-ci/nomacro-complete01/';REF='refs/heads/codex/nomacro-release06-data01'
H=lambda body:hashlib.sha256(body).hexdigest()
def git(*args,input=None,env=None):return subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*args],cwd=R,input=input,env=env)
head=git('rev-parse','HEAD').decode().strip();prior=git('rev-parse',REF).decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all')
roots={}
for name in ['release06-generic-grass-O2-v1','release06-generic-grass-O2-v2','release06-output-selector-unit-v1','release06-registered-source-preservation-v1','release06-selector-persisted-v1','release06-public-transaction-check-v1']:
 roots[name]=W/name
for name in ['release06-generic-grass-full-v2','release06-generic-grass-prefix-v2','release06-generic-grass-cold-v2','release06-generic-hupsel-cold-v1','release06-generic-hupsel-control-v1','release06-generic-hupsel-month-cold-v1','release06-generic-hupsel-month-control-v1']:
 roots[name]=E/name
files={}
for name,root in roots.items():
 assert root.is_dir(),root
 for path in root.rglob('*'):
  if path.is_file():files['actual-roles/'+name+'/'+path.relative_to(root).as_posix()]=path.read_bytes()
for pattern in ['RELEASE06_*.json','release06-*.py']:
 for path in E.glob(pattern):files['actual-methods-and-reports/'+path.name]=path.read_bytes()
for path in ['app/hybrid_water/original_output.py','tools/solute/run_original_project.py','tools/solute/qualify_practical_release06.py','tests/nomacro_drainage/original_output_inactive_selector06.py']:
 files['retention-source/'+path]=git('cat-file','blob',head+':'+path)
stem='RELEASE06_GENERIC_GRASS_SWBR_FAILURE_FIX_FULL1827_SEASONAL_NATIVE_AND_HUPSEL_MONTHLY_TRANSACTIONS_RAW_V2'
archive=E/(stem+'.zip')
with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as out:
 for name,body in sorted(files.items()):out.writestr(name,body)
body=archive.read_bytes();parts=[]
for index,at in enumerate(range(0,len(body),48*1024*1024),1):
 chunk=body[at:at+48*1024*1024];name=archive.name if len(body)<=48*1024*1024 else archive.name+'.part'+str(index).zfill(3);parts.append((name,chunk))
manifest=dict(archive=archive.name,bytes=len(body),sha256=H(body),actual_retention_source=head,previous_data_commit=prior,parts=[dict(file=name,bytes=len(chunk),sha256=H(chunk)) for name,chunk in parts],members={name:dict(bytes=len(chunk),sha256=H(chunk)) for name,chunk in files.items()},source_and_failure_roles_rebound=False,general_release_qualified=False,whole_scientific_equivalence='NOT_QUALIFIED')
index=W/'release06-custody-index-v2/retain.index';assert not index.exists();env=dict(os.environ,GIT_INDEX_FILE=str(index));git('read-tree',prior,env=env)
for name,chunk in [(stem+'.json',json.dumps(manifest,indent=2).encode()+b'\n'),*parts]:
 oid=git('hash-object','-w','--stdin',input=chunk).decode().strip();assert git('cat-file','blob',oid)==chunk
 git('update-index','--add','--cacheinfo','100644,'+oid+','+P+name,env=env)
tree=git('write-tree',env=env).decode().strip();data=git('commit-tree',tree,'-p',prior,'-p',head,input=b'Append exact original failure and corrected generic release06 proof; no qualification promotion\n').decode().strip()
back=b''.join(git('cat-file','blob',data+':'+P+name) for name,chunk in parts);assert back==body
with zipfile.ZipFile(io.BytesIO(back)) as recovered:
 assert recovered.testzip() is None
 for name,pin in manifest['members'].items():
  chunk=recovered.read(name);assert len(chunk)==pin['bytes'] and H(chunk)==pin['sha256']
git('update-ref',REF,data,prior)
record=dict(actual_data=data,previous_data=prior,source=head,archive=archive.name,sha256=H(body),bytes=len(body),members=len(files),actual_Git_CRC_every_member_readback=True,original_failure_and_execution_roles_preserved=True,general_release_qualified=False)
(E/'RELEASE06_SUPPLEMENT_GIT_CUSTODY_V2.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
