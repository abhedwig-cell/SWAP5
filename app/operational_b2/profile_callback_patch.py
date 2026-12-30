"""Observation-only work counts/timings on an OWNED fully patched Shared copy.

No numerical or physical values are changed. Timings overlap: total evaluate
contains the four named stages. Diagnostic counters are process-local only;
this instrumented copy is not the production source or a thread-safe profiler.
Apply after root/wet/ground generators. Call print_operational_shared_work from
the owning runner's existing timing output, never from each residual.
"""
from pathlib import Path
import argparse

def once(text,old,new):
 if text.count(old)!=1:raise ValueError(('profile anchor',old[:100],text.count(old)))
 return text.replace(old,new,1)

def patch_shared(path):
 path=Path(path);s=path.read_text()
 if ' subroutine evaluate_native_impl(' in s:
  return patch_numerical_shared(path,s)
 s=once(s,'module mod_b2_shared_surface_energy\n',
  'module mod_b2_shared_surface_energy\n use mod_operational_b2_shared_profile\n')
 s=once(s,' subroutine conditional_wet_temperature(r,x,f,soil,t,ok,rb,rf)\n',CONDITIONAL+
  ' subroutine profile_native_conditional_wet_temperature(r,x,f,soil,t,ok,rb,rf)\n')
 s=once(s,' subroutine evaluate(r,coordinate,y,root_environment,topology,dry_branch,air_branch,transfer_geometry)\n',EVALUATE+
  ' subroutine profile_native_evaluate(r,coordinate,y,root_environment,topology,dry_branch,air_branch,transfer_geometry)\n')
 start=s.index(' subroutine profile_native_evaluate(');end=s.index('\n end subroutine',start)
 e=s[start:end]
 e=once(e,'  integer::root_status,saturation_status,j\n',
  '  integer::root_status,saturation_status,j\n  integer(int64)::profile_tick\n')
 call='   call trial_b2_atmospheric_transfer(r%transfer_parameters,r%air_c,r%air_q,x(4),x(5)/1000,y%transfer,transfer_geometry)\n'
 e=once(e,call,'   call system_clock(profile_tick)\n'+call+'   call profile_elapsed(3,profile_tick)\n')
 for name,kind,finish in [('wet',4,'   if(.not.y%operational_wet%available)return\n'),
                          ('ground',5,'   if(.not.y%operational_ground%available)return\n')]:
  at=e.index('   call trial_operational_'+name+'_callback(')
  e=e[:at]+'   call system_clock(profile_tick)\n'+e[at:]
  e=once(e,finish,'   call profile_elapsed('+str(kind)+',profile_tick)\n'+finish)
 s=s[:start]+e+s[end:]
 # Count actual Newton work independently of early refusals and recursion.
 start=s.index(' recursive subroutine trial_b2_shared_surface(')
 at=s.index('  y=b2_surface_result_t()\n',start)
 s=s[:at]+'  call profile_event(1)\n'+s[at:]
 s=once(s,'  do it=1,60\n','  do it=1,60\n   call profile_event(2)\n')
 s=once(s,'    xp=x;xm=x;xp(j)=xp(j)+1d-4;xm(j)=xm(j)-1d-4\n',
  '    call profile_event(3)\n    xp=x;xm=x;xp(j)=xp(j)+1d-4;xm(j)=xm(j)-1d-4\n')
 needle='     call evaluate(r,xp,candidate,root_environment,topology,dry_branch,air_branch,transfer_geometry)\n'
 s=once(s,needle,'     call profile_event(4)\n'+needle)
 path.write_text(PROFILE+'\n'+s,newline='\n')

