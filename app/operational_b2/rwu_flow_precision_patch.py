"""ON-only native numerical refinement; original deck controls stay immutable.

Tol_2 is historically overloaded: endpoint/bracket checks use flow residual,
whereas Brent uses it as a pressure-interval stop. Both are refined here; the
resulting flow/heat quality must be verified, not inferred from Brent's TOL.
"""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError(('RWU precision anchor',a[:100],s.count(a)))
 return s.replace(a,b,1)

def patch_rwu(path):
 p=Path(path).absolute()
 if p.is_symlink() or p.stat().st_nlink!=1:raise ValueError('independent source required')
 for q in p.parents:
  if(q/'.git').exists() or q.is_symlink() or getattr(q,'is_junction',lambda:False)():raise ValueError('Git/linked source refused')
 raw=p.read_bytes();nl='\r\n' if b'\r\n'in raw else '\n';s=raw.decode().replace('\r\n','\n')
 if 'operational_effective_tol2' in s:raise ValueError('precision already installed')
 if s.count('if(operational_rwu_endpoint_refresh_enabled())fxp=myFun(xp)')!=2:
  raise ValueError('both original selected-endpoint refreshes required')
 start=s.index('subroutine RWU_micro(');end=s.index('end subroutine RWU_micro',start)
 body=s[start:end]
 # These are the only four active Tol_2 source statements in this procedure.
 for old in ['      if (dabs(fxp1) < Tol_2 .OR. dabs(fxp2) < Tol_2) exit\n',
             '   if (dabs(fxp1) < Tol_2) then\n',
             '   else if (dabs(fxp2) < Tol_2) then\n',
             '      xp  = zbrend2(myFun, xp1, xp2, fxp1, fxp2, Tol_2)\n']:
  body=once(body,old,old.replace('Tol_2','operational_effective_tol2'))
 body=once(body,'use MOD_arrays,       only: macp \n','use MOD_arrays,       only: macp \nuse ieee_arithmetic,only:ieee_is_finite\n')
 body=once(body,'real(8)                                   :: TotL, M\n',
  'real(8)                                   :: TotL, M\nreal(8)::operational_effective_tol2\n')
 body=once(body,'case (Rate)\n','''case (Rate)
   ! Numerical recipe only; Tol_2 in the input deck is never assigned here.
   operational_effective_tol2=Tol_2
   if(operational_rwu_endpoint_refresh_enabled())then
      if(.not.ieee_is_finite(Tol_2).or.Tol_2<=0)then
         call swap_error('rwu_micro','Invalid original Tol_2 for numerical refinement')
      endif
      operational_effective_tol2=min(Tol_2,1.0d-10)
   endif
''')
 s=s[:start]+body+s[end:];p.write_bytes(s.replace('\n',nl).encode())
