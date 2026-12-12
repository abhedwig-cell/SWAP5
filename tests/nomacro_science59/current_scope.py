"""Whole actual source preservation with explicit query and dispatch inverses."""
import hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='a660fc2757aab91b0aac9637b6d2c1a56c6a650d'
PINS=[BASE,'9b140b92a25360250c1b37ac8f4ddd329158e1e4','df8e4f37e772e5d0930f6296f32f32dd7403ab60','aed586fbd6182cc82e348bd3ea22e7cb886d468b','6dd18e5e4e5e9bfa7a3594ecbe5a94c79e307869','2eda1e80238f352b250ef31044ed468d0f6c25b6','bc089f34f015ac4e8463607a6647a68de8e6a443','6c3a214e4f2e24a126092a89975d2ed8a5861de9','770aab9ca3f985e45113a7813b1f90bccbad2c4d','e3203941bcd52e262c73be9ef9173b5abc29e17b','fcfe49d63061ee31a3a0c46e6dca7b7b12cdb30b','c6b5d54edd1bbf02aea780fffcf69e0c6f504edb']
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return{n.decode():h.decode()for row in git('ls-tree','-r','-z',ref).split(b'\0')if row for h,n in[row.split(b'\t',1)]}
def blob(ref,name):return git('show',ref+':'+name)
def validate(current,read):
 contract=json.loads(blob('HEAD','tests/nomacro_science59/CURRENT_SOURCE_CONTRACT_V1.json'));seams=json.loads(blob('HEAD',contract['query_inverse_record']));old=tree(BASE);hooks=contract['shared_inverse_insertions'];assert seams['baseline']==BASE
 inverses={**hooks,**{name:row['insertions']for name,row in seams['queries'].items()}}
 for name,row in old.items():
  if name in inverses:
   body=read(name);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();assert current.get(name)==row.rsplit(' ',1)[0]+' '+oid,('Entry and actual source bytes disagree',name)
   for insertion in inverses[name]:
    raw=insertion.encode();assert body.count(raw)==1,('Missing/duplicated declared addition',name);body=body.replace(raw,b'',1)
   assert body==blob(BASE,name),('Changed admitted complete body/types',name)
  else:assert current.get(name)==row,('Changed admitted source or closed owner',name)
 added=sorted(set(current)-set(old))
 for name in added:assert name.startswith(('tests/nomacro_science59/','integration/nomacro-science59/'))or name in('src/process/mod_coupled_soil_energy59.f90','.github/workflows/nomacro-science59.yml'),name
 assert 'src/process/mod_coupled_soil_energy59.f90'in added
 return dict(preserved_old_entries=len(old),new_paths=added,all_old_physics_and_closed_owners_literal_after_declared_readonly_queries=True,query_complete_body_and_type_inverses_exact=True,shared_dispatch_inverse_exact=True)
def check():
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[p for p in PINS if subprocess.run(['git','cat-file','-e',p+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 assert not git('status','--porcelain=v1','--untracked-files=all')and not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD')
 return dict(status='CURRENT_COUPLED_THERMAL_AND_ALL_ADMITTED_SOURCE_PRESERVED',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),**validate(tree('HEAD'),lambda name:blob('HEAD',name)),compiler_executions=0,model_executions=0)