def patch_numerical_shared(path,s):
 """Instrument the common full/probe implementation, not just its full shim."""
 s=once(s,'module mod_b2_shared_surface_energy\n',
  'module mod_b2_shared_surface_energy\n use mod_operational_b2_shared_profile\n')
 s=once(s,' subroutine conditional_wet_temperature(r,x,f,soil,t,ok,rb,rf)\n',CONDITIONAL+
  ' subroutine profile_native_conditional_wet_temperature(r,x,f,soil,t,ok,rb,rf)\n')
 header=' subroutine evaluate_native_impl(r,coordinate,y,root_environment,topology,dry_branch,air_branch,transfer_geometry,numerical_probe)\n'
 if header not in s:header=header.replace('numerical_probe)','numerical_probe,transfer_query)')
 start=s.index(header);end=s.index('\n end subroutine',start)
 e=s[start:end]
 decl='\n'.join(l for l in e.splitlines()[1:] if 'intent(' in l.lower())+'\n'
 wrapper=header+decl+'''  integer(int64)::started
  call system_clock(started)
  call profile_native_evaluate_impl(r,coordinate,y,root_environment,topology,dry_branch,air_branch,transfer_geometry,numerical_probe)
  call profile_elapsed(1,started)
 end subroutine
'''
 if 'type(operational_transfer_query_t)' in decl:
  wrapper=wrapper.replace('geometry,numerical_probe)\n','geometry,numerical_probe,transfer_query)\n')
 e=e.replace(header,header.replace('evaluate_native_impl','profile_native_evaluate_impl'),1)
 e=once(e,'  integer::root_status,saturation_status,j\n','  integer::root_status,saturation_status,j\n  integer(int64)::profile_tick\n')
 call='   call trial_b2_atmospheric_transfer(r%transfer_parameters,r%air_c,r%air_q,x(4),x(5)/1000,y%transfer,transfer_geometry)\n'
 if '   ! EXACT_TRANSFER_QUERY_STAGE_BEGIN\n' in e:
  e=once(e,'   ! EXACT_TRANSFER_QUERY_STAGE_BEGIN\n','   call system_clock(profile_tick)\n   ! EXACT_TRANSFER_QUERY_STAGE_BEGIN\n')
  e=once(e,'   ! EXACT_TRANSFER_QUERY_STAGE_END\n','   ! EXACT_TRANSFER_QUERY_STAGE_END\n   call profile_elapsed(3,profile_tick)\n')
 else:
  e=once(e,call,'   call system_clock(profile_tick)\n'+call+'   call profile_elapsed(3,profile_tick)\n')
 for name,kind in [('WET',4),('GROUND',5)]:
  e=once(e,'   ! NUMERICAL_'+name+'_STAGE_BEGIN\n','   call system_clock(profile_tick)\n   ! NUMERICAL_'+name+'_STAGE_BEGIN\n')
  e=once(e,'   ! NUMERICAL_'+name+'_STAGE_END\n','   call profile_elapsed('+str(kind)+',profile_tick)\n   ! NUMERICAL_'+name+'_STAGE_END\n')
 s=s[:start]+wrapper+e+s[end:]
 start=s.index(' recursive subroutine trial_b2_shared_surface(');at=s.index('  y=b2_surface_result_t()\n',start)
 s=s[:at]+'  call profile_event(1)\n'+s[at:]
 s=once(s,'  do it=1,60\n','  do it=1,60\n   call profile_event(2)\n')
 s=once(s,'    xp=x;xm=x;xp(j)=xp(j)+1d-4;xm(j)=xm(j)-1d-4\n','    call profile_event(3)\n    xp=x;xm=x;xp(j)=xp(j)+1d-4;xm(j)=xm(j)-1d-4\n')
 needle='     call evaluate_solver(r,xp,candidate,candidate_probe,root_environment,topology,dry_branch,air_branch,transfer_geometry)\n'
 if 'type(operational_transfer_query_t)' in decl:needle=needle.replace('transfer_geometry)','transfer_geometry,transfer_query)')
 s=once(s,needle,'     call profile_event(4)\n'+needle)
 s=instrument_jacobians(s)
 path.write_text(PROFILE+'\n'+s,newline='\n')

def instrument_jacobians(s):
 """Optional numerical scheduling counters; never change a branch or value."""
 hooks=[
  ('     ! OPERATIONAL_PREVIOUS_J_ACCEPT\n','     call profile_jacobian_event(1)\n'),
  ('     ! OPERATIONAL_PREVIOUS_J_REJECT\n',
   '     call profile_jacobian_event(2)\n'+
   '     if(chord_valid)then\n'+
   '      call profile_jacobian_mismatch(chord_key,r%operational_jacobian_key)\n'+
   '     else\n      call profile_jacobian_event(3)\n     endif\n'),
  ('    ! OPERATIONAL_CHORD_J_REUSE\n','    call profile_jacobian_event(4)\n'),
  ('      ! OPERATIONAL_CHORD_REFRESH\n','      call profile_jacobian_event(5)\n'),
  ('    ! OPERATIONAL_CHORD_REFRESH\n','    call profile_jacobian_event(6)\n'),
  ('    base=candidate;base_probe=candidate_probe;chord_have_base=.false.\n',
   '    call profile_jacobian_event(9)\n'),
 ]
 for marker,observation in hooks:
  marker='\n'+marker
  if s.count(marker)>1:raise ValueError(('ambiguous Jacobian profile marker',marker))
  if marker in s:s=s.replace(marker,marker+observation,1)
 publication='\n      y%operational_jacobian_available=.true.\n'
 if '     ! OPERATIONAL_PREVIOUS_J_ACCEPT\n' in s:
  s=once(s,publication,publication+'      call profile_jacobian_event(7)\n')
 carry='! OPERATIONAL_PREVIOUS_J_ZERO_WORK_CARRY'
 lines=s.splitlines(keepends=True)
 if sum(carry in line for line in lines)>1:raise ValueError('ambiguous zero-work carry marker')
 s=''.join(line+(line[:len(line)-len(line.lstrip())]+'call profile_jacobian_event(8)\n'
                 if carry in line else '') for line in lines)
 return s

