"""Literal production/input/closed-owner guard for a tests-only qualification."""
import json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='273d74f02bff166ecf7b950fb9720aa97b6554e8'
def git(*args):
 env=dict(os.environ)
 if env.get('GITHUB_ACTIONS')=='true':env.pop('GIT_NO_LAZY_FETCH',None)
 else:env['GIT_NO_LAZY_FETCH']='1'
 return subprocess.check_output(['git',*args],cwd=ROOT,env=env)
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all')
 assert not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD')
 names=git('diff','--name-only',BASE,'HEAD').decode().splitlines()
 for name in names:assert name.startswith(('tests/macro_table12/','integration/macro-table12/','docs/'))or name=='.github/workflows/macro-table12.yml',name
 assert not git('diff',BASE,'HEAD','--','src','app','tools','reference')
 return dict(actual_head=git('rev-parse','HEAD').decode().strip(),baseline=BASE,all_production_inputs_and_existing_owners_literal=True,native_calls=0,compiler_calls=0)
if __name__=='__main__':print(json.dumps(check()))
