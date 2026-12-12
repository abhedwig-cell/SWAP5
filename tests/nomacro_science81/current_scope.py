"""Current81: six qualified shared units, literal old owners and reversible dispatch."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
ROOT=Path(__file__).resolve().parents[2]
BASE='3286261986168fdaa86bb1aa21cee56e1b4e5d7d'
QUALIFIED_SOURCE='e0e3c267b1ffaf2f52275520041f1b7b9fa5114d'
CONTRACT='tests/nomacro_science81/CURRENT_SOURCE_CONTRACT_V1.json'
SHARED=['src/solver/mod_b110_dynamic_top_boundary_provider.f90','src/adapter/mod_b110_dynamic_top_boundary_solver_adapter.f90','src/adapter/mod_reference_richards_legacy_binding.f90','src/adapter/mod_reference_water_energy_observer66.f90','src/process/mod_surface_port_energy71.f90','src/process/mod_surface_gas_energy63.f90']
DISPATCH={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
FALSE_FLAGS=['whole_SWAP_energy_qualified','universal_private_rollback_qualified','runtime_robustness_qualified','production_B1_heat_defect_established','original_default_B1_heat_source_changed','actual_original_frozen_material_transport_qualified','general_release_ready','native_whole_project_cross_opt_bitwise_qualified']
TRUE_FLAGS=['full_cold_liquid_surface_energy_coupling_qualified','native_four_qualified','same_workspace_refusal_reconstruction_qualified','all_original_energy_and_mass_limits_unchanged','SWTILL1_with_SWBOTB9_excluded','root_task_active','first_warm_ghost_full_models_preserved_as_unqualified','original_coupled_fixture_compiler_failure_preserved','original_internal_retry_optional_field_failure_preserved']

def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def blob_entry(body):return '100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
def fixed_paths():
 paths=git('ls-tree','-r','--name-only',QUALIFIED_SOURCE,'tests/nomacro_science81').decode().splitlines()
 paths+=['.github/workflows/nomacro-science81.yml','integration/nomacro-science81/INTERFACE_CONTRACT_V1.md','integration/nomacro-science81/COLD_LIQUID_SKIN_ENERGY_CONTRACT_V1.md','integration/nomacro-science81/POINT_BOUNDARY_ENERGY_CONTRACT_V1.md','integration/nomacro-science81/GHOST_CONDUCTIVITY_CONTRACT_FINDING_V1.json','integration/nomacro-science81/LOCAL_COMPLETE_ENERGY_CUSTODY_V1.json','integration/nomacro-science81/AFFECTED_DEFAULT_PRESERVATION_V1.json']
 return sorted(paths)
def fixed_source():
 old=json.loads(git('show',BASE+':tests/nomacro_science80/CURRENT_SOURCE_CONTRACT_V1.json'))['fixed_source_sha256']
 old.update(json.loads(git('show',QUALIFIED_SOURCE+':tests/nomacro_science81/SELECT_NATIVE81.json'))['source_sha256'])
 old.update({p:H(v) for p,v in blobs(QUALIFIED_SOURCE,fixed_paths()).items()});return old
def prior_roles():
 ca=json.loads(git('show',BASE+':integration/nomacro-science80/CANONICAL_ADMISSION_RECEIPT.json'))['actual_code_admission']
 return {k:v for k,v in ca.items() if any(t in k.lower() for t in ['original','unresolved','censor','short76','retained76','later_native74'])}

def validate(now,read):
 c=json.loads(read(CONTRACT));assert c['baseline']==BASE and c['qualified_reader_source']==c['original_model_source']==QUALIFIED_SOURCE
 assert c['qualified_shared_paths']==SHARED and set(c['shared_inverse_insertions'])==DISPATCH
 assert c['fixed81_paths']==fixed_paths() and c['fixed_source_sha256']==fixed_source(),'Qualified source map must not be rewritten or exchange paths'
 old=tree(BASE)
 for path,entry in old.items():
  if path in DISPATCH:
   body=read(path);assert now[path]==blob_entry(body)
   for insertion in c['shared_inverse_insertions'][path]:
    raw=insertion.encode();assert body.count(raw)==1;body=body.replace(raw,b'',1)
   assert body==git('show',BASE+':'+path),('changed prior dispatcher or closed owner',path)
  elif path in SHARED:assert now[path]==blob_entry(read(path)) and H(read(path))==c['fixed_source_sha256'][path]
  else:assert now.get(path)==entry,('changed prior source, application, input, evidence or closed owner',path)
 added=sorted(set(now)-set(old))
 for path in added:assert path.startswith(('tests/nomacro_science81/','integration/nomacro-science81/')) or path=='.github/workflows/nomacro-science81.yml',path
 for path,sha in c['fixed_source_sha256'].items():assert H(read(path))==sha,('unqualified coherent source/hash update',path)
 s=json.loads(read('integration/nomacro-science81/STATUS.json'))
 for key in FALSE_FLAGS:assert s[key] is False,key
 for key in TRUE_FLAGS:assert s[key] is True,key
 assert s['historical_scientific_equivalence']=='NOT_QUALIFIED' and s['excluded_pair_actual_selections']==0
 assert s['prior_failure_and_unresolved_roles']==prior_roles()
 assert s['old_original71_Windows_O2_N4_failure']=='UNRESOLVED_NOT_REPRODUCED' and s['previous79_short_unresolved_fields']==11 and s['previous79_long_unresolved_fields']==9
 assert s['affected_default_native_pairs_exact_local']==68 and s['affected_default_stdout_pairs_exact_local']==18
 assert s['native_original_HTTP_members']==616 and s['native_full_image_pair_comparisons']==s['native_exact_image_pair_comparisons']==96
 assert s['native_corrupt_report_or_custody_controls_refused']==28
 return dict(all_prior_source_application_input_evidence_and_closed_owners_literal_except_six_exact_qualified_shared_units=True,four_exact_shared_dispatch_inverse_groups=True,six_qualified_shared_source_units=SHARED,actual_qualified_fixture_reader_and_physical_source_map_immutable=True,new_paths=added,old_closed_owners_executed=False,old_owner_HEAD_projected=False,whole_SWAP_energy_qualified=False)

def check():
 c=json.loads((ROOT/CONTRACT).read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[r for r in c['retained_commits'] if subprocess.run(['git','cat-file','-e',r+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 subprocess.run(['git','merge-base','--is-ancestor',BASE,actual],cwd=ROOT,check=True)
 paths=sorted(set(c['fixed_source_sha256'])|DISPATCH|{CONTRACT,'integration/nomacro-science81/STATUS.json'})
 current=blobs(actual,paths);now=tree(actual);result=validate(now,lambda p:current[p])
 for path in ['app','reference']:assert git('rev-parse',actual+':'+path)==git('rev-parse',BASE+':'+path)
 assert set(git('diff','--name-only',BASE,actual,'--','src').decode().splitlines())==set(SHARED)
 sys.path.insert(0,str(ROOT/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(ROOT).as_posix() for p in units];before=tree(BASE)
 changed=sorted(p for p in default if now[p]!=before[p]);assert len(default)==290 and changed==sorted(SHARED[:3])
 # Three default-closure units are explicitly qualified and have unchanged old
 # public ABI/default semantics; the other287 compile-source entries are literal.
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 return dict(actual_head=actual,baseline=BASE,**result,default_application_compile_closure_files=290,literal_default_application_compile_closure_files=287,qualified_changed_default_closure_files=changed,default_application_complete_source_closure_literal=False,affected_default_complete_native_preservation_pairs=68,compiler_executions=0,model_executions=0)
