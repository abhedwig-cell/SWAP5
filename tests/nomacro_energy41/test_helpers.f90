! TEST-only extra procedures; excluded caches/counters have no physical ownership.
 subroutine test_arm41()
  if(.not.pending.or.steps/=1.or.test_armed41)error stop 'E41 TEST arm requires one already accepted actual radiative interval'
  test_armed41=.true.
 end subroutine
 subroutine test_snapshot41(prefix)
  use mod_snow,only:ssnow,slw
  character(*),intent(in)::prefix
  integer::unit
  open(newunit=unit,file=prefix//'-owned.bin',status='new',access='stream',form='unformatted')
  call write_owner40(unit,accepted)
  write(unit)pending,steps,phase_step_active,working_phase%water%liquid,working_phase%water%ice, &
   working_phase%water%temperature,working_phase%temperature_available,elapsed,soil_in,top_water,soil_start,top_energy, &
   expected_clock,pending_snow,pending_liquid,ssnow,slw,step_water,step_temperature,atmosphere_in
  close(unit)
  call save(prefix//'-daily-phase.bin',phase_trial)
  open(newunit=unit,file=prefix//'-complete-contact-cache.bin',status='new',access='stream',form='unformatted')
  write(unit)capture_result(contact_trial);close(unit)
 end subroutine
 subroutine test_observe41(stage,request,soil,p,prior,amount,phase)
  use mod_soil_energy08_packet
  integer,intent(in)::stage
  type(soil_energy08_request_t),intent(in)::request
  type(soil_energy08_result_t),intent(in)::soil
  type(pure_water31_properties_t),intent(in)::p
  type(pure_water31_state_t),intent(in)::prior
  real(real64),intent(in)::amount
  type(pure_water31_result_t),intent(in)::phase
  integer::u
  if(stage==1)then
   test_serial41=test_serial41+1
   if(test_parent_unit41==0)open(newunit=test_parent_unit41,file='TEST_SOIL_PARENTS.txt',status='new')
   write(test_parent_unit41,'(a,2(1x,i0))')'ENERGY08_STEP',test_serial41,1
   call write_energy08_request(test_parent_unit41,request);call write_energy08_result(test_parent_unit41,soil);flush(test_parent_unit41)
  endif
  if(test_role_unit41==0)open(newunit=test_role_unit41,file='TEST_PARENT_ROLES.txt',status='new')
  write(test_role_unit41,'(4(i0,1x),2(l1,1x),10(es26.17e3,1x))')stage,test_serial41,soil%status,phase%status, &
   soil%produced,phase%candidate_available,p%ice_cp,p%tmin,p%tmax,prior%liquid,prior%ice,prior%temperature,amount, &
   phase%candidate%liquid,phase%candidate%ice,phase%candidate%temperature
  flush(test_role_unit41)
 end subroutine
 subroutine test_result41(result)
  type(atmosphere_phase_soil39_result_t),intent(in)::result
  integer::unit
  open(newunit=unit,file='TEST_CONTACT_RESULT.txt',status='new')
  write(unit,*)result%status,result%soil_calls,result%phase_calls,result%last_soil_status,result%last_phase_status,result%produced
  close(unit)
 end subroutine
 function bits(x)result(v)
  real(real64),intent(in)::x(:)
  integer(int64),allocatable::v(:)
  v=transfer(x,[0_int64],size(x))
 end function
 subroutine append(v,x)
  integer(int64),allocatable,intent(inout)::v(:)
  real(real64),allocatable,intent(in)::x(:)
  if(allocated(x))then
   v=[v,1_int64,int(size(x),int64),bits(x)]
  else
   v=[v,0_int64]
  endif
 end subroutine
 subroutine append2(v,x)
  integer(int64),allocatable,intent(inout)::v(:)
  real(real64),allocatable,intent(in)::x(:,:)
  if(allocated(x))then
   v=[v,1_int64,int(shape(x),int64),bits(reshape(x,[size(x)]))]
  else
   v=[v,0_int64]
  endif
 end subroutine
 function capture_soil(q)result(v)
  type(soil_energy08_result_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[int(q%status,int64),merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%complete_for_soil_contract), &
   merge(1_int64,0_int64,q%full_swap_energy_complete),merge(1_int64,0_int64,q%top_temperature_constrained), &
   bits([q%top_reaction_energy,q%storage_change,q%external_energy,q%residual])]
  call append(v,q%temperature);call append(v,q%conductive_energy);call append(v,q%water_energy);call append(v,q%gas_energy)
  call append(v,q%cell_storage_change);call append(v,q%cell_external_energy);call append(v,q%cell_residual)
 end function
 function capture_phase(q)result(v)
  type(pure_water31_result_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[int(q%status,int64),merge(1_int64,0_int64,q%evaluated),merge(1_int64,0_int64,q%candidate_available), &
   merge(1_int64,0_int64,q%soil_freezing_curve_qualified),merge(1_int64,0_int64,q%whole_swap_energy_qualified), &
   bits([q%candidate%liquid,q%candidate%ice,q%candidate%temperature]),int(q%ledger%status,int64), &
   merge(1_int64,0_int64,q%ledger%evaluated),merge(1_int64,0_int64,q%ledger%admissible), &
   merge(1_int64,0_int64,q%ledger%phase_equilibrium_qualified),merge(1_int64,0_int64,q%ledger%whole_swap_energy_qualified), &
   bits([q%ledger%water_column,q%ledger%dry_gas_column,q%ledger%energy_column])]
  call append2(v,q%ledger%mass_residual);call append(v,q%ledger%phase_column);call append(v,q%ledger%energy_residual)
  call append(v,q%ledger%u0);call append(v,q%ledger%u1);call append2(v,q%ledger%phase_energy_face);call append(v,q%ledger%net_energy)
 end function
 function capture_result(q)result(v)
  type(atmosphere_phase_soil39_result_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[int([q%status,q%soil_calls,q%phase_calls,q%scalar_iterations,q%last_soil_status,q%last_phase_status],int64), &
   merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%whole_swap_energy_qualified),capture_soil(q%soil),capture_phase(q%phase), &
   bits([q%contact_temperature_used,q%contact_into_phase_j_m2,q%contact_law_residual_j_m2,q%heat_rounding_residual_j_m2, &
    q%soil_inventory_change_j_m2,q%phase_inventory_change_j_m2,q%external_soil_energy_j_m2,q%external_phase_heat_j_m2,q%combined_residual_j_m2, &
    q%absorbed_shortwave_j_m2,q%absorbed_longwave_j_m2,q%outgoing_longwave_j_m2,q%sensible_air_j_m2, &
    q%atmosphere_law_residual_j_m2,q%combined_temperature_law_residual_j_m2])]
 end function
