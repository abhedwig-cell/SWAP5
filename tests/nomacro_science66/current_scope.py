"""Current composed source; historical owners are never run at a new HEAD."""
import functools,hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='2083ea288626197d2f3f615e3224aa5aa1ec5709'
PINS=['c4658db6ae70c5cb3d1e5cabea44ac0d2e658a1d','13e0cb2776c16727da2bdcf704198437743e4a4a','6b788ea93dcfddddb5be0b0feedd71c52867c67e',
 '64d98496c3c6f9d4ada1ccc5389ea0d845f8f58b','7b84d72a513d4ca130eea490fef97981797b2b75','b4e882af1cbe66e935a8fc036894ba2f17f41b5c',
 '57c0a4a59e44d8bdbc9cbb20426fca744c84ff58','a10f0963eeb2633a7d6b0dd11d6a9f1b5cdf869a',
 'db858f3f8bb97f321d762e415779297551fea7b6','06993742ea09ba76a2dd54a26d5fdb0602b861b6','fd8174298fc92c1516a0ddbfb6c0a9dead6c93ef',
 '33e5397a3a5da7fbc52c446394cda4f9b1a9d6cb','2a7b0b5df4004393e1a11a4fc1749e0ea8ef40ba',BASE,
 '80a7a50b86a4c4321f1d6833d613f4af0d54c21d','85d17a6f19a90efa050e06390385151da47408e7']
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
@functools.lru_cache(maxsize=None)
def blob(ref,path):return git('show',ref+':'+path)
H=lambda b:hashlib.sha256(b).hexdigest()
def validate(current,read):
 contract=json.loads(blob('HEAD','tests/nomacro_science66/CURRENT_SOURCE_CONTRACT_V1.json'));old=tree(BASE)
 inverses=contract['shared_inverse_insertions'];surface='src/process/mod_surface_gas_energy63.f90'
 for path,entry in old.items():
  if path not in inverses and path!=surface:assert current.get(path)==entry,('Changed admitted source/closed owner',path)
  else:
   body=read(path);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
   assert current.get(path)==entry.rsplit(' ',1)[0]+' '+oid,('Tree/source mismatch',path)
   if path==surface:
    assert H(body)==contract['surface_inverse']['new_sha256']
    for edit in reversed(contract['surface_inverse']['edits']):
     after=edit['after'].encode();assert body.count(after)==1;body=body.replace(after,edit['before'].encode())
   else:
    for insertion in inverses[path]:
     insertion=insertion.encode();assert body.count(insertion)==1;body=body.replace(insertion,b'',1)
   assert body==blob(BASE,path),('Changed original shared physical/default body',path)
 added=sorted(set(current)-set(old))
 new_src={'src/process/mod_water_energy_observation66.f90','src/adapter/mod_reference_water_energy_observer66.f90','src/process/mod_joint_water_energy66.f90'}
 for path in added:assert path.startswith(('tests/nomacro_science66/','integration/nomacro-science66/')) or path in new_src|{'.github/workflows/nomacro-science66.yml'},path
 assert new_src.issubset(added)
 for path,row in contract['immutable_current_dependencies'].items():
  body=read(path);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
  assert current.get(path)=='100644 blob '+oid and H(body)==row['sha256'],('Changed qualified actual dependency',path)
  assert body==blob(row['source'],path),('Actual source locator mismatch',path)
 status=json.loads(read('integration/nomacro-science66/STATUS.json'))
 assert status['whole_SWAP_energy_qualified'] is False and status['historical_scientific_equivalence']=='NOT_QUALIFIED'
 assert status['excluded_pair_actual_selections']==0 and status['SWTILL1_with_SWBOTB9_excluded']
 assert status['native_four_qualified'] and status['original_B1_heat_defect_established'] is False
 return dict(preserved_old_entries=len(old),new_paths=added,all_old_source_and_closed_owners_preserved_after_exact_inverses=True,
  actual_qualified_model_and_reader_dependencies_exact=True,shared_dispatch_inverse_exact=True,shared_physical_body_inverse_exact=True,
  old_default_entry_ABI_and_public_type_layouts_unchanged=True)
def check():
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[p for p in PINS if subprocess.run(['git','cat-file','-e',p+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD')
 return dict(status='CURRENT_NATIVE_WARM_GENERIC_ENERGY_AND_ADMITTED_SOURCE_PRESERVED',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),
  **validate(tree('HEAD'),lambda p:blob('HEAD',p)),compiler_executions=0,model_executions=0)
