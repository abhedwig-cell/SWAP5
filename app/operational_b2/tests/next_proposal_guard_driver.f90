program unadmitted_next_guards
 use mod_operational_b2_boundary,only:operational_next_proposal_only,operational_trial_ready
 implicit none
 character(16)::mode
 call get_command_argument(1,mode)
 operational_next_proposal_only=.true.;operational_trial_ready=.true.
 if(trim(mode)=='water')then
  call operational_b2_accept_water()
 elseif(trim(mode)=='material')then
  call operational_b2_finish_material()
 else
  error stop 'unknown guard case'
 endif
 error stop 'unadmitted NEXT returned from acceptance'
end program
