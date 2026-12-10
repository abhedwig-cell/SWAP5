"""Literal current baseline plus the two declared publication changes."""
import json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='5ca5a454483a906f0616bac389a0f50e91895a28'
PRODUCTION=('app/hybrid_water/macro_crop09.f90','app/hybrid_water/macro_crop09_run.py')
def git(*args):
 return subprocess.check_output(['git',*args],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'})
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
 return dict(actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,production_seal=seal['commit'],all_src_reference_and_closed_crop_owner_literal=True,native_calls=0,compiler_calls=0)
if __name__=='__main__':print(json.dumps(check(),indent=2))
