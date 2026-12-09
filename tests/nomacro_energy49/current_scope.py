"""Current composed E49 source boundary; old admitted bodies remain literal."""
import hashlib,os,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='7bb388648b9f44b33da4c938d23cc712e7bf02b8';SCI='f9bdb9d8fdd18deda2f489cbde9fe2e4febd687e'
FCI='.github/workflows/fci-canonical.yml';PUB='tests/nomacro_drainage/frost_publication_scope.py';RC1='.github/workflows/joint-rc1-admission.yml'
HOOK='if [[ -f tests/nomacro_energy49/verify.py ]]; then\n            mkdir -p "$RUNNER_TEMP/modular-feedback"\n            python3 -B tests/nomacro_energy49/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy49.json"\n          el'
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy49.json\n'
PUBHOOK="    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy49/verify.py').exists():\n        import importlib.util\n        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy49/verify.py'\n        spec=importlib.util.spec_from_file_location('energy49_actual_current_scope',path)\n        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)\n        return owner.publication_dependencies_unchanged()\n"
RC1HOOK="if Path('tests/nomacro_energy49/verify.py').is_file():\n              commands=[['tools/solute/test_release_source_identity.py'],['tests/nomacro_energy49/test_current_scope.py'],['tests/release_consolidation01/mc_controls.py','--report',str(out/'MC_CONTROLS.json')],['tests/nomacro_energy49/verify.py','--output',str(out/'RESULT.json')]]\n          el"
PINS=['7bb388648b9f44b33da4c938d23cc712e7bf02b8', 'f9bdb9d8fdd18deda2f489cbde9fe2e4febd687e', 'f9a441ce68b22d818f015d01be228c0b5db89ec1', '6d1a418ab31caa6b585555ebe229949cbd150aa0', '2abf900caca772594430cb2dbf78c8d22d8f7aa4', 'ac90176933263aee7af2af0f23cc3c0256747947', '8f561c1cecdb0a2cb51f0b7a88f79e0dc4b0dd48', '97795f061b6b7b310ea0727a49289d8d17d6f4a4', '9626dbf9f641d8d0aef1f91c911c526cf464983b', '124228af6f8b474684e6f7516023242eae2e3d9d', '42922c03ed4b900560a04d3e648d1bd186eb55d8', '2213abea6633fb591f7e2745def1695195586879', '16ed515296423aa91e2efc11a2f36cdda643c7e0', 'd3bc8245cd0ee74d1d8e6d7999d4b65e3fefa148', 'dd0ee08d0dd946ec3cc93a39e375e5980b2664ff', 'c97b1af4b779a62521b489a83cbfbdcfffc418bb', '9ecdb864401d8ed227323babb30c25fb933d0d7a', '376e2081daa390b6933fe3b5f23f3ad91df155a4', 'b0723e759cd7ce0b08be4061aa015a1caace2ab3']
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,name):return git('cat-file','blob',ref+':'+name)
def tree(ref):return{n.decode():h.decode()for r in git('ls-tree','-r','-z',ref).split(b'\0')if r for h,n in[r.split(b'\t',1)]}
def row_for(b):return'100644 blob '+hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def validate(current,read):
 old=tree(BASE)
 for name,row in old.items():
  if name in [FCI,PUB,RC1]:
   b=read(name);assert current[name]==row_for(b)
   if name==FCI:
    assert b.count(HOOK.encode())==b.count(ARTIFACT.encode())==1;b=b.replace(HOOK.encode(),b'',1).replace(ARTIFACT.encode(),b'',1)
   else:
    hook=(PUBHOOK if name==PUB else RC1HOOK).encode();assert b.count(hook)==1;b=b.replace(hook,b'',1)
   assert b==blob(BASE,name),('Changed admitted routing or controls',name)
  else:assert current.get(name)==row,('Changed admitted canonical source or evidence',name)
 added=sorted(set(current)-set(old))
 for name in added:assert name in ['src/process/mod_terminal_liquid_soil49.f90','.github/workflows/nomacro-energy49.yml']or name.startswith(('tests/nomacro_energy49/','app/soil_energy49/','integration/nomacro-energy49/')),('Unreviewed capability addition',name)
 return dict(old_entries=len(old),new_paths=added,all_old_SRC_and_app_and_closed_owner_bodies_literal=True,only_three_reversible_new_dispatch_hooks=True)
def check():
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[p for p in PINS if subprocess.run(['git','cat-file','-e',p+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:
   env=dict(os.environ);env.pop('GIT_NO_LAZY_FETCH',None);subprocess.check_call(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,env=env)
 assert not git('status','--porcelain=v1','--untracked-files=all')and not git('for-each-ref','--format=%(refname)','refs/replace');git('merge-base','--is-ancestor',BASE,'HEAD');summary=validate(tree('HEAD'),lambda p:blob('HEAD',p));return dict(status='ACTUAL_CLOSED_E48_LITERAL_NEW_INTERNAL_LIQUID_SOIL_FULL_ENERGY_CAPABILITY_AND_THREE_REVERSIBLE_OWNER_ROUTES',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),**summary,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
