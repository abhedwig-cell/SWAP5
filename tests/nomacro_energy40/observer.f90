module mod_open_phase40_observer
 use iso_fortran_env,only:real64
 use mod_open_water_phase33
 use mod_pure_water_phase31
 use mod_phase_energy13
 implicit none
 private
 public::save,phase
 contains
 subroutine save(path,v)
  character(*),intent(in)::path
  type(open_water33_result_t),intent(in)::v
  integer::unit
  open(newunit=unit,file=trim(path),access='stream',form='unformatted',status='new',action='write')
  write(unit)v%status,v%parent_status,v%completed_stages,v%candidate_available,v%export_available
  write(unit)v%candidate%water%liquid,v%candidate%water%ice,v%candidate%water%temperature,v%candidate%temperature_available
  write(unit)v%mixed%liquid,v%mixed%ice,v%mixed%temperature,v%after_sublimation%liquid, &
   v%after_sublimation%ice,v%after_sublimation%temperature,v%heated%liquid,v%heated%ice,v%heated%temperature
  write(unit)v%liquid_export,v%liquid_export_t,v%vapor_export,v%vapor_export_t,v%full_mass_residual, &
   v%full_energy_residual,v%allocated_sublimation_heat,v%remaining_heat,v%mix_reference_mass,v%mix_reference_heat
  call request(unit,v%mix_request);call request(unit,v%sublimation_request);call request(unit,v%drain_request)
  call ledger(unit,v%mix_ledger);call ledger(unit,v%sublimation_ledger);call ledger(unit,v%drain_ledger)
  call phase(unit,v%mix_inverse);call phase(unit,v%thermal_inverse)
  close(unit)
 end subroutine
 subroutine phase(unit,v)
  integer,intent(in)::unit
  type(pure_water31_result_t),intent(in)::v
  write(unit)v%status,v%evaluated,v%candidate_available,v%soil_freezing_curve_qualified,v%whole_swap_energy_qualified, &
   v%candidate%liquid,v%candidate%ice,v%candidate%temperature
  call ledger(unit,v%ledger)
 end subroutine
 subroutine ledger(unit,v)
  integer,intent(in)::unit
  type(phase_energy13_result_t),intent(in)::v
  write(unit)v%status,v%evaluated,v%admissible,v%phase_equilibrium_qualified,v%whole_swap_energy_qualified, &
   v%water_column,v%dry_gas_column,v%energy_column
  call r2(unit,v%mass_residual);call r1(unit,v%phase_column);call r1(unit,v%energy_residual)
  call r1(unit,v%u0);call r1(unit,v%u1);call r2(unit,v%phase_energy_face);call r1(unit,v%net_energy)
 end subroutine
 subroutine request(unit,v)
  integer,intent(in)::unit
  type(phase_energy13_request_t),intent(in)::v
  write(unit)v%tref,v%tmin,v%tmax,v%properties_available,v%conduction_role,v%solid_role,v%phase_owner,v%conduction_owner
  call i1(unit,v%phase);call r1(unit,v%cp);call r1(unit,v%href);call r1(unit,v%t0);call r1(unit,v%t1);call r1(unit,v%solid)
  call r2(unit,v%m0);call r2(unit,v%m1);call r2(unit,v%face);call r2(unit,v%source_in);call r2(unit,v%source_out)
  call r2(unit,v%source_t);call r2(unit,v%boundary_t);call r3(unit,v%transfer);call r1(unit,v%conduction);call r1(unit,v%heat)
  call l2(unit,v%inventory_known);call l2(unit,v%source_t_known);call l2(unit,v%boundary_t_known)
  call l1(unit,v%solid_known);call l1(unit,v%conduction_known);call l1(unit,v%heat_known);call l1(unit,v%transfer_known)
 end subroutine
 ! Every allocatable is serialized with availability, shape and values.
 ! No derived-type padding, file handles or opaque process memory is evidence.
 subroutine r1(unit,x)
  integer,intent(in)::unit
  real(real64),allocatable,intent(in)::x(:)
  write(unit)allocated(x)
  if(allocated(x))then
   write(unit)shape(x)
   write(unit)x
  endif
 end subroutine

 subroutine r2(unit,x)
  integer,intent(in)::unit
  real(real64),allocatable,intent(in)::x(:,:)
  write(unit)allocated(x)
  if(allocated(x))then
   write(unit)shape(x)
   write(unit)x
  endif
 end subroutine

 subroutine r3(unit,x)
  integer,intent(in)::unit
  real(real64),allocatable,intent(in)::x(:,:,:)
  write(unit)allocated(x)
  if(allocated(x))then
   write(unit)shape(x)
   write(unit)x
  endif
 end subroutine

 subroutine l1(unit,x)
  integer,intent(in)::unit
  logical,allocatable,intent(in)::x(:)
  write(unit)allocated(x)
  if(allocated(x))then
   write(unit)shape(x)
   write(unit)x
  endif
 end subroutine

 subroutine l2(unit,x)
  integer,intent(in)::unit
  logical,allocatable,intent(in)::x(:,:)
  write(unit)allocated(x)
  if(allocated(x))then
   write(unit)shape(x)
   write(unit)x
  endif
 end subroutine

 subroutine i1(unit,x)
  integer,intent(in)::unit
  integer,allocatable,intent(in)::x(:)
  write(unit)allocated(x)
  if(allocated(x))then
   write(unit)shape(x)
   write(unit)x
  endif
 end subroutine
end module
