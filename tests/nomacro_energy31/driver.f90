program driver
 use iso_fortran_env,only:real64
 use mod_pure_water_phase31
 implicit none
 type(pure_water31_properties_t)::p
 type(pure_water31_state_t)::s
 type(pure_water31_result_t)::r,bad,retry
 real(real64)::heat
 integer::n,i,known,owner,hknown
 character(512)::before,after
 character(8192)::direct,again
 read(*,*)n
 do i=1,n
  read(*,*)p%ice_cp,p%tmin,p%tmax,known,owner,s%liquid,s%ice,s%temperature,heat,hknown
  p%available=known==1;p%owner=''
  if(owner==1)p%owner='LABELLED_CALORIC_CONTROL_NOT_HISTORICAL'
  before=snapshot()
  call trial_pure_water31(p,s,heat,hknown==1,r)
  after=snapshot();if(before/=after)error stop 'PW31 actual input mutation'
  direct=signature(r)
  call trial_pure_water31(p,s,heat,.false.,bad)
  if(bad%candidate_available.or.bad%status==PW31_OK)error stop 'PW31 missing heat accepted'
  if(before/=snapshot())error stop 'PW31 refusal input mutation'
  call trial_pure_water31(p,s,heat,hknown==1,retry)
  again=signature(retry)
  if(before/=snapshot().or.direct/=again)error stop 'PW31 actual exact retry failure'
  write(*,'(a,1x,i0,1x,a)')'RESULT',i,trim(direct)
 enddo
 contains
 function snapshot()result(body)
  character(512)::body
  integer::bits(14)
  bits=transfer([p%ice_cp,p%tmin,p%tmax,s%liquid,s%ice,s%temperature,heat],bits)
  write(body,'(14(z8.8,1x),l1,1x,i0,1x,a)')bits,p%available,hknown,p%owner
 end function
 function signature(v)result(body)
  type(pure_water31_result_t),intent(in)::v
  character(8192)::body
  character(4096)::tail
  body='';tail=''
  write(body,'(i0,1x,4(l1,1x),3(es26.17e3,1x),i0,1x,4(l1,1x),3(es26.17e3,1x),l1)') &
   v%status,v%evaluated,v%candidate_available,v%soil_freezing_curve_qualified,v%whole_swap_energy_qualified, &
   v%candidate%liquid,v%candidate%ice,v%candidate%temperature,v%ledger%status, &
   v%ledger%evaluated,v%ledger%admissible,v%ledger%phase_equilibrium_qualified,v%ledger%whole_swap_energy_qualified, &
   v%ledger%water_column,v%ledger%dry_gas_column,v%ledger%energy_column,allocated(v%ledger%mass_residual)
  if(allocated(v%ledger%mass_residual))then
   write(tail,'(*(es26.17e3,1x))')v%ledger%mass_residual,v%ledger%phase_column, &
    v%ledger%energy_residual,v%ledger%u0,v%ledger%u1,v%ledger%phase_energy_face,v%ledger%net_energy
   body=trim(body)//' '//trim(tail)
  endif
 end function
end program
