"""Actual75 source boundary; exact opt-in adapter inverse and qualified bytes."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
ROOT=Path(__file__).resolve().parents[2]
BASE='2e7197bde90af1c3e4cb6f728d56925e8b313fb5'
QUALIFIED_SOURCE='a2e747460efb6f1a3846cc0dcad0f927bf7bf242'
CONTRACT='tests/nomacro_science75/CURRENT_SOURCE_CONTRACT_V1.json'
OBSERVER='src/adapter/mod_reference_water_energy_observer66.f90'

def tree(ref):
 return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def blob_entry(body):return '100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()

def validate(now,read):
 c=json.loads(read(CONTRACT));assert c['baseline']==BASE and c['qualified_physical_source']==QUALIFIED_SOURCE
 assert c['allowed_new_external_paths']==['.github/workflows/nomacro-science75.yml','src/process/mod_frozen_water_energy75.f90','src/solver/mod_frozen_liquid_hydraulics75.f90']
 assert set(c['shared_inverse_insertions'])=={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
 d=json.loads(read('tests/nomacro_science75/OBSERVER_ADDITIVE_DERIVATION_V1.json'))
 old=tree(BASE)
 for path,entry in old.items():
  if path==OBSERVER:
   body=read(path);assert now[path]==blob_entry(body) and H(body)==d['new_sha256'];body=body.decode()
   for row in reversed(d['replacements']):
    assert body.count(row['new'])==1;body=body.replace(row['new'],row['old'],1)
   assert body.encode()==git('show',BASE+':'+path)
  elif path in c['shared_inverse_insertions']:
   body=read(path);assert now[path]==blob_entry(body)
   for insertion in c['shared_inverse_insertions'][path]:
    text=insertion.encode();assert body.count(text)==1;body=body.replace(text,b'',1)
   assert body==git('show',BASE+':'+path),('changed prior dispatcher or closed owner',path)
  else:assert now.get(path)==entry,('changed prior source, application, input, evidence or closed owner',path)
 added=sorted(set(now)-set(old))
 for path in added:assert path.startswith(('tests/nomacro_science75/','integration/nomacro-science75/')) or path in c['allowed_new_external_paths'],path
 assert len(c['fixed_source_sha256'])==47
 qualified=blobs(QUALIFIED_SOURCE,c['fixed_source_sha256'])
 for path,sha in c['fixed_source_sha256'].items():assert H(read(path))==sha==H(qualified[path]),('unqualified coherent source/hash update',path)
 s=json.loads(read('integration/nomacro-science75/STATUS.json'))
 for key in ['whole_SWAP_energy_qualified','universal_private_rollback_qualified','runtime_robustness_qualified','production_B1_heat_defect_established','production_default_heat_repair_selected','native_whole_cross_opt_bitwise_qualified','temporal_convergence_qualified','actual_surface_atmosphere_cold_coupling_qualified','actual_original_frozen_material_transport_qualified']:assert s[key] is False,key
 assert s['historical_scientific_equivalence']=='NOT_QUALIFIED' and s['original71_failed_Windows_O2_job_still_failure'] and s['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED'
 assert s['SWTILL1_with_SWBOTB9_excluded'] and s['excluded_pair_actual_selections']==0 and s['root_task_active']
 return dict(exact_additive_observer_source_inverse=True,old_exact_warm_provider_guard_retained=True,
  four_exact_shared_dispatch_inverse_groups=True,all_other_prior_source_application_input_evidence_and_closed_owners_literal=True,
  actual_qualified_47_unit_cold_and_warm_source_bytes_fixed=True,new_paths=added,whole_SWAP_energy_qualified=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False)

def check():
 c=json.loads((ROOT/CONTRACT).read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[r for r in c['retained_commits'] if subprocess.run(['git','cat-file','-e',r+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 subprocess.run(['git','merge-base','--is-ancestor',BASE,actual],cwd=ROOT,check=True)
 paths=sorted(set(c['fixed_source_sha256'])|set(c['shared_inverse_insertions'])|{CONTRACT,'integration/nomacro-science75/STATUS.json','tests/nomacro_science75/OBSERVER_ADDITIVE_DERIVATION_V1.json'})
 current=blobs(actual,paths);now=tree(actual);result=validate(now,lambda p:current[p])
 for path in ['app','reference','src/legacy']:assert git('rev-parse',actual+':'+path)==git('rev-parse',BASE+':'+path)
 sys.path.insert(0,str(ROOT/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(ROOT).as_posix() for p in units]
 before=tree(BASE);assert len(default)==c['default_complete_compile_closure_files']==290
 assert all(now[p]==before[p] for p in default)
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 return dict(actual_head=actual,baseline=BASE,**result,default_application_compile_closure_files=290,default_application_complete_source_closure_literal=True,compiler_executions=0,model_executions=0)
