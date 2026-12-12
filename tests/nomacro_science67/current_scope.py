"""Actual composed source; preserve closed owners and all nonselected equations."""
import functools,hashlib,json,os,subprocess
from pathlib import Path
from tests.nomacro_science67.source_inverse import inverse,BASE,PATH
ROOT=Path(__file__).resolve().parents[2]
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
@functools.lru_cache(maxsize=None)
def blob(ref,path):return git('show',ref+':'+path)
H=lambda b:hashlib.sha256(b).hexdigest()
def validate(current,read):
 contract=json.loads(blob('HEAD','tests/nomacro_science67/CURRENT_SOURCE_CONTRACT_V1.json'));old=tree(BASE);hooks=contract['shared_inverse_insertions']
 for path,entry in old.items():
  if path not in hooks and path!=PATH:assert current.get(path)==entry,('Changed admitted source or closed owner',path)
  else:
   body=read(path);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();assert current.get(path)==entry.rsplit(' ',1)[0]+' '+oid
   if path==PATH:body=inverse(body)
   else:
    for insertion in hooks[path]:
     insertion=insertion.encode();assert body.count(insertion)==1;body=body.replace(insertion,b'',1)
   assert body==blob(BASE,path),('Changed nonselected shared equation or original dispatch',path)
 added=sorted(set(current)-set(old))
 for path in added:assert path.startswith(('tests/nomacro_science67/','integration/nomacro-science67/')) or path=='.github/workflows/nomacro-science67.yml',path
 for path,row in contract['immutable_current_dependencies'].items():
  body=read(path);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();assert current.get(path)=='100644 blob '+oid and H(body)==row['sha256']
  assert body==blob(row['source'],path),('Changed actually qualified model or reader',path)
 s=json.loads(read('integration/nomacro-science67/STATUS.json'));assert s['native_four_qualified'] and s['local_bounded_qualified'] and not s['whole_SWAP_energy_qualified']
 assert s['historical_scientific_equivalence']=='NOT_QUALIFIED' and not s['universal_private_rollback_qualified'] and not s['original_B1_heat_defect_established']
 assert s['SWTILL1_with_SWBOTB9_excluded'] and s['excluded_pair_actual_selections']==0
 return dict(preserved_old_entries=len(old),new_paths=added,all_old_entries_preserved_after_exact_selected_row_and_dispatch_inverses=True,actual_qualified_model_and_reader_dependencies_exact=True,all_legacy_and_N_greater_than_one_executed_rows_literal=True,default_B1_heat_source_literal=True)
def check():
 contract=json.loads(blob('HEAD','tests/nomacro_science67/CURRENT_SOURCE_CONTRACT_V1.json'))
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[p for p in contract['retained_commits'] if subprocess.run(['git','cat-file','-e',p+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace');git('merge-base','--is-ancestor',BASE,'HEAD')
 return dict(status='CURRENT_ONE_VOLUME_MASS_ENERGY_AND_PRESERVED_ADMITTED_SOURCE',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),**validate(tree('HEAD'),lambda p:blob('HEAD',p)),compiler_executions=0,model_executions=0)
