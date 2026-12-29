"""New separate atmospheric closure preserves every actual old canonical entry."""
import pathlib,subprocess,json
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='c30811377e6c95f6e66d2f31257eb2197297a46c'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 a,b=tree(BASE),tree('HEAD');assert all(b.get(n)==v for n,v in a.items());added=[n.decode() for n in set(b)-set(a)]
 assert all(n.startswith(('tests/nomacro_energy43/','integration/nomacro-energy43/','app/soil_energy43/')) or n in ['.github/workflows/nomacro-energy43.yml'] for n in added)
 return dict(status='WHOLE_ACTUAL_CANONICAL_PREDECESSOR_LITERAL_NEW_EXPLICIT_ATMOSPHERIC_COMPONENT_ONLY',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),old_entries_preserved=len(a),new_paths=sorted(added),old_owners_replayed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_periods_executed=0,excluded_pair_actual_selections=0)
