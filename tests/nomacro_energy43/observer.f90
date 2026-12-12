module mod_open_phase43_observer
 use iso_fortran_env,only:real64
 use mod_open_water_phase33
 use mod_pure_water_phase31
 use mod_phase_energy13
 use mod_soil_energy08
 use mod_soil_energy08_packet
 implicit none
 private
 public::save,initial_packet,packet,observe43
 integer,save::all_soil=0,all_phase=0,roles=0,forcings=0,initial_stream=0,ordinal=0,serial=0,open_serial=0
 contains
 subroutine save(path,v)
  character(*),intent(in)::path
  type(open_water33_result_t),intent(in)::v
  integer::unit
  open(newunit=unit,file=trim(path),access='stream',form='unformatted',status='new',action='write')
  call packet(unit,v)
  close(unit)
 end subroutine
 subroutine packet(unit,v)
  integer,intent(in)::unit
  type(open_water33_result_t),intent(in)::v
  write(unit)v%status,v%parent_status,v%completed_stages,v%candidate_available,v%export_available
  write(unit)v%candidate%water%liquid,v%candidate%water%ice,v%candidate%water%temperature,v%candidate%temperature_available
  write(unit)v%mixed%liquid,v%mixed%ice,v%mixed%temperature,v%after_sublimation%liquid, &
   v%after_sublimation%ice,v%after_sublimation%temperature,v%heated%liquid,v%heated%ice,v%heated%temperature
  write(unit)v%liquid_export,v%liquid_export_t,v%vapor_export,v%vapor_export_t,v%full_mass_residual, &
   v%full_energy_residual,v%allocated_sublimation_heat,v%remaining_heat,v%mix_reference_mass,v%mix_reference_heat
  call request(unit,v%mix_request);call request(unit,v%sublimation_request);call request(unit,v%drain_request)
  call ledger(unit,v%mix_ledger);call ledger(unit,v%sublimation_ledger);call ledger(unit,v%drain_ledger)
  call initial_packet(unit,v%mix_inverse);call initial_packet(unit,v%thermal_inverse)
 end subroutine
 subroutine initial_packet(unit,v)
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
 subroutine observe43(stage,request,soil,properties,prior,open_forcing,initial,phase)
  integer,intent(in)::stage
  type(soil_energy08_request_t),intent(in)::request
  type(soil_energy08_result_t),intent(in)::soil
  type(pure_water31_properties_t),intent(in)::properties
  type(open_water33_state_t),intent(in)::prior
  type(open_water33_forcing_t),intent(in)::open_forcing
  type(pure_water31_result_t),intent(in)::initial
  type(open_water33_result_t),intent(in)::phase
  character(128)::filename
  integer::u
  if(roles==0)then
   open(newunit=roles,file='energy43-parent-roles.txt',status='new',action='write')
   open(newunit=forcings,file='energy43-parent-forcing.txt',status='new',action='write')
   open(newunit=all_soil,file='energy43-parent-soil.txt',status='new',action='write')
   open(newunit=all_phase,file='energy43-parent-phase.bin',status='new',access='stream',form='unformatted')
   open(newunit=initial_stream,file='energy43-parent-initial.bin',status='new',access='stream',form='unformatted')
  endif
  if(stage==0)ordinal=ordinal+1
  if(stage==1)then
   serial=serial+1;write(all_soil,'(a,2(1x,i0))')'ENERGY08_STEP',serial,1
   call write_energy08_request(all_soil,request);call write_energy08_result(all_soil,soil);flush(all_soil)
  endif
  if(stage==0)then
   call initial_packet(initial_stream,initial);flush(initial_stream)
  endif
  if(stage==2)then
   open_serial=open_serial+1;call packet(all_phase,phase);flush(all_phase)
   write(forcings,'(3(i0,1x),7(es26.17e3,1x),3(l1,1x))')ordinal,open_serial,serial, &
    open_forcing%snow,open_forcing%rain,open_forcing%snow_t,open_forcing%rain_t,open_forcing%heat,open_forcing%sublimation,open_forcing%retention, &
    open_forcing%available,open_forcing%snow_t_known,open_forcing%rain_t_known
   flush(forcings)
  endif
  write(roles,'(7(i0,1x),3(l1,1x))')ordinal,stage,serial,open_serial,soil%status,initial%status,phase%status, &
   soil%produced,initial%candidate_available,phase%candidate_available
  flush(roles)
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
