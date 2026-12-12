"""Current74 source owner: literal admitted production plus exact new dispatch."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
ROOT=Path(__file__).resolve().parents[2]
BASE='8ae31922bb0c7c8ac2b2e1b7fb23a186a3829934'
CONTRACT='tests/nomacro_science74/CURRENT_SOURCE_CONTRACT_V1.json'
def tree(ref):
 return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def blob_entry(body):return '100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
def validate(now,read):
 c=json.loads(read(CONTRACT));assert c['baseline']==BASE and not c['production_source_changed']
 old=tree(BASE)
 assert set(c['shared_inverse_insertions'])=={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
 for path,entry in old.items():
  if path in c['shared_inverse_insertions']:
   body=read(path);assert now[path]==blob_entry(body)
   for text in c['shared_inverse_insertions'][path]:
    value=text.encode();assert body.count(value)==1;body=body.replace(value,b'',1)
   assert body==git('show',BASE+':'+path),('changed prior dispatcher or closed owner',path)
  else:assert now.get(path)==entry,('changed admitted source/input/evidence/closed owner',path)
 added=sorted(set(now)-set(old))
 assert c['allowed_new_external_paths']==['.github/workflows/nomacro-science74.yml']
 for path in added:assert path.startswith(('tests/nomacro_science74/','integration/nomacro-science74/')) or path in c['allowed_new_external_paths'],path
 assert len(c['fixed_source_sha256'])==44
 for path,sha in c['fixed_source_sha256'].items():assert H(read(path))==sha,path
 s=json.loads(read('integration/nomacro-science74/STATUS.json'))
 assert not s['whole_SWAP_energy_qualified'] and s['historical_scientific_equivalence']=='NOT_QUALIFIED'
 assert not s['production_B1_heat_defect_established'] and not s['universal_private_rollback_qualified'] and not s['runtime_robustness_qualified']
 assert not s['native_whole_cross_opt_bitwise_qualified'] and s['original71_failed_Windows_O2_job_still_failure']
 assert s['SWTILL1_with_SWBOTB9_excluded'] and s['excluded_pair_actual_selections']==0 and s['root_task_active']
 return dict(all_admitted_production_application_input_evidence_and_closed_owners_literal=True,
  four_exact_shared_dispatch_inverse_groups=True,actual_qualified_44_unit_source_bytes_fixed=True,
  original_default_B1_heat_source_literal=True,new_paths=added,whole_SWAP_energy_qualified=False,
  old_closed_owners_executed=False,old_owner_HEAD_projected=False)
def check():
 c=json.loads((ROOT/CONTRACT).read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[r for r in c['retained_commits'] if subprocess.run(['git','cat-file','-e',r+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 subprocess.run(['git','merge-base','--is-ancestor',BASE,actual],cwd=ROOT,check=True)
 paths=sorted(set(c['fixed_source_sha256'])|set(c['shared_inverse_insertions'])|{CONTRACT,'integration/nomacro-science74/STATUS.json'})
 current=blobs(actual,paths);now=tree(actual);result=validate(now,lambda p:current[p])
 for path in ['app','reference','src/legacy']:assert git('rev-parse',actual+':'+path)==git('rev-parse',BASE+':'+path)
 sys.path.insert(0,str(ROOT/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(ROOT).as_posix() for p in units]
 before=tree(BASE);assert len(default)==c['default_complete_compile_closure_files']==290
 assert all(now[p]==before[p] for p in default)
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 return dict(actual_head=actual,baseline=BASE,**result,default_application_compile_closure_files=290,
  default_application_complete_source_closure_literal=True,compiler_executions=0,model_executions=0)
