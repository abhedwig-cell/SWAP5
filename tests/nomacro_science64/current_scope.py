"""Whole actual source preservation with explicit query and dispatch inverses."""
import hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='347b451b6a4c14ece5ad341e80a1d0c209211180'
PINS=['347b451b6a4c14ece5ad341e80a1d0c209211180', 'e12dc209d76c6c53960ee77e62efdd8b172d1898', '475a1fea711937e88b2243bbfe8dd204dd584bc6', '85d17a6f19a90efa050e06390385151da47408e7', '6798bbb67fff8e41f6cecdb8ea297890f84243ad', '9e5bed32257ae8a09b3ec3dc21e78f1804505fa0', '80a7a50b86a4c4321f1d6833d613f4af0d54c21d', '023ce5177da41398ea543cde3a6395aa8802861d', '8c42637fff5c37a87621e142dc351fbb6b7e2acd', '7414255c18535a16e5733699905921dac997c79e', '2d1f2225dbe274a93592146c3df61fb252404261', 'f3bdda1c922ce5c197bb7526b081f128a6e620cd', '19cfe84e996c79703818a9b5390a1d33a5c89aa5']

def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return{n.decode():h.decode()for row in git('ls-tree','-r','-z',ref).split(b'\0')if row for h,n in[row.split(b'\t',1)]}
def blob(ref,name):return git('show',ref+':'+name)
def validate(current,read):
 contract=json.loads(blob('HEAD','tests/nomacro_science64/CURRENT_SOURCE_CONTRACT_V1.json'));old=tree(BASE);inverses=contract['shared_inverse_insertions']

 for name,row in old.items():
  if name in inverses:
   body=read(name);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();assert current.get(name)==row.rsplit(' ',1)[0]+' '+oid,('Entry and actual source bytes disagree',name)
   for insertion in inverses[name]:
    raw=insertion.encode();assert body.count(raw)==1,('Missing/duplicated declared addition',name);body=body.replace(raw,b'',1)
   assert body==blob(BASE,name),('Changed admitted complete body/types',name)
  else:assert current.get(name)==row,('Changed admitted source or closed owner',name)
 added=sorted(set(current)-set(old))
 for name in added:assert name.startswith(('app/soil_energy64/','tests/nomacro_science64/','integration/nomacro-science64/'))or name=='.github/workflows/nomacro-science64.yml',name
 assert {'app/soil_energy64/input_receipt.py'}.issubset(added)
 for path,pin in contract['immutable_current_native_dependencies'].items():
  b=read(path);oid=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert hashlib.sha256(b).hexdigest()==pin and current[path].rsplit(' ',1)[1]==oid,('Changed actual native input dependency',path)
 return dict(preserved_old_entries=len(old),new_paths=added,all_old_physics_app_and_closed_owners_literal_after_three_dispatch_inverses=True,no_new_old_source_query_or_numeric_body_change=True,shared_dispatch_inverse_exact=True)
def check():
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[p for p in PINS if subprocess.run(['git','cat-file','-e',p+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 assert not git('status','--porcelain=v1','--untracked-files=all')and not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD')
 return dict(status='CURRENT_INPUT_BOUNDARY_AND_ALL_ADMITTED_SOURCE_PRESERVED',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),**validate(tree('HEAD'),lambda name:blob('HEAD',name)),compiler_executions=0,model_executions=0)
