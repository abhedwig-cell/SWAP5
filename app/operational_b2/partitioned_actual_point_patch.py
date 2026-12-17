"""Bounded early CURRENT-point/NEXT work policy, with original full backstop.

Owned frozen copies only, after initial_actual_port_probe. Default FALSE.
No failed/private point is a physical result or an assertion of rootlessness.
"""
from pathlib import Path


def owned(path):
 p=Path(path)
 if p.is_symlink() or p.is_junction() or p.stat().st_nlink!=1:raise ValueError('ordinary owned source copy required')
 if any((a/'.git').exists() for a in p.resolve().parents):raise ValueError('Git native source must not be patched')
 return p


def once(s,a,b):
 if s.count(a)!=1:raise ValueError(('partitioned CURRENT point anchor',a[:110],s.count(a)))
 return s.replace(a,b,1)


def patch_shared(path):
 p=owned(path);s=p.read_text()
 s=once(s,'  logical::operational_initial_actual_port_probe=.false.\n',
  '  logical::operational_initial_actual_port_probe=.false.\n'
  '  logical::operational_partitioned_actual_point=.false.,operational_force_current_search=.false.\n')
 s=once(s,'  logical::attempted=.false.,mismatch=.false.\n',
  '  logical::attempted=.false.,mismatch=.false.,locally_admissible=.false.,full_evaluated=.false.\n'
  '  integer::point_status=0,point_reason=0\n')
 s=once(s,' type,public::b2_surface_result_t\n',
  ' type,public::b2_surface_result_t\n  logical::operational_partitioned_point_declined=.false.\n')
 a=s.index(' subroutine inspect_operational_initial_actual_port(')
 b=s.index('\n end subroutine',a);part=s[a:b]
 part=once(part,'  current%operational_initial_actual_port_probe=.false.\n',
  '  current%operational_initial_actual_port_probe=.false.\n'
  '  current%operational_partitioned_actual_point=.false.;current%operational_force_current_search=.false.\n')
 part=once(part,'  if(.not.point%operational_ground%observed_vapor_mismatch)return\n',
  '''  ! Preloop seed/range/context refusal has zero solver_iterations. It is
  ! NOT a failed CURRENT FULL point and must retain the old search.
  inspection%full_evaluated=point%produced.or.point%solver_iterations>0
  inspection%locally_admissible=point%produced.and.point%status==B2_ENERGY_OK
  inspection%point_status=point%status;inspection%point_reason=point%solver_reason
  if(.not.point%operational_ground%observed_vapor_mismatch)return
''')
 s=s[:a]+part+s[b:];p.write_text(s,newline='\n')


def patch_ground(path):
 p=owned(path);s=p.read_text()
 a='   if(port_inspection%mismatch)then\n'
 s=once(s,a,'''   if(r%operational_partitioned_actual_point.and.port_inspection%attempted.and.port_inspection%full_evaluated.and. &
    .not.port_inspection%locally_admissible)then
    ! Work-policy metadata ONLY. No point phase/stock/flux is published.
    y%operational_partitioned_point_declined=.true.
    info%status=port_inspection%point_status
    write(*,*)'OPERATIONAL_CURRENT_PRIVATE_POINT_NEXT',port_inspection%point_status,port_inspection%point_reason
    return
   endif
'''+a)
 p.write_text(s,newline='\n')


def patch_boundary(path):
 p=owned(path);s=p.read_text()
 s=once(s,'  logical::actual_context\n','  logical::actual_context,partitioned_declined\n')
 s=once(s,'  type(b2_surface_request_t)::current\n','  type(b2_surface_request_t)::current\n  type(b2_surface_request_t)::full_current_request\n')
 s=once(s,'  actual_context=.true.\n','  actual_context=.true.;partitioned_declined=.false.\n')
 old='''  current%operational_initial_actual_port_probe=.false.
  if(actual_context.and.operational_actual_ports_ready.and.present(previous_surface))then
   if(operational_actual_ports%observed.and.operational_actual_ports%native_water_admitted.and. &
    operational_actual_ports%seconds==r%seconds)current%operational_initial_actual_port_probe=.true.
  endif
'''
 s=once(s,old,old+'''  current%operational_partitioned_actual_point=.false.
  if(r%operational_partitioned_actual_point)then
   ! Counter is incremented AFTER a failed correction: 0..6 are first seven,
   ! 7 is LAST. Override the older typed shortcut's independent enable above.
   current%operational_initial_actual_port_probe=.false.
   if(use_partitioned_actual_point(r%operational_partitioned_actual_point,r%operational_force_current_search, &
    actual_context,operational_actual_ports_ready,present(previous_surface),operational_actual_ports%observed, &
    operational_actual_ports%native_water_admitted,operational_actual_ports%seconds==r%seconds,operational_correctors))then
    current%operational_partitioned_actual_point=.true.;current%operational_initial_actual_port_probe=.true.
   endif
  endif
  if(r%operational_force_current_search)then
   current%operational_partitioned_actual_point=.false.;current%operational_initial_actual_port_probe=.false.
  endif
''')
 s=once(s,'  if(available)call stage_current_ground_pond(current,y,available,actual_context)\n',
  '  partitioned_declined=y%operational_partitioned_point_declined\n'
  '  if(available)call stage_current_ground_pond(current,y,available,actual_context)\n')
 s=once(s,'  if(.not.available.and.actual_context.and.operational_actual_ports_ready)then\n',
  '  if(.not.available.and.actual_context.and.operational_actual_ports_ready.and..not.r%operational_force_current_search)then\n')
 anchor="   if(available)write(*,*)'OPERATIONAL_SAME_S0_UNADMITTED_NEXT_BOUNDARY',operational_clock,r%seconds\n"
 s=once(s,anchor,anchor+'''   if(use_original_current_backstop(partitioned_declined,available,r%operational_force_current_search))then
    ! Failed NEXT cannot eliminate the original CURRENT recovery. One child
    ! performs the literal full search/scalar path; it cannot re-enter NEXT.
    full_current_request=r
    full_current_request%operational_partitioned_actual_point=.false.
    full_current_request%operational_initial_actual_port_probe=.false.
    full_current_request%operational_force_current_search=.true.
    call evaluate_operational_boundary(full_current_request,y,available,previous_surface)
    write(*,*)'OPERATIONAL_CURRENT_FULL_SEARCH_BACKSTOP',available
   endif
''')
 s=once(s,'  if(actual_context)then\n   ! Outer public call includes its bounded proposal work;',
  '  if(actual_context.and..not.r%operational_force_current_search)then\n'
  '   ! Outer public call includes its bounded proposal work;')
 e=s.index('\nend module',s.index('module mod_operational_b2_boundary'))
 s=s[:e]+'\n'+POLICY_HELPERS+s[e:]
 p.write_text(s,newline='\n')


POLICY_HELPERS=''' pure logical function use_partitioned_actual_point(mode,forced,actual,ready,explicit_hint,observed, &
  water_admitted,seconds_match,prior_correctors)result(use_point)
  logical,intent(in)::mode,forced,actual,ready,explicit_hint,observed,water_admitted,seconds_match
  integer,intent(in)::prior_correctors
  use_point=mode.and..not.forced.and.actual.and.ready.and.explicit_hint.and.observed.and.water_admitted.and. &
   seconds_match.and.prior_correctors>=0.and.prior_correctors<7
 end function
 pure logical function use_original_current_backstop(point_declined,next_available,forced)result(use_full)
  logical,intent(in)::point_declined,next_available,forced
  use_full=point_declined.and..not.next_available.and..not.forced
 end function
'''
