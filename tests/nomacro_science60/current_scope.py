"""Whole actual source preservation with explicit query and dispatch inverses."""
import hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='bd4430d21d9cbb411c68ae9c4c892f8d8c69def4'
PINS=['bd4430d21d9cbb411c68ae9c4c892f8d8c69def4', '9230bc38ccc85bacd71badf24031f1bf7d2d524c', 'b4269b7f051aaf2f6c330f0ca1870d0fc9eff27d', '757f272351d362424c5f535804186d66ebd7f2dc', 'ed73f53dc629898055bf67cddb02294f20deb00b', 'defbdc3c1347bf79e707b9d51c6628dbd4843161', 'f7d3642dd557cd5ab26ec0794a06f5e49b26096f', 'd8751ddf2e2c005c7cf0e6073ee4ece33abfe786', '6384709873e7a88d8b241b1485a8e40b6ee86c62', '2dc072c67508b6012dbe2b9c5dff425786669e33', 'd83e1721f8cd3c3cfbfabd25a49b647370066450', 'c9f5bf4e511df6c7e78e797643d73d88f3345b51']

def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return{n.decode():h.decode()for row in git('ls-tree','-r','-z',ref).split(b'\0')if row for h,n in[row.split(b'\t',1)]}
def blob(ref,name):return git('show',ref+':'+name)
def validate(current,read):
 contract=json.loads(blob('HEAD','tests/nomacro_science60/CURRENT_SOURCE_CONTRACT_V1.json'));seams=json.loads(blob('HEAD',contract['query_inverse_record']));old=tree(BASE);hooks=contract['shared_inverse_insertions'];assert seams['baseline']==BASE
 inverses={**hooks,**{name:row['insertions']for name,row in seams['queries'].items()}}
 for name,row in old.items():
  if name in inverses:
   body=read(name);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();assert current.get(name)==row.rsplit(' ',1)[0]+' '+oid,('Entry and actual source bytes disagree',name)
   for insertion in inverses[name]:
    raw=insertion.encode();assert body.count(raw)==1,('Missing/duplicated declared addition',name);body=body.replace(raw,b'',1)
   assert body==blob(BASE,name),('Changed admitted complete body/types',name)
  else:assert current.get(name)==row,('Changed admitted source or closed owner',name)
 added=sorted(set(current)-set(old))
 for name in added:assert name.startswith(('tests/nomacro_science60/','integration/nomacro-science60/'))or name in('src/process/mod_surface_frozen_energy60.f90','.github/workflows/nomacro-science60.yml'),name
 assert 'src/process/mod_surface_frozen_energy60.f90'in added
 return dict(preserved_old_entries=len(old),new_paths=added,all_old_physics_and_closed_owners_literal_after_declared_readonly_queries=True,query_complete_body_and_type_inverses_exact=True,shared_dispatch_inverse_exact=True)
def check():
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[p for p in PINS if subprocess.run(['git','cat-file','-e',p+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 assert not git('status','--porcelain=v1','--untracked-files=all')and not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD')
 return dict(status='CURRENT_COUPLED_THERMAL_AND_ALL_ADMITTED_SOURCE_PRESERVED',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),**validate(tree('HEAD'),lambda name:blob('HEAD',name)),compiler_executions=0,model_executions=0)
