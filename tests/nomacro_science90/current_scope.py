"""Current90 composed source owner: literal production and bounded root workspace witnesses."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
ROOT=Path(__file__).resolve().parents[2]
BASE='1c6ff128b0cf727ae92f213d8ca2632baba3be72'
QUALIFIED='40fe1e74c7a86f313ef1b1e1943545ee4f340793'
CONTRACT='tests/nomacro_science90/CURRENT_SOURCE_CONTRACT_V1.json'
DISPATCH={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
META={'integration/nomacro-science90/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
MODEL='7bf5624633c597e456931504c06c21eea6d2384f'
FALSE_FLAGS=['whole_SWAP_energy_qualified','whole_crop_energy_qualified','universal_private_rollback_qualified','runtime_robustness_qualified','production_B1_heat_defect_established','original_default_B1_heat_source_changed','actual_original_frozen_material_transport_qualified','general_release_ready','historical_compatibility_complete','native_whole_project_cross_opt_bitwise_qualified','arbitrary_fabricated_history_authentication_qualified','persistent_canopy_heat_storage_qualified','biological_uptake_feedback_qualified']
TRUE_FLAGS=['bounded_persistent_joint_soil_skin_stateless_leaf_worker_qualified','native_four_qualified','all_original_energy_and_mass_limits_unchanged','SWTILL1_with_SWBOTB9_excluded','root_task_active','practical_RELEASE06_preserved','all_prior_failure_and_unresolved_roles_preserved','all45_native_objects_fresh_current_compiler','no_native_compiler_product_ABI_reuse','original90_local_hot_cold_diagnostic_reader_refusal_preserved','original90_native_provider_host_match_not_scientific_identity','original90_retainer_locator_refusal_preserved']

OWN90={'local90': {'data': 'f38082cdbe69dc1ccd375da5cd95bdffbc6cddf6', 'ref': 'refs/heads/codex/nomacro-science90-local-persistent-soil-leaf-data', 'path': 'integration/nomacro-science90/RAW/SCIENCE90_LOCAL_PERSISTENT_SOIL_SKIN_COLD_ROOT_WARM_LEAF_COMPLETE_ENERGY_AND_COLD_REFUSAL_RETRY_V1.zip', 'bytes': 3110550, 'sha256': '1d057dae25c479cc0a246f7389dd7b1b324e9f7fecd40f3ded7d494bd0079b11', 'logical_files': 600, 'actual_producer': 'fdd4b916c135ae4be23965beedb599be00c8c1d2', 'actual_original_failed_reader': 'a14132804040889be91bdff69efa66065a8c4320', 'actual_first_passing_independent_reader': 'f38c07573eb791c42e483faefaf8c39e68fe5b31', 'actual_current_control_reader': 'b2877c1cd2b167312126706992901cc0d1866dee', 'whole_SWAP_energy_qualified': False, 'whole_crop_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}, 'native90': {'data': 'ea40cbd8b6826e97420220e9f33b7847946e76b0', 'ref': 'refs/heads/codex/nomacro-science90-native-four-data', 'path': 'integration/nomacro-science90/RAW/SCIENCE90_FOUR_ORIGINAL_NATIVE_HTTP_PERSISTENT_JOINT_ENERGY_AND_FRESH_READ_V1.zip', 'bytes': 10780534, 'sha256': 'f1a396f448bcab4eb77022e23f77cec3a1909a989fd6909bc13492d398b193ab', 'logical_files': 134, 'actual_model_producer': '7bf5624633c597e456931504c06c21eea6d2384f', 'actual_original_independent_reader': '7bf5624633c597e456931504c06c21eea6d2384f', 'actual_fresh_independent_reader': '40fe1e74c7a86f313ef1b1e1943545ee4f340793', 'original_HTTP_members': 1264, 'full_binary_image_pair_comparisons': 624, 'exact_binary_image_pair_comparisons': 624, 'all_actual_Git_and_original_nested_member_bytes_read_back': True, 'whole_SWAP_energy_qualified': False, 'whole_crop_energy_qualified': False}}
def expected_custody():
 p=json.loads(git('show',QUALIFIED+':integration/nomacro-science90/UNCHANGED_PRIOR_CUSTODY_V1.json'))['pins'];p.update(OWN90);return p

def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def blob_entry(body):return '100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
def fixed_paths():return sorted(p for p in git('ls-tree','-r','--name-only',QUALIFIED,'tests/nomacro_science90','integration/nomacro-science90','.github/workflows/nomacro-science90.yml').decode().splitlines() if p not in META)
def fixed_source():
 old=json.loads(git('show',BASE+':tests/nomacro_science89/CURRENT_SOURCE_CONTRACT_V1.json'))['fixed_source_sha256']
 old.update(json.loads(git('show',QUALIFIED+':tests/nomacro_science90/SELECT_LOCAL90_V1.json'))['source_sha256']);old.update({p:H(v) for p,v in blobs(QUALIFIED,fixed_paths()).items()});return old

def validate(now,read):
 c=json.loads(read(CONTRACT));assert c['baseline']==BASE and c['qualified_source']==QUALIFIED
 assert c['fixed90_paths']==fixed_paths() and c['fixed_source_sha256']==fixed_source(),'Unqualified coherent source/hash update'
 assert set(c['shared_inverse_insertions'])==DISPATCH
 assert c['scientific_custody']==expected_custody() and json.loads(read('integration/nomacro-science90/CURRENT_CUSTODY_V1.json'))==expected_custody()
 old=tree(BASE)
 for path,entry in old.items():
  if path in DISPATCH:
   body=read(path);assert now[path]==blob_entry(body)
   for insertion in c['shared_inverse_insertions'][path]:
    raw=insertion.encode();assert body.count(raw)==1;body=body.replace(raw,b'',1)
   assert body==git('show',BASE+':'+path),('changed prior dispatcher or closed owner',path)
  else:assert now.get(path)==entry,('changed prior production input evidence or owner',path)
 added=sorted(set(now)-set(old))
 for path in added:assert path.startswith(('tests/nomacro_science90/','integration/nomacro-science90/')) or path=='.github/workflows/nomacro-science90.yml',path
 for path,sha in c['fixed_source_sha256'].items():assert H(read(path))==sha,('changed qualified source',path)
 s=json.loads(read('integration/nomacro-science90/STATUS.json'))
 for k in FALSE_FLAGS:assert s[k] is False,k
 for k in TRUE_FLAGS:assert s[k] is True,k
 assert s['historical_scientific_equivalence']=='NOT_QUALIFIED' and s['excluded_pair_actual_selections']==0
 assert s['inherited_science89_status']==json.loads(git('show',BASE+':integration/nomacro-science89/STATUS.json'))
 assert s['actual_native_model_source']==MODEL and s['actual_native_fresh_reader']==QUALIFIED and s['actual_native_run']==49022714719
 assert s['native_original_HTTP_members']==1264 and s['native_full_binary_image_pairs']==s['native_exact_binary_image_pairs']==624
 assert s['native_actual_compiles']==180 and s['native_actual_model_processes']==24 and s['native_committed_intervals']==40 and s['native_new_joint_soil_skin_heat_trial_periods']==56
 assert s['native_actual_post_soil_leaf_refusals']==s['native_exact_direct_retry_full_joint_images']==8 and s['native_reader_controls_refused']==108 and s['native_descriptor_identity_role_controls_refused']==12
 assert s['native_stale_refusals']==40 and s['native_forged_refusals']==160 and s['native_exact_own_cold_joint_image_pairs']==32
 assert s['local_full_binary_image_pairs']==s['local_exact_binary_image_pairs']==104 and s['local_reader_controls_refused']==54
 assert s['leaf_range_C']==[0,50] and s['liquid_donor_range_C']==[-20,20]
 assert c['qualified_physical_kernel_changes']==[] and c['qualified_production_source_changes']==[]
 return dict(all_prior_canonical_production_application_reference_input_evidence_and_closed_owners_literal=True,four_exact_dispatch_inverse_groups=True,fixed_source_map_derived_from_actual_qualified_source=True,new_paths=added,all_SRC_app_reference_trees_literal=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,whole_SWAP_energy_qualified=False)

def check():
 c=json.loads((ROOT/CONTRACT).read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[r for r in c['retained_commits'] if subprocess.run(['git','cat-file','-e',r+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 subprocess.run(['git','merge-base','--is-ancestor',BASE,actual],cwd=ROOT,check=True)
 paths=sorted(set(c['fixed_source_sha256'])|DISPATCH|{CONTRACT,'integration/nomacro-science90/STATUS.json','integration/nomacro-science90/CURRENT_CUSTODY_V1.json'});current=blobs(actual,paths);now=tree(actual);result=validate(now,lambda p:current[p])
 for path in ['src','app','reference']:assert git('rev-parse',actual+':'+path)==git('rev-parse',BASE+':'+path)
 sys.path.insert(0,str(ROOT/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(ROOT).as_posix() for p in units];before=tree(BASE)
 assert len(default)==290 and all(now[p]==before[p] for p in default)
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 return dict(actual_head=actual,baseline=BASE,**result,default_application_compile_closure_files=290,literal_default_application_compile_closure_files_relative_to_canonical89=290,compiler_executions=0,model_executions=0)