PROFILE='''! OBSERVATION-ONLY frozen copy; no physical quantities or gates altered.
module mod_operational_b2_shared_profile
 use iso_fortran_env,only:int64,real64
 implicit none
 integer(int64),save::profile_calls(5)=0,profile_ticks(5)=0,profile_events(4)=0
 integer(int64),save::profile_jacobian_events(9)=0,profile_jacobian_key_misses(35)=0
contains
 subroutine profile_elapsed(kind,started)
  integer,intent(in)::kind
  integer(int64),intent(in)::started
  integer(int64)::now
  call system_clock(now)
  profile_calls(kind)=profile_calls(kind)+1;profile_ticks(kind)=profile_ticks(kind)+now-started
 end subroutine
 subroutine profile_event(kind)
  integer,intent(in)::kind
  profile_events(kind)=profile_events(kind)+1
 end subroutine
 subroutine profile_jacobian_event(kind)
  integer,intent(in)::kind
  profile_jacobian_events(kind)=profile_jacobian_events(kind)+1
 end subroutine
 subroutine profile_jacobian_mismatch(current,previous)
  integer,intent(in)::current(35),previous(35)
  integer::j
  do j=1,35
   if(current(j)/=previous(j))profile_jacobian_key_misses(j)=profile_jacobian_key_misses(j)+1
  enddo
 end subroutine
 subroutine print_operational_shared_work(unit)
  integer,optional,intent(in)::unit
  integer::u,j
  integer(int64)::rate
  character(24),parameter::names(5)=[character(24)::'evaluate_inclusive','potential_48_bisection','atmospheric_transfer','wet_phase_callback','ground_phase_callback']
  u=6;if(present(unit))u=unit
  call system_clock(count_rate=rate)
  write(u,*)'OPERATIONAL_SHARED_WORK cumulative stages overlap; name calls seconds'
  do j=1,5
   write(u,*)trim(names(j)),profile_calls(j),real(profile_ticks(j),real64)/real(rate,real64)
  enddo
  write(u,*)'OPERATIONAL_SHARED_EVENTS trial_entries Newton_base_evaluations actual_FD_columns line_candidates',profile_events
  write(u,*)'OPERATIONAL_JACOBIAN_EVENTS prior_accept prior_reject invalid_current_key J_reuse pivot_refresh merit_refresh published zero_work_carry base_reuse',profile_jacobian_events
  write(u,*)'OPERATIONAL_JACOBIAN_KEY_MISMATCH indices1_to35',profile_jacobian_key_misses
 end subroutine
end module
'''
CONDITIONAL=''' subroutine conditional_wet_temperature(r,x,f,soil,t,ok,rb,rf)
  type(b2_surface_request_t),intent(in)::r
  real(real64),intent(in)::x(5),f,rb,rf
  logical,intent(in)::soil
  real(real64),intent(out)::t
  logical,intent(out)::ok
  integer(int64)::started
  call system_clock(started)
  call profile_native_conditional_wet_temperature(r,x,f,soil,t,ok,rb,rf)
  call profile_elapsed(2,started)
 end subroutine
'''
EVALUATE=''' subroutine evaluate(r,coordinate,y,root_environment,topology,dry_branch,air_branch,transfer_geometry)
  type(b2_surface_request_t),intent(in)::r
  type(b2_root_environment_t),intent(in)::root_environment
  type(b2_transfer_geometry_t),optional,intent(in)::transfer_geometry
  real(real64),intent(in)::coordinate(5)
  type(b2_surface_result_t),intent(out)::y
  integer,intent(in)::topology,dry_branch,air_branch
  integer(int64)::started
  call system_clock(started)
  call profile_native_evaluate(r,coordinate,y,root_environment,topology,dry_branch,air_branch,transfer_geometry)
  call profile_elapsed(1,started)
 end subroutine
'''
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('shared',type=Path);a=p.parse_args();patch_shared(a.shared)
