"""Prospective actual-water caller paths; no closed owner executed at new HEAD."""
import pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='3f34757c7009657a755dd26308cf2104c28be655'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return{n:h for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for h,n in[row.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all');a,b=tree(BASE),tree('HEAD');shared=b'src/process/mod_bare_atmosphere_soil45.f90';assert all(b.get(n)==v for n,v in a.items() if n!=shared);expected=git('cat-file','blob',BASE+':'+shared.decode()).decode()
 for old,new in OPTICAL_PATCHES:
  assert expected.count(old)==1;expected=expected.replace(old,new)
 assert git('cat-file','blob','HEAD:'+shared.decode()).decode()==expected
 added=[p.decode() for p in set(b)-set(a)];assert all(p.startswith(('app/soil_energy47/','tests/nomacro_energy47/','integration/nomacro-energy47/')) or p=='.github/workflows/nomacro-energy47.yml' for p in added)
 return dict(status='PROSPECTIVE_WARM_BARE_ACTUAL_WATER_CALLER_ONLY',actual_source=git('rev-parse','HEAD').decode().strip(),actual_canonical_metadata_baseline=BASE,original_B1_and_defaults_literal=True,old_owners_replayed=False,old_original_periods_executed=0,excluded_pair_actual_selections=0)

OPTICAL_PATCHES=[(' subroutine trial_bare_atmosphere45(r,water,atmos,out,observer)', ' subroutine trial_bare_atmosphere45(r,water,atmos,out,observer,optical_target_j_m2)'), ('  procedure(bare_atmosphere45_observer_t),optional::observer', '  procedure(bare_atmosphere45_observer_t),optional::observer\n  real(real128),intent(in),optional::optical_target_j_m2\n  real(real128)::target'), ('  out=bare_atmosphere45_result_t();available=.false.;best_score=huge(1.0_real128)', '  out=bare_atmosphere45_result_t();available=.false.;best_score=huge(1.0_real128)\n  target=ATM_LIMIT/16\n  if(present(optical_target_j_m2))then\n   if(.not.ieee_is_finite(optical_target_j_m2))return\n   if(optical_target_j_m2<=0.or.optical_target_j_m2>target)return\n   target=optical_target_j_m2\n  endif'), ('    if(best_score<=ATM_LIMIT/16)exit', '    if(best_score<=target)exit'), ('  if(.not.available.or.best_score>ATM_LIMIT)return', '  if(.not.available.or.best_score>ATM_LIMIT)return\n  if(present(optical_target_j_m2))then\n   if(best_score>target)return\n  endif')]
