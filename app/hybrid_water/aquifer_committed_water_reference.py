"""Stateless original formed-term independent and committed-kernel receipts."""
MODULE='hybrid_aquifer_committed_water_reference'
def source():
    return """module hybrid_aquifer_committed_water_reference
  use iso_fortran_env,only:real128
  use ieee_arithmetic,only:ieee_is_finite
  implicit none
  private
  public::committed_water_receipts
contains
  subroutine committed_water_receipts(terms,independent,kernel)
    real(8),intent(in)::terms(28)
    real(8),intent(out)::independent,kernel
    real(8)::ending,starting,incoming,outgoing
    if(.not.all(ieee_is_finite(terms)))error stop 'Nonfinite committed water receipt terms'
    independent=real(sum(real(terms,real128)),8)
    ! Match the host's math.fsum group totals, then original binary64 kernel arithmetic.
    ending=real(sum(real(-terms(23:28),real128)),8)
    starting=real(sum(real(terms(17:22),real128)),8)
    incoming=real(sum(real(terms(1:7),real128)),8)
    outgoing=real(sum(real(-terms(8:16),real128)),8)
    kernel=ending-starting-(incoming-outgoing)
  end subroutine
end module
"""
