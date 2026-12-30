! Caller-local numerical workspace. No constitutive/root law or physical state.
module mod_b2_root_fixed_point
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 type,public::b2_root_fixed_point_t
  private
  logical::ready=.false.,active=.false.
  real(real64)::omega=1d0
  real(real64),allocatable::previous(:)
 end type
 public::reset_b2_root_fixed_point,advance_b2_root_fixed_point,inspect_b2_root_fixed_point
contains
 subroutine reset_b2_root_fixed_point(w)
  type(b2_root_fixed_point_t),intent(out)::w
  w=b2_root_fixed_point_t()
 end subroutine
 subroutine inspect_b2_root_fixed_point(w,active,omega)
  type(b2_root_fixed_point_t),intent(in)::w
  logical,intent(out)::active
  real(real64),intent(out)::omega
  active=w%active;omega=w%omega
 end subroutine
 subroutine advance_b2_root_fixed_point(current,raw,rooted,root_error_mm,w,next,available)
  real(real64),intent(in)::current(:),raw(:),root_error_mm
  integer,intent(in)::rooted
  type(b2_root_fixed_point_t),intent(inout)::w
  real(real64),intent(out)::next(:)
  logical,intent(out)::available
  real(real64)::r(rooted),a(rooted),b(rooted),d(rooted),scale,den,weight
  available=.false.;next=0
  if(size(current)/=size(raw).or.size(next)/=size(raw).or.rooted<0.or.rooted>size(raw))return
  if(any(.not.ieee_is_finite(current)).or.any(.not.ieee_is_finite(raw)))return
  if(.not.ieee_is_finite(root_error_mm).or.root_error_mm<0)return
  next=raw
  if(rooted==0)then
   available=.true.;return
  endif
  r=raw(:rooted)-current(:rooted)
  if(any(.not.ieee_is_finite(r)))return
  if(w%ready)then
   if(size(w%previous)/=rooted)return
   scale=max(maxval(abs(r)),maxval(abs(w%previous)),tiny(1d0))
   a=r/scale;b=w%previous/scale;d=a-b
   if(root_error_mm>1d-8.and.dot_product(a,b)<0.and.maxval(abs(a))>=.5d0*maxval(abs(b)))w%active=.true.
   if(w%active)then
    den=dot_product(d,d)
    if(den>0)then
     weight=-w%omega*dot_product(b,d)/den
     if(ieee_is_finite(weight).and.weight>0)w%omega=max(.001d0,min(.5d0,weight))
    endif
   endif
  endif
  w%previous=r;w%ready=.true.
  if(w%omega/=1d0)next=(1-w%omega)*current+w%omega*raw
  available=all(ieee_is_finite(next))
 end subroutine
end module
