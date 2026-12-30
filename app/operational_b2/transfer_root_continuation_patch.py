"""Opt-in, immutable-anchor continuation of the SAME native MO equation.

This changes equilibrium selection in a multiple-root regime. It is not a new
transfer law or an assertion of dynamical stability/unique root. The search is
restricted to an immutable native constitutive segment around the anchor.
Turning points are sought with bounded numerical derivatives of native
B(invL)=invL*ustar**3*ra. This is not a global monotonicity theorem. The original
entry remains literal when disabled. Missing/ambiguous segments refuse.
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
    s = once(s, "  logical::paired_quadrature=.true.\n", """  logical::paired_quadrature=.true.
  logical::stability_segment_ready=.false.
  real(real64)::stability_segment_anchor=0,stability_segment_lower=0,stability_segment_upper=0
""")
    s = once(s, "  if(present(paired_quadrature))geometry%paired_quadrature=paired_quadrature\n", """  if(present(paired_quadrature))geometry%paired_quadrature=paired_quadrature
  if(p%stability_root_continuation.and.p%stability_root_anchor_inv_m>0) &
   call prepare_stability_segment(p,geometry,status)
""")
    s = once(s, " public::prepare_b2_transfer_geometry\n", """ public::prepare_b2_transfer_geometry
 public::observe_b2_stability_segment
""")
    s = once(s, "  if(.not.g%ready)return\n", """  if(.not.g%ready)return
  if(p%stability_root_continuation.neqv.g%key%stability_root_continuation)return
  if(p%stability_root_continuation)then
   if(transfer(p%stability_root_anchor_inv_m,0_int64)/=transfer(g%key%stability_root_anchor_inv_m,0_int64))return
  endif
""")
    s = once(s, "  tvref=(theta_ref_c+273.15d0)*(1+virtual_coefficient*qref)\n", """  if(p%stability_root_continuation)then
   if(.not.ieee_is_finite(p%stability_root_anchor_inv_m))return
  endif
  tvref=(theta_ref_c+273.15d0)*(1+virtual_coefficient*qref)
""")
    s = once(s, "  factor=-vk*gravity*delta/tvref\n", """  factor=-vk*gravity*delta/tvref
  if(p%stability_root_continuation.and.factor>0.and.p%stability_root_anchor_inv_m>0.and.abs(delta)>=1d-12)then
   call continue_stability_root(p,factor,y,reference,geometry)
   return
  endif
  ! No same-sign accepted root: retain the original neutral-crossing route.
