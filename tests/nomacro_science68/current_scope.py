"""Registration-only successor: every production, application and reference byte stays literal."""
import functools,hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='499161484cd26e380504c8428c80f2b0ce236a95'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
@functools.lru_cache(maxsize=None)
def blob(ref,path):return git('show',ref+':'+path)
H=lambda b:hashlib.sha256(b).hexdigest()
def validate(current,read):
 contract=json.loads(blob('HEAD','tests/nomacro_science68/CURRENT_SOURCE_CONTRACT_V1.json'));old=tree(BASE);hooks=contract['shared_inverse_insertions']
 for path,entry in old.items():
  if path not in hooks:assert current.get(path)==entry,('Changed existing production, source or closed owner',path)
  else:
   body=read(path);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();assert current.get(path)==entry.rsplit(' ',1)[0]+' '+oid
   for insertion in hooks[path]:
    insertion=insertion.encode();assert body.count(insertion)==1;body=body.replace(insertion,b'',1)
   assert body==blob(BASE,path),('Changed original shared source-dispatch body',path)
 added=sorted(set(current)-set(old))
 for path in added:assert path.startswith(('tests/nomacro_science68/','integration/nomacro-science68/')),path
 for path,row in contract['immutable_current_dependencies'].items():
  body=read(path);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();assert current.get(path)=='100644 blob '+oid and H(body)==row['sha256'] and body==blob(row['source'],path),('Changed qualified actual dependency',path)
 s=json.loads(read('integration/nomacro-science68/STATUS.json'));assert s['local_original_native_oracles_qualified'] and s['reused_native_four67_unchanged'] and not s['physics_changed'] and s['original67_failure_not_promoted']
 assert s['historical_scientific_equivalence']=='NOT_QUALIFIED' and not s['whole_SWAP_energy_qualified'] and not s['universal_private_rollback_qualified'] and s['SWTILL1_with_SWBOTB9_excluded'] and s['excluded_pair_actual_selections']==0
 return dict(preserved_old_entries=len(old),new_paths=added,all_production_application_reference_and_closed_owners_literal=True,six_shared_dispatch_and_sparse_inverses_exact=True,all_qualified_current_dependencies_exact=True)
def check():
 contract=json.loads(blob('HEAD','tests/nomacro_science68/CURRENT_SOURCE_CONTRACT_V1.json'))
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[p for p in contract['retained_commits'] if subprocess.run(['git','cat-file','-e',p+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace');git('merge-base','--is-ancestor',BASE,'HEAD')
 for path in ['src','app','reference']:assert git('rev-parse','HEAD:'+path)==git('rev-parse',BASE+':'+path)
 return dict(status='CURRENT_FSI35_SOURCE_REGISTRATION_SUCCESSOR_ALL_PHYSICS_LITERAL',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),**validate(tree('HEAD'),lambda p:blob('HEAD',p)),compiler_executions=0,model_executions=0)
