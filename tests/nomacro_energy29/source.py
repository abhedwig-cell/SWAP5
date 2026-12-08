"""Preserve every old canonical entry; no closed owner executed at new HEAD."""
import json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='f783ec39478ed50db22899217f21ee21c130ebdc'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 old,current=tree(BASE),tree('HEAD')
 for p,entry in old.items():assert current.get(p)==entry,('Old canonical entry changed',p)
 added=[]
 for p in set(current)-set(old):
  name=p.decode();assert name.startswith(('app/soil_energy29/','tests/nomacro_energy29/','integration/nomacro-energy29/')) or name=='.github/workflows/nomacro-energy29.yml',name
  added.append(name)
 return dict(status='WHOLE_CANONICAL_PREDECESSOR_LITERAL_NEW_EXPLICIT_CONTACT_ONLY',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),old_entries_preserved=len(old),new_paths=sorted(added),old_owners_replayed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,historical_scientific_equivalence='NOT_QUALIFIED')
if __name__=='__main__':print(json.dumps(check()))
