! Adapter I/O only; the E08 numerical kernel has no file or legacy dependency.
module mod_soil_energy08_packet
 use iso_fortran_env,only:real64
 use mod_soil_energy08
 implicit none
 private
 public::write_energy08_request,write_energy08_result
contains
 subroutine write_energy08_request(unit,r)
  integer,intent(in)::unit
  type(soil_energy08_request_t),intent(in)::r
  integer::i,n
  n=size(r%dz)
  write(unit,'(i0,3(1x,es26.17e3))')n,r%material(1)%reference_temperature_c, &
   r%material(1)%liquid_heat_capacity_j_cm3_k,r%material(1)%gas_heat_capacity_j_cm3_k
  write(unit,'(*(es26.17e3,1x))')r%dz
  write(unit,'(*(es26.17e3,1x))')(r%material(i)%theta_sat,i=1,n)
  write(unit,'(*(es26.17e3,1x))')(r%material(i)%solid_heat_capacity_j_cm3_k,i=1,n)
  write(unit,'(*(es26.17e3,1x))')r%water0
  write(unit,'(*(es26.17e3,1x))')r%water1
  write(unit,'(*(es26.17e3,1x))')r%temperature0
  if(n>1)write(unit,'(*(es26.17e3,1x))')r%conductance
  write(unit,'(*(es26.17e3,1x))')r%water_face
  write(unit,'(*(es26.17e3,1x))')r%gas_face
  write(unit,'(*(es26.17e3,1x))')r%water_in
  write(unit,'(*(es26.17e3,1x))')r%water_out
  write(unit,'(*(es26.17e3,1x))')r%gas_in
  write(unit,'(*(es26.17e3,1x))')r%gas_out
  write(unit,'(*(es26.17e3,1x))')r%water_source_t
  write(unit,'(*(es26.17e3,1x))')r%gas_source_t
  do i=1,n
   write(unit,'(i0,1x,i0)')merge(1,0,r%water_source_available(i)),merge(1,0,r%gas_source_available(i))
  end do
  write(unit,'(*(es26.17e3,1x))')r%water_boundary_t
  write(unit,'(*(es26.17e3,1x))')r%gas_boundary_t
  write(unit,'(i0,1x,i0)')merge(1,0,r%water_boundary_available(1)),merge(1,0,r%water_boundary_available(2))
  write(unit,'(i0,1x,i0)')merge(1,0,r%gas_boundary_available(1)),merge(1,0,r%gas_boundary_available(2))
  write(unit,'(*(es26.17e3,1x))')r%heat_into
  write(unit,'(*(es26.17e3,1x))')r%contact
  write(unit,'(*(es26.17e3,1x))')r%contact_t
  write(unit,'(i0,1x,i0)')merge(1,0,r%heat_available(1)),merge(1,0,r%heat_available(2))
  write(unit,'(i0,1x,i0)')merge(1,0,r%contact_available(1)),merge(1,0,r%contact_available(2))
  write(unit,'(5(i0,1x))')merge(1,0,r%phase_change_active),merge(1,0,r%vapor_active),merge(1,0,r%snow_active), &
   merge(1,0,r%macro_active),merge(1,0,r%mechanical_active)
 end subroutine
 subroutine write_energy08_result(unit,result)
  integer,intent(in)::unit
  type(soil_energy08_result_t),intent(in)::result
  integer::i
  write(unit,'(a,1x,i0,3(1x,l1))')'STATUS',result%status,result%produced,result%complete_for_soil_contract,result%full_swap_energy_complete
  if(.not.result%produced)return
  write(unit,'(a,3(1x,es26.17e3))')'BALANCE',result%storage_change,result%external_energy,result%residual
  do i=1,size(result%temperature)
   write(unit,'(a,1x,i0,4(1x,es26.17e3))')'NODE',i,result%temperature(i),result%cell_storage_change(i),result%cell_external_energy(i),result%cell_residual(i)
  end do
  do i=1,size(result%conductive_energy)
   write(unit,'(a,1x,i0,3(1x,es26.17e3))')'FACE',i,result%conductive_energy(i),result%water_energy(i),result%gas_energy(i)
  end do
 end subroutine
end module
