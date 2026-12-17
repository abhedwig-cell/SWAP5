"""Bound only the detached, context-free numerical scalar hint search.

The independent module is emitted before Shared in the same frozen source,
so this adds no native link object and no NativeState dependency cycle.
"""
from pathlib import Path
import re


MODULE = '''module mod_operational_b2_scalar_hint_budget
 use iso_fortran_env,only:int64
 implicit none
 private
 integer,parameter,public::NUM_HINT_UNAVAILABLE=131
 type,public::scalar_hint_budget_t
  private
  integer(int64)::limit=0,used=0,kinds(3)=0
  integer::status=NUM_HINT_UNAVAILABLE
 end type
 public::initialize_scalar_hint_budget,scalar_hint_work_step,scalar_hint_budget_exhausted,observe_scalar_hint_budget
contains
 subroutine initialize_scalar_hint_budget(b,limit)
  type(scalar_hint_budget_t),intent(out)::b
  integer,intent(in)::limit
  b%limit=int(limit,int64);b%used=0;b%kinds=0;b%status=0
  if(limit<=0)b%status=NUM_HINT_UNAVAILABLE
 end subroutine
 logical function scalar_hint_work_step(b,kind)result(allowed)
  type(scalar_hint_budget_t),intent(inout)::b
  integer,intent(in)::kind
  allowed=.false.
  if(b%status/=0)return
  if(kind<1.or.kind>3.or.b%used>=b%limit)then
   b%status=NUM_HINT_UNAVAILABLE;return
  endif
  b%used=b%used+1;b%kinds(kind)=b%kinds(kind)+1;allowed=.true.
 end function
 pure logical function scalar_hint_budget_exhausted(b)result(exhausted)
  type(scalar_hint_budget_t),intent(in)::b
  exhausted=b%status==NUM_HINT_UNAVAILABLE
 end function
 pure subroutine observe_scalar_hint_budget(b,used,limit,kinds,status)
  type(scalar_hint_budget_t),intent(in)::b
  integer(int64),intent(out)::used,limit,kinds(3)
  integer,intent(out)::status
  used=b%used;limit=b%limit;kinds=b%kinds;status=b%status
 end subroutine
end module

'''


HELPERS = ''' logical function operational_scalar_hint_active(r)result(active)
  type(b2_surface_request_t),intent(in)::r
  active=.false.
  if(.not.r%operational_numerical_hint_only)return
  if(r%operational_scalar_hint_work_cap<=0)return
  if(.not.associated(r%operational_scalar_hint_budget))return
  if(allocated(r%operational_wet_context).or.allocated(r%operational_ground_context))return
  active=.true.
 end function
 logical function operational_scalar_hint_exhausted(r)result(exhausted)
  type(b2_surface_request_t),intent(in)::r
  exhausted=.false.
  if(.not.operational_scalar_hint_active(r))return
  exhausted=scalar_hint_budget_exhausted(r%operational_scalar_hint_budget)
 end function
 subroutine scalar_hint_empty(y)
  type(b2_surface_result_t),intent(out)::y
  y=b2_surface_result_t();y%status=B2_ENERGY_SOLVE;y%solver_reason=NUM_HINT_UNAVAILABLE
 end subroutine
'''


def owned(path):
    p = Path(path)
    if p.is_symlink() or p.stat().st_nlink != 1:
        raise ValueError('independent frozen source required')
    for parent in p.parents:
        if (parent / '.git').exists() or parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)():
            raise ValueError('Git/linked target refused')
    return p


def once(s, a, b):
    if a.startswith('module '):
        hits=list(re.finditer('(?m)^'+re.escape(a),s))
        if len(hits)!=1:raise ValueError('unique module header required')
        m=hits[0];return s[:m.start()]+b+s[m.end():]
    if s.count(a) != 1:
        raise ValueError('scalar-budget anchor changed: ' + a[:100])
    return s.replace(a, b, 1)


