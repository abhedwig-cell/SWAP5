"""Current92 composed source owner; every prior body and numerical input explicit."""
import hashlib,json,os,subprocess,sys
from functools import lru_cache
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
R=Path(__file__).resolve().parents[2]
BASE='c013693f5d055cbe460d38e2ef746f29d327c0a4'
QUALIFIED='20ceb67b57c3a37603d55e86490bfce40c3b9fd2'
CONTRACT='tests/nomacro_science92/CURRENT_SOURCE_CONTRACT_V1.json'
META={'integration/nomacro-science92/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
DISPATCH={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
OWNER={'tests/nomacro_science92/'+n for n in ['current_scope.py','evidence.py','verify.py','unchanged_fross.py','test_current_scope.py','CURRENT_SOURCE_CONTRACT_V1.json']}|{'integration/nomacro-science92/CURRENT_CUSTODY_V1.json'}
OWN92={'code91': {'data': '41dda3f1cd951656d2e1158b338a5648e430997a', 'ref': 'refs/heads/codex/nomacro-science91-code-admission-data', 'path': 'integration/nomacro-science91/AUDIT/SCIENCE91_CODE_ADMISSION_RAW_V1.zip', 'bytes': 659264, 'sha256': '4079bad6234df03bc370c57c847b9915a71608fa33cb4b66da660ae5d480c9f1', 'logical_files': 206, 'actual_code_M': '539f48e31e6680b61f6873e222eb7dc78260faed', 'actual_C': '9dcfbd34fbf941f2d2ea0824401072551238ca8a', 'actual_S': 'be02347282efd2378462a791cde0768175ca6242', 'hard_guard_observed_tool_chunk': 'e24aa8', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}, 'metadata91': {'data': '10885bac08a93528c56ff5c9e0f2060ab193d456', 'ref': 'refs/heads/codex/nomacro-science91-metadata-scope-data', 'path': 'integration/nomacro-science91/AUDIT/SCIENCE91_METADATA_SCOPE_V1.zip', 'bytes': 150252, 'sha256': '54ffe9b7daaece6754417d4a24dc020f140ba465b5af0a87ecf6279e57a77273', 'logical_files': 49, 'actual_metadata_M': 'c013693f5d055cbe460d38e2ef746f29d327c0a4', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}, 'operations91': {'data': '9bd3f55233fdb0ed396e0076354cac4a3b5132d6', 'ref': 'refs/heads/codex/storage-retained/nomacro-science91-operations-20261213', 'path': 'storage/nomacro-science91/SCIENCE91_OPERATIONAL_AUDIT_20261213.zip', 'bytes': 1418455, 'sha256': '6c6c4de0326624a2c162841c4aa0e192670ffafd589ba38b5d73af802b3372f5', 'logical_files': 248, 'original_bytes': 37779385, 'all_actual_Git_and_original_member_bytes_read_back': True, 'root_task_active': True, 'whole_SWAP_energy_qualified': False}, 'local92': {'data': '36a45b157ed98de53141c9cafe4fda528b080f3e', 'ref': 'refs/heads/codex/nomacro-science92-local-temporal-data', 'path': 'integration/nomacro-science92/RAW/SCIENCE92_LOCAL_DYADIC_TEMPORAL_JOINT_ENERGY_AND_REFUSALS_V1.zip', 'bytes': 2678366, 'sha256': '276212e9e9af7ab716a3fc3305a242ea72e4616cf28e45cc20a8107abf72cc2b', 'logical_files': 1164, 'actual_O0_producer': '73ff208e49c516188e342520bf0c7c371f783765', 'actual_O2_producer': '0599fc57c892d0d94f60c9a72e005e3d48bd360d', 'actual_current_control_reader': 'fe089201a7e9efe736b15a888583c464a76abe34', 'all_actual_Git_and_original_member_bytes_read_back': True, 'native_four_qualified': False, 'whole_SWAP_energy_qualified': False}, 'r16local92': {'data': '276cee57fd914514dd210d4669a48326de981373', 'ref': 'refs/heads/codex/nomacro-science92-local-r16-data', 'path': 'integration/nomacro-science92/RAW/SCIENCE92_LOCAL_R16_COMPLETE_ENERGY_AND_REFINEMENT_COMPARISON_V1.zip', 'bytes': 2666472, 'sha256': '018b68a838d042212b77e0f491bd2d807ffd12aab962cf8e7bc26e8b912b0f90', 'logical_files': 1236, 'actual_model_producer': '13e816379601ad788b029e6312f8114ab7d48303', 'actual_independent_reader': '13e816379601ad788b029e6312f8114ab7d48303', 'all_actual_Git_and_original_member_bytes_read_back': True, 'native_four_qualified': False, 'whole_SWAP_energy_qualified': False}, 'native92': {'data': '9315eb0ee9362cdf37b9e57f558b2c6f2bc0aede', 'ref': 'refs/heads/codex/nomacro-science92-native-four-data', 'path': 'integration/nomacro-science92/RAW/SCIENCE92_FOUR_ORIGINAL_NATIVE_HTTP_COMPLETE_ENERGY_AND_FRESH_READ_V1.zip', 'bytes': 13042367, 'sha256': '4194cda2d52562c5ec53a66907586ad3623bfbc887f4f13ff54e7e3d6b08842f', 'logical_files': 137, 'actual_model_producer': '20ceb67b57c3a37603d55e86490bfce40c3b9fd2', 'actual_original_reader': '20ceb67b57c3a37603d55e86490bfce40c3b9fd2', 'actual_fresh_reader': '20ceb67b57c3a37603d55e86490bfce40c3b9fd2', 'original_HTTP_regular_members': 5344, 'all_actual_Git_and_original_nested_member_bytes_read_back': True, 'six_context_image_pairs': 16740, 'six_context_exact_image_pairs': 15366, 'six_context_unequal_image_pairs': 1374, 'whole_SWAP_energy_qualified': False}}
FALSE_FLAGS=['whole_SWAP_energy_qualified','whole_crop_energy_qualified','universal_private_rollback_qualified','runtime_robustness_qualified','production_B1_heat_defect_established','B1_patch_selected','general_release_ready','historical_compatibility_complete','native_whole_project_cross_opt_bitwise_qualified','persistent_canopy_heat_storage_qualified','biological_uptake_feedback_qualified','actual_original_frozen_material_transport_qualified','arbitrary_fabricated_history_authentication_qualified','absolute_temporal_or_continuum_accuracy_certified','universal_convergence_order_qualified']
TRUE_FLAGS=['bounded_complete_joint_energy_qualified','native_four_qualified','local_residues_qualified_for_declared_profiles','full_interval_and_fixed_origin_energy_qualified_for_declared_profiles','unchanged90_internal_rollback_proof_reused','all_prior_failure_and_unresolved_roles_preserved','all_original_energy_and_mass_limits_unchanged','original_and_fresh_report_bodies_preserved','original92_postread_comparison_failure_preserved','all_normative_original_and_fresh_report_fields_exact','SWTILL1_with_SWBOTB9_excluded','practical_RELEASE06_preserved','all45_native_objects_fresh_current_compiler','root_task_active']
FACTS=dict(actual_native_run=49041999232,actual_native_model_source=QUALIFIED,actual_native_original_and_fresh_reader_source=QUALIFIED,native_original_HTTP_members=5344,native_contexts=4,native_actual_compiles=180,native_actual_links=4,native_model_processes=40,native_new_joint_intervals=744,native_local_cells=1488,native_original_controls_refused=36,native_fresh_controls_refused=36,local_new_joint_intervals=372,total_new_joint_intervals=1116,total_local_native_model_processes=60,six_context_image_pairs=16740,six_context_exact_image_pairs=15366,six_context_unequal_image_pairs=1374,new_serialized_difference_source_level_cause='NOT_ESTABLISHED',derived_log2_display_difference_count=2,original_local_O0_final_counter_harness_failures=1,original_local_first_reader_theta_exactness_failures=1,original_postread_full_report_equality_assertion_failures=1,minimum_supported_original_numerical_thermal_nodes=2)
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def blob_entry(body):return '100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
@lru_cache(maxsize=1)
def baseline_tree():return tree(BASE)
@lru_cache(maxsize=1)
def baseline_dispatch():return blobs(BASE,sorted(DISPATCH))
@lru_cache(maxsize=1)
def expected_custody():return {**json.loads(git('show',BASE+':integration/nomacro-science91/CURRENT_CUSTODY_V1.json')),**OWN92}
@lru_cache(maxsize=1)
def insertions():
 old=json.loads(git('show',BASE+':tests/nomacro_science91/CURRENT_SOURCE_CONTRACT_V1.json'))['shared_inverse_insertions'];return {p:[s.replace('science91','science92') for s in chunks] for p,chunks in old.items()}
@lru_cache(maxsize=1)
def qualified_paths():return sorted(p for p in git('ls-tree','-r','--name-only',QUALIFIED,'tests/nomacro_science92','integration/nomacro-science92','.github/workflows/nomacro-science92.yml').decode().splitlines() if p not in META)
@lru_cache(maxsize=1)
def fixed_source():
 d=json.loads(git('show',BASE+':tests/nomacro_science91/CURRENT_SOURCE_CONTRACT_V1.json'))['fixed_source_sha256'];d.update({p:H(v) for p,v in blobs(QUALIFIED,qualified_paths()).items()});return d
@lru_cache(maxsize=1)
def energy90_dependencies():return json.loads(git('show',BASE+':tests/nomacro_science90/SELECT_LOCAL90_V1.json'))['source_sha256']
def validate(now,read):
 c=json.loads(read(CONTRACT));assert c['baseline']==BASE and c['qualified_source']==QUALIFIED and c['qualified92_paths']==qualified_paths()
 assert c['fixed_source_sha256']==fixed_source() and c['shared_inverse_insertions']==insertions(),'Unqualified coherent source/hash update'
 assert c['scientific_custody']==expected_custody() and json.loads(read('integration/nomacro-science92/CURRENT_CUSTODY_V1.json'))==expected_custody()
 assert c['unchanged_energy90_physical_dependency_sha256']==energy90_dependencies()
 old=baseline_tree()
 for p,entry in old.items():
  if p in DISPATCH:
   body=read(p);assert now[p]==blob_entry(body)
   for chunk in insertions()[p]:raw=chunk.encode();assert body.count(raw)==1;body=body.replace(raw,b'',1)
   assert body==baseline_dispatch()[p],('Changed prior dispatcher',p)
  else:assert now.get(p)==entry,('Changed prior production/source/input/evidence/closed owner',p)
 added=set(now)-set(old);assert added==set(qualified_paths())|OWNER|META,('Uncontracted new source path',added^(set(qualified_paths())|OWNER|META))
 for p,sha in c['fixed_source_sha256'].items():assert H(read(p))==sha,('Changed qualified source',p)
 for p,sha in energy90_dependencies().items():assert H(read(p))==sha,('Changed reused90 energy/rollback dependency',p)
 s=json.loads(read('integration/nomacro-science92/STATUS.json'));assert set(s)==set(FALSE_FLAGS)|set(TRUE_FLAGS)|set(FACTS)|{'stage','candidate_admitted','canonical_base','historical_scientific_equivalence','excluded_pair_actual_selections','three_judgments','next_action'}
 assert s['stage']=='QUALIFIED_FOUR_NATIVE_COMPLETE_ENERGY_AND_MEASURED_REFINEMENT_PENDING_CURRENT_SOURCE_ADMISSION' and s['candidate_admitted'] is False and s['canonical_base']==BASE
 for k in FALSE_FLAGS:assert s[k] is False,k
 for k in TRUE_FLAGS:assert s[k] is True,k
 for k,v in FACTS.items():assert s[k]==v,k
 assert s['historical_scientific_equivalence']==s['three_judgments']['scientific_equivalence']=='NOT_QUALIFIED' and s['excluded_pair_actual_selections']==0
 return dict(all_prior_source_input_evidence_and_closed_owners_literal_except_four_exact_dispatch_groups=True,all_qualified92_inputs_literal=True,all45_reused90_energy_and_rollback_dependencies_literal=True,new_paths=sorted(added),whole_SWAP_energy_qualified=False)
def check():
 c=json.loads((R/CONTRACT).read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[x for x in c['retained_commits'] if subprocess.run(['git','cat-file','-e',x+'^{commit}'],cwd=R,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=R,check=True)
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace');subprocess.run(['git','merge-base','--is-ancestor',BASE,actor],cwd=R,check=True)
 paths=sorted(set(c['fixed_source_sha256'])|DISPATCH|{CONTRACT,'integration/nomacro-science92/CURRENT_CUSTODY_V1.json','integration/nomacro-science92/STATUS.json'});current=blobs(actor,paths);r=validate(tree(actor),current.__getitem__)
 for p in ['src','app','reference']:assert git('rev-parse',actor+':'+p)==git('rev-parse',BASE+':'+p)
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(R).as_posix() for p in units];before,now=baseline_tree(),tree(actor);assert len(default)==290 and all(now[p]==before[p] for p in default)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 return dict(actual_head=actor,baseline=BASE,**r,SRC_app_reference_trees_literal=True,default_application_compile_closure_files=290,all290_default_compile_inputs_literal=True,compiler_executions=0,model_executions=0)
