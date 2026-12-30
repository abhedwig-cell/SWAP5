"""Optional chord/previous-J eligibility for a strictly absent canopy.

Apply after previous-J/carry, before transfer-cache/profile on owned copies.
No numerical wet receipt is created. Existing native ground/full gates remain.
"""
from pathlib import Path


def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(('absent canopy Jacobian anchor', old[:100], s.count(old)))
    return s.replace(old, new, 1)


def patch_shared(path):
    p = Path(path)
    if p.is_symlink() or p.is_junction() or p.stat().st_nlink != 1:
        raise ValueError('ordinary owned source copy required')
    if any((a / '.git').exists() for a in p.resolve().parents):
        raise ValueError('Git native source must not be patched')
    s = p.read_text()
    s = once(s, '  logical::operational_chord_newton=.false.\n',
             '  logical::operational_chord_newton=.false.\n'
             '  logical::operational_absent_canopy_jacobian=.false.\n')
    s = once(s, '   allocated(r%operational_ground_context).and.allocated(r%operational_wet_context).and. &\n',
             '   allocated(r%operational_ground_context).and. &\n'
             '   (allocated(r%operational_wet_context).or.operational_chord_canopy_absent(r)).and. &\n')
    a = s.index(' subroutine operational_chord_key(')
    b = s.index('\n end subroutine', a)
    key = s[a:b]
    key = once(key, '  real(real64)::v(13)\n', '  real(real64)::v(13)\n  logical::absent\n')
    key = once(key, '  key=0;valid=.false.\n',
               '  key=0;valid=.false.;absent=operational_chord_canopy_absent(r)\n')
    key = once(key, '  if(.not.probe%wet%numerical_available.or..not.probe%ground%numerical_available)return\n',
               '  if(.not.probe%ground%numerical_available)return\n'
               '  if(.not.absent.and..not.probe%wet%numerical_available)return\n')
    old = '''  key(9:14)=[wet_solver_class(view,probe),ground_solver_class(view,probe),view%dry_phase_class,view%air_phase_class, &
   merge(1,0,wet_solver_empty(view,probe)),merge(1,0,ground_solver_bare(view,probe))]
'''
    key = once(key, old, '''  if(absent)then
   ! -1/2 explicitly identify ABSENCE, not a fictional empty wet phase.
   key(9:14)=[-1,ground_solver_class(view,probe),0,view%air_phase_class,2,merge(1,0,ground_solver_bare(view,probe))]
  else
'''+old+'''  endif
''')
    old = '''  key(27:29)=[merge(1,0,probe%wet%canopy%liquid_throughfall>0),merge(1,0,probe%wet%canopy%ice_throughfall>0), &
   merge(1,0,probe%ground%drain_mm>0)]
'''
    key = once(key, old, '''  if(absent)then
   key(27:29)=[0,0,merge(1,0,probe%ground%drain_mm>0)]
  else
'''+old+'''  endif
''')
    key = once(key, '  key(34:35)=[merge(1,0,view%dew_mm>0),merge(1,0,probe%wet%canopy%allocation%overflow_mm>0)]\n',
               '''  if(absent)then
   key(15:17)=0;key(20:24)=0;key(30:31)=0
   key(34:35)=[merge(1,0,view%dew_mm>0),0]
  else
   key(34:35)=[merge(1,0,view%dew_mm>0),merge(1,0,probe%wet%canopy%allocation%overflow_mm>0)]
  endif
''')
    s = s[:a] + HELPER + key + s[b:]
    p.write_text(s, newline='\n')


HELPER = ''' logical function operational_chord_canopy_absent(r)result(absent)
  type(b2_surface_request_t),intent(in)::r
  absent=r%operational_absent_canopy_jacobian.and.r%lai==0.and.r%cover==0.and. &
   r%canopy_capacity_mm==0.and.r%storage_mm==0.and.r%canopy_phase_precip_mm==0.and. &
   .not.allocated(r%operational_wet_context)
 end function
'''
