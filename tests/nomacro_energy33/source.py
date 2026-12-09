"""Literal old production/owners; only explicitly new open-phase paths allowed."""
import json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='19b950d208f674a85ae95ff00add3cda534591c9'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 old,current=tree(BASE),tree('HEAD')
 for p,entry in old.items():assert current.get(p)==entry,('Old entry changed',p)
 added=[]
 for p in set(current)-set(old):
  name=p.decode();assert name.startswith(('tests/nomacro_energy33/','integration/nomacro-energy33/')) or name in ('.github/workflows/nomacro-energy33.yml','src/process/mod_open_water_phase33.f90'),name
  added.append(name)
 return dict(status='ALL_PREDECESSOR_PRODUCTION_DEFAULTS_CLOSED_OWNERS_LITERAL',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),old_entries_preserved=len(old),new_paths=sorted(added),old_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,historical_scientific_equivalence='NOT_QUALIFIED')
if __name__=='__main__':print(json.dumps(check()))
