! New numerical-policy validation only: no numerical parent/model execution.
program optical_policy47
 use iso_fortran_env,only:real128
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_soil_energy08,only:soil_energy08_request_t
 use mod_bare_surface_energy15,only:bare_surface15_forcing_t
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_bare_atmosphere_soil45
 implicit none
 type(soil_energy08_request_t)::r
 type(bare_surface15_forcing_t)::f
 type(atmosphere39_forcing_t)::a
 type(bare_atmosphere45_result_t)::out
 real(real128)::target(4)
 integer::i
 target=[0.0_real128,-1.0_real128,1.e-5_real128,ieee_value(0.0_real128,ieee_quiet_nan)]
 do i=1,size(target)
  call trial_bare_atmosphere45(r,f,a,out,optical_target_j_m2=target(i))
  if(out%status/=B45_INPUT.or.out%produced.or.out%bare%produced.or.out%parent_calls/=0)error stop 'E47 invalid optical policy published or executed parent'
 enddo
 write(*,'(a)')'POLICY47_ZERO_PARENT_TYPED_REFUSALS 4'
end program
