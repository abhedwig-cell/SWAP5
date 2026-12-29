"""Current88 composed source owner: literal production and bounded root workspace witnesses."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
ROOT=Path(__file__).resolve().parents[2]
BASE='3290bedb0d90ef961809f564623807ab9eb84444'
QUALIFIED='9ea8eec95400ccb374709105cf60d38c219a02ca'
CONTRACT='tests/nomacro_science88/CURRENT_SOURCE_CONTRACT_V1.json'
DISPATCH={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
FALSE_FLAGS=['whole_SWAP_energy_qualified','universal_private_rollback_qualified','runtime_robustness_qualified','production_B1_heat_defect_established','original_default_B1_heat_source_changed','actual_original_frozen_material_transport_qualified','general_release_ready','historical_compatibility_complete','native_whole_project_cross_opt_bitwise_qualified','native_diagnostic_bitwise_equal_across_profiles','original_mistyped_500W_soil_power_condition_qualified']
TRUE_FLAGS=['bounded_root_dynamic_point_same_workspace_reconstruction_qualified','native_four_qualified','unchanged_complete_energy87_qualification_reused','all_original_energy_and_mass_limits_unchanged','SWTILL1_with_SWBOTB9_excluded','root_task_active','practical_RELEASE06_preserved','original88_reader_import_and_rational_quad_refusals_preserved','original88_native_residual_differences_preserved','diagnostic_images_not_restart_envelopes']

def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def blob_entry(body):return '100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
def fixed_paths():return sorted(git('ls-tree','-r','--name-only',QUALIFIED,'tests/nomacro_science88','integration/nomacro-science88','.github/workflows/nomacro-science88.yml').decode().splitlines())
def fixed_source():
 old=json.loads(git('show',BASE+':tests/nomacro_science87/CURRENT_SOURCE_CONTRACT_V1.json'))['fixed_source_sha256']
 old.update(json.loads(git('show',QUALIFIED+':tests/nomacro_science88/SELECT_NATIVE88.json'))['source_sha256']);old.update({p:H(v) for p,v in blobs(QUALIFIED,fixed_paths()).items()});return old

def validate(now,read):
 c=json.loads(read(CONTRACT));assert c['baseline']==BASE and c['qualified_source']==QUALIFIED
 assert c['fixed88_paths']==fixed_paths() and c['fixed_source_sha256']==fixed_source(),'Unqualified coherent source/hash update'
 assert set(c['shared_inverse_insertions'])==DISPATCH
 old=tree(BASE)
 for path,entry in old.items():
  if path in DISPATCH:
   body=read(path);assert now[path]==blob_entry(body)
   for insertion in c['shared_inverse_insertions'][path]:
    raw=insertion.encode();assert body.count(raw)==1;body=body.replace(raw,b'',1)
   assert body==git('show',BASE+':'+path),('changed prior dispatcher or closed owner',path)
  else:assert now.get(path)==entry,('changed prior production input evidence or owner',path)
 added=sorted(set(now)-set(old))
 for path in added:assert path.startswith(('tests/nomacro_science88/','integration/nomacro-science88/')) or path=='.github/workflows/nomacro-science88.yml',path
 for path,sha in c['fixed_source_sha256'].items():assert H(read(path))==sha,('changed qualified source',path)
 s=json.loads(read('integration/nomacro-science88/STATUS.json'))
 for k in FALSE_FLAGS:assert s[k] is False,k
 for k in TRUE_FLAGS:assert s[k] is True,k
 assert s['historical_scientific_equivalence']=='NOT_QUALIFIED' and s['excluded_pair_actual_selections']==0
 assert s['inherited_science87_status']==json.loads(git('show',BASE+':integration/nomacro-science87/STATUS.json'))
 assert s['native_original_HTTP_members']==440 and s['native_full_diagnostic_image_pair_comparisons']==36 and s['native_exact_diagnostic_image_pair_comparisons']==24 and s['native_unequal_diagnostic_image_pair_comparisons']==12
 assert s['native_physical_reader_controls_refused']==188 and s['native_actual_backend_calls']==16
 assert s['native_changed_root_one_Newton_refusals']==4 and s['native_exact_baseline_retry_pristine_witness_pairs']==12 and s['native_exact_base_request_and_provider_pairs']==4
 assert s['native_residual_difference_word_offsets']==[19,20,21,22,82,83,84,85] and s['native_refused_B_residual_difference_word_offsets']==[25] and s['native_residual_difference_source_cause']=='NOT_ESTABLISHED'
 assert s['root_rates_A_cm_day']==[.001,.002] and s['failed_root_rates_B_cm_day']==[.003,.004]
 return dict(all_prior_canonical_production_application_reference_input_evidence_and_closed_owners_literal=True,four_exact_dispatch_inverse_groups=True,fixed_source_map_derived_from_actual_qualified_source=True,new_paths=added,all_SRC_app_reference_trees_literal=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,whole_SWAP_energy_qualified=False)

def check():
 c=json.loads((ROOT/CONTRACT).read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[r for r in c['retained_commits'] if subprocess.run(['git','cat-file','-e',r+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 subprocess.run(['git','merge-base','--is-ancestor',BASE,actual],cwd=ROOT,check=True)
 paths=sorted(set(c['fixed_source_sha256'])|DISPATCH|{CONTRACT,'integration/nomacro-science88/STATUS.json'});current=blobs(actual,paths);now=tree(actual);result=validate(now,lambda p:current[p])
 for path in ['src','app','reference']:assert git('rev-parse',actual+':'+path)==git('rev-parse',BASE+':'+path)
 sys.path.insert(0,str(ROOT/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(ROOT).as_posix() for p in units];before=tree(BASE)
 assert len(default)==290 and all(now[p]==before[p] for p in default)
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 return dict(actual_head=actual,baseline=BASE,**result,default_application_compile_closure_files=290,literal_default_application_compile_closure_files_relative_to_canonical87=290,compiler_executions=0,model_executions=0)
