"""Frozen-copy numerical retry for cancellation in pure-branch PW31 input.

Original FULL trial is always first. One fresh retry may replace only an
evaluated E13 ENERGY refusal after successful native PW31. No mass threshold,
heat adjustment, source change, or alternate equation of state is introduced.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1:raise ValueError(('pure branch anchor',a[:100],s.count(a)))
    return s.replace(a,b,1)

def patch_pool(path):
    p=Path(path).absolute()
    if p.is_symlink() or p.is_junction() or p.stat().st_nlink!=1:raise ValueError('independent source copy required')
    if any((a/'.git').exists() or a.is_symlink() or a.is_junction() for a in p.parents):raise ValueError('Git/linked source refused')
    raw=p.read_bytes();nl='\r\n' if b'\r\n'in raw else '\n';s=raw.decode().replace('\r\n','\n')
    s=once(s,' type,public::b2_phase_pool_parameters_t\n',' type,public::b2_phase_pool_parameters_t\n  logical::numerical_pure_branch_retry=.false.\n')
    a=' subroutine trial_b2_surface_phase_pool_impl(p,s,f,o,material_context,numerical_probe)\n'
    dispatcher=''' subroutine trial_b2_surface_phase_pool_impl(p,s,f,o,material_context,numerical_probe)
  type(b2_phase_pool_probe_t),optional,intent(out)::numerical_probe
  type(b2_pool_material_context_t),optional,intent(in)::material_context
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_phase_pool_state_t),intent(in)::s
  type(b2_phase_pool_forcing_t),intent(in)::f
  type(b2_phase_pool_result_t),intent(out)::o
  type(b2_phase_pool_result_t)::retry
  ! Default/probe arithmetic and admission remain the original native body.
  call trial_b2_surface_phase_pool_body(p,s,f,o,material_context,numerical_probe)
  if(present(numerical_probe))return
  if(.not.p%numerical_pure_branch_retry)return
  if(o%produced.or.o%status/=B2_POOL_ENERGY.or.o%native_status/=0)return
  if(.not.o%ledger%evaluated.or.o%ledger%status/=PE_ENERGY)return
  ! One local transaction, from the SAME S0 and forcing. No failed receipt is
  ! edited or used as a physical base; private body recomputes total_t itself.
  call trial_b2_surface_phase_pool_body(p,s,f,retry,material_context,stable_pure_energy=.true.)
  if(retry%produced)o=retry
 end subroutine
 subroutine trial_b2_surface_phase_pool_body(p,s,f,o,material_context,numerical_probe,stable_pure_energy)
'''
    s=once(s,a,dispatcher)
    start=s.index(' subroutine trial_b2_surface_phase_pool_body(')
    a='  type(b2_phase_pool_probe_t),optional,intent(out)::numerical_probe\n'
    body=s[start:];body=once(body,a,a+'  logical,optional,intent(in)::stable_pure_energy\n');s=s[:start]+body
    a='  hv=h(2,t);energy=target-real(ev,real128)*hv\n'
    addition='''  ! OPERATIONAL_PURE_BRANCH_ENERGY_RETRY: same native EOS, same
  ! well-conditioned total-ledger t BEFORE caloric inversion, same pre-drain
  ! reference mass. Mixed/empty cases never take this numerical alternative.
  if(present(stable_pure_energy))then
   if(stable_pure_energy)then
    if(mass<=0.or.t==0.or..not.ieee_is_finite(t))return
    if(t>0)then
     energy=real(real(mass,real64),real128)*h(1,t)
    else
     energy=real(real(mass,real64),real128)*h(3,t)
    endif
   endif
  endif
'''
    s=once(s,a,a+addition)
    p.write_bytes(s.replace('\n',nl).encode())
