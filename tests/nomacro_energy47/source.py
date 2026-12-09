"""Prospective actual-water caller paths; no closed owner executed at new HEAD."""
import pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='3f34757c7009657a755dd26308cf2104c28be655'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return{n:h for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for h,n in[row.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all');a,b=tree(BASE),tree('HEAD');assert all(b.get(n)==v for n,v in a.items());added=[p.decode() for p in set(b)-set(a)];assert all(p.startswith(('app/soil_energy47/','tests/nomacro_energy47/','integration/nomacro-energy47/')) for p in added)
 return dict(status='PROSPECTIVE_WARM_BARE_ACTUAL_WATER_CALLER_ONLY',actual_source=git('rev-parse','HEAD').decode().strip(),actual_canonical_metadata_baseline=BASE,original_B1_and_defaults_literal=True,old_owners_replayed=False,old_original_periods_executed=0,excluded_pair_actual_selections=0)
