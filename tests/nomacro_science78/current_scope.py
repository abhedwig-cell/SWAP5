"""Current77: one new opt-in context, literal prior tree, reversible dispatch."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
ROOT=Path(__file__).resolve().parents[2]
BASE='0622cba5415c62d2494cf49708576a31dec368e2'
QUALIFIED_SOURCE='819e052161abdc8c3ec9bf285c869f6297847883'
CONTRACT='tests/nomacro_science78/CURRENT_SOURCE_CONTRACT_V1.json'
FIXED78=['tests/nomacro_science78/build78.py', 'tests/nomacro_science78/native_build78.py', 'tests/nomacro_science78/read78.py', 'tests/nomacro_science78/SELECT_LOCAL_V1.json', 'tests/nomacro_science78/SELECT_NATIVE78.json', 'tests/nomacro_science78/FACTORY_DERIVATION_V1.json', 'tests/nomacro_science78/CONTEXT_DERIVATION_V1.json']

def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def blob_entry(body):return '100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
def fixed_source():
 old=json.loads(git('show',QUALIFIED_SOURCE+':tests/nomacro_science77/CURRENT_SOURCE_CONTRACT_V1.json'))['fixed_source_sha256']
 old.update(json.loads(git('show',QUALIFIED_SOURCE+':tests/nomacro_science78/SELECT_NATIVE78.json'))['source_sha256'])
 old.update({p:H(b) for p,b in blobs(QUALIFIED_SOURCE,FIXED78).items()});assert len(old)==74;return old
def validate(now,read):
 c=json.loads(read(CONTRACT));assert c['baseline']==BASE and c['qualified_physical_source']==QUALIFIED_SOURCE
 assert c['allowed_new_external_paths']==['.github/workflows/nomacro-science78.yml','src/process/mod_frozen_bare_evaporation_energy78.f90'] and c['fixed78_paths']==FIXED78
 assert set(c['shared_inverse_insertions'])=={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
 old=tree(BASE)
 for path,entry in old.items():
  if path in c['shared_inverse_insertions']:
   body=read(path);assert now[path]==blob_entry(body)
   for insertion in c['shared_inverse_insertions'][path]:
    text=insertion.encode();assert body.count(text)==1;body=body.replace(text,b'',1)
   assert body==git('show',BASE+':'+path),('changed prior dispatcher or closed owner',path)
  else:assert now.get(path)==entry,('changed prior source, application, input, evidence or closed owner',path)
 added=sorted(set(now)-set(old))
 for path in added:assert path.startswith(('tests/nomacro_science78/','integration/nomacro-science78/')) or path in c['allowed_new_external_paths'],path
 assert c['fixed_source_sha256']==fixed_source(),'Qualified source map cannot be coherently rewritten or have paths exchanged'
 for path,sha in c['fixed_source_sha256'].items():assert H(read(path))==sha,('unqualified coherent source/hash update',path)
 s=json.loads(read('integration/nomacro-science78/STATUS.json'))
 for key in ['whole_SWAP_energy_qualified','universal_private_rollback_qualified','runtime_robustness_qualified','production_B1_heat_defect_established','production_default_heat_repair_selected','native_whole_project_cross_opt_bitwise_qualified','absolute_continuum_accuracy_certified','current_bare_surface_temporal_convergence_qualified','actual_surface_atmosphere_cold_coupling_qualified','actual_dynamic_surface_mass_cold_coupling_qualified','actual_original_frozen_material_transport_qualified','general_release_ready']:assert s[key] is False,key
 assert s['historical_scientific_equivalence']=='NOT_QUALIFIED'
 for key in ['bounded_cold_bare_atmosphere_actual_water_energy_qualified','bounded_own_one_Newton_outer_heat_active_gas_rollback_qualified','short76_ice_temporal_difference_still_unresolved','retained76_long_empirical_endpoint_trend_qualified','native_qualified','original_first_radiation_unit_failures_still_failure','original_first_reader_sum_bound_assertion_still_failure','all_original_physical_and_primitive_limits_unchanged']:assert s[key]
 assert s['SWTILL1_with_SWBOTB9_excluded'] and s['excluded_pair_actual_selections']==0 and s['root_task_active']
 return dict(four_exact_shared_dispatch_inverse_groups=True,all_prior_source_application_input_evidence_and_closed_owners_literal=True,one_new_opt_in_frozen_bare_context_only=True,actual_qualified_74_unit_fixture_reader_and_physical_source_map_immutable=True,new_paths=added,whole_SWAP_energy_qualified=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False)
def check():
 c=json.loads((ROOT/CONTRACT).read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[r for r in c['retained_commits'] if subprocess.run(['git','cat-file','-e',r+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 subprocess.run(['git','merge-base','--is-ancestor',BASE,actual],cwd=ROOT,check=True)
 paths=sorted(set(c['fixed_source_sha256'])|set(c['shared_inverse_insertions'])|{CONTRACT,'integration/nomacro-science78/STATUS.json'})
 current=blobs(actual,paths);now=tree(actual);result=validate(now,lambda p:current[p])
 for path in ['app','reference']:assert git('rev-parse',actual+':'+path)==git('rev-parse',BASE+':'+path)
 assert git('diff','--name-only',BASE,actual,'--','src').decode().splitlines()==['src/process/mod_frozen_bare_evaporation_energy78.f90']
 sys.path.insert(0,str(ROOT/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(ROOT).as_posix() for p in units]
 before=tree(BASE);assert len(default)==c['default_complete_compile_closure_files']==290 and all(now[p]==before[p] for p in default)
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 return dict(actual_head=actual,baseline=BASE,**result,default_application_compile_closure_files=290,default_application_complete_source_closure_literal=True,compiler_executions=0,model_executions=0)
