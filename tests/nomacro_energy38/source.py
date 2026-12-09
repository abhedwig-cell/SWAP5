"""Pre-admission scientific fixture preserves actual qualified E37 candidate source."""
import pathlib,subprocess,json
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='fd53ae9ddbd184e1f8a4ee5e9f4f5c8878046309'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 a,b=tree(BASE),tree('HEAD');assert all(b.get(n)==v for n,v in a.items())
 added=[n.decode() for n in set(b)-set(a)];assert all(n.startswith(('tests/nomacro_energy38/','integration/nomacro-energy38/')) or n=='.github/workflows/nomacro-energy38.yml' for n in added)
 return dict(status='ACTUAL_QUALIFIED_E37_CANDIDATE_SOURCE_LITERAL_ONLY_ADDITIVE_TEST_FIXTURE',actual_head=git('rev-parse','HEAD').decode().strip(),actual_qualified_candidate=BASE,canonical_admission_not_inferred=True,old_entries_preserved=len(a),new_paths=sorted(added),old_owners_replayed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
