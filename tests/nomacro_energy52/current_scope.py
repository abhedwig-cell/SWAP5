"""Current composed E52 source boundary; old admitted bodies remain literal."""
import hashlib,os,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='91a05dcf47b9b12301f066f0843cd722056e4cb1';SCI='5a6cca5101a367dc150415be4cdf028b88e595eb'
FCI='.github/workflows/fci-canonical.yml';PUB='tests/nomacro_drainage/frost_publication_scope.py';RC1='.github/workflows/joint-rc1-admission.yml'
HOOK='if [[ -f tests/nomacro_energy52/verify.py ]]; then\n            mkdir -p "$RUNNER_TEMP/modular-feedback"\n            python3 -B tests/nomacro_energy52/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy52.json"\n          el'
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy52.json\n'
PUBHOOK="    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy52/verify.py').exists():\n        import importlib.util\n        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy52/verify.py'\n        spec=importlib.util.spec_from_file_location('energy52_actual_current_scope',path)\n        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)\n        return owner.publication_dependencies_unchanged()\n"
RC1HOOK="if Path('tests/nomacro_energy52/verify.py').is_file():\n              commands=[['tools/solute/test_release_source_identity.py'],['tests/nomacro_energy52/test_current_scope.py'],['tests/release_consolidation01/mc_controls.py','--report',str(out/'MC_CONTROLS.json')],['tests/nomacro_energy52/verify.py','--output',str(out/'RESULT.json')]]\n          el"
PINS=['7bb388648b9f44b33da4c938d23cc712e7bf02b8', 'f9bdb9d8fdd18deda2f489cbde9fe2e4febd687e', 'f9a441ce68b22d818f015d01be228c0b5db89ec1', '6d1a418ab31caa6b585555ebe229949cbd150aa0', '2abf900caca772594430cb2dbf78c8d22d8f7aa4', 'ac90176933263aee7af2af0f23cc3c0256747947', '8f561c1cecdb0a2cb51f0b7a88f79e0dc4b0dd48', '97795f061b6b7b310ea0727a49289d8d17d6f4a4', '9626dbf9f641d8d0aef1f91c911c526cf464983b', '124228af6f8b474684e6f7516023242eae2e3d9d', '42922c03ed4b900560a04d3e648d1bd186eb55d8', '2213abea6633fb591f7e2745def1695195586879', '16ed515296423aa91e2efc11a2f36cdda643c7e0', 'd3bc8245cd0ee74d1d8e6d7999d4b65e3fefa148', 'dd0ee08d0dd946ec3cc93a39e375e5980b2664ff', 'c97b1af4b779a62521b489a83cbfbdcfffc418bb', '9ecdb864401d8ed227323babb30c25fb933d0d7a', '376e2081daa390b6933fe3b5f23f3ad91df155a4', 'b0723e759cd7ce0b08be4061aa015a1caace2ab3']
PINS += ['87ae2ecb690497088b19fc9ff2b67ad4a9599ed4', '52d36011d2e02e8df514588732efc8d50a383f73', '33536d82a44602aca79387e5d0e4be3f155d3c53', '640dea047e90723e306b4fa57e95d8483dd346f6', '778bf3ebbb261b39f1627a7c438cb48a2c5ff510', '23edc6e1023e0f631b00dae4dcbfe3703eb839f8', '68d1fd482730dbad5456e10ca6cfcb06d9d525eb', '18e367a91b15a3644353db797aabf73d49c8b701', '313fd9df95c00873d4f885f98fa27bc8f6539dc0', 'dbc1efc2b15fa59db38473dea4e071cfa84f72b8']

PINS += ['f148ae3e17c5fb443353cb293dccaeaceb0dcf8c', '927c1d4ccd5ab5885d30e33e6af9b32519c5baa2', '7c1c7f41f852255cc2276f9cb93327d9fbd93055', 'ec580abd7e10532d74faec11f4a1701e36665354']
PINS += ['5476bb991ea392778a8204a0bfd1eeba378b5076', 'bce38ccbc1e49a6ef771f0fb1e7afea2981d3c60', '6d58a45b46af450bd6f0d909f95c1ecd4ac69333', '21a7c25b1f117c11925cdd8ff9aa7dfc5cd9c0a7', '1ef2b02d858ce2ed85b25734ca9e887911348c94', 'd276533e1decdcaad8975eda73dcc387429e4d6a', '5d80af6ba3ab4a03bed2dcb488832d11e2af7caf', '27d33a5e79f97e610aff2f7981db362eef005421', '0294a6b33c5383ef7c468563202226dd8516fb03', 'df616698fb75ad8a514ae7a34c3907f1b661d12c', '165598b1011ac76fa9b62b5630e43cd83e4c8668', 'dbd0916f683a1307139cc1d6d1008d18aff80a3c', '381f68f6b1e528cf54e3e9f49ecfbfeaf99aaef5', '53e0f6b2f871a3cdbf2961ebefab2ea743e64009']
PINS += ['91a05dcf47b9b12301f066f0843cd722056e4cb1', '5a6cca5101a367dc150415be4cdf028b88e595eb', 'c43c91ab311001d7acbc28550a9b06fd2e19e017', '7e6b5b98666988e9001a7de839e2fc16b6ceec3a', '0780aef07e753c6e8842e704bc211f3ea39bf921', 'bbad2b6a9faa629100659407421f292c31e3dadb', 'b488b39acf365a54e43f3fe1764042235a83919c', '6dd2bd710172d4166fdbb22cdc13d31d02a06ccb', '86a32800548082f0a815d072ce83fcea112724d5']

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
 for name in added:assert name in ['src/process/mod_terminal_explicit_soil52.f90','.github/workflows/nomacro-energy52.yml']or name.startswith(('tests/nomacro_energy52/','app/soil_energy52/','integration/nomacro-energy52/')),('Unreviewed capability addition',name)
 return dict(old_entries=len(old),new_paths=added,all_old_SRC_and_app_and_closed_owner_bodies_literal=True,only_three_reversible_new_dispatch_hooks=True)
def check():
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[p for p in PINS if subprocess.run(['git','cat-file','-e',p+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:
   env=dict(os.environ);env.pop('GIT_NO_LAZY_FETCH',None);subprocess.check_call(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,env=env)
 assert not git('status','--porcelain=v1','--untracked-files=all')and not git('for-each-ref','--format=%(refname)','refs/replace');git('merge-base','--is-ancestor',BASE,'HEAD');summary=validate(tree('HEAD'),lambda p:blob('HEAD',p));return dict(status='ACTUAL_CLOSED_E51_LITERAL_NEW_PARTIAL_TERMINAL_BARE_TRUE_FULL_EXTERIOR_FIFTEEN_PRIMARY_CAPABILITY_AND_THREE_REVERSIBLE_OWNER_ROUTES',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),**summary,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
