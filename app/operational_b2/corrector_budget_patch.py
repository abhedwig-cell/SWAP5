"""Bounded ON numerical work extension; independent frozen native copies only."""
from pathlib import Path

def owned(path):
 p=Path(path).absolute()
 if p.is_symlink() or p.stat().st_nlink!=1:raise ValueError('independent source required')
 for q in p.parents:
  if(q/'.git').exists() or q.is_symlink() or getattr(q,'is_junction',lambda:False)():raise ValueError('Git/linked source refused')
 return p
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(('corrector budget anchor',a[:100],s.count(a)))
 return s.replace(a,b,1)
def read(path):
 p=owned(path);raw=p.read_bytes();return p,raw.decode().replace('\r\n','\n'),'\r\n' if b'\r\n'in raw else '\n'

def patch_dispatch(path,enabled=False):
 p,s,nl=read(path)
 if not enabled:return
 if 'continue_corrector_budget' in s:raise ValueError('already patched')
 a='subroutine operational_b2_apply_trial()\n'
 s=once(s,a,a+' use mod_operational_b2_corrector_budget,only:reset_corrector_budget\n')
 a='  operational_clock=clock;operational_dt=dt;operational_correctors=0\n'
 s=once(s,a,a+'  call reset_corrector_budget(.true.,clock,dt)\n')
 a='subroutine operational_b2_check_water(repeat)\n'
 s=once(s,a,a+' use mod_operational_b2_corrector_budget,only:continue_corrector_budget\n use ieee_arithmetic,only:ieee_is_finite\n use mod_phase_energy13,only:PE_MASS_LIMIT\n')
 a=' logical::available\n';start=s.index('subroutine operational_b2_check_water(repeat)\n');end=s.index('end subroutine',start)
 part=s[start:end];part=once(part,a,a+' logical::budget_current,budget_ports,budget_feedback,budget_continue\n')
 a=' if(operational_correctors>=8)then\n'
 replacement=''' ! Work eligibility cannot admit a physical result. The original success
 ! predicate above already ran; all extra updates remain SAME-S0 FULL work.
 budget_current=available.and.fresh%produced.and.fresh%status==B2_ENERGY_OK.and..not.operational_next_proposal_only
 budget_ports=operational_actual_ports_ready.and.operational_actual_ports%observed.and. &
  operational_actual_ports%native_water_admitted.and.operational_actual_ports%seconds==dt*86400d0
 budget_feedback=operational_pond_native_match.and.all(ieee_is_finite([operational_pond_input_error, &
  operational_pond_vapor_error,operational_pond_source_error,operational_pond_view_error]))
 if(budget_feedback)budget_feedback=maxval(abs([operational_pond_input_error,operational_pond_vapor_error, &
  operational_pond_source_error,operational_pond_view_error]))<=PE_MASS_LIMIT
 budget_continue=continue_corrector_budget(.true.,operational_clock,dt,operational_correctors,error_root,error_water, &
  budget_current,budget_ports,budget_feedback)
 if(operational_correctors==8.and.budget_continue)write(*,*)'OPERATIONAL_CORRECTOR_WORK_EXTENDED', &
  operational_clock,operational_correctors,error_root,error_water,32
 if(.not.budget_continue)then
'''
 part=once(part,a,replacement);s=s[:start]+part+s[end:]
 a='  write(u,\'(a)\')\'"whole_caloric_qualified":false}\'\n'
 s=once(s,a,'  write(u,\'(a)\')\'"native_corrector_work_policy":"BASE8_ONE_CURRENT_BOOTSTRAP9_THEN_CONSECUTIVE_CONTRACTING_MAX32",\'\n'+a)
 old='FIRST_SIX_POINT_NEXT_LAST_TWO_OR_FAILED_NEXT_ORIGINAL_FULL'
 s=once(s,old,'FIRST_SIX_POINT_NEXT_THEN_FULL_OR_FAILED_NEXT_ORIGINAL_FULL')
 p.write_bytes(s.replace('\n',nl).encode())

def patch_timecontrol(path,enabled=False):
 p,s,nl=read(path)
 if not enabled:return
 if 'invalidate_corrector_budget' in s:raise ValueError('already patched')
 s=once(s,'   use MOD_timer\n','   use MOD_timer\n   use mod_operational_b2_corrector_budget,only:invalidate_corrector_budget\n')
 s=once(s,'   case (5)\n','   case (5)\n      call invalidate_corrector_budget()\n')
 p.write_bytes(s.replace('\n',nl).encode())
