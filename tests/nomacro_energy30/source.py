"""Whole predecessor entry preservation before numerical production selection."""
import json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='b40793c41081a890063c6380f4e54b3c447a6bc1'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 old,current=tree(BASE),tree('HEAD')
 for p,entry in old.items():assert current.get(p)==entry,('Old canonical entry changed',p)
 added=[]
 for p in set(current)-set(old):
  n=p.decode();assert n.startswith(('app/soil_energy30/','tests/nomacro_energy30/','integration/nomacro-energy30/')) or n=='.github/workflows/nomacro-energy30.yml',n;added.append(n)
 return dict(status='WHOLE_CANONICAL_PREDECESSOR_LITERAL_NEW_ATMOSPHERIC_PHASE_INTERFACE_ONLY',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),old_entries_preserved=len(old),new_paths=sorted(added),old_owners_replayed=False,old_owner_HEAD_projected=False,compiler_executions=0,production_model_executions=0,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
if __name__=='__main__':print(json.dumps(check()))
