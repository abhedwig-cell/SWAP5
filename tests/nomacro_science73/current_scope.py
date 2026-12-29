"""Actual composed73 source boundary, not a projected closed72 owner."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science73.source_inverse import inverse
ROOT=Path(__file__).resolve().parents[2]
BASE='24211f13f9ef14703ede1e90945b89115b7c2742'
def tree(ref):
 return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def blob_entry(body):
 return '100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
def validate(now,read):
 contract=json.loads((ROOT/'tests/nomacro_science73/CURRENT_SOURCE_CONTRACT_V1.json').read_bytes())
 derivation=json.loads((ROOT/'tests/nomacro_science73/SOURCE_DERIVATION_V1.json').read_bytes())
 assert contract['baseline']==derivation['baseline']==BASE
 old=tree(BASE);previous=blobs(BASE,derivation['files'])
 pattern=re.compile(br'^ type,public::(\w+)\n.*?^ end type\n',re.M|re.S)
 for path,entry in old.items():
  if path in derivation['files']:
   body=read(path);assert now[path]==blob_entry(body)
   assert inverse(path,body,derivation)==previous[path]
   before={m[1]:m[0] for m in pattern.finditer(previous[path])};after={m[1]:m[0] for m in pattern.finditer(body)}
   assert before and all(after.get(k)==v for k,v in before.items()),path
  elif path in contract['shared_inverse_insertions']:
   body=read(path);assert now[path]==blob_entry(body)
   for insertion in contract['shared_inverse_insertions'][path]:
    value=insertion.encode();assert body.count(value)==1;body=body.replace(value,b'',1)
   assert body==git('show',BASE+':'+path),('changed prior dispatch body',path)
  else:assert now.get(path)==entry,('changed old source, application, input, evidence or closed owner',path)
 added=sorted(set(now)-set(old))
 for path in added:
  assert path.startswith(('tests/nomacro_science73/','integration/nomacro-science73/')) or path in contract['allowed_new_external_paths'],path
 for path,sha in contract['fixed_source_sha256'].items():assert H(read(path))==sha,path
 status=json.loads(read('integration/nomacro-science73/STATUS.json'))
 assert not status['whole_SWAP_energy_qualified'] and status['historical_scientific_equivalence']=='NOT_QUALIFIED'
 assert not status['production_B1_heat_defect_established'] and not status['universal_private_rollback_qualified']
 assert status['SWTILL1_with_SWBOTB9_excluded'] and status['excluded_pair_actual_selections']==0
 return dict(two_exact_optional_source_inverses=True,existing_public_types_and_old_native_formats_literal=True,
  four_exact_shared_dispatch_inverse_groups=True,all_other_canonical72_paths_and_closed_owners_literal=True,
  actual_qualified_44_unit_source_bytes_fixed=True,original_default_B1_heat_source_literal=True,new_paths=added,
  whole_SWAP_energy_qualified=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False)
def check():
 contract=json.loads((ROOT/'tests/nomacro_science73/CURRENT_SOURCE_CONTRACT_V1.json').read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[r for r in contract['retained_commits'] if subprocess.run(['git','cat-file','-e',r+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 actual=git('rev-parse','HEAD').decode().strip()
 assert not git('status','--porcelain=v1','--untracked-files=all')
 assert not git('for-each-ref','--format=%(refname)','refs/replace')
 subprocess.run(['git','merge-base','--is-ancestor',BASE,actual],cwd=ROOT,check=True)
 paths=sorted(set(contract['fixed_source_sha256'])|set(contract['shared_inverse_insertions'])|{'integration/nomacro-science73/STATUS.json'})
 current=blobs(actual,paths);now=tree(actual);result=validate(now,lambda p:current[p])
 for path in ['app','reference','src/legacy']:assert git('rev-parse',actual+':'+path)==git('rev-parse',BASE+':'+path)
 sys.path.insert(0,str(ROOT/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(ROOT).as_posix() for p in units]
 before=tree(BASE);assert len(default)==contract['default_complete_compile_closure_files']==290
 assert all(now[p]==before[p] for p in default)
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 return dict(actual_head=actual,baseline=BASE,**result,default_application_compile_closure_files=len(default),
  default_application_complete_source_closure_literal=True,compiler_executions=0,model_executions=0)
