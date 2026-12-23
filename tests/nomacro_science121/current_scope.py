"""Current composed source contract; old owners and all unaffected code stay literal."""
import hashlib,json,os,subprocess,sys
from functools import lru_cache
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
R=Path(__file__).resolve().parents[2]
BASE='7b1e7a91eb5403dc27e51e2e2b5a45f5421e9870'
QUALIFIED='5ec290ffa772e321b9b079277e73be6ba3cff842'
CONTRACT='tests/nomacro_science121/CURRENT_SOURCE_CONTRACT_V1.json'
META={'integration/nomacro-science121/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
PUBLIC=set()
DISPATCH={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
OWNER={'tests/nomacro_science121/'+n for n in ['current_scope.py','verify.py','evidence.py','unchanged_fross.py','test_current_scope.py','CURRENT_SOURCE_CONTRACT_V1.json']}|{'integration/nomacro-science121/CURRENT_CUSTODY_V1.json'}

def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def blob_entry(body):return '100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
def same_json(a,b):return json.dumps(a,sort_keys=True,separators=(',',':'))==json.dumps(b,sort_keys=True,separators=(',',':'))
@lru_cache(maxsize=1)
def baseline_tree():return tree(BASE)
@lru_cache(maxsize=1)
def baseline_dispatch():return blobs(BASE,sorted(DISPATCH))
@lru_cache(maxsize=1)
def qualified_paths():return sorted(p for p in git('diff','--name-only',BASE,QUALIFIED).decode().splitlines() if p not in META|OWNER|DISPATCH)
@lru_cache(maxsize=1)
def previous_physical_dependencies():return json.loads(git('show',BASE+':tests/nomacro_science120/CURRENT_SOURCE_CONTRACT_V1.json'))['fixed_source_sha256']
@lru_cache(maxsize=1)
def fixed_source():return {**{p:v for p,v in previous_physical_dependencies().items() if p not in PUBLIC|DISPATCH},**{p:H(b) for p,b in blobs(QUALIFIED,qualified_paths()).items()}}
@lru_cache(maxsize=1)
def expected_custody():return json.loads(git('show',QUALIFIED+':integration/nomacro-science121/CURRENT_CUSTODY_V1.json'))
@lru_cache(maxsize=1)
def retained_commits():
 old=json.loads(git('show',BASE+':tests/nomacro_science120/CURRENT_SOURCE_CONTRACT_V1.json'))['retained_commits']
 selection=json.loads(git('show',QUALIFIED+':tests/nomacro_science121/SELECT_NATIVE121.json'))
 pins=expected_custody();extra=[p['data'] for p in pins.values() if isinstance(p,dict) and 'data' in p]
 previous=pins['previous_actual120_recovery'];body=git('show',previous['data']+':'+previous['path']);assert len(body)==previous['bytes'] and H(body)==previous['sha256'];record=json.loads(body)
 extra.extend(p['data'] for p in record['pins'].values() if isinstance(p,dict) and 'data' in p)
 return sorted({BASE,QUALIFIED,*old,*extra,*selection['fetch_refs']})

def insertions():
 return {
 '.github/workflows/fci-canonical.yml':[
 'if [[ -f tests/nomacro_science121/verify.py ]]; then\n            mkdir -p "$RUNNER_TEMP/modular-feedback"\n            python3 -B tests/nomacro_science121/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-science121.json"\n          el',
 '            ${{ runner.temp }}/modular-feedback/nomacro-science121.json\n'],
 '.github/workflows/fci96-fross12-postimage-preservation.yml':[
 'if [[ -f tests/nomacro_science121/verify.py ]]; then\n            python3 -B tests/nomacro_science121/unchanged_fross.py --output "$RUNNER_TEMP/science102-fross-source.json"\n          el'],
 '.github/workflows/joint-rc1-admission.yml':[
 '            /integration/nomacro-science121/*.json\n',
 "if Path('tests/nomacro_science121/verify.py').is_file():\n              commands=[['tools/solute/test_release_source_identity.py'],['tests/nomacro_science121/test_current_scope.py'],['tests/release_consolidation01/mc_controls.py','--report',str(out/'MC_CONTROLS.json')],['tests/nomacro_science121/verify.py','--output',str(out/'RESULT.json')]]\n          el"],
 'tests/nomacro_drainage/frost_publication_scope.py':[
 "    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science121/verify.py').exists():\n        import importlib.util\n        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science121/verify.py'\n        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)\n        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)\n        return owner.publication_dependencies_unchanged()\n"]}
@lru_cache(maxsize=1)
def expected_status():return json.loads(git('show',QUALIFIED+':integration/nomacro-science121/STATUS.json'))

def pending_receipt():return dict(stage='PENDING_ACTUAL_COMPOSED121_ADMISSION',baseline=BASE,whole_SWAP_energy_qualified=False,root_task_active=True)
@lru_cache(maxsize=1)
def expected_recovery():return git('show',QUALIFIED+':integration/nomacro-science121/RECOVERY.md')

def validate(now,read):
 c=json.loads(read(CONTRACT));assert c['baseline']==BASE and c['qualified_source']==QUALIFIED and c['qualified_paths']==qualified_paths()
 assert c['fixed_source_sha256']==fixed_source() and c['shared_inverse_insertions']==insertions() and c['retained_commits']==retained_commits(),'Coherent source/hash update is not qualification'
 assert same_json(c['scientific_custody'],expected_custody()) and same_json(json.loads(read('integration/nomacro-science121/CURRENT_CUSTODY_V1.json')),expected_custody())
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
 s=json.loads(read('integration/nomacro-science121/STATUS.json'));assert json.dumps(s,sort_keys=True)==json.dumps(expected_status(),sort_keys=True),'Changed scientific fact, source, role, count, type or promotion'
 assert read('integration/nomacro-science121/RECOVERY.md')==expected_recovery()
 for name in ['CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']:assert same_json(json.loads(read('integration/nomacro-science121/'+name)),pending_receipt())
 return dict(all_prior_source_input_evidence_and_closed_owners_literal_except_explicit_public_delta_and_four_inverse_dispatch_groups=True,all_qualified_current121_source_findings_and_previous115_dependencies_literal=True,two_new_optional_forward_clock_and_whole_state_SRC_units_only_no_default_kernel_or_original_native_schema_change=True,new_paths=sorted(added),whole_SWAP_energy_qualified=False)

def check():
 if os.environ.get('GITHUB_ACTIONS')=='true':
  def fetch_missing(refs):
   absent=[x for x in refs if subprocess.run(['git','cat-file','-e',x+'^{commit}'],cwd=R,capture_output=True,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}).returncode]
   if absent:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*absent],cwd=R,check=True)
  fetch_missing([BASE,QUALIFIED]);fetch_missing(retained_commits())
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace');subprocess.run(['git','merge-base','--is-ancestor',BASE,actor],cwd=R,check=True)
 paths=sorted(set(fixed_source())|DISPATCH|META|{CONTRACT,'integration/nomacro-science121/CURRENT_CUSTODY_V1.json'});bodies=blobs(actor,paths);r=validate(tree(actor),bodies.__getitem__)
 for p in ['reference','app/hybrid_water']:assert git('rev-parse',actor+':'+p)==git('rev-parse',BASE+':'+p)
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('app/hybrid_water/project_window.f90');default=[p.relative_to(R).as_posix() for p in units];old,now=baseline_tree(),tree(actor);assert len(default)==290 and all(now[p]==old[p] for p in default)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');return dict(actual_head=actor,baseline=BASE,**r,all_prior_production_src_reference_and_application_files_literal=True,new_source_finding_readers_literal_to_qualified_source=True,default_application_compile_closure_files=290,all290_default_compile_inputs_literal=True,compiler_executions=0,model_executions=0)
