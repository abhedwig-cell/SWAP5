"""Actual RC1+energy47 source; closed actors remain immutable history."""
import hashlib,json,os,pathlib,subprocess
from tests.nomacro_energy47.source import OPTICAL_PATCHES
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='b6002513d0d3700c5fa844f3c77fa86ff7f1b949';SCI='b0723e759cd7ce0b08be4061aa015a1caace2ab3'
FCI='.github/workflows/fci-canonical.yml';PUB='tests/nomacro_drainage/frost_publication_scope.py';RC1='.github/workflows/joint-rc1-admission.yml';PHYS='src/process/mod_bare_atmosphere_soil45.f90'
HOOK='if [[ -f tests/nomacro_energy47/verify.py ]]; then\n            mkdir -p "$RUNNER_TEMP/modular-feedback"\n            python3 -B tests/nomacro_energy47/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy47.json"\n          el'
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy47.json\n'
PUBHOOK="    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy47/verify.py').exists():\n        import importlib.util\n        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy47/verify.py'\n        spec=importlib.util.spec_from_file_location('energy47_actual_current_scope',path)\n        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)\n        return owner.publication_dependencies_unchanged()\n"
RC1HOOK="          if Path('tests/nomacro_energy47/verify.py').is_file():\n              commands=[['tools/solute/test_release_source_identity.py'],['tests/nomacro_energy47/test_current_scope.py'],['tests/release_consolidation01/mc_controls.py','--report',str(out/'MC_CONTROLS.json')],['tests/nomacro_energy47/verify.py','--output',str(out/'RESULT.json')]]\n"
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,name):return git('cat-file','blob',ref+':'+name)
def tree(ref):return {n.decode():h.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for h,n in[row.split(b'\t',1)]}
def row_for(body,row):
 words=row.split();assert words[:2]==['100644','blob'];return '100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
def validate(current,read):
 old=tree(BASE);science=tree(SCI)
 for name,row in old.items():
  assert name in current,('Missing canonical path',name)
  if name==PHYS:
   assert current[name]==science[name];expected=blob(BASE,name).decode()
   for a,b in OPTICAL_PATCHES:assert expected.count(a)==1;expected=expected.replace(a,b)
   assert read(name)==expected.encode()
  elif name in [FCI,PUB,RC1]:
   body=read(name);assert current[name]==row_for(body,current[name]);prior=blob(BASE,name)
   if name==FCI:
    assert body.count(HOOK.encode())==body.count(ARTIFACT.encode())==1;body=body.replace(HOOK.encode(),b'',1).replace(ARTIFACT.encode(),b'',1)
   else:
    hook=(PUBHOOK if name==PUB else RC1HOOK).encode();assert body.count(hook)==1;body=body.replace(hook,b'',1)
   assert body==prior,('Changed previous canonical routing or controls',name)
  else:assert current[name]==row,('Changed previous canonical entry',name)
 added=[]
 for name in set(current)-set(old):
  assert name.startswith(('app/soil_energy47/','tests/nomacro_energy47/','integration/nomacro-energy47/')) or name=='.github/workflows/nomacro-energy47.yml',('Unreviewed source addition',name);added.append(name)
 return dict(old_entries=len(old),new_paths=sorted(added))
def check():
 # Actions source clones may be shallow and omit detached genuine actors/data.
 # Fetch only immutable object identities, never project or substitute HEAD.
 if os.environ.get('GITHUB_ACTIONS')=='true':
  pins=[BASE,SCI,'c1806b4e680f71af3acf626753fd670378961dd4','48e62153114bf83bcec4181ca50bc1a482617845','8b5b47a43e295f2da100ad7eca6fcc3d0de2f700','f425db2dd6382e1ee762119528fa4a67d3ca82c2','aa25a5dc29843db51708654da24a589beab214d9','56c4f3ae7331edf5f719acb6d022a476cea79578','7c7102789e141702855393d95e1b36f09bff7e39','f1eb5b1aa6f9ee5312f12b372033847fce35bfd4','380bc3cd1e3ac040c0a3ec3a06fb2ad5532fe9db','e9c2cb77ddbabb9fee23c05fe777c8f1990facf4','0f33fc864bba6e7ead625ad5ca92651121376a24']
  missing=[p for p in pins if subprocess.run(['git','cat-file','-e',p+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:
   env=dict(os.environ);env.pop('GIT_NO_LAZY_FETCH',None);subprocess.check_call(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,env=env)
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace');git('merge-base','--is-ancestor',BASE,'HEAD');summary=validate(tree('HEAD'),lambda p:blob('HEAD',p))
 return dict(status='ACTUAL_RC1_CANONICAL_LITERAL_EXCEPT_EXACT_OPTICAL_POLICY_AND_THREE_REVERSIBLE_CURRENT_OWNER_ROUTES',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),**summary,old_closed_owner_HEAD_projected=False,old_closed_owner_executed=False,all_original_MC_and_source_identity_controls_preserved=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
