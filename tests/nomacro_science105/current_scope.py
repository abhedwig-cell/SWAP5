"""Current composed source contract; old owners and all unaffected code stay literal."""
import hashlib,json,os,subprocess,sys
from functools import lru_cache
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
R=Path(__file__).resolve().parents[2]
BASE='3a0420f465d29ef5642459925303239aa8b5434c'
QUALIFIED='65393d6d95be9fa373a66c0043a209930816172a'
CONTRACT='tests/nomacro_science105/CURRENT_SOURCE_CONTRACT_V1.json'
META={'integration/nomacro-science105/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
PUBLIC={'app/soil_energy08/original_project.py'}
DISPATCH={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
OWNER={'tests/nomacro_science105/'+n for n in ['current_scope.py','verify.py','unchanged_fross.py','test_current_scope.py','CURRENT_SOURCE_CONTRACT_V1.json']}|{'integration/nomacro-science105/CURRENT_CUSTODY_V1.json'}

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
def previous_physical_dependencies():return json.loads(git('show',BASE+':tests/nomacro_science104/CURRENT_SOURCE_CONTRACT_V1.json'))['fixed_source_sha256']
@lru_cache(maxsize=1)
def fixed_source():return {**{p:v for p,v in previous_physical_dependencies().items() if p not in PUBLIC},**{p:H(b) for p,b in blobs(QUALIFIED,qualified_paths()).items()}}
@lru_cache(maxsize=1)
def expected_custody():return json.loads(git('show',QUALIFIED+':integration/nomacro-science105/CURRENT_CUSTODY_V1.json'))
@lru_cache(maxsize=1)
def retained_commits():
 old=json.loads(git('show',BASE+':tests/nomacro_science104/CURRENT_SOURCE_CONTRACT_V1.json'))['retained_commits']
 extra=['f32ea23ef60b1a514931b018ae0e786603f8bd0b', 'ba4225936a421dbf73205ce6a98cdc1c788e60f6', '0bcf33320b3aaffbaecd4a69107b55d615cf512e', '9a7ecf9d57c3372ccee79eb9d77b96117ddc15c5', '2dfd49cc885d43fa67a65bafbfa16a17d2dcd148', '38aa9aad819049786a7b72639b05fff2ad510cb0', '7086caf3a53409bf5974d71162457a52d294b2fb', '1ed9bc83adddc8a1b36a9b840efde5e9700f0422']
 return sorted({BASE,QUALIFIED,*old,*extra,*[p['data'] for p in expected_custody().values() if isinstance(p,dict) and 'data' in p]})

def insertions():
 return {
 '.github/workflows/fci-canonical.yml':[
 'if [[ -f tests/nomacro_science105/verify.py ]]; then\n            mkdir -p "$RUNNER_TEMP/modular-feedback"\n            python3 -B tests/nomacro_science105/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-science105.json"\n          el',
 '            ${{ runner.temp }}/modular-feedback/nomacro-science105.json\n'],
 '.github/workflows/fci96-fross12-postimage-preservation.yml':[
 'if [[ -f tests/nomacro_science105/verify.py ]]; then\n            python3 -B tests/nomacro_science105/unchanged_fross.py --output "$RUNNER_TEMP/science102-fross-source.json"\n          el'],
 '.github/workflows/joint-rc1-admission.yml':[
 '            /integration/nomacro-science105/*.json\n',
 "if Path('tests/nomacro_science105/verify.py').is_file():\n              commands=[['tools/solute/test_release_source_identity.py'],['tests/nomacro_science105/test_current_scope.py'],['tests/release_consolidation01/mc_controls.py','--report',str(out/'MC_CONTROLS.json')],['tests/nomacro_science105/verify.py','--output',str(out/'RESULT.json')]]\n          el"],
 'tests/nomacro_drainage/frost_publication_scope.py':[
 "    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science105/verify.py').exists():\n        import importlib.util\n        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science105/verify.py'\n        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)\n        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)\n        return owner.publication_dependencies_unchanged()\n"]}
@lru_cache(maxsize=1)
def expected_status():return json.loads(git('show',QUALIFIED+':integration/nomacro-science105/STATUS.json'))

def pending_receipt():return dict(stage='PENDING_ACTUAL_COMPOSED105_ADMISSION',baseline=BASE,whole_SWAP_energy_qualified=False,root_task_active=True)
@lru_cache(maxsize=1)
def expected_recovery():return b"# Current warm numeric B1 private rollback recovery\n\nNONMACRO SCIENCE105. Baseline 3a0420f465d29ef5642459925303239aa8b5434c.\nRead CURRENT_CUSTODY_V1.json and retained actual Git members, not old caches.\nNative producer 1ed9bc83adddc8a1b36a9b840efde5e9700f0422, run49128076580.\nActual local public build/execution7086caf3a53409bf5974d71162457a52d294b2fb.\n\nThe original numeric B1 private SAVE workspace and module GAir change during\nactual early water and late post-solve negative-liquid managed refusals after\nfour accepted thermal callbacks. Old public state and direct retry already\npass: this is a demonstrated transaction-state gap, not an inferred physical\nequation defect. Preserve that original role and the cold diagnostic separately.\n\nThe explicit --private-b1-rollback energy build now captures and restores eight\nfull private numeric arrays, GAir/GAirdry and allocated table/fAir representations\non existing refusal paths. Same-process original allocation shapes and initialization\ngeneration must match. Invalid payload/header imports refuse before mutation.\nNo floating operation reads undefined scratch tails; opaque memcpy owns bytes.\nOriginal archive/provider stay immutable; the identity binds the reversible\nderived B1 source/object and selected bridge. Modern O0/O2 uses original legacy\nO2 compiler recipe. The unselected default water release and all290inputs stay\nliteral. No automatic CLI retry or cold private-memory equality is claimed.\n\nSix contexts pass both actual refusals, complete private direct/retry and literal\noriginal public result/input/trace preservation. Public full declared soil liquid,\ngas, solid sensible and massless bare-surface books include radiation, air, rain,\nvapor/runoff, bottom and distributed/local gas reservoir ports. All prefixes\nretain the original stock. Current selected local traces exactly equal104;\nall own complete native cold continuations pass.42energy and24private independent\ncontrols plus396literal public file comparisons pass.3464original HTTP members\nare independently read. Preserve14exact/16unequal native pairs and3575exact/\n2560unequal frame pairs,0unpaired; unequal source-level cause NOT_ESTABLISHED.\n\nOriginal104 actual code/metadata signatures, source reports and all early-draft,\nsource-harness, canceled/failure/censor/negative roles remain in accepted custody.\nThe first105 independent reader had a wrong archived provider root locator,\ncorrected without models; the cleanup wrapper treated two known absent records'\npolicy exit3 as an exception after successful deletion, original report recovered.\nNeither changes a physical observation. No old closed owner runs at this HEAD.\n\nNo full private coupled-water/crop rollback, general/default B1 promotion, crop\nchemical/tissue or whole SWAP energy or historical equivalence is qualified.\nSWTILL1/SWBOTB9 has zero actual selections, including negative model cases.\nActual C/genuineS/M, original source HTTP and hard premerge guard precede code\nadmission; then only four metadata files. Never execute sealed owners at metadata.\nContinue authorized independent scientific work afterward; root stays active.\n"

def validate(now,read):
 c=json.loads(read(CONTRACT));assert c['baseline']==BASE and c['qualified_source']==QUALIFIED and c['qualified_paths']==qualified_paths()
 assert c['fixed_source_sha256']==fixed_source() and c['shared_inverse_insertions']==insertions() and c['retained_commits']==retained_commits(),'Coherent source/hash update is not qualification'
 assert same_json(c['scientific_custody'],expected_custody()) and same_json(json.loads(read('integration/nomacro-science105/CURRENT_CUSTODY_V1.json')),expected_custody())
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
 s=json.loads(read('integration/nomacro-science105/STATUS.json'));assert json.dumps(s,sort_keys=True)==json.dumps(expected_status(),sort_keys=True),'Changed scientific fact, source, role, count, type or promotion'
 assert read('integration/nomacro-science105/RECOVERY.md')==expected_recovery()
 for name in ['CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']:assert same_json(json.loads(read('integration/nomacro-science105/'+name)),pending_receipt())
 return dict(all_prior_source_input_evidence_and_closed_owners_literal_except_explicit_public_delta_and_four_inverse_dispatch_groups=True,all_qualified_private_B1_and_unaffected_previous104_dependencies_literal=True,no_new_production_SRC_or_default_kernel_or_native_schema=True,new_paths=sorted(added),whole_SWAP_energy_qualified=False)

def check():
 if os.environ.get('GITHUB_ACTIONS')=='true':
  def fetch_missing(refs):
   absent=[x for x in refs if subprocess.run(['git','cat-file','-e',x+'^{commit}'],cwd=R,capture_output=True,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}).returncode]
   if absent:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*absent],cwd=R,check=True)
  fetch_missing([BASE,QUALIFIED]);fetch_missing(retained_commits())
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace');subprocess.run(['git','merge-base','--is-ancestor',BASE,actor],cwd=R,check=True)
 paths=sorted(set(fixed_source())|DISPATCH|META|{CONTRACT,'integration/nomacro-science105/CURRENT_CUSTODY_V1.json'});bodies=blobs(actor,paths);r=validate(tree(actor),bodies.__getitem__)
 for p in ['src','reference','app/hybrid_water']:assert git('rev-parse',actor+':'+p)==git('rev-parse',BASE+':'+p)
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(R).as_posix() for p in units];old,now=baseline_tree(),tree(actor);assert len(default)==290 and all(now[p]==old[p] for p in default)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');return dict(actual_head=actor,baseline=BASE,**r,production_src_reference_and_hybrid_trees_literal=True,default_application_compile_closure_files=290,all290_default_compile_inputs_literal=True,compiler_executions=0,model_executions=0)
