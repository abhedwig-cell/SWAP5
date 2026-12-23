! Native FULL gross comparison for the EXACT zero-end temperature gauge.
! No state/source/heat rewriting; no positive-stock threshold or tolerance change.
module mod_operational_b2_zero_end_comparison
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_surface_phase_pool,only:b2_phase_pool_result_t
 use mod_phase_energy13,only:phase_energy13_full_observer_t,phase_energy13_result_t, &
  prepare_phase_energy13_full_observer,observe_full_specific_enthalpy_phase_energy13, &
  PE_OK,PE_MASS_LIMIT,PE_ENERGY_LIMIT
 implicit none
 private
 public::compatible_exact_zero_end_phase
contains
 subroutine compatible_exact_zero_end_phase(a,b,compatible,mass_error_mm,energy_error_j_m2)
  type(b2_phase_pool_result_t),intent(in)::a,b
  logical,intent(out)::compatible
  real(real64),intent(out)::mass_error_mm,energy_error_j_m2
  type(phase_energy13_full_observer_t)::oa,ob
  type(phase_energy13_result_t)::la,lb
  real(real128)::ha0(3),hb0(3),ha1(3),hb1(3),has(3),hbs(3),e
  integer::i,j,status
  compatible=.false.;mass_error_mm=huge(1d0);energy_error_j_m2=huge(1d0)
  if(.not.a%produced.or..not.b%produced)return
  ! Re-evaluate the actual complete native ledgers, not stored admissible bits.
  call prepare_phase_energy13_full_observer(a%caloric,oa,status,la)
  if(status/=PE_OK)return
  call prepare_phase_energy13_full_observer(b%caloric,ob,status,lb)
  if(status/=PE_OK)return
  if(size(a%caloric%phase)/=3.or.size(b%caloric%phase)/=3)return
  if(any(a%caloric%phase/=[1,2,3]).or.any(b%caloric%phase/=[1,2,3]))return
  if(any(shape(a%caloric%m1)/=[3,1]).or.any(shape(b%caloric%m1)/=[3,1]))return
  if(any(a%caloric%solid/=0).or.any(b%caloric%solid/=0))return
  if(a%candidate%water%liquid/=a%caloric%m1(1,1).or.a%candidate%water%ice/=a%caloric%m1(3,1))return
  if(b%candidate%water%liquid/=b%caloric%m1(1,1).or.b%candidate%water%ice/=b%caloric%m1(3,1))return
  if(a%candidate%water%temperature/=a%caloric%t1(1).or.b%candidate%water%temperature/=b%caloric%t1(1))return
  ! This exception NEVER applies to two positive native endpoint inventories,
  ! however small. At least one complete native M1 must be EXACTLY zero.
  if(.not.all(a%caloric%m1==0).and..not.all(b%caloric%m1==0))return
  if(any(a%caloric%cp/=b%caloric%cp).or.any(a%caloric%href/=b%caloric%href))return
  if(a%caloric%tref/=b%caloric%tref.or.a%caloric%tmin/=b%caloric%tmin.or. &
   a%caloric%tmax/=b%caloric%tmax)return
  if(a%caloric%phase_owner/=b%caloric%phase_owner)return
  if(a%caloric%conduction_role/=b%caloric%conduction_role.or.a%caloric%solid_role/=b%caloric%solid_role)return
  mass_error_mm=max(maxval(abs(a%caloric%m0-b%caloric%m0)),maxval(abs(a%caloric%m1-b%caloric%m1)), &
   maxval(abs(a%caloric%source_in-b%caloric%source_in)),maxval(abs(a%caloric%source_out-b%caloric%source_out)), &
   maxval(abs(a%caloric%transfer-b%caloric%transfer)),maxval(abs(a%caloric%face-b%caloric%face)))
  if(.not.ieee_is_finite(mass_error_mm).or.mass_error_mm>PE_MASS_LIMIT)return
  e=max(maxval(abs(real(a%caloric%heat,real128)-b%caloric%heat)), &
   maxval(abs(real(a%caloric%conduction,real128)-b%caloric%conduction)), &
   maxval(abs(real(la%phase_energy_face,real128)-lb%phase_energy_face)))
  do i=1,3
   call observe_full_specific_enthalpy_phase_energy13(oa,i,a%caloric%t0(1),.true.,ha0(i),status)
   if(status/=PE_OK)return
   call observe_full_specific_enthalpy_phase_energy13(ob,i,b%caloric%t0(1),.true.,hb0(i),status)
   if(status/=PE_OK)return
   call observe_full_specific_enthalpy_phase_energy13(oa,i,a%caloric%t1(1),.true.,ha1(i),status)
   if(status/=PE_OK)return
   call observe_full_specific_enthalpy_phase_energy13(ob,i,b%caloric%t1(1),.true.,hb1(i),status)
   if(status/=PE_OK)return
   call observe_full_specific_enthalpy_phase_energy13(oa,i,a%caloric%source_t(i,1),.true.,has(i),status)
   if(status/=PE_OK)return
   call observe_full_specific_enthalpy_phase_energy13(ob,i,b%caloric%source_t(i,1),.true.,hbs(i),status)
   if(status/=PE_OK)return
   e=max(e,abs(real(a%caloric%m0(i,1),real128)*ha0(i)-real(b%caloric%m0(i,1),real128)*hb0(i)), &
    abs(real(a%caloric%m1(i,1),real128)*ha1(i)-real(b%caloric%m1(i,1),real128)*hb1(i)), &
    abs(real(a%caloric%source_in(i,1),real128)*has(i)-real(b%caloric%source_in(i,1),real128)*hbs(i)), &
    abs(real(a%caloric%source_out(i,1),real128)*ha1(i)-real(b%caloric%source_out(i,1),real128)*hb1(i)))
  enddo
  do i=1,3
   do j=1,3
    e=max(e,abs(real(a%caloric%transfer(i,j,1),real128)*(ha1(j)-ha1(i))- &
     real(b%caloric%transfer(i,j,1),real128)*(hb1(j)-hb1(i))))
   enddo
  enddo
  if(.not.ieee_is_finite(e).or.e>huge(1d0))return
  energy_error_j_m2=real(e,real64)
  if(energy_error_j_m2>PE_ENERGY_LIMIT)return
  compatible=.true.
 end subroutine
end module
