"""Current predecessor literal; only new explicit phase/soil contact paths."""
import json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='06e788dcc812b5b30c6b7c30a916055ffc51e9a2'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 old,current=tree(BASE),tree('HEAD')
 for p,entry in old.items():assert current.get(p)==entry,('Old entry changed',p)
 added=[]
 for p in set(current)-set(old):
  name=p.decode();assert name.startswith(('tests/nomacro_energy32/','integration/nomacro-energy32/')) or name in ('src/process/mod_phase_soil_contact32.f90','.github/workflows/nomacro-energy32.yml'),name;added.append(name)
 return dict(status='WHOLE_CANONICAL_PREDECESSOR_LITERAL_NEW_EXPLICIT_PHASE_SOIL_CONTACT_ONLY',actual_head=git('rev-parse','HEAD').decode().strip(),baseline=BASE,old_entries_preserved=len(old),new_paths=sorted(added),old_owner_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,historical_scientific_equivalence='NOT_QUALIFIED')
if __name__=='__main__':print(json.dumps(check()))
