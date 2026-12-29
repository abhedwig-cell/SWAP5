"""Version-fixed E43 candidate source only, no admission inferred or owner replay."""
import pathlib,subprocess,json
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='29fdd9a5f5a4ab80ba9f8967afcef44f340c0be1'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 a,b=tree(BASE),tree('HEAD');assert all(b.get(n)==v for n,v in a.items());added=[n.decode() for n in set(b)-set(a)]
 assert all(n.startswith(('tests/nomacro_energy44/','integration/nomacro-energy44/')) or n=='.github/workflows/nomacro-energy44.yml' for n in added)
 return dict(status='WHOLE_VERSION_FIXED_E43_CANDIDATE_PREDECESSOR_LITERAL_NEW_TEST_ONLY_NO_ADMISSION_INFERRED',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),old_entries_preserved=len(a),new_paths=sorted(added),old_owners_replayed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_periods_executed=0,excluded_pair_actual_selections=0)
if __name__=='__main__':print(json.dumps(check()))
