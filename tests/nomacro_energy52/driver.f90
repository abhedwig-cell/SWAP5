program terminal_explicit52_controls
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_terminal_explicit_soil52
 use mod_open_water_phase33
 use mod_pure_water_phase31
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_soil_energy08
 use mod_soil_energy08_packet
 use mod_linear_mixture_sensible_storage,only:initialize_linear_mixture_sensible_storage_parameters
 use mod_open_phase43_observer,only:save
 implicit none
 type(terminal_explicit52_proposal_t)::proposal,good_proposal
 type(terminal_explicit52_result_t)::result,direct,retry,plain
 type(pure_water31_properties_t)::p
 type(open_water33_state_t)::prior
 type(open_water33_forcing_t)::active,forcing
 type(open_water33_result_t)::phase,after
 type(atmosphere39_forcing_t)::atmos
 type(soil_energy08_request_t)::r,good
 real(real128)::contact,qa,qc2,qa2
 real(real64)::k,bottom
 integer::index,mode,count,status,after_status,calls,after_calls,unit,parents,ordinal=0,role=0
 character(128)::name
 open(newunit=parents,file='SOIL_PARENT.txt',status='new',action='write')
 index=0;call fixture(0,good_proposal,good)
 call save('DIRECT_PHASE.bin',phase)
 call request_image('DIRECT_INPUT',good)
 call complete_terminal_explicit_soil52(good_proposal,good,direct,observe)
 if(.not.direct%produced)then
  call inspect_terminal_explicit52(good_proposal,status,phase,active,contact,qa,calls)
  write(*,'(a,4(1x,i0))')'DIRECT_REFUSAL51',status,direct%status,calls,phase%status
  flush(6)
  error stop 'DIRECT_PARTIAL_PHASE52_REFUSAL'
 endif
 call result_image('DIRECT.txt',direct)
 read(*,*)count
 do index=1,count
  read(*,*)mode
  call fixture(mode,proposal,r)
  call inspect_terminal_explicit52(proposal,status,phase,active,contact,qa,calls)
  write(name,'(a,i0,a)')'PHASE-',index,'.bin';call save(trim(name),phase)
  call request_image('BEFORE',r)
  role=0;call complete_terminal_explicit_soil52(proposal,r,result,observe)
  call request_image('AFTER',r)
  call inspect_terminal_explicit52(proposal,after_status,after,forcing,qc2,qa2,after_calls)
  if(status/=after_status.or.calls/=after_calls.or.contact/=qc2.or.qa/=qa2)error stop 'PROPOSAL_MUTATION'
  write(name,'(a,i0,a)')'PHASE-AFTER-',index,'.bin';call save(trim(name),after)
  if(bytes(trim(name))/=phase_bytes(index))error stop 'COMPLETE_PHASE_PARENT_MUTATION'
  if(request_bytes('BEFORE')/=request_bytes('AFTER'))error stop 'RECEIVER_INPUT_MUTATION'
  call complete_terminal_explicit_soil52(proposal,r,plain)
  write(name,'(a,i0,a)')'RESULT-',index,'.txt';call result_image(trim(name),result)
  write(name,'(a,i0,a)')'PLAIN-',index,'.txt';call result_image(trim(name),plain)
  if(bytes(trim(name))/=result_bytes(index))error stop 'OBSERVER_CHANGED_COMPLETE_RESULT'
  if(.not.result%produced)then
   if(allocated(result%request%material).or.allocated(result%soil%temperature))error stop 'FAILED_PARTIAL_CANDIDATE'
   if(result%phase%candidate_available.or.result%phase%export_available.or.result%residual/=0)error stop 'FAILED_PARTIAL_PHASE'
  endif
  role=1;call complete_terminal_explicit_soil52(good_proposal,good,retry,observe)
  write(name,'(a,i0,a)')'RETRY-',index,'.txt';call result_image(trim(name),retry)
  if(bytes(trim(name))/=bytes('DIRECT.txt'))error stop 'DIRECT_RETRY_WITHOUT_RESTORE_CHANGED'
  write(*,'(a,6(1x,i0),2(1x,l1))')'CASE52',index,mode,status,result%status,calls,phase%status,result%produced,result%whole_swap_energy_qualified
  write(*,'(a,2(1x,es52.35e4),7(1x,es26.17e3))')'FORCING52',contact,qa,active%snow,active%rain,active%snow_t,active%rain_t,active%heat,active%sublimation,active%retention
 enddo
 close(parents)
 contains
 subroutine fixture(mode,proposal,r)
  integer,intent(in)::mode
  type(terminal_explicit52_proposal_t),intent(out)::proposal
  type(soil_energy08_request_t),intent(out)::r
  integer::i,code
  real(real64)::volume
  p=pure_water31_properties_t(2100d0,-50d0,50d0,.true.,'MANUFACTURED_E52_NOT_FIELD_DATA')
  prior=open_water33_state_t(pure_water31_state_t(.7d0,9.3d0,0d0),.true.)
  forcing=open_water33_forcing_t(0d0,0d0,0d0,10d0,0d0,0d0,7d0/93d0,.true.,.true.,.true.,'MANUFACTURED_E52')
  atmos=atmosphere39_forcing_t(4d6,0d0,86.4d0,0d0,0d0,5.67d-8,0d0,15d0,.true.,.true.,'MANUFACTURED_E52')
  k=.001d0;bottom=0d0
  if(mode==1)then
   atmos%shortwave_j_m2=4.2d6;k=.005d0
  endif
  if(mode==2)then
   forcing%rain=.01d0;forcing%sublimation=.001d0
  endif
  if(mode==3)bottom=.0001d0
  if(mode==4)atmos%forcing_available=.false.
  if(mode==5)atmos%properties_available=.false.
  if(mode==6)prior%water%temperature=-1d0
  if(mode==7)prior%water%ice=0d0
  if(mode==8)forcing%heat=1d0
  if(mode==14)atmos%shortwave_j_m2=1d9
  if(mode==16)k=ieee_value(0d0,ieee_quiet_nan)
  if(mode==18)atmos%shortwave_j_m2=5000d0
  call propose_terminal_explicit52(p,prior,forcing,atmos,k,15d0,proposal)
  call inspect_terminal_explicit52(proposal,code,phase,active,contact,qa,calls)
  volume=0d0;if(code==TE52_OK)volume=phase%liquid_export/10d0
  allocate(r%material(2))
  do i=1,2
   call initialize_linear_mixture_sensible_storage_parameters(theta_sat=.45d0,solid_heat_capacity_j_cm3_k=1.4d0, &
    liquid_heat_capacity_j_cm3_k=4.18d0,gas_heat_capacity_j_cm3_k=.001212d0,reference_temperature_c=0d0,parameters=r%material(i),status=code)
   if(code/=0)error stop 'FIXTURE_MATERIAL'
  enddo
  r%dz=[5d0,10d0];r%water0=[.20d0,.25d0];r%water1=[.20d0+volume/5d0,.25d0-bottom/10d0]
  r%temperature0=[15d0,15d0];r%conductance=[.01d0]
  r%water_face=[volume,0d0,bottom];r%gas_face=[0d0,0d0,0d0]
  r%water_in=[0d0,0d0];r%water_out=[0d0,0d0]
  r%gas_in=max(-r%dz*(r%water1-r%water0),0d0);r%gas_out=max(r%dz*(r%water1-r%water0),0d0)
  r%water_source_t=[10d0,10d0];r%gas_source_t=[10d0,10d0]
  r%water_source_available=[.true.,.true.];r%gas_source_available=[.true.,.true.]
  r%heat_available=.true.
  if(mode==9)r%water_face(1)=r%water_face(1)+.0001d0
  if(mode==10)r%heat_into(1)=1d0
  if(mode==11)r%water_boundary_available(1)=.true.
  if(mode==12)r%temperature0(2)=-1d0
  if(mode==13)then
   r%water_face(3)=-.0001d0;r%water1(2)=.25d0+.0001d0/10d0
   r%gas_in=0;r%gas_out=max(r%dz*(r%water1-r%water0),0d0)
  endif
  if(mode==15)r%temperature0(1)=16d0
  if(mode==17)then
   r%gas_in(2)=.0001d0;r%gas_out(2)=.0001d0;r%gas_source_available(2)=.false.
  endif
 end subroutine
 subroutine observe(request,value)
  type(soil_energy08_request_t),intent(in)::request
  type(soil_energy08_result_t),intent(in)::value
  ordinal=ordinal+1;write(parents,'(a,2(1x,i0))')'ENERGY08_STEP',ordinal,1
  call write_energy08_request(parents,request);call write_energy08_result(parents,value)
  write(*,'(a,4(1x,i0),1x,l1)')'SOIL52',index,role,ordinal,value%status,value%produced
 end subroutine
 subroutine request_image(label,request)
  character(*),intent(in)::label
  type(soil_energy08_request_t),intent(in)::request
  write(name,'(a,a,i0,a)')trim(label),'-',index,'.txt'
  open(newunit=unit,file=trim(name),status='new',action='write');call write_energy08_request(unit,request);close(unit)
 end subroutine
 subroutine result_image(path,value)
  character(*),intent(in)::path
  type(terminal_explicit52_result_t),intent(in)::value
  open(newunit=unit,file=path,status='new',action='write')
  write(unit,'(i0,2(1x,l1))')value%status,value%produced,value%whole_swap_energy_qualified
  write(unit,'(11(es52.35e4,1x))')value%soil_change,value%phase_change,value%exterior,value%residual,value%mass_residual, &
   value%contact,value%atmosphere,value%internal_mass,value%internal_enthalpy,value%heat_rounding,0._real128
  if(value%produced)then
   call write_energy08_request(unit,value%request);call write_energy08_result(unit,value%soil)
  endif
  close(unit)
 end subroutine
 function bytes(path)result(body)
  character(*),intent(in)::path
  character(:),allocatable::body
  integer::u,n
  inquire(file=path,size=n);allocate(character(n)::body)
  open(newunit=u,file=path,status='old',access='stream',form='unformatted');read(u)body;close(u)
 end function
 function phase_bytes(i)result(body)
  integer,intent(in)::i
  character(:),allocatable::body
  character(80)::path
  write(path,'(a,i0,a)')'PHASE-',i,'.bin';body=bytes(trim(path))
 end function
 function request_bytes(label)result(body)
  character(*),intent(in)::label
  character(:),allocatable::body
  character(80)::path
  write(path,'(a,a,i0,a)')label,'-',index,'.txt';body=bytes(trim(path))
 end function
 function result_bytes(i)result(body)
  integer,intent(in)::i
  character(:),allocatable::body
  character(80)::path
  write(path,'(a,i0,a)')'RESULT-',i,'.txt';body=bytes(trim(path))
 end function
end program
