"""Current80: new opt-in ice context only; literal prior production and reversible dispatch."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
ROOT=Path(__file__).resolve().parents[2]
BASE='767be3eae732e0d17508a2b74fe7c2e064665ecf'
QUALIFIED_SOURCE='28e16a36305a0bcc5ae5a768d8cc3097d411526f'
MODEL_SOURCE='28e16a36305a0bcc5ae5a768d8cc3097d411526f'
CONTRACT='tests/nomacro_science80/CURRENT_SOURCE_CONTRACT_V1.json'
FIXED80=['tests/nomacro_science80/build80.py', 'tests/nomacro_science80/native_build80.py', 'tests/nomacro_science80/read80.py', 'tests/nomacro_science80/ice_surface_driver80.f90', 'tests/nomacro_science80/CONTEXT_DERIVATION_V1.json', 'tests/nomacro_science80/FIXTURE_DERIVATION_V1.json', 'tests/nomacro_science80/READER_DERIVATION_V1.json', 'tests/nomacro_science80/NATIVE_BUILD_DERIVATION_V1.json', 'tests/nomacro_science80/SELECT_LOCAL_V1.json', 'tests/nomacro_science80/SELECT_NATIVE80.json', '.github/workflows/nomacro-science80.yml', 'integration/nomacro-science80/PURE_ICE_SURFACE_ENERGY_CONTRACT_V1.json']
FALSE_FLAGS=['whole_SWAP_energy_qualified', 'universal_private_rollback_qualified', 'runtime_robustness_qualified', 'production_B1_heat_defect_established', 'production_default_heat_repair_selected', 'native_whole_project_cross_opt_bitwise_qualified', 'absolute_continuum_accuracy_certified', 'current_pure_ice_surface_temporal_convergence_qualified', 'actual_surface_atmosphere_cold_coupling_qualified', 'actual_dynamic_surface_mass_cold_coupling_qualified', 'actual_dynamic_liquid_surface_cold_coupling_qualified', 'actual_original_frozen_material_transport_qualified', 'general_release_ready']
TRUE_FLAGS=['bounded_cold_pure_ice_atmosphere_actual_water_energy_qualified', 'bounded_pure_ice_surface_snow_sublimation_cold_coupling_qualified', 'bounded_own_one_Newton_outer_heat_active_gas_rollback_qualified', 'native_qualified', 'all_original_physical_and_primitive_limits_unchanged', 'original79_Ubuntu_O2_clock_assertion_job_still_failure', 'original79_first_read_only_Windows_audit_failures_still_failure', 'original79_first_diagnostic_parser_refusals_preserved']
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def blob_entry(body):return '100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
def fixed_source():
 old=json.loads(git('show',BASE+':tests/nomacro_science79/CURRENT_SOURCE_CONTRACT_V1.json'))['fixed_source_sha256']
 old.update(json.loads(git('show',QUALIFIED_SOURCE+':tests/nomacro_science80/SELECT_NATIVE80.json'))['source_sha256'])
 old.update({p:H(b) for p,b in blobs(QUALIFIED_SOURCE,FIXED80).items()});return old
def validate(now,read):
 c=json.loads(read(CONTRACT));assert c['baseline']==BASE and c['qualified_reader_source']==QUALIFIED_SOURCE and c['original_model_source']==MODEL_SOURCE
 assert c['allowed_new_external_paths']==['.github/workflows/nomacro-science80.yml','src/process/mod_frozen_ice_surface_energy80.f90'] and c['fixed80_paths']==FIXED80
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
 for path in added:assert path.startswith(('tests/nomacro_science80/','integration/nomacro-science80/')) or path in c['allowed_new_external_paths'],path
 assert c['fixed_source_sha256']==fixed_source(),'Qualified source map cannot be coherently rewritten or have paths exchanged'
 for path,sha in c['fixed_source_sha256'].items():assert H(read(path))==sha,('unqualified coherent source/hash update',path)
 s=json.loads(read('integration/nomacro-science80/STATUS.json'))
 for key in FALSE_FLAGS:assert s[key] is False,key
 for key in TRUE_FLAGS:assert s[key] is True,key
 prior=json.loads(git('show',BASE+':integration/nomacro-science79/CANONICAL_ADMISSION_RECEIPT.json'))['actual_code_admission']
 for key in ['short76_ice_temporal_difference_still_unresolved','retained76_long_empirical_endpoint_trend_qualified','original_default_B1_heat_source_unchanged','original71_failed_Windows_O2_job_still_failure','original71_runtime_failure_cause','three_original_sanitizer_compiler_censors_still_censored','two_first73_process_censors_still_censored','original_Ubuntu72_pressure_one_ULP_is_same_actual_native_water_word','later_native74_energy_integral_low_words_explicitly_preserved','original75_first_compile_failure_preserved','original75_first_low_word_control_assertion_failure_preserved','original77_first_radiation_unit_failures_still_failure','original77_first_reader_sum_bound_assertion_still_failure','original78_O0_nonfinite_guard_SIGFPE_still_failure','original78_four_native_setup_ref_failures_still_failure']:
  assert s[key]==prior[key],('changed prior admitted failure/censor/unresolved/runtime role',key)
 assert s['historical_scientific_equivalence']=='NOT_QUALIFIED' and s['SWTILL1_with_SWBOTB9_excluded'] and s['excluded_pair_actual_selections']==0 and s['root_task_active']
 assert s['previous79_short_unresolved_fields']==11 and s['previous79_long_unresolved_fields']==9
 return dict(four_exact_shared_dispatch_inverse_groups=True,all_prior_source_application_input_evidence_and_closed_owners_literal=True,one_new_opt_in_ice_surface_context_only=True,actual_qualified_fixture_reader_and_physical_source_map_immutable=True,new_paths=added,whole_SWAP_energy_qualified=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False)
def check():
 c=json.loads((ROOT/CONTRACT).read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[r for r in c['retained_commits'] if subprocess.run(['git','cat-file','-e',r+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 subprocess.run(['git','merge-base','--is-ancestor',BASE,actual],cwd=ROOT,check=True)
 paths=sorted(set(c['fixed_source_sha256'])|set(c['shared_inverse_insertions'])|{CONTRACT,'integration/nomacro-science80/STATUS.json'})
 current=blobs(actual,paths);now=tree(actual);result=validate(now,lambda p:current[p])
 for path in ['app','reference']:assert git('rev-parse',actual+':'+path)==git('rev-parse',BASE+':'+path)
 assert git('diff','--name-only',BASE,actual,'--','src').decode().splitlines()==['src/process/mod_frozen_ice_surface_energy80.f90']
 sys.path.insert(0,str(ROOT/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(ROOT).as_posix() for p in units]
 before=tree(BASE);assert len(default)==c['default_complete_compile_closure_files']==290 and all(now[p]==before[p] for p in default)
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 return dict(actual_head=actual,baseline=BASE,**result,default_application_compile_closure_files=290,default_application_complete_source_closure_literal=True,compiler_executions=0,model_executions=0)
