"""Whole actual source preservation with explicit query and dispatch inverses."""
import hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='45b71f7f7ffe7f12920e04806c07364903d6f6bd'
PINS=['45b71f7f7ffe7f12920e04806c07364903d6f6bd', '6bac1f89833f9455eefc34f9f7996681cc73e78a', 'd76cc612c0ad3c816c10dde1c83ca994c5119a42', '69dd934545a5a702419ccd04e66dfbfce385172a', '55bb1a61f608e5d52fccb957b231bfd5b13ee937', '5ba31517d81cbaca87d0f3a562832c45fa5619d4', '203cbf5bf2904c45e9997d81d8067624c600aeda', 'ba80f697e49bd7580cb79d5842229a59edbd895f', 'f0f12d7eb4abd82b5513d3187f11a45aa16a562f', '48d3394cd27c21ef7ee18c8202fdba0483a5934a', '3c3ed3645ea0a343ff6ac1c5bef7c61718f647d3', 'b47b40df06ebe6fbaf5a038fc16c7c24904747c2', 'f91b6b7e62c1cfa5dc2ca6d1b96d9f19819ca934', 'bc397274c2b59e6fc8f1422a93bc8916a6ed510e', '7adc30be0d83d30844d035bf2ff2f65221338951']

def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return{n.decode():h.decode()for row in git('ls-tree','-r','-z',ref).split(b'\0')if row for h,n in[row.split(b'\t',1)]}
def blob(ref,name):return git('show',ref+':'+name)
def validate(current,read):
 contract=json.loads(blob('HEAD','tests/nomacro_science62/CURRENT_SOURCE_CONTRACT_V1.json'));seams=json.loads(blob('HEAD',contract['query_inverse_record']));old=tree(BASE);hooks=contract['shared_inverse_insertions'];assert seams['baseline']==BASE
 inverses={**hooks,**{name:row['insertions']for name,row in seams['queries'].items()}}
 for name,row in old.items():
  if name in inverses:
   body=read(name);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();assert current.get(name)==row.rsplit(' ',1)[0]+' '+oid,('Entry and actual source bytes disagree',name)
   for insertion in inverses[name]:
    raw=insertion.encode();assert body.count(raw)==1,('Missing/duplicated declared addition',name);body=body.replace(raw,b'',1)
   assert body==blob(BASE,name),('Changed admitted complete body/types',name)
  else:assert current.get(name)==row,('Changed admitted source or closed owner',name)
 added=sorted(set(current)-set(old))
 for name in added:assert name.startswith(('tests/nomacro_science62/','integration/nomacro-science62/'))or name in('src/process/mod_profile_gas_soil_energy62.f90','.github/workflows/nomacro-science62.yml','.github/workflows/nomacro-science62-read.yml'),name
 assert {'src/process/mod_profile_gas_soil_energy62.f90'}.issubset(added)
 return dict(preserved_old_entries=len(old),new_paths=added,all_old_physics_and_closed_owners_literal_after_declared_readonly_queries=True,query_complete_body_and_type_inverses_exact=True,shared_dispatch_inverse_exact=True)
def check():
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[p for p in PINS if subprocess.run(['git','cat-file','-e',p+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 assert not git('status','--porcelain=v1','--untracked-files=all')and not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD')
 return dict(status='CURRENT_COUPLED_THERMAL_AND_ALL_ADMITTED_SOURCE_PRESERVED',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),**validate(tree('HEAD'),lambda name:blob('HEAD',name)),compiler_executions=0,model_executions=0)