""")
    anchor = " end subroutine\nend module\n"
    s = once(s, anchor, " end subroutine\n" + CONTINUATION + "end module\n")
    p.write_text(s, newline="\n")


CONTINUATION = """ subroutine stability_b(p,x,b,y,ok,reference,geometry)
  type(b2_transfer_parameters_t),intent(in)::p
  real(real64),intent(in)::x
  real(real64),intent(out)::b
  type(b2_transfer_result_t),intent(out)::y
  logical,intent(out)::ok
  logical,intent(in)::reference
  type(b2_transfer_geometry_t),intent(in)::geometry
  call at_stability(p,x,y,ok,reference,geometry)
  b=0
  if(.not.ok)return
  b=x*y%ustar**3*y%ra
  ok=ieee_is_finite(b)
 end subroutine
 subroutine stability_slope(p,x,d,ok,geometry,ambiguous)
  type(b2_transfer_parameters_t),intent(in)::p
  real(real64),intent(in)::x
  real(real64),intent(out)::d
  logical,intent(out)::ok
  logical,intent(out)::ambiguous
  type(b2_transfer_geometry_t),intent(in)::geometry
  type(b2_transfer_result_t)::z
  real(real64)::h,bp,bm,coarse,fine
  logical::a,b
  d=0;ok=.false.;ambiguous=.false.
  if(x<=0)return
  h=min(.25d0*x,1d-4*max(x,.01d0/max(p%reference_height_m,1d0)))
  if(x+h==x.or.x-h==x)return
  call stability_b(p,x+h,bp,z,a,.false.,geometry)
  call stability_b(p,x-h,bm,z,b,.false.,geometry)
  if(.not.a.or..not.b)return
  coarse=(bp-bm)/(2*h)
  h=h/2
  call stability_b(p,x+h,bp,z,a,.false.,geometry)
  call stability_b(p,x-h,bm,z,b,.false.,geometry)
  if(.not.a.or..not.b)return
  fine=(bp-bm)/(2*h)
  if(.not.all(ieee_is_finite([coarse,fine])))return
  ! Unresolved derivative sign is an ambiguous numerical segment, not a
  ! physical zero/floor. A turning-point bracket can retain this uncertainty.
  if(coarse==0.or.fine==0.or.sign(1d0,coarse)/=sign(1d0,fine))then
   ambiguous=.true.;return
  endif
  d=fine;ok=.true.
 end subroutine
 subroutine stability_turn(p,a0,b0,da0,left,right,ok,geometry)
  type(b2_transfer_parameters_t),intent(in)::p
  real(real64),intent(in)::a0,b0,da0
  real(real64),intent(out)::left,right
  logical,intent(out)::ok
  type(b2_transfer_geometry_t),intent(in)::geometry
  real(real64)::middle,d
  logical::valid,ambiguous
  integer::i
  left=a0;right=b0;ok=.false.
  do i=1,64
   middle=(left+right)/2
   if(middle==left.or.middle==right)exit
   call stability_slope(p,middle,d,valid,geometry,ambiguous)
   if(.not.valid)then
    if(ambiguous)exit
    return
   endif
   if(sign(1d0,d)==sign(1d0,da0))then
    left=middle
   else
    right=middle
   endif
  enddo
  ok=left<right
 end subroutine
 subroutine prepare_stability_segment(p,g,status)
  type(b2_transfer_parameters_t),intent(in)::p
  type(b2_transfer_geometry_t),intent(inout)::g
  integer,intent(out)::status
  real(real64)::anchor,d0,x,xn,d,left,right
  logical::ok,found,ambiguous
  integer::i
  status=B2_TRANSFER_SOLVE;g%stability_segment_ready=.false.
  anchor=p%stability_root_anchor_inv_m
  if(.not.ieee_is_finite(anchor).or.anchor<=0)return
  call stability_slope(p,anchor,d0,ok,g,ambiguous)
  if(.not.ok)return
  g%stability_segment_lower=0;x=anchor;found=.false.
  do i=1,128
   xn=x/1.25d0
   if(xn==0.or.xn==x)exit
   call stability_slope(p,xn,d,ok,g,ambiguous)
   if(.not.ok)return
   if(sign(1d0,d)/=sign(1d0,d0))then
    call stability_turn(p,xn,x,d,left,right,ok,g)
    if(.not.ok)return
    g%stability_segment_lower=right;found=.true.;exit
   endif
   x=xn
  enddo
  ! No lower turning point observed: the native neutral endpoint is exact.
  x=anchor;found=.false.
  do i=1,128
   xn=max(x*1.25d0,.01d0/max(p%reference_height_m,1d0))
   if(.not.ieee_is_finite(xn).or.xn<=x)return
   call stability_slope(p,xn,d,ok,g,ambiguous)
   if(.not.ok)return
   if(sign(1d0,d)/=sign(1d0,d0))then
    call stability_turn(p,x,xn,d0,left,right,ok,g)
    if(.not.ok)return
    g%stability_segment_upper=left;found=.true.;exit
   endif
   x=xn
  enddo
  ! The finite observed upper extent is a numerical work bound, not infinity.
  if(.not.found)g%stability_segment_upper=x
  if(g%stability_segment_lower>=anchor.or.g%stability_segment_upper<=anchor)return
  g%stability_segment_anchor=anchor;g%stability_segment_ready=.true.;status=B2_TRANSFER_OK
 end subroutine
 subroutine observe_b2_stability_segment(g,lower,upper,anchor,status)
  type(b2_transfer_geometry_t),intent(in)::g
  real(real64),intent(out)::lower,upper,anchor
  integer,intent(out)::status
  lower=g%stability_segment_lower;upper=g%stability_segment_upper;anchor=g%stability_segment_anchor
  status=B2_TRANSFER_SOLVE
  if(g%stability_segment_ready)status=B2_TRANSFER_OK
 end subroutine
 subroutine continue_stability_root(p,factor,y,reference,geometry)
  type(b2_transfer_parameters_t),intent(in)::p
  real(real64),intent(in)::factor
  type(b2_transfer_result_t),intent(out)::y
  logical,intent(in)::reference
  type(b2_transfer_geometry_t),optional,intent(in)::geometry
  type(b2_transfer_result_t)::current,left_result,right_result,candidate
  type(b2_transfer_geometry_t)::g
  real(real64)::x,f,bv,lo,hi,bl,bh,fl,fh,xp,bc,fc,tolerance,scale,derivative,h,bp,bm
  logical::ok,okp,okm
  integer::i,status
  y=b2_transfer_result_t();y%status=B2_TRANSFER_SOLVE
  x=p%stability_root_anchor_inv_m;scale=max(p%reference_height_m,1d0)
  if(present(geometry))then
   g=geometry
  else
   call prepare_b2_transfer_geometry(p,g,status)
   if(status/=B2_TRANSFER_OK)return
  endif
  if(.not.g%stability_segment_ready.or.g%stability_segment_anchor/=x)then
   call prepare_stability_segment(p,g,status)
   if(status/=B2_TRANSFER_OK)return
  endif
  lo=g%stability_segment_lower;hi=g%stability_segment_upper
  call stability_b(p,lo,bl,left_result,ok,.false.,g)
  call stability_b(p,hi,bh,right_result,okp,.false.,g)
  if(.not.ok.or..not.okp)return
  fl=bl-factor;fh=bh-factor
  if(fl*fh>=0)return
  call stability_b(p,x,bv,current,ok,reference,g)
  if(.not.ok)return
  do i=1,64
   f=x-factor/(current%ustar**3*current%ra)
   tolerance=1d-13*max(1d0/scale,abs(x))
   if(.not.ieee_is_finite(f))return
   if(abs(f)<=tolerance)then
    y=current;y%iterations=i;y%stability_residual=f
    return
   endif
   fc=bv-factor
   if(sign(1d0,fc)==sign(1d0,fl))then
    lo=x;fl=fc
   else
    hi=x;fh=fc
   endif
   ! Derivatives are numerical hints; every candidate remains in the immutable
   ! segment and is independently evaluated by the same native body.
   h=1d-5*max(x,.01d0/scale)
   call stability_b(p,x+h,bp,candidate,okp,reference,g)
   call stability_b(p,max(0d0,x-h),bm,candidate,okm,reference,g)
   derivative=0
   if(okp.and.okm)derivative=(bp-bm)/(x+h-max(0d0,x-h))
   xp=(lo+hi)/2
   if(ieee_is_finite(derivative).and.derivative/=0)then
    bc=x-fc/derivative
    if(bc>lo.and.bc<hi)xp=bc
   endif
   if(xp==lo.or.xp==hi)return
   call stability_b(p,xp,bv,candidate,ok,reference,g)
   if(.not.ok)return
   x=xp;current=candidate
  enddo
 end subroutine
"""
