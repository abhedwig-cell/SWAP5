"""Exact whole-predecessor preservation; no predecessor-owner HEAD projection."""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='a20d2a2f62c7d7e261892d051c41a02d36c9ed64'
FILES={'app/hybrid_water/macro_public08.py','app/hybrid_water/macro_public08.f90',
 'src/adapter/mod_fmr_macropore_public_input08.f90'}
PREFIXES=('tests/macro_public08/','integration/macro-public08/')
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'})
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert not git('status','--porcelain=v1','--untracked-files=all')
 assert not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD')
 rows=git('diff','--name-status',BASE,'HEAD').decode().splitlines();added=[]
 for row in rows:
  status,name=row.split('\t');assert status=='A'and(name in FILES or name.startswith(PREFIXES)),row
  added.append(name)
 assert FILES.issubset(added)
 # These production input paths must never import test preparation/oracle state.
 for path in FILES:
  body=git('show','HEAD:'+path).lower()
  for word in (b'tests/',b'initial-context.bin',b'first-request.bin',b'509801',b'original_packet'):
   assert word not in body,(path,word)
 old=git('ls-tree','-r',BASE,'src/').splitlines()
 result=dict(status='PUBLIC08_EXACT_PREDECESSOR_SOURCE_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),baseline=BASE,
  actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),old_production_files_exact=len(old),
  added_paths=added,source_or_HEAD_projected=False,native_executions=0,compiler_executions=0,
  canonical_admitted=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False)
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
