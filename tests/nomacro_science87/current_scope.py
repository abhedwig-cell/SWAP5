"""Current87 composed source owner: literal prior production and one isolated read-only conjunction."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
ROOT=Path(__file__).resolve().parents[2]
BASE='713c17771070fbfe753d1f683942e3f79a8207d6';QUALIFIED='69cb8290d14f19854e458eb278897e7e2add7948';MODEL_SOURCE='7c66ccd7c478dd05b52efdec02e3c267051b7370'
CONTRACT='tests/nomacro_science87/CURRENT_SOURCE_CONTRACT_V1.json';ADAPTER='src/adapter/mod_reference_root_surface_energy_observer87.f90'
WORKFLOWS={'.github/workflows/nomacro-science87.yml','.github/workflows/nomacro-science87-readonly.yml'}
DISPATCH={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
FALSE_FLAGS=['whole_SWAP_energy_qualified','universal_private_rollback_qualified','runtime_robustness_qualified','production_B1_heat_defect_established','original_default_B1_heat_source_changed','actual_original_frozen_material_transport_qualified','general_release_ready','historical_compatibility_complete','native_whole_project_cross_opt_bitwise_qualified','original_mistyped_500W_soil_power_condition_qualified']
TRUE_FLAGS=['bounded_persistent_root_dynamic_frozen_surface_complete_energy_qualified','native_four_corrected_host_readonly_qualified','unchanged_past_energy_and_rollback_proofs_reused','all_original_energy_and_mass_limits_unchanged','SWTILL1_with_SWBOTB9_excluded','root_task_active','practical_RELEASE06_preserved','original_pilot_preflight_and_retainer_refusals_preserved','original_native_control_inventory_failures_preserved','selected_full_native_images_bitwise_equal_across_profiles','earlier86_native_residual_differences_not_promoted','only_one_new_isolated_read_only_observer','production_default_heat_kernel_unchanged','actual_soil_heat_interval_units_clarified_and_original_label_error_preserved']

def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def blob_entry(body):return '100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
def fixed_paths():return sorted(git('ls-tree','-r','--name-only',QUALIFIED,'tests/nomacro_science87','integration/nomacro-science87',*sorted(WORKFLOWS)).decode().splitlines())
def fixed_source():
 old=json.loads(git('show',BASE+':tests/nomacro_science86/CURRENT_SOURCE_CONTRACT_V1.json'))['fixed_source_sha256'];models=json.loads(git('show',QUALIFIED+':tests/nomacro_science87/SELECT_NATIVE87.json'))['source_sha256'];assert models==json.loads(git('show',MODEL_SOURCE+':tests/nomacro_science87/SELECT_NATIVE87.json'))['source_sha256']
 old.update(models);old.update({p:H(v) for p,v in blobs(QUALIFIED,fixed_paths()).items()});return old

def validate(now,read):
 c=json.loads(read(CONTRACT));assert c['baseline']==BASE and c['qualified_source']==QUALIFIED and c['actual_original_model_source']==MODEL_SOURCE
 assert c['fixed87_paths']==fixed_paths() and c['fixed_source_sha256']==fixed_source(),'Unqualified coherent source/hash update'
 assert set(c['shared_inverse_insertions'])==DISPATCH
 old=tree(BASE)
 for path,entry in old.items():
  if path in DISPATCH:
   body=read(path);assert now[path]==blob_entry(body)
   for insertion in c['shared_inverse_insertions'][path]:raw=insertion.encode();assert body.count(raw)==1;body=body.replace(raw,b'',1)
   assert body==git('show',BASE+':'+path),('changed prior dispatcher or closed owner',path)
  else:assert now.get(path)==entry,('changed prior production input evidence or owner',path)
 added=sorted(set(now)-set(old))
 for path in added:assert path.startswith(('tests/nomacro_science87/','integration/nomacro-science87/')) or path in WORKFLOWS or path==ADAPTER,path
 assert [p for p in added if p.startswith('src/')]==[ADAPTER]
 for path,sha in c['fixed_source_sha256'].items():assert H(read(path))==sha,('changed qualified source',path)
 s=json.loads(read('integration/nomacro-science87/STATUS.json'))
 for k in FALSE_FLAGS:assert s[k] is False,k
 for k in TRUE_FLAGS:assert s[k] is True,k
 assert s['historical_scientific_equivalence']=='NOT_QUALIFIED' and s['excluded_pair_actual_selections']==0
 assert s['inherited_science86_status']==json.loads(git('show',BASE+':integration/nomacro-science86/STATUS.json'))
 facts=dict(original_native_job_terminal_failures=4,original_native_job_terminal_successes=0,original_native_model_steps_success=4,original_native_independent_energy_read_steps_success=4,corrected_host_readonly_jobs_terminal_success=4,native_original_HTTP_members=604,corrected_readonly_HTTP_members=12,native_full_state_image_pair_comparisons=120,native_exact_full_state_image_pair_comparisons=120,native_corrected_physical_reader_controls_refused=144,native_same_actual_solve_observer_bindings_refused=48,native_original_compiles=8,native_original_links=4,native_original_model_processes=24,native_original_primary_committed_intervals=40,native_exact_own_hot_chained_cold_image_pairs=32,corrected_readonly_compiler_executions=0,corrected_readonly_model_executions=0,additional_solver_or_heat_calls_for_observer_controls=0)
 for k,v in facts.items():assert s[k]==v,k
 assert s['root_prescribed_rates_cm_day']==[.001,.002]
 assert s['actual_soil_heat_J_m2_per_cell_per_interval']==[500,-200,300] and s['original_mistyped_soil_power_condition']=='NOT_SELECTED_NOT_QUALIFIED'
 return dict(all_prior_canonical_production_application_reference_input_evidence_and_closed_owners_literal=True,four_exact_dispatch_inverse_groups=True,fixed_source_map_derived_from_actual_qualified_source=True,only_one_new_isolated_read_only_observer=True,new_paths=added,all_prior_SRC_app_reference_bodies_literal=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,original_native_job_failures_preserved=True,corrected_readonly_host_jobs_separately_qualified=True,whole_SWAP_energy_qualified=False)

def check():
 c=json.loads((ROOT/CONTRACT).read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[r for r in c['retained_commits'] if subprocess.run(['git','cat-file','-e',r+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace');subprocess.run(['git','merge-base','--is-ancestor',BASE,actual],cwd=ROOT,check=True)
 paths=sorted(set(c['fixed_source_sha256'])|DISPATCH|{CONTRACT,'integration/nomacro-science87/STATUS.json'});current=blobs(actual,paths);now=tree(actual);result=validate(now,lambda p:current[p])
 for path in ['app','reference']:assert git('rev-parse',actual+':'+path)==git('rev-parse',BASE+':'+path)
 sys.path.insert(0,str(ROOT/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(ROOT).as_posix() for p in units];before=tree(BASE);assert len(default)==290 and all(now[p]==before[p] for p in default)
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 return dict(actual_head=actual,baseline=BASE,**result,default_application_compile_closure_files=290,literal_default_application_compile_closure_files_relative_to_canonical86=290,compiler_executions=0,model_executions=0)