def patch_shared(path):
    p = owned(path);s = p.read_text()
    if 'module mod_operational_b2_scalar_hint_budget' in s:
        raise ValueError('budget already patched')
    s = once(s, 'module mod_b2_shared_surface_energy\n', 'module mod_b2_shared_surface_energy\n use mod_operational_b2_scalar_hint_budget\n')
    a = '  logical::operational_material_coordinate_hint=.false.\n'
    s = once(s, a, a + '  integer::operational_scalar_hint_work_cap=0\n  logical::operational_numerical_hint_only=.false.\n  type(scalar_hint_budget_t),pointer::operational_scalar_hint_budget=>null()\n')
    a = 'contains\n'
    start = s.index('module mod_b2_shared_surface_energy\n')
    at = s.index(a, start)
    s = s[:at] + ' public::operational_scalar_hint_active,operational_scalar_hint_exhausted\n' + s[at:at + len(a)] + HELPERS + s[at + len(a):]
    # Common FULL/probe native evaluation entry, including reduced searches.
    start = s.index(' subroutine evaluate_native_impl(')
    at = s.index('  call system_clock(started)\n', start)
    guard = '''  if(operational_scalar_hint_active(r))then
   if(.not.scalar_hint_work_step(r%operational_scalar_hint_budget,2))then
    call scalar_hint_empty(y)
    if(present(numerical_probe))then
     numerical_probe=operational_surface_probe_t();numerical_probe%status=NUM_HINT_UNAVAILABLE
    endif
    return
   endif
  endif
'''
    s = s[:at] + guard + s[at:]
    start = s.index(' recursive subroutine trial_b2_shared_surface(')
    at = s.index('  call profile_event(1)\n', start)
    guard = '''  if(operational_scalar_hint_active(r))then
   if(.not.scalar_hint_work_step(r%operational_scalar_hint_budget,1))then
    call scalar_hint_empty(y);return
   endif
  endif
'''
    s = s[:at] + guard + s[at:]
    a = '  recursive subroutine failed(reason)\n'
    start = s.index(a);at = s.index('   if(allocated(r%operational_wet_context))', start)
    s = s[:at] + '   if(operational_scalar_hint_exhausted(r))then\n    call scalar_hint_empty(y);return\n   endif\n' + s[at:]
    a = '  root=b2_surface_result_t();root%status=B2_ENERGY_SOLVE\n'
    guard = '''  if(operational_scalar_hint_active(r))then
   if(.not.scalar_hint_work_step(r%operational_scalar_hint_budget,3))then
    root%solver_reason=NUM_HINT_UNAVAILABLE;return
   endif
  endif
'''
    s = once(s, a, a + guard)
    # Unwind reduced nested scans immediately, before constructing another
    # bracket/query. These are private search frames, never admitted objects.
    start=s.index(' subroutine reduced_saturated_air_trial(')
    end=s.index('\n subroutine certify_operational_shared_phase_point',start)
    part=s[start:end]
    for anchor in ['   call node_trial(nodes(i),point,coordinate,ok)\n',
                   '       call node_trial(mid,middle,mid_coordinate,ok)\n']:
        part=once(part,anchor,anchor+'   if(operational_scalar_hint_exhausted(r))then\n    call scalar_hint_empty(root);return\n   endif\n')
    for anchor in ['    call dry_trial(node_coordinate,qgrid(iq),middle,mid_x,exists)\n',
                   '       call dry_trial(node_coordinate,qm,y,x,exists)\n']:
        part=once(part,anchor,anchor+'    if(operational_scalar_hint_exhausted(r))return\n')
    s=s[:start]+part+s[end:]
    p.write_text(MODULE + s)


def patch_boundary(path, work_cap=0):
    if isinstance(work_cap, bool) or not isinstance(work_cap, int) or not 0 <= work_cap <= 2147483647:
        raise ValueError('nonnegative explicit work policy required')
    p = owned(path);s = p.read_text()
    a = '  current=r\n'
    s = once(s, a, a + f'  current%operational_scalar_hint_work_cap={work_cap}\n  current%operational_numerical_hint_only=.false.\n  nullify(current%operational_scalar_hint_budget)\n')
    p.write_text(s)


