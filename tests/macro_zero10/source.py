"""Literal current baseline plus the two declared publication changes."""
import json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='5ca5a454483a906f0616bac389a0f50e91895a28'
PRODUCTION=('app/hybrid_water/macro_crop09.f90','app/hybrid_water/macro_crop09_run.py')
FCI='.github/workflows/fci-canonical.yml'
PUB='tests/nomacro_drainage/frost_publication_scope.py'
FCI_OLD='          if [[ -f tests/nomacro_science53/verify.py ]]; then'
FCI_HOOK='''          if [[ -f tests/macro_zero10/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/macro_zero10/verify.py --output "$RUNNER_TEMP/modular-feedback/macro-zero10.json"
          el'''
FCI_ARTIFACT='            ${{ runner.temp }}/modular-feedback/macro-zero10.json\n'
PREFLIGHT_OLD='              python3 -B tests/macro_crop09/selection_gate.py "$SWAP5_TEST_SELECTION_RECORD"'
PREFLIGHT_NEW='              python3 -B tests/macro_zero10/selection_gate.py "$SWAP5_TEST_SELECTION_RECORD"'
PUB_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/macro_zero10/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/macro_zero10/verify.py'
        spec=importlib.util.spec_from_file_location('macro_zero10_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
def git(*args):
 env=dict(os.environ)
 if env.get('GITHUB_ACTIONS')=='true':env.pop('GIT_NO_LAZY_FETCH',None)
 else:env['GIT_NO_LAZY_FETCH']='1'
 return subprocess.check_output(['git',*args],cwd=ROOT,env=env)
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all')
 assert not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD')
 assert not git('diff','--name-only',BASE,'HEAD','--','src','reference','tests/macro_crop09'), 'Closed physics/input/evidence owner changed'
 seal=json.loads((ROOT/'integration/macro-zero10/PRODUCTION.json').read_text())
 for name in PRODUCTION:assert git('cat-file','blob','HEAD:'+name)==git('cat-file','blob',seal['commit']+':'+name),name
 allowed=(*PRODUCTION,'.github/workflows/macro-zero10.yml','.github/workflows/fci-canonical.yml','tests/nomacro_drainage/frost_publication_scope.py')
 for name in git('diff','--name-only',BASE,'HEAD').decode().splitlines():
  assert name in allowed or name.startswith(('tests/macro_zero10/','integration/macro-zero10/','docs/')),name
 for name in (FCI,PUB):
  body=git('cat-file','blob','HEAD:'+name).decode()
  if name==FCI:
   hook=FCI_HOOK+FCI_OLD[10:];assert body.count(hook)==1 and body.count(FCI_ARTIFACT)==1 and body.count(PREFLIGHT_NEW)==1
   body=body.replace(hook,FCI_OLD,1).replace(FCI_ARTIFACT,'',1).replace(PREFLIGHT_NEW,PREFLIGHT_OLD,1)
  else:assert body.count(PUB_HOOK)==1;body=body.replace(PUB_HOOK,'',1)
  assert body.encode()==git('cat-file','blob',BASE+':'+name),('Successor hook inverse differs',name)
 return dict(actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,production_seal=seal['commit'],all_src_reference_and_closed_crop_owner_literal=True,native_calls=0,compiler_calls=0)
if __name__=='__main__':print(json.dumps(check(),indent=2))
