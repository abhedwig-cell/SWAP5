"""New separate atmospheric closure preserves every actual old canonical entry."""
import pathlib,subprocess,json
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='1b3da3b779fc8cec13f6a44953745f5178d7ccf9'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 a,b=tree(BASE),tree('HEAD');assert all(b.get(n)==v for n,v in a.items());added=[n.decode() for n in set(b)-set(a)]
 assert all(n.startswith(('tests/nomacro_energy41/','integration/nomacro-energy41/')) or n in ['src/process/mod_atmosphere_phase_soil39.f90','.github/workflows/nomacro-energy41.yml'] for n in added)
 return dict(status='WHOLE_VERSION_FIXED_E40_CANDIDATE_PREDECESSOR_LITERAL_NEW_TEST_ONLY_NO_ADMISSION_INFERRED',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),old_entries_preserved=len(a),new_paths=sorted(added),old_owners_replayed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_periods_executed=0,excluded_pair_actual_selections=0)
