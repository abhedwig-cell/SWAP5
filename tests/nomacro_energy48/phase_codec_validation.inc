 ! This codec validates retained states; it never replays an energy/phase solver.
 subroutine pack_cache48(q,n,words)
  type(terminal_phase_surface48_result_t),intent(in)::q
  integer,intent(in)::n
  integer(int64),allocatable,intent(out)::words(:)
  words=[transfer('S5PC4801',0_int64),1_int64,int(n,int64)]
  call write_cache(words,q,n)
 end subroutine
 subroutine encode_phase_cache48(q,n,words,status)
  type(terminal_phase_surface48_result_t),intent(in)::q
  integer,intent(in)::n
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  integer(int64),allocatable::raw(:)
  type(terminal_phase_surface48_result_t)::checked
  allocate(words(0));status=PC48_STATE
  if(n<1.or.n>1000)return
  call pack_cache48(q,n,raw)
  call decode_phase_cache48(raw,n,checked,status)
  if(status==PC48_OK)words=raw
 end subroutine
 subroutine decode_phase_cache48(words,n,q,status,failure_word)
  integer(int64),intent(in)::words(:)
  integer,intent(in)::n
  type(terminal_phase_surface48_result_t),intent(out)::q
  integer,intent(out)::status
  integer,optional,intent(out)::failure_word
  type(word_reader48_t)::r
  type(terminal_phase_surface48_result_t)::candidate,empty
  integer(int64),allocatable::canonical(:)
  integer::version,count
  q=terminal_phase_surface48_result_t();status=PC48_FORMAT
  if(present(failure_word))failure_word=1
  if(n<1.or.n>1000)return
  call start48(r,words)
  if(word48(r)/=transfer('S5PC4801',0_int64))return
  version=get_i48(r);count=get_i48(r)
  if(.not.r%ok.or.version/=1.or.count/=n)return
  call read_cache(r,candidate,n)
  if(present(failure_word))failure_word=r%pos
  if(.not.r%ok.or.r%pos/=size(words)+1)return
  status=PC48_STATE
  if(candidate%produced)then
   if(.not.cache_valid48(candidate,n))return
  else
   call pack_cache48(empty,n,canonical)
   if(size(canonical)/=size(words))return
   if(any(canonical/=words))return
  endif
  call pack_cache48(candidate,n,canonical)
  if(size(canonical)/=size(words))return
  if(any(canonical/=words))return
  q=candidate;status=PC48_OK
  if(present(failure_word))failure_word=0
 end subroutine
 logical function request_valid48(q)result(ok)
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
 logical function ledger_valid48(q,phases)result(ok)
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
 logical function water_valid48(w,lo,hi)result(ok)
  type(pure_water31_state_t),intent(in)::w
  real(real64),intent(in)::lo,hi
  ok=min(w%liquid,w%ice)>=0d0.and.w%temperature>=lo.and.w%temperature<=hi
  if(w%ice>0d0.and.w%liquid>0d0)ok=ok.and.w%temperature==0d0
  if(w%ice>0d0)ok=ok.and.w%temperature<=0d0
  if(w%liquid>0d0)ok=ok.and.w%temperature>=0d0
 end function
 logical function pure_valid48(q,lo,hi)result(ok)
  type(pure_water31_result_t),intent(in)::q
  real(real64),intent(in)::lo,hi
  ok=.false.
  if(q%status/=PW31_OK.or..not.q%evaluated.or..not.q%candidate_available)return
  if(q%soil_freezing_curve_qualified.or.q%whole_swap_energy_qualified)return
  if(.not.water_valid48(q%candidate,lo,hi).or..not.ledger_valid48(q%ledger,2))return
  ok=.true.
 end function
 logical function cache_valid48(q,n)result(ok)
  type(terminal_phase_surface48_result_t),intent(in)::q
  integer,intent(in)::n
  real(real64)::lo,hi
  logical::empty
  ok=.false.
  if(q%status/=TPS48_OK.or.q%whole_swap_energy_qualified.or.q%initial_calls/=1)return
  if(q%soil_calls<1.or.q%phase_calls<q%soil_calls.or.q%scalar_iterations<0.or.q%scalar_iterations>96)return
  if(q%last_initial_status/=0.or.q%last_soil_status/=0.or.q%last_phase_status/=0)return
  if(.not.q%interface_temperature_available.or..not.q%external_receiver_validated)return
  if(q%soil%status/=0.or..not.q%soil%produced.or..not.q%soil%complete_for_soil_contract)return
  if(q%soil%full_swap_energy_complete.or..not.arrays_soil(q%soil,n))return
  if(maxval(abs(q%soil%cell_residual))>1d-9.or.abs(q%soil%residual)>1d-9)return
  if(q%phase%status/=OW33_OK.or.q%phase%parent_status/=0.or.q%phase%completed_stages/=4)return
  if(.not.q%phase%candidate_available.or..not.q%phase%export_available)return
  if(.not.request_valid48(q%phase%mix_request).or..not.request_valid48(q%phase%sublimation_request))return
  if(.not.request_valid48(q%phase%drain_request))return
  if(.not.ledger_valid48(q%phase%mix_ledger).or..not.ledger_valid48(q%phase%sublimation_ledger))return
  if(.not.ledger_valid48(q%phase%drain_ledger))return
  lo=q%phase%mix_request%tmin;hi=q%phase%mix_request%tmax
  if(q%phase%sublimation_request%tmin/=lo.or.q%phase%drain_request%tmin/=lo)return
  if(q%phase%sublimation_request%tmax/=hi.or.q%phase%drain_request%tmax/=hi)return
  if(any(q%phase%sublimation_request%cp/=q%phase%mix_request%cp))return
  if(any(q%phase%drain_request%cp/=q%phase%mix_request%cp))return
  if(.not.pure_valid48(q%phase%mix_inverse,lo,hi).or..not.pure_valid48(q%phase%thermal_inverse,lo,hi))return
  if(.not.water_valid48(q%phase%mixed,lo,hi).or..not.water_valid48(q%phase%after_sublimation,lo,hi))return
  if(.not.water_valid48(q%phase%heated,lo,hi).or..not.water_valid48(q%phase%candidate%water,lo,hi))return
  if(q%interface_temperature_c/=q%phase%heated%temperature.or.q%contact_temperature_used/=q%interface_temperature_c)return
  empty=q%phase%candidate%water%liquid==0d0.and.q%phase%candidate%water%ice==0d0
  if(q%empty_phase_after.neqv.empty)return
  if(q%phase%candidate%temperature_available.eqv.empty)return
  if(empty.and.q%phase%candidate%water%temperature/=0d0)return
  if(min(q%phase%liquid_export,q%phase%vapor_export)<0d0)return
  if(abs(q%phase%full_mass_residual)>1d-12.or.abs(q%phase%full_energy_residual)>1d-5)return
  if(abs(q%water_residual_kg_m2)>1.e-12_real128.or.abs(q%phase_source_closure_j_m2)>1.e-10_real128)return
  if(abs(q%combined_residual_j_m2)>1d-5)return
  ok=.true.
 end function
