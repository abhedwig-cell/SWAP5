"""Current composed source contract; old owners and all unaffected code stay literal."""
import hashlib,json,os,subprocess,sys
from functools import lru_cache
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
R=Path(__file__).resolve().parents[2]
BASE='87b8c1b6bf2bac2a90e954a34ee7a72d27a77a1e'
QUALIFIED='88bc5f91f980e9f875c81702ac7273fbfc5a2a95'
CONTRACT='tests/nomacro_science106/CURRENT_SOURCE_CONTRACT_V1.json'
META={'integration/nomacro-science106/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
PUBLIC=set()
DISPATCH={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
OWNER={'tests/nomacro_science106/'+n for n in ['current_scope.py','verify.py','unchanged_fross.py','test_current_scope.py','CURRENT_SOURCE_CONTRACT_V1.json']}|{'integration/nomacro-science106/CURRENT_CUSTODY_V1.json'}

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
def previous_physical_dependencies():return json.loads(git('show',BASE+':tests/nomacro_science105/CURRENT_SOURCE_CONTRACT_V1.json'))['fixed_source_sha256']
@lru_cache(maxsize=1)
def fixed_source():return {**{p:v for p,v in previous_physical_dependencies().items() if p not in PUBLIC},**{p:H(b) for p,b in blobs(QUALIFIED,qualified_paths()).items()}}
@lru_cache(maxsize=1)
def expected_custody():return json.loads(git('show',QUALIFIED+':integration/nomacro-science106/CURRENT_CUSTODY_V1.json'))
@lru_cache(maxsize=1)
def retained_commits():
 old=json.loads(git('show',BASE+':tests/nomacro_science105/CURRENT_SOURCE_CONTRACT_V1.json'))['retained_commits']
 extra=['b199b651c2a9007c33c9440731f1edad654726b4', 'a3d17f5d87fb538ce964883f075c45b04adfe50e', 'c4db0f4c41c7c847ae4cfc5b69106857b3991cfd', '915746ff39bf640c1838e35269d48c0b077d803a', 'ab4de559bdc55452c7a67183267307ccee09a31e', '8539a2462579f317f682fd06612713daddde7133', '11b518d640a645bab8b7168b0cd195c750f7bca5', '9a801a7e0fcb687f9c561612b8551f6c002a53a1', '829c4f38c0babb50db6978c47b0e9382e4bc0e19', '846ba330fe460f63996a105bc21dca1d6384d80a', 'bd675509f4e8917a2448a06e9d5e1a1d0c0eb971']
 return sorted({BASE,QUALIFIED,*old,*extra,*[p['data'] for p in expected_custody().values() if isinstance(p,dict) and 'data' in p]})

def insertions():
 return {
 '.github/workflows/fci-canonical.yml':[
 'if [[ -f tests/nomacro_science106/verify.py ]]; then\n            mkdir -p "$RUNNER_TEMP/modular-feedback"\n            python3 -B tests/nomacro_science106/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-science106.json"\n          el',
 '            ${{ runner.temp }}/modular-feedback/nomacro-science106.json\n'],
 '.github/workflows/fci96-fross12-postimage-preservation.yml':[
 'if [[ -f tests/nomacro_science106/verify.py ]]; then\n            python3 -B tests/nomacro_science106/unchanged_fross.py --output "$RUNNER_TEMP/science102-fross-source.json"\n          el'],
 '.github/workflows/joint-rc1-admission.yml':[
 '            /integration/nomacro-science106/*.json\n',
 "if Path('tests/nomacro_science106/verify.py').is_file():\n              commands=[['tools/solute/test_release_source_identity.py'],['tests/nomacro_science106/test_current_scope.py'],['tests/release_consolidation01/mc_controls.py','--report',str(out/'MC_CONTROLS.json')],['tests/nomacro_science106/verify.py','--output',str(out/'RESULT.json')]]\n          el"],
 'tests/nomacro_drainage/frost_publication_scope.py':[
 "    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science106/verify.py').exists():\n        import importlib.util\n        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science106/verify.py'\n        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)\n        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)\n        return owner.publication_dependencies_unchanged()\n"]}
@lru_cache(maxsize=1)
def expected_status():return json.loads(git('show',QUALIFIED+':integration/nomacro-science106/STATUS.json'))

def pending_receipt():return dict(stage='PENDING_ACTUAL_COMPOSED105_ADMISSION',baseline=BASE,whole_SWAP_energy_qualified=False,root_task_active=True)
@lru_cache(maxsize=1)
def expected_recovery():return b'# Current original finite-canopy all-prefix energy recovery\n\nNONMACRO SCIENCE106. Baseline87b8c1b6bf2bac2a90e954a34ee7a72d27a77a1e.\nRead CURRENT_CUSTODY_V1.json and retained actual Git members, not old caches.\nOriginal ENERGY24 source9a801a7e0fcb687f9c561612b8551f6c002a53a1 has four\nnative original HTTPs and an accepted complete-period endpoint observer/report\nin admission11b518d640a645bab8b7168b0cd195c750f7bca5. Reuse that exact observer\nby complete inverse; do not describe the original endpoint as missing.\n\nFirst current reader829c4f38c0babb50db6978c47b0e9382e4bc0e19 owns6140prefixes\nacross4original native profiles/full+own-cold sequences. Every fixed-origin full\ndeclared soil liquid/gas/solid sensible and massless skin/leaf plus finite Rutter\nliquid heat book closes at the unchanged1e-9J/cm2 gate. Maximum6.57149867650242e-11.\nActual material, geometry, accepted soil/canopy continuity and original endpoint\nresults remain exact. The separate complete liquid-prefix diagnostic closes\nat1e-12kg/m2, maximum3.45407854497731e-13, without a new water-production claim.\nRoot sensible heat is internal; all radiation/air/gross-rain/vapor/runoff/bottom/\ndistributed water-gas ports are assembled externally. No reported residual closes it.\n\nPreserve the first aggregate NOT_QUALIFIED role:72control observations included\n4non-discriminating rain-unit controls in dry cold periods. Source activity later\nproves every original gross rain volume and incoming heat exactly zero there.\nClassifier846ba330fe460f63996a105bc21dca1d6384d80a preserves that first result;\n68active controls actually refuse and4are NOT_APPLICABLE_ZERO_ORIGINAL_GROSS_RAIN,\nnever PASS. No model, original period, input, physical coefficient or gate changes.\nFresh readerbd675509f4e8917a2448a06e9d5e1a1d0c0eb971 independently repeats actual\nbooks, all applicable refusals/zero-port roles,4140whole original member hashes\nand complete native own-cold equality, with no compilers/models.\n\nCurrent105 code authorityc30162cc6b62084a2c97cd5d9c4c22927d729070 and metadata\n87b8c1b6bf2bac2a90e954a34ee7a72d27a77a1e are re-audited through original actual\nC/genuineS/M reports/signatures and pure current actual-byte readers. Its6current\nprivate numeric B1/soil-surface contexts,42energy/24private controls and396literal\npublic comparisons remain qualified. No closed owner runs at this HEAD.\n\nThis new read qualifies ORIGINAL-source declared finite-canopy energy accounting,\nnot fresh current E24 execution or its private B1 rollback. No tissue/chemical/\nwhole SWAP/crop energy, general/default B1 promotion or historical equivalence.\nAll original failure/censor/unequal/operator roles remain in accepted custody.\nSWTILL1/SWBOTB9 has zero actual selections, including negative model cases.\nAll app/src/reference and290default compile inputs stay literal. Only four inverse\nadmission dispatch groups are new. Actual C/genuineS/M/original-source-HTTP and\nprior separate hard premerge guard precede code admission; only4metadata files\nfollow, without sealed owner replay. Continue authorized work; root stays active.\n'

def validate(now,read):
 c=json.loads(read(CONTRACT));assert c['baseline']==BASE and c['qualified_source']==QUALIFIED and c['qualified_paths']==qualified_paths()
 assert c['fixed_source_sha256']==fixed_source() and c['shared_inverse_insertions']==insertions() and c['retained_commits']==retained_commits(),'Coherent source/hash update is not qualification'
 assert same_json(c['scientific_custody'],expected_custody()) and same_json(json.loads(read('integration/nomacro-science106/CURRENT_CUSTODY_V1.json')),expected_custody())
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
 s=json.loads(read('integration/nomacro-science106/STATUS.json'));assert json.dumps(s,sort_keys=True)==json.dumps(expected_status(),sort_keys=True),'Changed scientific fact, source, role, count, type or promotion'
 assert read('integration/nomacro-science106/RECOVERY.md')==expected_recovery()
 for name in ['CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']:assert same_json(json.loads(read('integration/nomacro-science106/'+name)),pending_receipt())
 return dict(all_prior_source_input_evidence_and_closed_owners_literal_except_explicit_public_delta_and_four_inverse_dispatch_groups=True,all_qualified_finite_canopy_prefix_and_unaffected_previous105_dependencies_literal=True,no_new_production_SRC_or_default_kernel_or_native_schema=True,new_paths=sorted(added),whole_SWAP_energy_qualified=False)

def check():
 if os.environ.get('GITHUB_ACTIONS')=='true':
  def fetch_missing(refs):
   absent=[x for x in refs if subprocess.run(['git','cat-file','-e',x+'^{commit}'],cwd=R,capture_output=True,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}).returncode]
   if absent:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*absent],cwd=R,check=True)
  fetch_missing([BASE,QUALIFIED]);fetch_missing(retained_commits())
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace');subprocess.run(['git','merge-base','--is-ancestor',BASE,actor],cwd=R,check=True)
 paths=sorted(set(fixed_source())|DISPATCH|META|{CONTRACT,'integration/nomacro-science106/CURRENT_CUSTODY_V1.json'});bodies=blobs(actor,paths);r=validate(tree(actor),bodies.__getitem__)
 for p in ['src','reference','app/hybrid_water','app']:assert git('rev-parse',actor+':'+p)==git('rev-parse',BASE+':'+p)
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(R).as_posix() for p in units];old,now=baseline_tree(),tree(actor);assert len(default)==290 and all(now[p]==old[p] for p in default)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');return dict(actual_head=actor,baseline=BASE,**r,production_src_reference_and_hybrid_trees_literal=True,default_application_compile_closure_files=290,all290_default_compile_inputs_literal=True,compiler_executions=0,model_executions=0)
