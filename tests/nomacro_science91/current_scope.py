"""Explicit91 source owner: one early checkpoint guard, literal physical dependencies."""
import hashlib,json,os,subprocess,sys
from functools import lru_cache
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
R=Path(__file__).resolve().parents[2]
BASE='e5919a774119dd69ed7ac1f78cfecb78cc01d468'
QUALIFIED='aab4933290ccb4c45901fbf1bbf8fb6c4017455b'
GATE='app/hybrid_water/original_output_thermal_domain.f90'
CONTRACT='tests/nomacro_science91/CURRENT_SOURCE_CONTRACT_V1.json'
META={'integration/nomacro-science91/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
DISPATCH={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
OWNER={'tests/nomacro_science91/'+n for n in ['current_scope.py','evidence.py','verify.py','unchanged_fross.py','test_current_scope.py','CURRENT_SOURCE_CONTRACT_V1.json']}|{'integration/nomacro-science91/CURRENT_CUSTODY_V1.json'}
OWN91={'code90': {'data': '8dff31215cc2d9fd9a9bdbb96096419655ed25ca', 'ref': 'refs/heads/codex/nomacro-science90-code-admission-data', 'path': 'integration/nomacro-science90/AUDIT/SCIENCE90_CODE_ADMISSION_RAW_V1.zip', 'bytes': 1095127, 'sha256': '21d8683ae1ce204f9d903ccfc127943e751bda9902d12f9306e4a921d220cfd0', 'logical_files': 231, 'actual_code_M': '11f8a1ffa361c4eb127cbdfaf36ffa095b3b2e12', 'actual_C': 'cd9631f05817b5737195a33deb6a16662b34f306', 'actual_S': '0a5ca8254869df19afddbc6c487a756fd625a906', 'hard_guard_observed_tool_chunk': '0331c7', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}, 'metadata90': {'data': '2bd42cc7be1da3b6388ceca945305d40dd5dae17', 'ref': 'refs/heads/codex/nomacro-science90-metadata-scope-data', 'path': 'integration/nomacro-science90/AUDIT/SCIENCE90_METADATA_SCOPE_V1.zip', 'bytes': 201559, 'sha256': '2a4f79940b9895f797e9d661182b90348b0b2cc601f88cbd3bc18ebb01b0e65f', 'logical_files': 60, 'actual_metadata_M': 'e5919a774119dd69ed7ac1f78cfecb78cc01d468', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}, 'original91': {'data': '036c8edbc5811d60e6c048d7bf01a1b591497c25', 'ref': 'refs/heads/codex/nomacro-science91-local-original-boundary-data', 'path': 'integration/nomacro-science91/RAW/SCIENCE91_LOCAL_ORIGINAL_THERMAL_COMPONENT_BOUNDARY_DIAGNOSTIC_V1.zip', 'bytes': 229904, 'sha256': '00b23e40e8b1fc7d3a0efa8f0669f8cc7478c679d208a45ceca41cc5c77c1774', 'logical_files': 125, 'actual_O0_producer': '444def05095fdeb7b437c18aed2bd46bcf5d315b', 'actual_O2_producer': 'b6cfd65a048a7d508d12ad99eeb7238b171d2799', 'actual_independent_reader': 'b6cfd65a048a7d508d12ad99eeb7238b171d2799', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}, 'local91': {'data': '6314f863d47e86a7b3611957b2194bfb07e7ffca', 'ref': 'refs/heads/codex/nomacro-science91-local-checkpoint-data', 'path': 'integration/nomacro-science91/RAW/SCIENCE91_LOCAL_THERMAL_CHECKPOINT_DOMAIN_ALIGNMENT_V1.zip', 'bytes': 115689, 'sha256': '512a4fb9f61cec9a629ab3edc705bf4bfa71e543946329adc4b84e9955438c1b', 'logical_files': 178, 'actual_successful_gate_producer': '4afec4164241b2cac073a99e49d18349076e2be1', 'actual_independent_reader': '60ddde963d5f21e892f029490f68475e090c0d1e', 'actual_original_failed_helper_source': '2dacfe7d958026b3f1de784d739dce2807e2b4c1', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}, 'native91': {'data': '23f27c27b1bcac4e762e3921a75fab2b32771175', 'ref': 'refs/heads/codex/nomacro-science91-native-four-data', 'path': 'integration/nomacro-science91/RAW/SCIENCE91_FOUR_ORIGINAL_NATIVE_HTTP_CHECKPOINT_DOMAIN_AND_FRESH_READ_V1.zip', 'bytes': 336176, 'sha256': '09164a0bef9caeca73a8c3b5660bd1f142e896fc6725072d8906bc872a37f67e', 'logical_files': 45, 'actual_model_producer': 'aab4933290ccb4c45901fbf1bbf8fb6c4017455b', 'actual_original_independent_reader': 'aab4933290ccb4c45901fbf1bbf8fb6c4017455b', 'actual_fresh_independent_reader': 'aab4933290ccb4c45901fbf1bbf8fb6c4017455b', 'original_HTTP_members': 264, 'total_supported_N2_image_pair_checks': 21, 'all_actual_Git_and_original_nested_member_bytes_read_back': True, 'whole_SWAP_energy_qualified': False}}
FALSE_FLAGS=['whole_SWAP_energy_qualified','whole_crop_energy_qualified','universal_private_rollback_qualified','runtime_robustness_qualified','production_B1_heat_defect_established','B1_patch_selected','general_release_ready','historical_compatibility_complete','native_whole_project_cross_opt_bitwise_qualified','persistent_canopy_heat_storage_qualified','biological_uptake_feedback_qualified','actual_original_frozen_material_transport_qualified','arbitrary_fabricated_history_authentication_qualified']
TRUE_FLAGS=['bounded_checkpoint_domain_alignment_qualified','native_four_qualified','unchanged_bounded_energy90_proof_reused_by_literal_dependency_closure','all_prior_failure_and_unresolved_roles_preserved','all_original_energy_and_mass_limits_unchanged','SWTILL1_with_SWBOTB9_excluded','practical_RELEASE06_preserved','root_task_active','all_context_units_fresh_current_compiler','no_historical_compiler_product_ABI_reuse','original_local_compiler_module_filename_refusal_preserved']
FACTS=dict(actual_native_run=49031202995,actual_native_model_source=QUALIFIED,actual_native_original_and_fresh_reader_source=QUALIFIED,native_original_HTTP_members=264,native_contexts=4,native_actual_compiles=24,native_actual_links=8,native_neutral_gate_programs=32,native_baseline_successful_gate_calls=16,native_current_N1_early_refusals=8,native_current_N2_successful_gate_calls=8,native_original_thermal_steps=0,native_original_water_crop_steps=0,native_original_project_periods=0,within_profile_exact_supported_N2_pairs=6,cross_profile_exact_supported_N2_pairs=15,total_supported_N2_image_pair_checks=21,local_original_component_failures=2,local_original_discriminating_controls=6,local_original_thermal_component_steps=8,local_successful_gate_compiles=12,local_failed_prelink_compiles=6,minimum_supported_original_numerical_thermal_nodes=2)
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def blob_entry(body):return '100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
@lru_cache(maxsize=1)
def baseline_tree():return tree(BASE)
@lru_cache(maxsize=1)
def expected_custody():return {**json.loads(git('show',BASE+':integration/nomacro-science90/CURRENT_CUSTODY_V1.json')),**OWN91}
@lru_cache(maxsize=1)
def insertions():
 old=json.loads(git('show',BASE+':tests/nomacro_science90/CURRENT_SOURCE_CONTRACT_V1.json'))['shared_inverse_insertions']
 return {p:[s.replace('science90','science91') for s in chunks] for p,chunks in old.items()}
@lru_cache(maxsize=1)
def qualified_paths():return sorted(p for p in git('ls-tree','-r','--name-only',QUALIFIED,'tests/nomacro_science91','integration/nomacro-science91','.github/workflows/nomacro-science91.yml').decode().splitlines() if p not in META)
@lru_cache(maxsize=1)
def fixed_source():
 d=json.loads(git('show',BASE+':tests/nomacro_science90/CURRENT_SOURCE_CONTRACT_V1.json'))['fixed_source_sha256']
 d.update({p:H(v) for p,v in blobs(QUALIFIED,qualified_paths()+[GATE]).items()});return d
@lru_cache(maxsize=1)
def energy90_dependencies():return json.loads(git('show',BASE+':tests/nomacro_science90/SELECT_LOCAL90_V1.json'))['source_sha256']
def validate(now,read):
 c=json.loads(read(CONTRACT));assert c['baseline']==BASE and c['qualified_source']==QUALIFIED
 assert c['qualified91_paths']==qualified_paths() and c['fixed_source_sha256']==fixed_source(),'Unqualified coherent source/hash update'
 assert c['shared_inverse_insertions']==insertions() and c['scientific_custody']==expected_custody() and json.loads(read('integration/nomacro-science91/CURRENT_CUSTODY_V1.json'))==expected_custody()
 assert c['unchanged_energy90_physical_dependency_sha256']==energy90_dependencies() and GATE not in energy90_dependencies()
 old=baseline_tree()
 for p,entry in old.items():
  if p in DISPATCH:
   body=read(p);assert now[p]==blob_entry(body)
   for chunk in insertions()[p]:raw=chunk.encode();assert body.count(raw)==1;body=body.replace(raw,b'',1)
   assert body==git('show',BASE+':'+p),('Changed prior dispatcher',p)
  elif p==GATE:
   body=read(p);before=git('show',BASE+':'+p);assert before.count(b'numnod<1.or.')==1 and body==before.replace(b'numnod<1.or.',b'numnod<2.or.',1) and now[p]==blob_entry(body),'Changed checkpoint beyond existing minimum alignment'
  else:assert now.get(p)==entry,('Changed prior source/input/evidence/closed owner',p)
 added=sorted(set(now)-set(old));assert set(added)==set(qualified_paths())|OWNER|META,('Uncontracted new source path',set(added)^(set(qualified_paths())|OWNER|META))
 for p,sha in c['fixed_source_sha256'].items():assert H(read(p))==sha,('Changed qualified source',p)
 for p,sha in energy90_dependencies().items():assert H(read(p))==sha,('Changed reused energy90 dependency',p)
 s=json.loads(read('integration/nomacro-science91/STATUS.json'));assert set(s)==set(FALSE_FLAGS)|set(TRUE_FLAGS)|set(FACTS)|{'stage','candidate_admitted','canonical_base','historical_scientific_equivalence','excluded_pair_actual_selections','three_judgments','next_action'}
 assert s['stage']=='QUALIFIED_NATIVE_CHECKPOINT_DOMAIN_ALIGNMENT_PENDING_CURRENT_SOURCE_ADMISSION' and s['candidate_admitted'] is False and s['canonical_base']==BASE and s['three_judgments']['scientific_equivalence']=='NOT_QUALIFIED'
 for k in FALSE_FLAGS:assert s[k] is False,k
 for k in TRUE_FLAGS:assert s[k] is True,k
 for k,v in FACTS.items():assert s[k]==v,k
 assert s['historical_scientific_equivalence']=='NOT_QUALIFIED' and s['excluded_pair_actual_selections']==0
 return dict(all_prior_bodies_literal_except_one_checkpoint_guard_and_four_exact_dispatch_groups=True,all_qualified_energy90_physical_dependencies_literal=True,unchanged_energy90_proof_reused_without_executing_closed_owner=True,minimum_original_thermal_checkpoint_nodes=2,all_prior_closed_owners_literal=True,new_paths=added,whole_SWAP_energy_qualified=False)
def check():
 c=json.loads((R/CONTRACT).read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[x for x in c['retained_commits'] if subprocess.run(['git','cat-file','-e',x+'^{commit}'],cwd=R,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=R,check=True)
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
 subprocess.run(['git','merge-base','--is-ancestor',BASE,actor],cwd=R,check=True)
 paths=sorted(set(c['fixed_source_sha256'])|DISPATCH|{GATE,CONTRACT,'integration/nomacro-science91/CURRENT_CUSTODY_V1.json','integration/nomacro-science91/STATUS.json'});current=blobs(actor,paths);now=tree(actor);r=validate(now,lambda p:current[p])
 for p in ['src','reference']:assert git('rev-parse',actor+':'+p)==git('rev-parse',BASE+':'+p)
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(R).as_posix() for p in units];before=baseline_tree();assert len(default)==290 and GATE not in default and all(now[p]==before[p] for p in default)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 return dict(actual_head=actor,baseline=BASE,**r,SRC_reference_trees_literal=True,default_application_compile_closure_files=290,all290_default_compile_inputs_literal=True,compiler_executions=0,model_executions=0)
