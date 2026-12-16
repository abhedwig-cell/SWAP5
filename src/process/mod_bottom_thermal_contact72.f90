! Explicit interval-integrated Robin port. No state, I/O or heat solver.
module mod_bottom_thermal_contact72
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 type,public::bottom_thermal_contact72_t
  logical::known=.false.
  character(128)::owner=''
  real(real64)::conductance_J_m2_K=0,reservoir_temperature_C=0
 end type
 public::valid_bottom_thermal_contact72
contains
 pure logical function valid_bottom_thermal_contact72(port)result(ok)
  type(bottom_thermal_contact72_t),intent(in)::port
  ok=.false.
  if(.not.port%known.or.len_trim(port%owner)==0)return
  if(.not.ieee_is_finite(port%conductance_J_m2_K))return
  if(.not.ieee_is_finite(port%reservoir_temperature_C))return
  if(port%conductance_J_m2_K<0)return
  ok=.true.
 end function
end module
