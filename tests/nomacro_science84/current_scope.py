"""Current84: mixed phase retention and partial freezing; all canonical production remains literal."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
ROOT=Path(__file__).resolve().parents[2]
BASE='25d4cb1c20d76253fe7436c65b76fa5ad1bb5f70'
QUALIFIED='b05e9e9df724479d052b68ef3c7c825e8935228c'
CONTRACT='tests/nomacro_science84/CURRENT_SOURCE_CONTRACT_V1.json'
DISPATCH={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
FALSE_FLAGS=['whole_SWAP_energy_qualified','universal_private_rollback_qualified','runtime_robustness_qualified','production_B1_heat_defect_established','original_default_B1_heat_source_changed','actual_original_frozen_material_transport_qualified','general_release_ready','historical_compatibility_complete','native_whole_project_cross_opt_bitwise_qualified']
TRUE_FLAGS=['bounded_persistent_mixed_retention_and_cooling_complete_energy_qualified','native_four_qualified','bounded_own_accepted_state_refusal_retry_and_cold_qualified','all_original_energy_and_mass_limits_unchanged','SWTILL1_with_SWBOTB9_excluded','root_task_active','practical_RELEASE06_preserved']

def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def blob_entry(body):return '100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
def fixed_paths():return sorted(git('ls-tree','-r','--name-only',QUALIFIED,'tests/nomacro_science84','integration/nomacro-science84','.github/workflows/nomacro-science84.yml').decode().splitlines())
def fixed_source():
 old=json.loads(git('show',BASE+':tests/nomacro_science83/CURRENT_SOURCE_CONTRACT_V1.json'))['fixed_source_sha256']
 old.update(json.loads(git('show',QUALIFIED+':tests/nomacro_science84/SELECT_NATIVE84.json'))['source_sha256']);old.update({p:H(v) for p,v in blobs(QUALIFIED,fixed_paths()).items()});return old

def validate(now,read):
 c=json.loads(read(CONTRACT));assert c['baseline']==BASE and c['qualified_source']==QUALIFIED
 assert c['fixed84_paths']==fixed_paths() and c['fixed_source_sha256']==fixed_source(),'Unqualified coherent source/hash update'
 assert set(c['shared_inverse_insertions'])==DISPATCH
 old=tree(BASE)
 for path,entry in old.items():
  if path in DISPATCH:
   body=read(path);assert now[path]==blob_entry(body)
   for insertion in c['shared_inverse_insertions'][path]:
    raw=insertion.encode();assert body.count(raw)==1;body=body.replace(raw,b'',1)
   assert body==git('show',BASE+':'+path),('changed prior dispatcher or closed owner',path)
  else:assert now.get(path)==entry,('changed prior production, input, scientific evidence or owner',path)
 added=sorted(set(now)-set(old))
 for path in added:assert path.startswith(('tests/nomacro_science84/','integration/nomacro-science84/')) or path=='.github/workflows/nomacro-science84.yml',path
 for path,sha in c['fixed_source_sha256'].items():assert H(read(path))==sha,('changed qualified source',path)
 s=json.loads(read('integration/nomacro-science84/STATUS.json'))
 for k in FALSE_FLAGS:assert s[k] is False,k
 for k in TRUE_FLAGS:assert s[k] is True,k
 assert s['historical_scientific_equivalence']=='NOT_QUALIFIED' and s['excluded_pair_actual_selections']==0
 assert s['inherited_science83_status']==json.loads(git('show',BASE+':integration/nomacro-science83/STATUS.json'))
 assert s['native_original_HTTP_members']==492 and s['native_full_image_pair_comparisons']==s['native_exact_image_pair_comparisons']==36
 assert s['native_physical_reader_controls_refused']==76
 assert s['original84_strict_parser_retry_trace_refusal_preserved'] is True
 return dict(all_prior_canonical_production_application_reference_input_evidence_and_closed_owners_literal=True,four_exact_dispatch_inverse_groups=True,fixed_source_map_derived_from_actual_qualified_source=True,new_paths=added,old_closed_owners_executed=False,old_owner_HEAD_projected=False,whole_SWAP_energy_qualified=False)

def check():
 c=json.loads((ROOT/CONTRACT).read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[r for r in c['retained_commits'] if subprocess.run(['git','cat-file','-e',r+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 subprocess.run(['git','merge-base','--is-ancestor',BASE,actual],cwd=ROOT,check=True)
 paths=sorted(set(c['fixed_source_sha256'])|DISPATCH|{CONTRACT,'integration/nomacro-science84/STATUS.json'});current=blobs(actual,paths);now=tree(actual);result=validate(now,lambda p:current[p])
 for path in ['src','app','reference']:assert git('rev-parse',actual+':'+path)==git('rev-parse',BASE+':'+path)
 sys.path.insert(0,str(ROOT/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(ROOT).as_posix() for p in units];before=tree(BASE)
 assert len(default)==290 and all(now[p]==before[p] for p in default)
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 return dict(actual_head=actual,baseline=BASE,**result,default_application_compile_closure_files=290,literal_default_application_compile_closure_files_relative_to_canonical83=290,compiler_executions=0,model_executions=0)
