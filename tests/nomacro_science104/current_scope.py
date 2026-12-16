"""Current composed source contract; old owners and all unaffected code stay literal."""
import hashlib,json,os,subprocess,sys
from functools import lru_cache
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
R=Path(__file__).resolve().parents[2]
BASE='bdff1dcb05c07c869a5801c271e8ae3a2645151e'
QUALIFIED='b85913ad51b607718616b57f161e9ba122d471c3'
CONTRACT='tests/nomacro_science104/CURRENT_SOURCE_CONTRACT_V1.json'
META={'integration/nomacro-science104/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
PUBLIC=set()
DISPATCH={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
OWNER={'tests/nomacro_science104/'+n for n in ['current_scope.py','verify.py','unchanged_fross.py','test_current_scope.py','CURRENT_SOURCE_CONTRACT_V1.json']}|{'integration/nomacro-science104/CURRENT_CUSTODY_V1.json'}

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
def previous_physical_dependencies():return json.loads(git('show',BASE+':tests/nomacro_science103/CURRENT_SOURCE_CONTRACT_V1.json'))['fixed_source_sha256']
@lru_cache(maxsize=1)
def fixed_source():return {**{p:H(b) for p,b in blobs(QUALIFIED,qualified_paths()).items()},**previous_physical_dependencies()}
@lru_cache(maxsize=1)
def expected_custody():return json.loads(git('show',QUALIFIED+':integration/nomacro-science104/CURRENT_CUSTODY_V1.json'))
@lru_cache(maxsize=1)
def retained_commits():
 old=json.loads(git('show',BASE+':tests/nomacro_science103/CURRENT_SOURCE_CONTRACT_V1.json'))['retained_commits']
 extra=['8c857f281d244b939554c4c1194b9b9b976e58c9', 'aaccadc1f340fbeb8ba7cc7c6cf96008376f3698', 'a66d23777cb27ee94684bf2c5dcd38ee0850972c', '9aa2a51f63b7dacdbc5c695b9823e9d7e6a75d83', '630405e46cb25e3f336b53375c2ab93ffaf43a81', '7f1bb9523ab89102c452606b7982ed3c983c1599', '3855c56fd53bc804511a314b3e849be69b36f145', '205dd5729d7881bc875dbfc807fcbb4e867ce818', 'c4f4a087a18bcd911dd623e16fe95d1e3138618d']
 return sorted({BASE,QUALIFIED,*old,*extra,*[p['data'] for p in expected_custody().values() if isinstance(p,dict) and 'data' in p]})

def insertions():
 return {
 '.github/workflows/fci-canonical.yml':[
 'if [[ -f tests/nomacro_science104/verify.py ]]; then\n            mkdir -p "$RUNNER_TEMP/modular-feedback"\n            python3 -B tests/nomacro_science104/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-science104.json"\n          el',
 '            ${{ runner.temp }}/modular-feedback/nomacro-science104.json\n'],
 '.github/workflows/fci96-fross12-postimage-preservation.yml':[
 'if [[ -f tests/nomacro_science104/verify.py ]]; then\n            python3 -B tests/nomacro_science104/unchanged_fross.py --output "$RUNNER_TEMP/science102-fross-source.json"\n          el'],
 '.github/workflows/joint-rc1-admission.yml':[
 '            /integration/nomacro-science104/*.json\n',
 "if Path('tests/nomacro_science104/verify.py').is_file():\n              commands=[['tools/solute/test_release_source_identity.py'],['tests/nomacro_science104/test_current_scope.py'],['tests/release_consolidation01/mc_controls.py','--report',str(out/'MC_CONTROLS.json')],['tests/nomacro_science104/verify.py','--output',str(out/'RESULT.json')]]\n          el"],
 'tests/nomacro_drainage/frost_publication_scope.py':[
 "    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science104/verify.py').exists():\n        import importlib.util\n        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science104/verify.py'\n        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)\n        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)\n        return owner.publication_dependencies_unchanged()\n"]}
@lru_cache(maxsize=1)
def expected_status():
 s=json.loads(git('show',QUALIFIED+':integration/nomacro-science104/STATUS.json'));s.update(stage='SIX_CONTEXT_SOIL_SURFACE_FIXED_ORIGIN_ENERGY_QUALIFIED_PENDING_CURRENT_COMPOSED_ADMISSION',canonical_base=BASE,candidate_admitted=False,current_composed_owner_qualified=False,all_prior_failure_censor_and_unresolved_roles_preserved=True,all_unequal_and_unpaired_observations_preserved=True,practical_RELEASE06_preserved=True,SWTILL1_with_SWBOTB9_excluded=True,three_judgments=dict(functional_release='PRACTICAL_RELEASE06_AND_PRIOR_ADMITTED_DOMAINS_PRESERVED',bounded_scientific_qualification='FULL_DECLARED_WARM_SOIL_BARE_SURFACE_EXTERNAL_ENERGY_AND_FIXED_ORIGIN_STOCKS_NATIVE_COLD_QUALIFIED_ADMISSION_PENDING',scientific_equivalence='NOT_QUALIFIED'));return s

def pending_receipt():return dict(stage='PENDING_ACTUAL_COMPOSED104_ADMISSION',baseline=BASE,whole_SWAP_energy_qualified=False,root_task_active=True)
@lru_cache(maxsize=1)
def expected_recovery():return b'# Current soil and bare-surface full energy recovery\n\nNonmacro SCIENCE104. Baseline bdff1dcb05c07c869a5801c271e8ae3a2645151e.\nQualified readers b85913ad51b607718616b57f161e9ba122d471c3; actual native\nproducer c4f4a087a18bcd911dd623e16fe95d1e3138618d, run49117024154.\nActual local compiler/execution source205dd5729d7881bc875dbfc807fcbb4e867ce818.\nUse CURRENT_CUSTODY_V1.json and original retained manifests, not physical caches.\n\nComplete declared soil liquid/gas/solid sensible storage and massless bare\nskin include radiation, air sensible exchange, gross liquid supply, actual\nvapor/runoff enthalpy, bottom exchange, local gas reservoirs and distributed\nsources/sinks. Every prefix is checked from its original stock; no balancing\nport is invented from residuals. The independent four-original-native read\nis retained unchanged; current local O0/O2 and four current native contexts\nadd the strict numerical water/public interface. Each current full run has\n409 frames; own cold has200. Six-context42 targeted read controls pass.\n\nPreserve14 exact and16 unequal native pairs,3575 exact and2560 unequal frame\npairs,0 unpaired frames. Unequal source-level cause NOT_ESTABLISHED. No global\nbitwise, full crop/system energy, historical equivalence or default B1 promotion.\nNo production app/src/reference change or demonstrated B1 equation defect.\n\nThe original exact drainage case is refused before builds/models. Current\ncase explicitly selects SWDRA0; no original coefficient is invented. Preserve\nthe additional optional-SWTILL-key harness failure, also before models.\nReuse original E16 thermal-refusal and unchanged102 actual15250-word thermal\ncallback rollback only. Do not promote private/coupled-water/crop rollback.\nSWTILL1/SWBOTB9 has zero actual selections, including negative model cases.\n\nCode admission requires current source/science/coherent controls and actual\nC/genuineS/M, original source HTTP and a hard premerge guard exit0 observed\nin a separate prior call. A distinct four-file metadata phase follows. Never\nrun a sealed historical owner at metadata/current HEAD. Continue authorized\nremaining energy work after this batch; root remains active at checkpoints.\n'

def validate(now,read):
 c=json.loads(read(CONTRACT));assert c['baseline']==BASE and c['qualified_source']==QUALIFIED and c['qualified_paths']==qualified_paths()
 assert c['fixed_source_sha256']==fixed_source() and c['shared_inverse_insertions']==insertions() and c['retained_commits']==retained_commits(),'Coherent source/hash update is not qualification'
 assert same_json(c['scientific_custody'],expected_custody()) and same_json(json.loads(read('integration/nomacro-science104/CURRENT_CUSTODY_V1.json')),expected_custody())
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
 s=json.loads(read('integration/nomacro-science104/STATUS.json'));assert json.dumps(s,sort_keys=True)==json.dumps(expected_status(),sort_keys=True),'Changed scientific fact, source, role, count, type or promotion'
 assert read('integration/nomacro-science104/RECOVERY.md')==expected_recovery()
 for name in ['CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']:assert same_json(json.loads(read('integration/nomacro-science104/'+name)),pending_receipt())
 return dict(all_prior_source_input_evidence_and_closed_owners_literal_except_explicit_public_delta_and_four_inverse_dispatch_groups=True,all_qualified_soil_surface_energy_and_previous103_dependencies_literal=True,no_new_production_SRC_or_default_kernel_or_native_schema=True,new_paths=sorted(added),whole_SWAP_energy_qualified=False)

def check():
 if os.environ.get('GITHUB_ACTIONS')=='true':
  def fetch_missing(refs):
   absent=[x for x in refs if subprocess.run(['git','cat-file','-e',x+'^{commit}'],cwd=R,capture_output=True,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}).returncode]
   if absent:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*absent],cwd=R,check=True)
  fetch_missing([BASE,QUALIFIED]);fetch_missing(retained_commits())
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace');subprocess.run(['git','merge-base','--is-ancestor',BASE,actor],cwd=R,check=True)
 paths=sorted(set(fixed_source())|DISPATCH|META|{CONTRACT,'integration/nomacro-science104/CURRENT_CUSTODY_V1.json'});bodies=blobs(actor,paths);r=validate(tree(actor),bodies.__getitem__)
 for p in ['src','reference','app/hybrid_water']:assert git('rev-parse',actor+':'+p)==git('rev-parse',BASE+':'+p)
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(R).as_posix() for p in units];old,now=baseline_tree(),tree(actor);assert len(default)==290 and all(now[p]==old[p] for p in default)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');return dict(actual_head=actor,baseline=BASE,**r,production_src_reference_and_hybrid_trees_literal=True,default_application_compile_closure_files=290,all290_default_compile_inputs_literal=True,compiler_executions=0,model_executions=0)
