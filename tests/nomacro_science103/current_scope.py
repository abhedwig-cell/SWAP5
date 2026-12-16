"""Current composed source contract; old owners and all unaffected code stay literal."""
import hashlib,json,os,subprocess,sys
from functools import lru_cache
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
R=Path(__file__).resolve().parents[2]
BASE='be4eb8dd0beb8acf436974ef876ff854835d732d'
QUALIFIED='a72b8bc6c4778d7c2eb7f449eecd2a675bae1cf4'
CONTRACT='tests/nomacro_science103/CURRENT_SOURCE_CONTRACT_V1.json'
META={'integration/nomacro-science103/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
PUBLIC=set()
DISPATCH={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
OWNER={'tests/nomacro_science103/'+n for n in ['current_scope.py','verify.py','unchanged_fross.py','test_current_scope.py','CURRENT_SOURCE_CONTRACT_V1.json']}|{'integration/nomacro-science103/CURRENT_CUSTODY_V1.json'}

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
def previous_physical_dependencies():return json.loads(git('show',BASE+':tests/nomacro_science102/CURRENT_SOURCE_CONTRACT_V1.json'))['fixed_source_sha256']
@lru_cache(maxsize=1)
def fixed_source():return {**{p:H(b) for p,b in blobs(QUALIFIED,qualified_paths()).items()},**previous_physical_dependencies()}
@lru_cache(maxsize=1)
def expected_custody():return json.loads(git('show',QUALIFIED+':integration/nomacro-science103/CURRENT_CUSTODY_V1.json'))
@lru_cache(maxsize=1)
def retained_commits():
 old=json.loads(git('show',BASE+':tests/nomacro_science102/CURRENT_SOURCE_CONTRACT_V1.json'))['retained_commits']
 extra=['34580a55db3305e30b538bb22d8f7153e4729fde','aee90fa7015e0b0c5e0d5a613884e1ecae47437c','058b9559844bd3602d7959322f05e66acb476890','ab28ab16aee61e66a5850ef34584b706cb491db5','6dd0f64b90e55e2cee8f1eae6b73aa17dc1f3370','048d86664f8bbe8bf8a5ed73bd63aac2055d7e67','faacf20704a7038d72c3e997ecd2c56fe7618d0b','2d805e7f8a030a13825038ffdc1e83f08987c0fb','ca5d9dc6af89e128e1264a8099a26effb4710af5','e5303c0f299d050142623eadbf0fb3ce7ed61d9b']
 return sorted({BASE,QUALIFIED,*old,*extra,*[p['data'] for p in expected_custody().values()]})

def insertions():
 return {
 '.github/workflows/fci-canonical.yml':[
 'if [[ -f tests/nomacro_science103/verify.py ]]; then\n            mkdir -p "$RUNNER_TEMP/modular-feedback"\n            python3 -B tests/nomacro_science103/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-science103.json"\n          el',
 '            ${{ runner.temp }}/modular-feedback/nomacro-science103.json\n'],
 '.github/workflows/fci96-fross12-postimage-preservation.yml':[
 'if [[ -f tests/nomacro_science103/verify.py ]]; then\n            python3 -B tests/nomacro_science103/unchanged_fross.py --output "$RUNNER_TEMP/science102-fross-source.json"\n          el'],
 '.github/workflows/joint-rc1-admission.yml':[
 '            /integration/nomacro-science103/*.json\n',
 "if Path('tests/nomacro_science103/verify.py').is_file():\n              commands=[['tools/solute/test_release_source_identity.py'],['tests/nomacro_science103/test_current_scope.py'],['tests/release_consolidation01/mc_controls.py','--report',str(out/'MC_CONTROLS.json')],['tests/nomacro_science103/verify.py','--output',str(out/'RESULT.json')]]\n          el"],
 'tests/nomacro_drainage/frost_publication_scope.py':[
 "    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science103/verify.py').exists():\n        import importlib.util\n        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science103/verify.py'\n        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)\n        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)\n        return owner.publication_dependencies_unchanged()\n"]}
@lru_cache(maxsize=1)
def expected_status():
 s=json.loads(git('show',QUALIFIED+':integration/nomacro-science103/STATUS.json'));s.update(stage='SIX_CONTEXT_ACTIVE_ROOT_SOIL_ENERGY_QUALIFIED_PENDING_CURRENT_COMPOSED_ADMISSION',canonical_base=BASE,candidate_admitted=False,current_composed_owner_qualified=False,all_prior_failure_censor_and_unresolved_roles_preserved=True,all_unequal_and_unpaired_observations_preserved=True,practical_RELEASE06_preserved=True,SWTILL1_with_SWBOTB9_excluded=True,three_judgments=dict(functional_release='PRACTICAL_RELEASE06_AND_PRIOR_ADMITTED_DOMAINS_PRESERVED',bounded_scientific_qualification='EXPLICIT_PUBLIC_TWO_DAY_ACTIVE_ROOT_SOIL_SENSIBLE_ENERGY_NATIVE_COLD_AND_OUTER_TRANSACTIONS_WITH_UNCHANGED102_THERMAL_CALLBACK_ROLLBACK_QUALIFIED_ADMISSION_PENDING',scientific_equivalence='NOT_QUALIFIED'));return s

def pending_receipt():return dict(stage='PENDING_ACTUAL_COMPOSED103_ADMISSION',baseline=BASE,whole_SWAP_energy_qualified=False,root_task_active=True)
@lru_cache(maxsize=1)
def expected_recovery():return b"# Current active-root soil energy admission recovery\n\nWorkstream: nonmacro migration. Unit: SCIENCE103.\nBaseline: be4eb8dd0beb8acf436974ef876ff854835d732d. Qualified source/readers: a72b8bc6c4778d7c2eb7f449eecd2a675bae1cf4.\nNative producer source: aee90fa7015e0b0c5e0d5a613884e1ecae47437c.\nActual local compile, execution, reader and refusal actors remain separate in\nthe retained manifests. Never project a closed owner to a different HEAD.\n\nSee CONTRACT.md, STATUS.json and CURRENT_CUSTODY_V1.json. Actual root export,\noriginal integral daily root/evaporation receipts, positive LAI, full consumed\ncrop restart records and fixed-origin sensible energy/mass pass six contexts.\nOwn complete native cold and accepted-origin discard/direct retry are exact.\nThe unchanged15250-word actual science102 thermal callback refusal proof is\nreused only; no universal private or full coupled-water rollback is promoted.\nCrop biomass remains constant in this short fixture; complete crop/system\nenergy and historical scientific equivalence remain unqualified. Default B1\nand general release promotion remain unselected. SWTILL1/SWBOTB9 has zero\nactual selections, including negative model cases.\n\nNative run49109469749 has two terminal-success host jobs. Both original HTTP\npackages and all2892 original regular members are retained exactly in bounded\nhost archives. Independent rechecks read36 producer controls and recheck24\nnative attacks. Preserve16 unequal native pairs,2896 unequal frame pairs and\n400 unpaired frames with cause NOT_ESTABLISHED; no universal bitwise claim.\nTwo original prepare refusals and the original calendar initialization failure\n(two actual children,zero accepted steps) remain unpromoted. The original\ncold wrapper's revision2-versus1 observation is retained; new worker revision\nis administrative lineage, while every physical daily field and native state\nis exact. Completed O0 full/cold periods were reused, not repeated.\n\nRequired raw evidence is preserved once centrally by the custody refs, with\naccepted identities and hashes. Reproduce reads through Git/registered caches;\ndo not depend on released local copies. The current public provider stays\nprotected for subsequent affected energy interface work. Two already missing\nold worktree registrations remain blocked without force. Root stays active.\n\nNext: current source/science and coherent controls, then actual PR/canonical\nC/genuineS/M, original source HTTP and hard premerge guard exit0 observed in\na separate prior call. A distinct four-file metadata phase follows. Continue\nthe authorized energy contract work after this batch; do not finish the root\nat a checkpoint or infer whole-crop energy from soil sensible bookkeeping.\n"

def validate(now,read):
 c=json.loads(read(CONTRACT));assert c['baseline']==BASE and c['qualified_source']==QUALIFIED and c['qualified_paths']==qualified_paths()
 assert c['fixed_source_sha256']==fixed_source() and c['shared_inverse_insertions']==insertions() and c['retained_commits']==retained_commits(),'Coherent source/hash update is not qualification'
 assert same_json(c['scientific_custody'],expected_custody()) and same_json(json.loads(read('integration/nomacro-science103/CURRENT_CUSTODY_V1.json')),expected_custody())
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
 s=json.loads(read('integration/nomacro-science103/STATUS.json'));assert json.dumps(s,sort_keys=True)==json.dumps(expected_status(),sort_keys=True),'Changed scientific fact, source, role, count, type or promotion'
 assert read('integration/nomacro-science103/RECOVERY.md')==expected_recovery()
 for name in ['CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']:assert same_json(json.loads(read('integration/nomacro-science103/'+name)),pending_receipt())
 return dict(all_prior_source_input_evidence_and_closed_owners_literal_except_explicit_public_delta_and_four_inverse_dispatch_groups=True,all_qualified_root_energy_and_previous102_dependencies_literal=True,no_new_production_SRC_or_default_kernel_or_native_schema=True,new_paths=sorted(added),whole_SWAP_energy_qualified=False)

def check():
 if os.environ.get('GITHUB_ACTIONS')=='true':
  def fetch_missing(refs):
   absent=[x for x in refs if subprocess.run(['git','cat-file','-e',x+'^{commit}'],cwd=R,capture_output=True,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}).returncode]
   if absent:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*absent],cwd=R,check=True)
  fetch_missing([BASE,QUALIFIED]);fetch_missing(retained_commits())
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace');subprocess.run(['git','merge-base','--is-ancestor',BASE,actor],cwd=R,check=True)
 paths=sorted(set(fixed_source())|DISPATCH|META|{CONTRACT,'integration/nomacro-science103/CURRENT_CUSTODY_V1.json'});bodies=blobs(actor,paths);r=validate(tree(actor),bodies.__getitem__)
 for p in ['src','reference','app/hybrid_water']:assert git('rev-parse',actor+':'+p)==git('rev-parse',BASE+':'+p)
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(R).as_posix() for p in units];old,now=baseline_tree(),tree(actor);assert len(default)==290 and all(now[p]==old[p] for p in default)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');return dict(actual_head=actor,baseline=BASE,**r,production_src_reference_and_hybrid_trees_literal=True,default_application_compile_closure_files=290,all290_default_compile_inputs_literal=True,compiler_executions=0,model_executions=0)
