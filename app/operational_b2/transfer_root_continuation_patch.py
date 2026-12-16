"""Opt-in, immutable-anchor continuation of the SAME native MO equation.

This changes equilibrium selection in a multiple-root regime. It is not a new
transfer law or an assertion of dynamical stability/unique root. The search is
restricted to an immutable +/-25% anchor window. More than one root may exist
inside that window. The original entry remains literal when disabled. A failed
local search is refused, never switched to a global bracket. Owned copies only.
"""
from pathlib import Path


def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(("transfer continuation anchor", old[:80], s.count(old)))
    return s.replace(old, new, 1)


def patch_transfer(path):
    p = Path(path)
    s = p.read_text()
    s = once(s, "  logical::bonan_ground_and_beta=.false.\n", """  logical::bonan_ground_and_beta=.false.
  ! Immutable per-request numerical equilibrium-selection recipe.
  logical::stability_root_continuation=.false.
  real(real64)::stability_root_anchor_inv_m=0
""")
    s = once(s, "  tvref=(theta_ref_c+273.15d0)*(1+virtual_coefficient*qref)\n", """  if(p%stability_root_continuation)then
   if(.not.ieee_is_finite(p%stability_root_anchor_inv_m))return
  endif
  tvref=(theta_ref_c+273.15d0)*(1+virtual_coefficient*qref)
""")
    s = once(s, "  factor=-vk*gravity*delta/tvref\n", """  factor=-vk*gravity*delta/tvref
  if(p%stability_root_continuation.and.factor*p%stability_root_anchor_inv_m>0.and.abs(delta)>=1d-12)then
   call continue_stability_root(p,factor,y,reference,geometry)
   return
  endif
  ! No same-sign accepted root: retain the original neutral-crossing route.
""")
    anchor = " end subroutine\nend module\n"
    s = once(s, anchor, " end subroutine\n" + CONTINUATION + "end module\n")
    p.write_text(s, newline="\n")


CONTINUATION = """ subroutine continue_stability_root(p,factor,y,reference,geometry)
  type(b2_transfer_parameters_t),intent(in)::p
  real(real64),intent(in)::factor
  type(b2_transfer_result_t),intent(out)::y
  logical,intent(in)::reference
  type(b2_transfer_geometry_t),optional,intent(in)::geometry
  type(b2_transfer_result_t)::current,plus,minus,candidate
  real(real64)::x,f,fp,fm,h,derivative,step,xp,fc,alpha,tolerance,scale,radius
  logical::ok,okp,okm
  integer::i,j
  y=b2_transfer_result_t();y%status=B2_TRANSFER_SOLVE
  x=p%stability_root_anchor_inv_m;scale=max(p%reference_height_m,1d0)
  ! Immutable LOCAL search window, not merely a per-step trust radius. It
  ! excludes distant branch jumps but is not a uniqueness/stability theorem.
  radius=.25d0*max(abs(x),.01d0/scale)
  call at_stability(p,x,current,ok,reference,geometry)
  if(.not.ok)return
  f=x-factor/(current%ustar**3*current%ra)
  do i=1,40
   tolerance=1d-13*max(1d0/scale,abs(x))
   if(.not.ieee_is_finite(f))return
   if(abs(f)<=tolerance)then
    y=current;y%iterations=i;y%stability_residual=f
    return
   endif
   h=1d-5*max(abs(x),.01d0/scale)
   call at_stability(p,x+h,plus,okp,reference,geometry)
   call at_stability(p,x-h,minus,okm,reference,geometry)
   if(.not.okp.or..not.okm)return
   fp=x+h-factor/(plus%ustar**3*plus%ra)
   fm=x-h-factor/(minus%ustar**3*minus%ra)
   derivative=(fp-fm)/(2*h)
   if(.not.ieee_is_finite(derivative).or.derivative==0)return
   step=-f/derivative
   if(abs(step)>radius)step=sign(radius,step)
   alpha=1
   do j=1,20
    xp=x+alpha*step
    if(xp*factor>0.and.abs(xp-p%stability_root_anchor_inv_m)<=radius)then
     call at_stability(p,xp,candidate,ok,reference,geometry)
     if(ok)then
      fc=xp-factor/(candidate%ustar**3*candidate%ra)
      if(ieee_is_finite(fc))then
       if(abs(fc)<abs(f))exit
      endif
     endif
    endif
    alpha=alpha/2
   enddo
   if(j>20)return
   x=xp;f=fc;current=candidate
  enddo
 end subroutine
"""
