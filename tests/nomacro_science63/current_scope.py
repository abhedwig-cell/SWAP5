"""Whole actual source preservation with explicit query and dispatch inverses."""
import hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='cb6928a858e0c40d606ea375a5511f6a0a417408'
PINS=['cb6928a858e0c40d606ea375a5511f6a0a417408', '3452452a1a25e963994571c466b55bffa68c32fe', '9bd4cabcdec653202f4c5617d138d1d2949b3bbf', 'f3c3b5aaa7cd96b130608053b621aee92ed516f8', 'd5078bf588620c39118c39666069c7a078c3cf2c', 'd277a63199bd4073a01eabcab8dcc44e41350c0f', '9f688b4a15aba785d7a5ca88fc994b15f4e7f109', '2b6e495228032f92b6a9e1a75fb135b34dcd648c', '06497b8d78f60bbc31b03c134d4a0c77823ac462', '4fd8b66ef47b4e277e2161cdbe2d2c21a8726027', 'ef125d4aae16dbc8f2c21640d106c6783e35717d', '5418229455a3a9797cc4f9d7962d850b55cc864f', 'c891ab6518c3210bf77a588a87412ca7c499b7b5', 'c3907111bab0d7c911a93270e0fe495d2644e51d']

def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return{n.decode():h.decode()for row in git('ls-tree','-r','-z',ref).split(b'\0')if row for h,n in[row.split(b'\t',1)]}
def blob(ref,name):return git('show',ref+':'+name)
def validate(current,read):
 contract=json.loads(blob('HEAD','tests/nomacro_science63/CURRENT_SOURCE_CONTRACT_V1.json'));seams=json.loads(blob('HEAD',contract['query_inverse_record']));old=tree(BASE);hooks=contract['shared_inverse_insertions'];assert seams['baseline']==BASE
 inverses={**hooks,**{name:row['insertions']for name,row in seams['queries'].items()}}
 for name,row in old.items():
  if name in inverses:
   body=read(name);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();assert current.get(name)==row.rsplit(' ',1)[0]+' '+oid,('Entry and actual source bytes disagree',name)
   for insertion in inverses[name]:
    raw=insertion.encode();assert body.count(raw)==1,('Missing/duplicated declared addition',name);body=body.replace(raw,b'',1)
   assert body==blob(BASE,name),('Changed admitted complete body/types',name)
  else:assert current.get(name)==row,('Changed admitted source or closed owner',name)
 added=sorted(set(current)-set(old))
 for name in added:assert name.startswith(('tests/nomacro_science63/','integration/nomacro-science63/'))or name in('src/process/mod_surface_gas_energy63.f90','.github/workflows/nomacro-science63.yml'),name
 assert {'src/process/mod_surface_gas_energy63.f90'}.issubset(added)
 return dict(preserved_old_entries=len(old),new_paths=added,all_old_physics_and_closed_owners_literal_after_declared_readonly_queries=True,query_complete_body_and_type_inverses_exact=True,shared_dispatch_inverse_exact=True)
def check():
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[p for p in PINS if subprocess.run(['git','cat-file','-e',p+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 assert not git('status','--porcelain=v1','--untracked-files=all')and not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD')
 return dict(status='CURRENT_COUPLED_THERMAL_AND_ALL_ADMITTED_SOURCE_PRESERVED',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),**validate(tree('HEAD'),lambda name:blob('HEAD',name)),compiler_executions=0,model_executions=0)
