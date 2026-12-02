"""Explicit stock-formation precision reference; not selected by any host policy.

Consumes original binary64 arrays and original28 formed terms. No inventory,
flux, equation or acceptance bound is written. Caller supplies genuine initial
and current theta under the same immutable grid; no cached/native state exists.
"""
MODULE='hybrid_aquifer_stock_precision_reference'

def source():
    return """module hybrid_aquifer_stock_precision_reference
  use iso_fortran_env,only:real128
  use ieee_arithmetic,only:ieee_is_finite
  implicit none
  private
  public::precise_stock_residual
contains
  function precise_stock_residual(terms,initial_theta,current_theta,dz) result(residual)
    real(8),intent(in)::terms(28),initial_theta(:),current_theta(:),dz(:)
    real(real128)::residual,initial_stock,current_stock
    integer::n
    n=size(dz)
    if(n<1.or.size(initial_theta)/=n.or.size(current_theta)/=n) &
      error stop 'Invalid precision reference grid'
    if(.not.all(ieee_is_finite(terms)).or..not.all(ieee_is_finite(initial_theta)).or. &
       .not.all(ieee_is_finite(current_theta)).or..not.all(ieee_is_finite(dz))) &
      error stop 'Nonfinite precision reference input'
    if(any(dz<=0d0).or.any(initial_theta<0d0).or.any(current_theta<0d0).or. &
       any(initial_theta>1d0).or.any(current_theta>1d0))error stop 'Invalid precision reference domain'
    initial_stock=sum(real(initial_theta,real128)*real(dz,real128))
    current_stock=sum(real(current_theta,real128)*real(dz,real128))
    residual=sum(real(terms(1:16),real128))+initial_stock+sum(real(terms(18:22),real128)) &
             -current_stock+sum(real(terms(24:28),real128))
  end function
end module
"""

# NEVER MERGE hydraulic tillage source ownership negative
