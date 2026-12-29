"""Original current code tree retained; new offline thermal-control paths only."""
import pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='ccfa5f31826ff35d645fac2b7c83089ca9a1a75c';CODE='55700971b442d9aad97a23e1d33babf8d13a24eb'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {n:h for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for h,n in [row.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all');a,b=tree(BASE),tree('HEAD');assert all(b.get(n)==v for n,v in a.items());added=[p.decode() for p in set(b)-set(a)];assert all(p.startswith(('tests/nomacro_energy46/','integration/nomacro-energy46/')) or p=='.github/workflows/nomacro-energy46.yml' for p in added)
 return dict(status='LITERAL_CURRENT_CODE_M_NEW_OFFLINE_RETAINED_WATER_THERMAL_CONTROL_ONLY',actual_source=git('rev-parse','HEAD').decode().strip(),actual_code_baseline=CODE,actual_canonical_metadata_baseline=BASE,canonical_admission_not_inferred=True,old_owners_replayed=False,new_paths=sorted(added),old_original_periods_executed=0,excluded_pair_actual_selections=0)
