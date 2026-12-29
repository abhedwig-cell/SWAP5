"""New separate atmospheric closure preserves every actual old canonical entry."""
import pathlib,subprocess,json
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='f210a0be036d0de355a23b9c83a6df824e29dd22'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 a,b=tree(BASE),tree('HEAD');assert all(b.get(n)==v for n,v in a.items());added=[n.decode() for n in set(b)-set(a)]
 assert all(n.startswith(('tests/nomacro_energy39/','integration/nomacro-energy39/')) or n in ['src/process/mod_atmosphere_phase_soil39.f90','.github/workflows/nomacro-energy39.yml'] for n in added)
 return dict(status='WHOLE_ACTUAL_CANONICAL_PREDECESSOR_LITERAL_NEW_EXPLICIT_ATMOSPHERIC_COMPONENT_ONLY',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),old_entries_preserved=len(a),new_paths=sorted(added),old_owners_replayed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_periods_executed=0,excluded_pair_actual_selections=0)