def patch_ground(path):
    p = owned(path);s = p.read_text()
    a = 'module mod_operational_b2_ground_closure\n'
    s = once(s, a, a + ' use mod_operational_b2_scalar_hint_budget\n')
    a = '  integer(int64),save::scalar_search_calls=0\n'
    s = once(s, a, a + '  type(scalar_hint_budget_t),target::scalar_hint_budget\n  integer(int64)::hint_used,hint_limit,hint_kinds(3)\n  integer::hint_status\n')
    a = '   call trial_operational_ground_closure(p,ground_base,canopy_base,scalar_request,scalar_seed,scalar_ground, &\n'
    hook = '''   if(scalar_request%operational_scalar_hint_work_cap>0.and..not.scalar_request%operational_numerical_hint_only)then
    call initialize_scalar_hint_budget(scalar_hint_budget,scalar_request%operational_scalar_hint_work_cap)
    scalar_request%operational_scalar_hint_budget=>scalar_hint_budget
    scalar_request%operational_numerical_hint_only=.true.
   endif
'''
    s = once(s, a, hook + a)
    a = "   write(6,*)'OPERATIONAL_SCALAR_SEED available status evaluations physical_T node_q; CURRENT callback recertification required'\n"
    hook = '''   if(operational_scalar_hint_active(scalar_request))then
    call observe_scalar_hint_budget(scalar_request%operational_scalar_hint_budget,hint_used,hint_limit,hint_kinds,hint_status)
    if(operational_scalar_hint_exhausted(scalar_request))then
     ok=.false.;scalar_seed=b2_surface_result_t();scalar_seed%solver_reason=NUM_HINT_UNAVAILABLE
     scalar_info%status=NUM_HINT_UNAVAILABLE
    endif
    write(6,*)'OPERATIONAL_SCALAR_HINT_WORK_BUDGET used limit entry eval reduced status', &
     hint_used,hint_limit,hint_kinds,hint_status
   endif
'''
    s = once(s, a, hook + a)
    # The scalar helper can abort every outer search path immediately. Its
    # original caller's physical CURRENT 'surface' is deliberately untouched.
    a = '  incoming=b2_phase_pool_forcing_t()\n'
    if s.count(a)!=2:raise ValueError('ground initialization anchors changed')
    s = s.replace(a, '  if(operational_scalar_hint_exhausted(r))then\n   info%status=NUM_HINT_UNAVAILABLE\n   if(present(information))information=info\n   return\n  endif\n' + a,1)
    a = '   residual=huge(1d0);valid=.false.;info%evaluations=info%evaluations+1\n'
    s = once(s, a, '   residual=huge(1d0);valid=.false.\n   if(operational_scalar_hint_exhausted(r))then\n    info%status=NUM_HINT_UNAVAILABLE;return\n   endif\n   info%evaluations=info%evaluations+1\n')
    # Three literal call sites, including the fallback midpoint call.
    a = '   call evaluate(x,f,ok)\n'
    if s.count(a) != 2:
        raise ValueError('scalar ground call sites changed')
    s = s.replace(a, a + '   if(operational_scalar_hint_exhausted(r))goto 900\n')
    a = '    x=(lo+hi)/2;call evaluate(x,f,ok)\n'
    s = once(s, a, a + '    if(operational_scalar_hint_exhausted(r))goto 900\n')
    a = '900 continue\n'
    if a not in s:
        a = '900  continue\n'
    s = once(s, a, a + '  if(operational_scalar_hint_exhausted(r))then\n   y=b2_surface_result_t();y%status=B2_ENERGY_SOLVE;y%solver_reason=NUM_HINT_UNAVAILABLE\n   ground=b2_phase_pool_result_t();canopy=b2_phase_canopy_result_t();drain_to_soil_mm=0\n   available=.false.;info%observable_certificate=.false.;info%status=NUM_HINT_UNAVAILABLE\n  endif\n')
    p.write_text(s)


def patch_canopy(path):
    p = owned(path);s = p.read_text()
    a = 'module mod_operational_b2_canopy_closure\n'
    s = once(s, a, a + ' use mod_operational_b2_scalar_hint_budget,only:NUM_HINT_UNAVAILABLE\n')
    a = '  subroutine finish()\n'
    s = once(s, a, a + '   if(operational_scalar_hint_exhausted(r))then\n    available=.false.;y=b2_surface_result_t();y%status=B2_ENERGY_SOLVE;y%solver_reason=NUM_HINT_UNAVAILABLE\n    canopy=b2_phase_canopy_result_t();info%status=NUM_HINT_UNAVAILABLE\n   endif\n')
    a = '   valid=.false.;q=0;f=0\n'
    s = once(s, a, a + '   if(operational_scalar_hint_exhausted(r))return\n')
    p.write_text(s)
