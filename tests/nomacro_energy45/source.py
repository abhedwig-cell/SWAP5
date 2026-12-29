"""Literal actual E44 candidate tree; no admission projected to a new source."""
import pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='808208eabf91008b406570ce5be60fdbf4e2c15c'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {n:h for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for h,n in [row.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 a,b=tree(BASE),tree('HEAD');assert all(b.get(n)==v for n,v in a.items());added=[n.decode() for n in set(b)-set(a)]
 assert all(n.startswith(('tests/nomacro_energy45/','integration/nomacro-energy45/')) or n in ['src/process/mod_bare_atmosphere_soil45.f90','.github/workflows/nomacro-energy45.yml'] for n in added)
 return dict(status='ACTUAL_E44_CANDIDATE_TREE_LITERAL_NEW_PURE_BARE_ATMOSPHERE_ONLY',actual_source=git('rev-parse','HEAD').decode().strip(),baseline=BASE,baseline_role='ACTUAL_CANDIDATE_NOT_FORMAL_ADMISSION',old_entries_preserved=len(a),new_paths=sorted(added),old_owners_replayed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_periods_executed=0,excluded_pair_actual_selections=0)
