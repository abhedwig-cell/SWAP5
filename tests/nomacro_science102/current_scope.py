"""Current composed source contract; old owners and all unaffected code stay literal."""
import hashlib,json,os,subprocess,sys
from functools import lru_cache
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
R=Path(__file__).resolve().parents[2]
BASE='5473e9a653f0f7c8e488c60721cc74c32f1d71a8'
QUALIFIED='4067d64a482b8f358d6c873e12655e70e99a7441'
CONTRACT='tests/nomacro_science102/CURRENT_SOURCE_CONTRACT_V1.json'
META={'integration/nomacro-science102/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
PUBLIC={'app/soil_energy08/original_project.py','app/soil_energy08/README.md'}
DISPATCH={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
OWNER={'tests/nomacro_science102/'+n for n in ['current_scope.py','verify.py','unchanged_fross.py','test_current_scope.py','CURRENT_SOURCE_CONTRACT_V1.json']}|{'integration/nomacro-science102/CURRENT_CUSTODY_V1.json'}

def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def blob_entry(body):return '100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
def same_json(a,b):return json.dumps(a,sort_keys=True,separators=(',',':'))==json.dumps(b,sort_keys=True,separators=(',',':'))
@lru_cache(maxsize=1)
def baseline_tree():return tree(BASE)
@lru_cache(maxsize=1)
def baseline_dispatch():return blobs(BASE,sorted(DISPATCH))
@lru_cache(maxsize=1)
def qualified_paths():return sorted(p for p in git('diff','--name-only',BASE,QUALIFIED).decode().splitlines() if p not in META|OWNER)
@lru_cache(maxsize=1)
def previous_physical_dependencies():return json.loads(git('show',BASE+':tests/nomacro_science101/CURRENT_SOURCE_CONTRACT_V1.json'))['fixed_source_sha256']
@lru_cache(maxsize=1)
def fixed_source():return {**{p:H(b) for p,b in blobs(QUALIFIED,qualified_paths()).items()},**previous_physical_dependencies()}
@lru_cache(maxsize=1)
def expected_custody():
 p={k:json.loads(git('show',QUALIFIED+':integration/nomacro-science102/'+n)) for k,n in [('local102','LOCAL_CUSTODY.json'),('first_native102','FIRST_NATIVE_CUSTODY.json'),('native102','NATIVE_CUSTODY.json')]}
 p['code101']=dict(data='b1fbb77900741803213ecbcb69c32ec3746e03c8',path='integration/nomacro-science101/AUDIT/SCIENCE101_CODE_ADMISSION_RAW_V1.zip',sha256='1793e8d8428d8a2fd01660be8102e19aba0549954fb36f0ee6f965a40b071a3c')
 p['metadata101']=dict(data='707bdbc91a46164f4cf46166eff54534e0486c51',path='integration/nomacro-science101/AUDIT/SCIENCE101_METADATA_SCOPE_V1.zip',sha256='a867d814be9f99516bc15c288d74b00b7a653e7847af4b055c8735f027be2d16')
 return p
@lru_cache(maxsize=1)
def retained_commits():
 old=json.loads(git('show',BASE+':tests/nomacro_science101/CURRENT_SOURCE_CONTRACT_V1.json'))['scientific_custody']
 return sorted({BASE,QUALIFIED,'24e5eee777f5c3406d269fa19709cf0d589afa82','be0cc748adf1e4e3e7f5fb61307c7f2afa8c0010','6eee9152b1b3ee8855b206e071d58ce5fa462b78','899eb99d0b5f2cf747bed9562964a4daadb97f02','b33f9786ce974c8bf789669d3989fd8e4cf59047','f300667d0a23d00339c7334c04dbec406893ec3a','b49194b89db3aa47b4f3edae0baae900abfdba04',*[p['data'] for p in expected_custody().values()],*[p['data'] for p in old.values()]})
def insertions():
 return {
 '.github/workflows/fci-canonical.yml':[
 'if [[ -f tests/nomacro_science102/verify.py ]]; then\n            mkdir -p "$RUNNER_TEMP/modular-feedback"\n            python3 -B tests/nomacro_science102/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-science102.json"\n          el',
 '            ${{ runner.temp }}/modular-feedback/nomacro-science102.json\n'],
 '.github/workflows/fci96-fross12-postimage-preservation.yml':[
 'if [[ -f tests/nomacro_science102/verify.py ]]; then\n            python3 -B tests/nomacro_science102/unchanged_fross.py --output "$RUNNER_TEMP/science102-fross-source.json"\n          el'],
 '.github/workflows/joint-rc1-admission.yml':[
 '            /integration/nomacro-science102/*.json\n            /reference/soil-energy08/oracle.py\n',
 "if Path('tests/nomacro_science102/verify.py').is_file():\n              commands=[['tools/solute/test_release_source_identity.py'],['tests/nomacro_science102/test_current_scope.py'],['tests/release_consolidation01/mc_controls.py','--report',str(out/'MC_CONTROLS.json')],['tests/nomacro_science102/verify.py','--output',str(out/'RESULT.json')]]\n          el"],
 'tests/nomacro_drainage/frost_publication_scope.py':[
 "    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science102/verify.py').exists():\n        import importlib.util\n        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science102/verify.py'\n        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)\n        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)\n        return owner.publication_dependencies_unchanged()\n"]}
@lru_cache(maxsize=1)
def expected_status():
 s=json.loads(git('show',QUALIFIED+':integration/nomacro-science102/STATUS.json'));s.update(stage='QUALIFIED_PUBLIC_ENERGY_NATIVE_AND_REAL_CALLBACK_PENDING_CURRENT_COMPOSED_ADMISSION',canonical_base=BASE,candidate_admitted=False,current_composed_owner_qualified=False,all_prior_failure_censor_and_unresolved_roles_preserved=True,all_unequal_and_unpaired_observations_preserved=True,practical_RELEASE06_preserved=True,SWTILL1_with_SWBOTB9_excluded=True,three_judgments=dict(functional_release='PRACTICAL_RELEASE06_AND_PRIOR_ADMITTED_DOMAINS_PRESERVED',bounded_scientific_qualification='EXPLICIT_PUBLIC_TWO_DAY_SENSIBLE_ENERGY_WATER_ACCEPTANCE_NATIVE_COLD_AND_PUBLIC_CALLBACK_ROLLBACK_QUALIFIED_ADMISSION_PENDING',scientific_equivalence='NOT_QUALIFIED'));return s
def pending_receipt():return dict(stage='PENDING_ACTUAL_COMPOSED102_ADMISSION',baseline=BASE,whole_SWAP_energy_qualified=False,root_task_active=True)
@lru_cache(maxsize=1)
def expected_recovery():
 return (f'# Current public energy admission recovery\n\nWorkstream: nonmacro migration. Unit: SCIENCE102. Baseline: {BASE}.\nQualified source and pure readers: {QUALIFIED}.\nNative source actors: be0cc748adf1e4e3e7f5fb61307c7f2afa8c0010 and\n6eee9152b1b3ee8855b206e071d58ce5fa462b78. Actual producer/compile actors\nremain recorded separately; no old owner is projected to this HEAD.\n\nSee CONTRACT.md, QUALIFICATION.md and CURRENT_CUSTODY_V1.json. Public energy\nkeeps explicit local gas displacement; the added policy is numerical only.\nFull declared sensible books, own complete native cold continuations and\n15250-word public callback rollback pass local/native contexts. Entire coupled\nwater/private rollback, whole-crop/system energy and historical equivalence\nremain unqualified. Default B1/general release promotion is unselected.\nSWTILL1/SWBOTB9 has zero actual selections, including negative model cases.\n\nFirst native run49097025675 remains failed; its completed Windows and Ubuntu\nO0 application proofs are reused. Corrected run49098464713 covers only missing\nUbuntu work, with exact compiler/runtime/image/provider recovery. Original\npermission and readonly-adapter failures, all16 unequal native pairs,1248 unequal\nsequence frames and16 unpaired frames retain their original roles.\n\nOne local public provider remains protected for the next affected crop/root\nto heat interface. Completed copies were matched to actual Git bodies before\nshared cleanup; two already missing old worktree registrations remain blocked,\nwithout forced removal. Root lifecycle stays active.\n\nNext: qualify this new composed source owner and coherent controls, then actual\nPR/canonical code admission with genuine C/S/M, source HTTP custody and hard\npremerge guard observed exit0 in a separate prior tool call. Metadata follows\nas a distinct four-file source-only phase. After admission continue the next\nauthorized dependency-selected scientific work; do not finish at a checkpoint.\n').encode()

def validate(now,read):
 c=json.loads(read(CONTRACT));assert c['baseline']==BASE and c['qualified_source']==QUALIFIED and c['qualified_paths']==qualified_paths()
 assert c['fixed_source_sha256']==fixed_source() and c['shared_inverse_insertions']==insertions() and c['retained_commits']==retained_commits(),'Coherent source/hash update is not qualification'
 assert same_json(c['scientific_custody'],expected_custody()) and same_json(json.loads(read('integration/nomacro-science102/CURRENT_CUSTODY_V1.json')),expected_custody())
 old=baseline_tree()
 for p,entry in old.items():
  if p in DISPATCH:
   body=read(p);assert now[p]==blob_entry(body)
   for chunk in insertions()[p]:raw=chunk.encode();assert body.count(raw)==1;body=body.replace(raw,b'',1)
   assert body==baseline_dispatch()[p],('Changed prior dispatcher',p)
  elif p in PUBLIC:assert now[p]==blob_entry(read(p)) and H(read(p))==fixed_source()[p],('Changed qualified public application',p)
  else:assert now.get(p)==entry,('Changed prior source/input/evidence/closed owner',p)
 added=set(now)-set(old);wanted=(set(qualified_paths())-set(old))|OWNER|META;assert added==wanted,('Uncontracted new source path',added^wanted)
 for p,sha in fixed_source().items():assert H(read(p))==sha,('Changed qualified or inherited dependency',p)
 s=json.loads(read('integration/nomacro-science102/STATUS.json'));assert json.dumps(s,sort_keys=True)==json.dumps(expected_status(),sort_keys=True),'Changed scientific fact, source, role, count, type or promotion'
 assert read('integration/nomacro-science102/RECOVERY.md')==expected_recovery()
 for name in ['CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']:assert same_json(json.loads(read('integration/nomacro-science102/'+name)),pending_receipt())
 return dict(all_prior_source_input_evidence_and_closed_owners_literal_except_explicit_public_delta_and_four_inverse_dispatch_groups=True,all_qualified_public_energy_and_previous74_dependencies_literal=True,no_new_production_SRC_or_default_kernel_or_native_schema=True,new_paths=sorted(added),whole_SWAP_energy_qualified=False)

def check():
 if os.environ.get('GITHUB_ACTIONS')=='true':
  def fetch_missing(refs):
   absent=[x for x in refs if subprocess.run(['git','cat-file','-e',x+'^{commit}'],cwd=R,capture_output=True,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}).returncode]
   if absent:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*absent],cwd=R,check=True)
  fetch_missing([BASE,QUALIFIED]);fetch_missing(retained_commits())
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace');subprocess.run(['git','merge-base','--is-ancestor',BASE,actor],cwd=R,check=True)
 paths=sorted(set(fixed_source())|DISPATCH|META|{CONTRACT,'integration/nomacro-science102/CURRENT_CUSTODY_V1.json'});bodies=blobs(actor,paths);r=validate(tree(actor),bodies.__getitem__)
 for p in ['src','reference','app/hybrid_water']:assert git('rev-parse',actor+':'+p)==git('rev-parse',BASE+':'+p)
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(R).as_posix() for p in units];old,now=baseline_tree(),tree(actor);assert len(default)==290 and all(now[p]==old[p] for p in default)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');return dict(actual_head=actor,baseline=BASE,**r,production_src_reference_and_hybrid_trees_literal=True,default_application_compile_closure_files=290,all290_default_compile_inputs_literal=True,compiler_executions=0,model_executions=0)
