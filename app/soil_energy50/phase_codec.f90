! Complete persistent positive-ice cache; unchanged state-free words48 helpers.
module mod_phase_cache50_codec
 use iso_fortran_env,only:int64,real64,real128
 use mod_owner_words48
 use mod_phase_energy13
 use mod_pure_water_phase31
 use mod_open_water_phase33
 use mod_soil_energy08
 use mod_persistent_phase_soil50
 implicit none
 private
 integer,parameter,public::PC50_OK=0,PC50_FORMAT=5041,PC50_STATE=5042
 public::encode_phase_cache50,decode_phase_cache50
contains
 subroutine write_water(v,q,n)
  integer(int64),allocatable,intent(inout)::v(:)
  type(pure_water31_state_t),intent(in)::q
  integer,intent(in)::n
  call put_d48(v,q%liquid)
  call put_d48(v,q%ice)
  call put_d48(v,q%temperature)
 end subroutine
 subroutine read_water(r,q,n)
  type(word_reader48_t),intent(inout)::r
  type(pure_water31_state_t),intent(out)::q
  integer,intent(in)::n
  q%liquid=get_d48(r)
  q%ice=get_d48(r)
  q%temperature=get_d48(r)
 end subroutine
 subroutine write_state(v,q,n)
  integer(int64),allocatable,intent(inout)::v(:)
  type(open_water33_state_t),intent(in)::q
  integer,intent(in)::n
  call write_water(v,q%water,n)
  call put_l48(v,q%temperature_available)
 end subroutine
 subroutine read_state(r,q,n)
  type(word_reader48_t),intent(inout)::r
  type(open_water33_state_t),intent(out)::q
  integer,intent(in)::n
  call read_water(r,q%water,n)
  q%temperature_available=get_l48(r)
 end subroutine
 subroutine write_request(v,q,n)
  integer(int64),allocatable,intent(inout)::v(:)
  type(phase_energy13_request_t),intent(in)::q
  integer,intent(in)::n
  call put_d48(v,q%tref)
  call put_d48(v,q%tmin)
  call put_d48(v,q%tmax)
  call put_l48(v,q%properties_available)
  call put_i48(v,q%conduction_role)
  call put_i48(v,q%solid_role)
  call put_s48(v,q%phase_owner)
  call put_s48(v,q%conduction_owner)
  call put_i148(v,q%phase)
  call put_d148(v,q%cp)
  call put_d148(v,q%href)
  call put_d148(v,q%t0)
  call put_d148(v,q%t1)
  call put_d148(v,q%solid)
  call put_d248(v,q%m0)
  call put_d248(v,q%m1)
  call put_d248(v,q%face)
  call put_d248(v,q%source_in)
  call put_d248(v,q%source_out)
  call put_d248(v,q%source_t)
  call put_d248(v,q%boundary_t)
  call put_d348(v,q%transfer)
  call put_d148(v,q%conduction)
  call put_d148(v,q%heat)
  call put_l248(v,q%inventory_known)
  call put_l248(v,q%source_t_known)
  call put_l248(v,q%boundary_t_known)
  call put_l148(v,q%solid_known)
  call put_l148(v,q%conduction_known)
  call put_l148(v,q%heat_known)
  call put_l148(v,q%transfer_known)
 end subroutine
 subroutine read_request(r,q,n)
  type(word_reader48_t),intent(inout)::r
  type(phase_energy13_request_t),intent(out)::q
  integer,intent(in)::n
  q%tref=get_d48(r)
  q%tmin=get_d48(r)
  q%tmax=get_d48(r)
  q%properties_available=get_l48(r)
  q%conduction_role=get_i48(r)
  q%solid_role=get_i48(r)
  q%phase_owner=get_s48(r)
  q%conduction_owner=get_s48(r)
  call get_i148(r,q%phase,[3])
  call get_d148(r,q%cp,[3])
  call get_d148(r,q%href,[3])
  call get_d148(r,q%t0,[1])
  call get_d148(r,q%t1,[1])
  call get_d148(r,q%solid,[1])
  call get_d248(r,q%m0,[3,1])
  call get_d248(r,q%m1,[3,1])
  call get_d248(r,q%face,[3,2])
  call get_d248(r,q%source_in,[3,1])
  call get_d248(r,q%source_out,[3,1])
  call get_d248(r,q%source_t,[3,1])
  call get_d248(r,q%boundary_t,[3,2])
  call get_d348(r,q%transfer,[3,3,1])
  call get_d148(r,q%conduction,[2])
  call get_d148(r,q%heat,[1])
  call get_l248(r,q%inventory_known,[3,2])
  call get_l248(r,q%source_t_known,[3,1])
  call get_l248(r,q%boundary_t_known,[3,2])
  call get_l148(r,q%solid_known,[1])
  call get_l148(r,q%conduction_known,[2])
  call get_l148(r,q%heat_known,[1])
  call get_l148(r,q%transfer_known,[1])
 end subroutine
 subroutine write_ledger(v,q,n)
  integer(int64),allocatable,intent(inout)::v(:)
  type(phase_energy13_result_t),intent(in)::q
  integer,intent(in)::n
  call put_i48(v,q%status)
  call put_l48(v,q%evaluated)
  call put_l48(v,q%admissible)
  call put_l48(v,q%phase_equilibrium_qualified)
  call put_l48(v,q%whole_swap_energy_qualified)
  call put_d48(v,q%water_column)
  call put_d48(v,q%dry_gas_column)
  call put_d48(v,q%energy_column)
  call put_d248(v,q%mass_residual)
  call put_d148(v,q%phase_column)
  call put_d148(v,q%energy_residual)
  call put_d148(v,q%u0)
  call put_d148(v,q%u1)
  call put_d248(v,q%phase_energy_face)
  call put_d148(v,q%net_energy)
 end subroutine
 subroutine read_ledger(r,q,n)
  type(word_reader48_t),intent(inout)::r
  type(phase_energy13_result_t),intent(out)::q
  integer,intent(in)::n
  q%status=get_i48(r)
  q%evaluated=get_l48(r)
  q%admissible=get_l48(r)
  q%phase_equilibrium_qualified=get_l48(r)
  q%whole_swap_energy_qualified=get_l48(r)
  q%water_column=get_d48(r)
  q%dry_gas_column=get_d48(r)
  q%energy_column=get_d48(r)
  call get_d248(r,q%mass_residual,[3,1])
  call get_d148(r,q%phase_column,[3])
  call get_d148(r,q%energy_residual,[1])
  call get_d148(r,q%u0,[1])
  call get_d148(r,q%u1,[1])
  call get_d248(r,q%phase_energy_face,[3,2])
  call get_d148(r,q%net_energy,[1])
 end subroutine
 subroutine write_pure(v,q,n)
  integer(int64),allocatable,intent(inout)::v(:)
  type(pure_water31_result_t),intent(in)::q
  integer,intent(in)::n
  call put_i48(v,q%status)
  call put_l48(v,q%evaluated)
  call put_l48(v,q%candidate_available)
  call put_l48(v,q%soil_freezing_curve_qualified)
  call put_l48(v,q%whole_swap_energy_qualified)
  call write_water(v,q%candidate,n)
  call write_ledger2(v,q%ledger,n)
 end subroutine
 subroutine read_pure(r,q,n)
  type(word_reader48_t),intent(inout)::r
  type(pure_water31_result_t),intent(out)::q
  integer,intent(in)::n
  q%status=get_i48(r)
  q%evaluated=get_l48(r)
  q%candidate_available=get_l48(r)
  q%soil_freezing_curve_qualified=get_l48(r)
  q%whole_swap_energy_qualified=get_l48(r)
  call read_water(r,q%candidate,n)
  call read_ledger2(r,q%ledger,n)
 end subroutine
 subroutine write_open(v,q,n)
  integer(int64),allocatable,intent(inout)::v(:)
  type(open_water33_result_t),intent(in)::q
  integer,intent(in)::n
  call put_i48(v,q%status)
  call put_i48(v,q%parent_status)
  call put_i48(v,q%completed_stages)
  call put_l48(v,q%candidate_available)
  call put_l48(v,q%export_available)
  call write_state(v,q%candidate,n)
  call write_water(v,q%mixed,n)
  call write_water(v,q%after_sublimation,n)
  call write_water(v,q%heated,n)
  call put_d48(v,q%liquid_export)
  call put_d48(v,q%liquid_export_t)
  call put_d48(v,q%vapor_export)
  call put_d48(v,q%vapor_export_t)
  call put_d48(v,q%full_mass_residual)
  call put_d48(v,q%full_energy_residual)
  call put_d48(v,q%allocated_sublimation_heat)
  call put_d48(v,q%remaining_heat)
  call put_d48(v,q%mix_reference_mass)
  call put_d48(v,q%mix_reference_heat)
  call write_request(v,q%mix_request,n)
  call write_request(v,q%sublimation_request,n)
  call write_request(v,q%drain_request,n)
  call write_ledger(v,q%mix_ledger,n)
  call write_ledger(v,q%sublimation_ledger,n)
  call write_ledger(v,q%drain_ledger,n)
  call write_pure(v,q%mix_inverse,n)
  call write_pure(v,q%thermal_inverse,n)
 end subroutine
 subroutine read_open(r,q,n)
  type(word_reader48_t),intent(inout)::r
  type(open_water33_result_t),intent(out)::q
  integer,intent(in)::n
  q%status=get_i48(r)
  q%parent_status=get_i48(r)
  q%completed_stages=get_i48(r)
  q%candidate_available=get_l48(r)
  q%export_available=get_l48(r)
  call read_state(r,q%candidate,n)
  call read_water(r,q%mixed,n)
  call read_water(r,q%after_sublimation,n)
  call read_water(r,q%heated,n)
  q%liquid_export=get_d48(r)
  q%liquid_export_t=get_d48(r)
  q%vapor_export=get_d48(r)
  q%vapor_export_t=get_d48(r)
  q%full_mass_residual=get_d48(r)
  q%full_energy_residual=get_d48(r)
  q%allocated_sublimation_heat=get_d48(r)
  q%remaining_heat=get_d48(r)
  q%mix_reference_mass=get_d48(r)
  q%mix_reference_heat=get_d48(r)
  call read_request(r,q%mix_request,n)
  call read_request(r,q%sublimation_request,n)
  call read_request(r,q%drain_request,n)
  call read_ledger(r,q%mix_ledger,n)
  call read_ledger(r,q%sublimation_ledger,n)
  call read_ledger(r,q%drain_ledger,n)
  call read_pure(r,q%mix_inverse,n)
  call read_pure(r,q%thermal_inverse,n)
 end subroutine
 subroutine write_soil(v,q,n)
  integer(int64),allocatable,intent(inout)::v(:)
  type(soil_energy08_result_t),intent(in)::q
  integer,intent(in)::n
  call put_i48(v,q%status)
  call put_l48(v,q%produced)
  call put_l48(v,q%complete_for_soil_contract)
  call put_l48(v,q%full_swap_energy_complete)
  call put_l48(v,q%top_temperature_constrained)
  call put_d48(v,q%top_reaction_energy)
  call put_d48(v,q%storage_change)
  call put_d48(v,q%external_energy)
  call put_d48(v,q%residual)
  call put_d148(v,q%temperature)
  call put_d148(v,q%conductive_energy)
  call put_d148(v,q%water_energy)
  call put_d148(v,q%gas_energy)
  call put_d148(v,q%cell_storage_change)
  call put_d148(v,q%cell_external_energy)
  call put_d148(v,q%cell_residual)
 end subroutine
 subroutine read_soil(r,q,n)
  type(word_reader48_t),intent(inout)::r
  type(soil_energy08_result_t),intent(out)::q
  integer,intent(in)::n
  q%status=get_i48(r)
  q%produced=get_l48(r)
  q%complete_for_soil_contract=get_l48(r)
  q%full_swap_energy_complete=get_l48(r)
  q%top_temperature_constrained=get_l48(r)
  q%top_reaction_energy=get_d48(r)
  q%storage_change=get_d48(r)
  q%external_energy=get_d48(r)
  q%residual=get_d48(r)
  call get_d148(r,q%temperature,[n])
  call get_d148(r,q%conductive_energy,[n+1])
  call get_d148(r,q%water_energy,[n+1])
  call get_d148(r,q%gas_energy,[n+1])
  call get_d148(r,q%cell_storage_change,[n])
  call get_d148(r,q%cell_external_energy,[n])
  call get_d148(r,q%cell_residual,[n])
 end subroutine
 subroutine write_cache(v,q,n)
  integer(int64),allocatable,intent(inout)::v(:)
  type(persistent_phase_soil50_result_t),intent(in)::q
  integer,intent(in)::n
  call put_i48(v,q%status)
  call put_i48(v,q%initial_calls)
  call put_i48(v,q%soil_calls)
  call put_i48(v,q%phase_calls)
  call put_i48(v,q%scalar_iterations)
  call put_i48(v,q%last_initial_status)
  call put_i48(v,q%last_soil_status)
  call put_i48(v,q%last_phase_status)
  call put_l48(v,q%produced)
  call put_l48(v,q%whole_swap_energy_qualified)
  call put_l48(v,q%interface_temperature_available)
  call put_l48(v,q%empty_phase_after)
  call put_l48(v,q%no_liquid_export_validated)
  call put_d48(v,q%interface_temperature_c)
  call put_d48(v,q%phase_heat_used_j_m2)
  call put_q48(v,q%water_residual_kg_m2)
  call put_q48(v,q%phase_source_closure_j_m2)
  call write_soil(v,q%soil,n)
  call write_open(v,q%phase,n)
  call put_d48(v,q%contact_temperature_used)
  call put_d48(v,q%contact_into_phase_j_m2)
  call put_d48(v,q%contact_law_residual_j_m2)
  call put_d48(v,q%heat_rounding_residual_j_m2)
  call put_d48(v,q%incoming_phase_energy_j_m2)
  call put_d48(v,q%vapor_export_energy_j_m2)
  call put_d48(v,q%liquid_export_energy_j_m2)
  call put_d48(v,q%phase_boundary_energy_j_m2)
  call put_d48(v,q%soil_inventory_change_j_m2)
  call put_d48(v,q%phase_inventory_change_j_m2)
  call put_d48(v,q%soil_boundary_energy_j_m2)
  call put_d48(v,q%external_phase_heat_j_m2)
  call put_d48(v,q%combined_residual_j_m2)
  call put_d48(v,q%absorbed_shortwave_j_m2)
  call put_d48(v,q%absorbed_longwave_j_m2)
  call put_d48(v,q%outgoing_longwave_j_m2)
  call put_d48(v,q%sensible_air_j_m2)
  call put_d48(v,q%atmosphere_law_residual_j_m2)
  call put_d48(v,q%combined_temperature_law_residual_j_m2)
  call put_q48(v,q%internal_mass_residual_kg_m2)
  call put_q48(v,q%internal_enthalpy_residual_j_m2)
  call put_d48(v,q%soil_liquid_receive_energy_j_m2)
  call put_d48(v,q%combined_exterior_energy_j_m2)
 end subroutine
 subroutine read_cache(r,q,n)
  type(word_reader48_t),intent(inout)::r
  type(persistent_phase_soil50_result_t),intent(out)::q
  integer,intent(in)::n
  q%status=get_i48(r)
  q%initial_calls=get_i48(r)
  q%soil_calls=get_i48(r)
  q%phase_calls=get_i48(r)
  q%scalar_iterations=get_i48(r)
  q%last_initial_status=get_i48(r)
  q%last_soil_status=get_i48(r)
  q%last_phase_status=get_i48(r)
  q%produced=get_l48(r)
  q%whole_swap_energy_qualified=get_l48(r)
  q%interface_temperature_available=get_l48(r)
  q%empty_phase_after=get_l48(r)
  q%no_liquid_export_validated=get_l48(r)
  q%interface_temperature_c=get_d48(r)
  q%phase_heat_used_j_m2=get_d48(r)
  q%water_residual_kg_m2=get_q48(r)
  q%phase_source_closure_j_m2=get_q48(r)
  call read_soil(r,q%soil,n)
  call read_open(r,q%phase,n)
  q%contact_temperature_used=get_d48(r)
  q%contact_into_phase_j_m2=get_d48(r)
  q%contact_law_residual_j_m2=get_d48(r)
  q%heat_rounding_residual_j_m2=get_d48(r)
  q%incoming_phase_energy_j_m2=get_d48(r)
  q%vapor_export_energy_j_m2=get_d48(r)
  q%liquid_export_energy_j_m2=get_d48(r)
  q%phase_boundary_energy_j_m2=get_d48(r)
  q%soil_inventory_change_j_m2=get_d48(r)
  q%phase_inventory_change_j_m2=get_d48(r)
  q%soil_boundary_energy_j_m2=get_d48(r)
  q%external_phase_heat_j_m2=get_d48(r)
  q%combined_residual_j_m2=get_d48(r)
  q%absorbed_shortwave_j_m2=get_d48(r)
  q%absorbed_longwave_j_m2=get_d48(r)
  q%outgoing_longwave_j_m2=get_d48(r)
  q%sensible_air_j_m2=get_d48(r)
  q%atmosphere_law_residual_j_m2=get_d48(r)
  q%combined_temperature_law_residual_j_m2=get_d48(r)
  q%internal_mass_residual_kg_m2=get_q48(r)
  q%internal_enthalpy_residual_j_m2=get_q48(r)
  q%soil_liquid_receive_energy_j_m2=get_d48(r)
  q%combined_exterior_energy_j_m2=get_d48(r)
 end subroutine
 subroutine write_ledger2(v,q,n)
  integer(int64),allocatable,intent(inout)::v(:)
  type(phase_energy13_result_t),intent(in)::q
  integer,intent(in)::n
  call put_i48(v,q%status)
  call put_l48(v,q%evaluated)
  call put_l48(v,q%admissible)
  call put_l48(v,q%phase_equilibrium_qualified)
  call put_l48(v,q%whole_swap_energy_qualified)
  call put_d48(v,q%water_column)
  call put_d48(v,q%dry_gas_column)
  call put_d48(v,q%energy_column)
  call put_d248(v,q%mass_residual)
  call put_d148(v,q%phase_column)
  call put_d148(v,q%energy_residual)
  call put_d148(v,q%u0)
  call put_d148(v,q%u1)
  call put_d248(v,q%phase_energy_face)
  call put_d148(v,q%net_energy)
 end subroutine
 subroutine read_ledger2(r,q,n)
  type(word_reader48_t),intent(inout)::r
  type(phase_energy13_result_t),intent(out)::q
  integer,intent(in)::n
  q%status=get_i48(r)
  q%evaluated=get_l48(r)
  q%admissible=get_l48(r)
  q%phase_equilibrium_qualified=get_l48(r)
  q%whole_swap_energy_qualified=get_l48(r)
  q%water_column=get_d48(r)
  q%dry_gas_column=get_d48(r)
  q%energy_column=get_d48(r)
  call get_d248(r,q%mass_residual,[2,1])
  call get_d148(r,q%phase_column,[2])
  call get_d148(r,q%energy_residual,[1])
  call get_d148(r,q%u0,[1])
  call get_d148(r,q%u1,[1])
  call get_d248(r,q%phase_energy_face,[2,2])
  call get_d148(r,q%net_energy,[1])
 end subroutine
 logical function arrays_request(q,n)result(ok)
  type(phase_energy13_request_t),intent(in)::q
  integer,intent(in)::n
  ok=.false.
  if(.not.allocated(q%phase))return
  if(any(shape(q%phase)/=[3]))return
  if(.not.allocated(q%cp))return
  if(any(shape(q%cp)/=[3]))return
  if(.not.allocated(q%href))return
  if(any(shape(q%href)/=[3]))return
  if(.not.allocated(q%t0))return
  if(any(shape(q%t0)/=[1]))return
  if(.not.allocated(q%t1))return
  if(any(shape(q%t1)/=[1]))return
  if(.not.allocated(q%solid))return
  if(any(shape(q%solid)/=[1]))return
  if(.not.allocated(q%m0))return
  if(any(shape(q%m0)/=[3,1]))return
  if(.not.allocated(q%m1))return
  if(any(shape(q%m1)/=[3,1]))return
  if(.not.allocated(q%face))return
  if(any(shape(q%face)/=[3,2]))return
  if(.not.allocated(q%source_in))return
  if(any(shape(q%source_in)/=[3,1]))return
  if(.not.allocated(q%source_out))return
  if(any(shape(q%source_out)/=[3,1]))return
  if(.not.allocated(q%source_t))return
  if(any(shape(q%source_t)/=[3,1]))return
  if(.not.allocated(q%boundary_t))return
  if(any(shape(q%boundary_t)/=[3,2]))return
  if(.not.allocated(q%transfer))return
  if(any(shape(q%transfer)/=[3,3,1]))return
  if(.not.allocated(q%conduction))return
  if(any(shape(q%conduction)/=[2]))return
  if(.not.allocated(q%heat))return
  if(any(shape(q%heat)/=[1]))return
  if(.not.allocated(q%inventory_known))return
  if(any(shape(q%inventory_known)/=[3,2]))return
  if(.not.allocated(q%source_t_known))return
  if(any(shape(q%source_t_known)/=[3,1]))return
  if(.not.allocated(q%boundary_t_known))return
  if(any(shape(q%boundary_t_known)/=[3,2]))return
  if(.not.allocated(q%solid_known))return
  if(any(shape(q%solid_known)/=[1]))return
  if(.not.allocated(q%conduction_known))return
  if(any(shape(q%conduction_known)/=[2]))return
  if(.not.allocated(q%heat_known))return
  if(any(shape(q%heat_known)/=[1]))return
  if(.not.allocated(q%transfer_known))return
  if(any(shape(q%transfer_known)/=[1]))return
  ok=.true.
 end function
 logical function arrays_ledger(q,n)result(ok)
  type(phase_energy13_result_t),intent(in)::q
  integer,intent(in)::n
  ok=.false.
  if(.not.allocated(q%mass_residual))return
  if(any(shape(q%mass_residual)/=[3,1]))return
  if(.not.allocated(q%phase_column))return
  if(any(shape(q%phase_column)/=[3]))return
  if(.not.allocated(q%energy_residual))return
  if(any(shape(q%energy_residual)/=[1]))return
  if(.not.allocated(q%u0))return
  if(any(shape(q%u0)/=[1]))return
  if(.not.allocated(q%u1))return
  if(any(shape(q%u1)/=[1]))return
  if(.not.allocated(q%phase_energy_face))return
  if(any(shape(q%phase_energy_face)/=[3,2]))return
  if(.not.allocated(q%net_energy))return
  if(any(shape(q%net_energy)/=[1]))return
  ok=.true.
 end function
 logical function arrays_ledger2(q,n)result(ok)
  type(phase_energy13_result_t),intent(in)::q
  integer,intent(in)::n
  ok=.false.
  if(.not.allocated(q%mass_residual))return
  if(any(shape(q%mass_residual)/=[2,1]))return
  if(.not.allocated(q%phase_column))return
  if(any(shape(q%phase_column)/=[2]))return
  if(.not.allocated(q%energy_residual))return
  if(any(shape(q%energy_residual)/=[1]))return
  if(.not.allocated(q%u0))return
  if(any(shape(q%u0)/=[1]))return
  if(.not.allocated(q%u1))return
  if(any(shape(q%u1)/=[1]))return
  if(.not.allocated(q%phase_energy_face))return
  if(any(shape(q%phase_energy_face)/=[2,2]))return
  if(.not.allocated(q%net_energy))return
  if(any(shape(q%net_energy)/=[1]))return
  ok=.true.
 end function
 logical function arrays_soil(q,n)result(ok)
  type(soil_energy08_result_t),intent(in)::q
  integer,intent(in)::n
  ok=.false.
  if(.not.allocated(q%temperature))return
  if(any(shape(q%temperature)/=[n]))return
  if(.not.allocated(q%conductive_energy))return
  if(any(shape(q%conductive_energy)/=[n+1]))return
  if(.not.allocated(q%water_energy))return
  if(any(shape(q%water_energy)/=[n+1]))return
  if(.not.allocated(q%gas_energy))return
  if(any(shape(q%gas_energy)/=[n+1]))return
  if(.not.allocated(q%cell_storage_change))return
  if(any(shape(q%cell_storage_change)/=[n]))return
  if(.not.allocated(q%cell_external_energy))return
  if(any(shape(q%cell_external_energy)/=[n]))return
  if(.not.allocated(q%cell_residual))return
  if(any(shape(q%cell_residual)/=[n]))return
  ok=.true.
 end function
 ! This codec validates retained states; it never replays an energy/phase solver.
 subroutine pack_cache50(q,n,words)
  type(persistent_phase_soil50_result_t),intent(in)::q
  integer,intent(in)::n
  integer(int64),allocatable,intent(out)::words(:)
  words=[transfer('S5PC5001',0_int64),1_int64,int(n,int64)]
  call write_cache(words,q,n)
 end subroutine
 subroutine encode_phase_cache50(q,n,words,status)
  type(persistent_phase_soil50_result_t),intent(in)::q
  integer,intent(in)::n
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  integer(int64),allocatable::raw(:)
  type(persistent_phase_soil50_result_t)::checked
  allocate(words(0));status=PC50_STATE
  if(n<1.or.n>1000)return
  call pack_cache50(q,n,raw)
  call decode_phase_cache50(raw,n,checked,status)
  if(status==PC50_OK)words=raw
 end subroutine
 subroutine decode_phase_cache50(words,n,q,status,failure_word)
  integer(int64),intent(in)::words(:)
  integer,intent(in)::n
  type(persistent_phase_soil50_result_t),intent(out)::q
  integer,intent(out)::status
  integer,optional,intent(out)::failure_word
  type(word_reader48_t)::r
  type(persistent_phase_soil50_result_t)::candidate,empty
  integer(int64),allocatable::canonical(:)
  integer::version,count
  q=persistent_phase_soil50_result_t();status=PC50_FORMAT
  if(present(failure_word))failure_word=1
  if(n<1.or.n>1000)return
  call start48(r,words)
  if(word48(r)/=transfer('S5PC5001',0_int64))return
  version=get_i48(r);count=get_i48(r)
  if(.not.r%ok.or.version/=1.or.count/=n)return
  call read_cache(r,candidate,n)
  if(present(failure_word))failure_word=r%pos
  if(.not.r%ok.or.r%pos/=size(words)+1)return
  status=PC50_STATE
  if(candidate%produced)then
   if(.not.cache_valid50(candidate,n))return
  else
   call pack_cache50(empty,n,canonical)
   if(size(canonical)/=size(words))return
   if(any(canonical/=words))return
  endif
  call pack_cache50(candidate,n,canonical)
  if(size(canonical)/=size(words))return
  if(any(canonical/=words))return
  q=candidate;status=PC50_OK
  if(present(failure_word))failure_word=0
 end subroutine
 logical function request_valid50(q)result(ok)
  type(phase_energy13_request_t),intent(in)::q
  ok=.false.;if(.not.arrays_request(q,1))return
  if(any(q%phase/=[1,2,3]).or.any(q%cp<=0d0))return
  if(any(q%cp(1:2)/=[4180d0,1819d0]).or.any(q%href/=[0d0,2501000d0,-333580d0]))return
  if(q%tref/=0d0.or.q%tmin<=-273.15d0.or.q%tmin>=0d0.or.q%tmax<=0d0)return
  if(.not.q%properties_available.or.q%conduction_role/=PE_PURE_CONDUCTION.or.q%solid_role/=PE_SENSIBLE_SOLID)return
  if(len_trim(q%phase_owner)==0.or.len_trim(q%conduction_owner)==0)return
  if(.not.all(q%inventory_known).or..not.all(q%source_t_known).or..not.all(q%boundary_t_known))return
  if(.not.all(q%solid_known).or..not.all(q%conduction_known).or..not.all(q%heat_known).or..not.all(q%transfer_known))return
  if(any(q%t0<q%tmin).or.any(q%t0>q%tmax).or.any(q%t1<q%tmin).or.any(q%t1>q%tmax))return
  if(any(q%m0<0d0).or.any(q%m1<0d0).or.any(q%source_in<0d0).or.any(q%source_out<0d0))return
  if(any(q%transfer<0d0).or.any(q%solid/=0d0).or.any(q%conduction/=0d0))return
  if(any(q%source_t<q%tmin).or.any(q%source_t>q%tmax))return
  if(any(q%boundary_t<q%tmin).or.any(q%boundary_t>q%tmax))return
  ok=.true.
 end function
 logical function ledger_valid50(q,phases)result(ok)
  type(phase_energy13_result_t),intent(in)::q
  integer,optional,intent(in)::phases
  ok=.false.
  if(present(phases))then
   if(phases/=2)return
   if(.not.arrays_ledger2(q,1))return
  else
   if(.not.arrays_ledger(q,1))return
  endif
  if(q%status/=PE_OK.or..not.q%evaluated.or..not.q%admissible)return
  if(q%whole_swap_energy_qualified.or.q%phase_equilibrium_qualified)return
  if(abs(q%water_column)>1d-12.or.abs(q%dry_gas_column)>1d-12.or.abs(q%energy_column)>1d-5)return
  if(maxval(abs(q%mass_residual))>1d-12.or.maxval(abs(q%energy_residual))>1d-5)return
  ok=.true.
 end function
 logical function water_valid50(w,lo,hi)result(ok)
  type(pure_water31_state_t),intent(in)::w
  real(real64),intent(in)::lo,hi
  ok=min(w%liquid,w%ice)>=0d0.and.w%temperature>=lo.and.w%temperature<=hi
  if(w%ice>0d0.and.w%liquid>0d0)ok=ok.and.w%temperature==0d0
  if(w%ice>0d0)ok=ok.and.w%temperature<=0d0
  if(w%liquid>0d0)ok=ok.and.w%temperature>=0d0
 end function
 logical function pure_valid50(q,lo,hi)result(ok)
  type(pure_water31_result_t),intent(in)::q
  real(real64),intent(in)::lo,hi
  ok=.false.
  if(q%status/=PW31_OK.or..not.q%evaluated.or..not.q%candidate_available)return
  if(q%soil_freezing_curve_qualified.or.q%whole_swap_energy_qualified)return
  if(.not.water_valid50(q%candidate,lo,hi).or..not.ledger_valid50(q%ledger,2))return
  ok=.true.
 end function
 logical function cache_valid50(q,n)result(ok)
  type(persistent_phase_soil50_result_t),intent(in)::q
  integer,intent(in)::n
  real(real64)::lo,hi
  logical::empty
  ok=.false.
  if(q%status/=PS50_OK.or.q%whole_swap_energy_qualified.or.q%initial_calls/=1)return
  if(q%soil_calls<1.or.q%phase_calls<q%soil_calls.or.q%scalar_iterations<0.or.q%scalar_iterations>96)return
  if(q%last_initial_status/=0.or.q%last_soil_status/=0.or.q%last_phase_status/=0)return
  if(.not.q%interface_temperature_available.or..not.q%no_liquid_export_validated)return
  if(q%soil%status/=0.or..not.q%soil%produced.or..not.q%soil%complete_for_soil_contract)return
  if(q%soil%full_swap_energy_complete.or..not.arrays_soil(q%soil,n))return
  if(maxval(abs(q%soil%cell_residual))>1d-9.or.abs(q%soil%residual)>1d-9)return
  if(q%phase%status/=OW33_OK.or.q%phase%parent_status/=0.or.q%phase%completed_stages/=4)return
  if(.not.q%phase%candidate_available.or..not.q%phase%export_available)return
  if(.not.request_valid50(q%phase%mix_request).or..not.request_valid50(q%phase%sublimation_request))return
  if(.not.request_valid50(q%phase%drain_request))return
  if(.not.ledger_valid50(q%phase%mix_ledger).or..not.ledger_valid50(q%phase%sublimation_ledger))return
  if(.not.ledger_valid50(q%phase%drain_ledger))return
  lo=q%phase%mix_request%tmin;hi=q%phase%mix_request%tmax
  if(q%phase%sublimation_request%tmin/=lo.or.q%phase%drain_request%tmin/=lo)return
  if(q%phase%sublimation_request%tmax/=hi.or.q%phase%drain_request%tmax/=hi)return
  if(any(q%phase%sublimation_request%cp/=q%phase%mix_request%cp))return
  if(any(q%phase%drain_request%cp/=q%phase%mix_request%cp))return
  if(.not.pure_valid50(q%phase%mix_inverse,lo,hi).or..not.pure_valid50(q%phase%thermal_inverse,lo,hi))return
  if(.not.water_valid50(q%phase%mixed,lo,hi).or..not.water_valid50(q%phase%after_sublimation,lo,hi))return
  if(.not.water_valid50(q%phase%heated,lo,hi).or..not.water_valid50(q%phase%candidate%water,lo,hi))return
  if(q%interface_temperature_c/=q%phase%heated%temperature.or.q%contact_temperature_used/=q%interface_temperature_c)return
  empty=q%phase%candidate%water%liquid==0d0.and.q%phase%candidate%water%ice==0d0
  if(q%empty_phase_after.neqv.empty)return
  if(q%phase%candidate%temperature_available.eqv.empty)return
  if(empty.and.q%phase%candidate%water%temperature/=0d0)return
  if(min(q%phase%liquid_export,q%phase%vapor_export)<0d0)return
  if(abs(q%phase%full_mass_residual)>1d-12.or.abs(q%phase%full_energy_residual)>1d-5)return
  if(abs(q%water_residual_kg_m2)>1.e-12_real128.or.abs(q%phase_source_closure_j_m2)>1.e-10_real128)return
  if(abs(q%combined_residual_j_m2)>1d-5)return
  if(empty.or.q%phase%candidate%water%ice<=0d0.or.q%phase%liquid_export/=0d0)return
  if(abs(q%internal_mass_residual_kg_m2)>1.e-12_real128)return
  if(abs(q%internal_enthalpy_residual_j_m2)>1.e-5_real128)return
  if(abs(real(q%soil_liquid_receive_energy_j_m2,real128)-real(q%liquid_export_energy_j_m2,real128))>1.e-5_real128)return
  ok=.true.
 end function
end module
