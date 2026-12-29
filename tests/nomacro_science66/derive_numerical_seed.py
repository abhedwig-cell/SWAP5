"""One shared implementation, explicit opt-in seed; inverse recovers old bytes."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='8602b57dcb9e57aca0f8bd36c67bcfce3b31f580'
P='src/process/mod_surface_gas_energy63.f90'
old=subprocess.check_output(['git','show',BASE+':'+P],cwd=ROOT).decode()
edits=[]
def change(s,a,b):
 assert s.count(a)==1,(a,s.count(a))
 edits.append(dict(before=a,after=b));return s.replace(a,b)
decl='''  type(surface_gas63_context_t),intent(in)::c
  type(surface_gas63_state_t),intent(in)::s
  type(surface_gas63_interval_t),intent(in)::interval
  type(surface_gas63_water_t),intent(in)::water
  type(surface_gas63_forcing_t),intent(in)::f
  type(surface_gas63_numerics_t),intent(in)::n
  type(surface_gas63_trial_t),intent(out)::out
'''
wrappers=''' subroutine trial_surface_gas63(c,s,interval,water,f,n,out)
'''+decl+'''  call trial_surface_gas63_impl(c,s,interval,water,f,n,out,.false.,0d0)
 end subroutine
 subroutine trial_surface_gas63_with_guess(c,s,interval,water,f,n,guess_C,out)
'''+decl+'''  real(real64),intent(in)::guess_C
  call trial_surface_gas63_impl(c,s,interval,water,f,n,out,.true.,guess_C)
 end subroutine
'''
s=change(old,' public::observe_surface_gas63_child\n',' public::observe_surface_gas63_child\n public::trial_surface_gas63_with_guess\n')
s=change(s,' subroutine trial_surface_gas63(c,s,interval,water,f,n,out)\n'+decl,wrappers+' subroutine trial_surface_gas63_impl(c,s,interval,water,f,n,out,use_guess,guess_C)\n'+decl+'''  logical,intent(in)::use_guess
  real(real64),intent(in)::guess_C
''')
anchor='  guess=t0;surface_guess=0;if(s%surface%temperature_available)surface_guess=s%surface%water%temperature\n'
s=change(s,anchor,anchor+'''  ! Execution policy only: an empty surface still has no physical temperature.
  if(use_guess)then
   if(.not.ieee_is_finite(guess_C))return
   if(s%surface%temperature_available.or.s%surface%water%liquid/=0.or.s%surface%water%ice/=0.or.f%rain<=0)return
   if(guess_C<c%p%surface%tmin.or.guess_C>c%p%surface%tmax)return
   surface_guess=guess_C
  endif
''')
anchor='   guess=guess+n%relaxation*(tnew-guess);surface_guess=surface_guess+n%relaxation*(used-surface_guess)\n'
s=change(s,anchor,anchor+'''   ! The explicit seed route damps only the low-inventory surface fixed point.
   if(use_guess)guess=tnew
''')
inverse=s
for e in reversed(edits):
 assert inverse.count(e['after'])==1
 inverse=inverse.replace(e['after'],e['before'])
assert inverse==old
(ROOT/P).write_bytes(s.encode())
(Path(__file__).with_name('NUMERICAL_SEED_DERIVATION_V1.json')).write_text(json.dumps(dict(baseline=BASE,path=P,original_sha256=hashlib.sha256(old.encode()).hexdigest(),new_sha256=hashlib.sha256(s.encode()).hexdigest(),inverse_exact=True,edits=edits),indent=2)+'\n')
