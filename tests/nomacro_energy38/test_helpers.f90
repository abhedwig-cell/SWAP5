! TEST-only extra procedures; excluded caches/counters have no physical ownership.
 subroutine test_arm38()
  if(.not.pending.or.steps/=0.or.test_armed38)error stop 'E38 TEST arm requires untouched pending interval'
  test_armed38=.true.
 end subroutine
 subroutine test_snapshot38(prefix)
  use mod_snow,only:ssnow,slw
  character(*),intent(in)::prefix
  integer::unit
  open(newunit=unit,file=prefix//'-owned.bin',status='new',access='stream',form='unformatted')
  call write_owner37(unit,accepted)
  write(unit)pending,steps,phase_step_active,working_phase%water%liquid,working_phase%water%ice, &
   working_phase%water%temperature,working_phase%temperature_available,elapsed,soil_in,top_water,soil_start,top_energy, &
   expected_clock,pending_snow,pending_liquid,ssnow,slw,step_water,step_temperature
  close(unit)
  call save(prefix//'-daily-phase.bin',phase_trial)
 end subroutine
 subroutine test_observe38(stage,request,soil,p,prior,amount,phase)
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
   test_serial38=test_serial38+1
   if(test_parent_unit38==0)open(newunit=test_parent_unit38,file='TEST_SOIL_PARENTS.txt',status='new')
   write(test_parent_unit38,'(a,2(1x,i0))')'ENERGY08_STEP',test_serial38,1
   call write_energy08_request(test_parent_unit38,request);call write_energy08_result(test_parent_unit38,soil);flush(test_parent_unit38)
  endif
  if(test_role_unit38==0)open(newunit=test_role_unit38,file='TEST_PARENT_ROLES.txt',status='new')
  write(test_role_unit38,'(4(i0,1x),2(l1,1x),10(es26.17e3,1x))')stage,test_serial38,soil%status,phase%status, &
   soil%produced,phase%candidate_available,p%ice_cp,p%tmin,p%tmax,prior%liquid,prior%ice,prior%temperature,amount, &
   phase%candidate%liquid,phase%candidate%ice,phase%candidate%temperature
  flush(test_role_unit38)
 end subroutine
 subroutine test_result38(result)
  type(phase_soil32_result_t),intent(in)::result
  integer::unit
  open(newunit=unit,file='TEST_CONTACT_RESULT.txt',status='new')
  write(unit,*)result%status,result%soil_calls,result%phase_calls,result%last_soil_status,result%last_phase_status,result%produced
  close(unit)
 end subroutine
