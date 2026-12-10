"""Whole actual source preservation with explicit query and dispatch inverses."""
import hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='4fbb67ab986fefae575e744a61038f453ee41bc2'
PINS=['4fbb67ab986fefae575e744a61038f453ee41bc2', '143cdf7e8289532d865aaff998b3ff63e015a0b4', '2784c13c62fb0251dddef244aad5e7dabf60c262', '44eeb87b9c3080344f82eece74d479e4a71d09a4', '83c7a566f52b6bef1901450e5592ee78e1f52e24', 'b0dd2b62336784e70c2cd73c6b79b45d635977d0', '1d159db925ebca5d2ea4cdc73f29fd70458d5531', '4015c806941abf8cae1917e3f63c233dc37b9671', '63381a25e6c081b5c94947aecb407d7ecdabca2f', '03884b893237fee2f48d9959f948cb37386d00cf', '239c0794df5416cddab0acaf079f47140507a768', '3b5f1b038535f383fc1723ae7e238eb3d0cd7d5e', '7b3f81f6df9fa993ed32e11deab7ead99251e694']

def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return{n.decode():h.decode()for row in git('ls-tree','-r','-z',ref).split(b'\0')if row for h,n in[row.split(b'\t',1)]}
def blob(ref,name):return git('show',ref+':'+name)
def validate(current,read):
 contract=json.loads(blob('HEAD','tests/nomacro_science61/CURRENT_SOURCE_CONTRACT_V1.json'));seams=json.loads(blob('HEAD',contract['query_inverse_record']));old=tree(BASE);hooks=contract['shared_inverse_insertions'];assert seams['baseline']==BASE
 inverses={**hooks,**{name:row['insertions']for name,row in seams['queries'].items()}}
 for name,row in old.items():
  if name in inverses:
   body=read(name);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();assert current.get(name)==row.rsplit(' ',1)[0]+' '+oid,('Entry and actual source bytes disagree',name)
   for insertion in inverses[name]:
    raw=insertion.encode();assert body.count(raw)==1,('Missing/duplicated declared addition',name);body=body.replace(raw,b'',1)
   assert body==blob(BASE,name),('Changed admitted complete body/types',name)
  else:assert current.get(name)==row,('Changed admitted source or closed owner',name)
 added=sorted(set(current)-set(old))
 for name in added:assert name.startswith(('tests/nomacro_science61/','integration/nomacro-science61/'))or name in('src/process/mod_profile_soil_energy61.f90','src/process/mod_surface_profile_energy61.f90','.github/workflows/nomacro-science61.yml'),name
 assert {'src/process/mod_surface_profile_energy61.f90','src/process/mod_profile_soil_energy61.f90'}.issubset(added)
 return dict(preserved_old_entries=len(old),new_paths=added,all_old_physics_and_closed_owners_literal_after_declared_readonly_queries=True,query_complete_body_and_type_inverses_exact=True,shared_dispatch_inverse_exact=True)
def check():
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[p for p in PINS if subprocess.run(['git','cat-file','-e',p+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 assert not git('status','--porcelain=v1','--untracked-files=all')and not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD')
 return dict(status='CURRENT_COUPLED_THERMAL_AND_ALL_ADMITTED_SOURCE_PRESERVED',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),**validate(tree('HEAD'),lambda name:blob('HEAD',name)),compiler_executions=0,model_executions=0)
