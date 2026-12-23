! New predeclared terminal-drain controls only; no original model period.
! Labelled explicit open flux / radiation / soil controls; no model periods.
program terminal_liquid49_driver
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_terminal_liquid_soil49
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_open_water_phase33
 use mod_pure_water_phase31
 use mod_soil_energy08
 use mod_soil_energy08_packet
 use mod_open_phase43_observer,only:save,save_initial=>initial_packet
 use mod_linear_mixture_sensible_storage,only:initialize_linear_mixture_sensible_storage_parameters
 implicit none
 type(soil_energy08_request_t)::r,good,final_request
 type(pure_water31_properties_t)::p,gp
 type(open_water33_state_t)::s,gs
 type(open_water33_forcing_t)::of,gof
 type(phase_liquid_soil49_receiver_t)::receiver,greceiver
 type(atmosphere39_forcing_t)::f,gf
 type(terminal_liquid_soil49_result_t)::result,plain,direct,retry,empty
 real(real64)::k
 integer::count,index,mode,known,owner,hknown,oknown,fowner,phase_tk,open_known,open_owner,snow_known,rain_known
 integer::soil_unit,role_unit,forcing_unit,ordinal=0,phase_serial=0,u,receiver_known,receiver_owner
 integer(int64),allocatable::before(:)
 character(128)::filename
 read(*,*)count
 open(newunit=soil_unit,file='SOIL_PARENT.txt',status='new',action='write')
 open(newunit=role_unit,file='PARENT_ROLES.txt',status='new',action='write')
 open(newunit=forcing_unit,file='OPEN_FORCING.txt',status='new',action='write')
 call fixture(0,good);gp=pure_water31_properties_t(2100d0,-50d0,50d0,.true.,'LABELLED_CONTROL_NOT_HISTORICAL')
 gs=open_water33_state_t(pure_water31_state_t(0d0,.001d0,-5d0),.true.)
 greceiver=phase_liquid_soil49_receiver_t(.true.,TLS49_SOIL_TOP_LIQUID,.001d0,'LABELLED_INTERNAL_SOIL49')
 gf=atmosphere39_forcing_t(18000d0,25920d0,86.4d0,.15d0,.98d0,5.67d-8,432d0,15d0,.true.,.true.,'NEW_TERMINAL_DRAIN48_NOT_HISTORICAL')
 gof=open_water33_forcing_t(0d0,0d0,-5d0,15d0,0d0,0d0,0d0,.true.,.true.,.true.,'NEW_TERMINAL_DRAIN48_NOT_HISTORICAL')
 index=0
 call trial_terminal_liquid_soil49(good,gp,gs,gof,gf,1.d-5,greceiver,direct,observe)
 if(.not.direct%produced)then
  write(*,'(a,8(1x,i0))')'DIRECT_REFUSAL49',direct%status,direct%initial_calls,direct%soil_calls,direct%phase_calls, &
   direct%scalar_iterations,direct%last_initial_status,direct%last_soil_status,direct%last_phase_status
  call save('DIRECT_REFUSAL_PHASE49.bin',direct%phase)
  flush(6)
  error stop 'ACTUAL_OPEN_JOINT_BASELINE_REFUSED'
 endif
 call save('DIRECT_REFERENCE_PHASE.bin',direct%phase)
 do index=1,count
  read(*,*)mode,p%ice_cp,p%tmin,p%tmax,known,owner,s%water%liquid,s%water%ice,s%water%temperature,phase_tk,k, &
   f%shortwave_j_m2,f%longwave_down_j_m2,f%duration_seconds,f%albedo,f%emissivity,f%sigma_j_m2_s_K4, &
   f%air_contact_j_m2_K,f%air_temperature_c,hknown,oknown,fowner, &
   of%snow,of%rain,of%snow_t,of%rain_t,of%heat,of%sublimation,of%retention,open_known,open_owner,snow_known,rain_known, &
   receiver_known,receiver%kind,receiver%expected_export_kg_m2,receiver_owner
  p%available=known==1;p%owner='';if(owner==1)p%owner='LABELLED_CONTROL_NOT_HISTORICAL'
  s%temperature_available=phase_tk==1;f%forcing_available=hknown==1;f%properties_available=oknown==1;f%owner=''
  if(fowner==1)f%owner='EXPLICIT_OPTICAL_AND_ATMOSPHERIC_CONTROL_NOT_HISTORICAL'
  of%available=open_known==1;of%snow_t_known=snow_known==1;of%rain_t_known=rain_known==1;of%owner=''
  if(open_owner==1)of%owner='EXPLICIT_OPEN_CONTROL_NOT_HISTORICAL'
  receiver%available=receiver_known==1;receiver%owner=''
  if(receiver_owner==1)receiver%owner='LABELLED_INTERNAL_SOIL49'
  call fixture(mode,r);before=capture_input()
  call trial_terminal_liquid_soil49(r,p,s,of,f,k,receiver,result,observe)
  if(any(before/=capture_input()))error stop 'ACTUAL_OPEN_JOINT_INPUT_MUTATION'
  call trial_terminal_liquid_soil49(r,p,s,of,f,k,receiver,plain)
  if(any(before/=capture_input()))error stop 'ACTUAL_UNOBSERVED_OPEN_INPUT_MUTATION'
  if(any(capture_result(result)/=capture_result(plain)))error stop 'READ_ONLY_OPEN_OBSERVER_CHANGED_RESULT'
  call phase_image('observed',result%phase);call phase_image('plain',plain%phase)
  if(file_bytes(case_path('observed'))/=file_bytes(case_path('plain')))error stop 'OPEN_OBSERVER_CHANGED_FULL_PHASE_PARENTS'
  if(.not.result%produced)then
   empty=terminal_liquid_soil49_result_t();empty%status=result%status;empty%initial_calls=result%initial_calls
   empty%soil_calls=result%soil_calls;empty%phase_calls=result%phase_calls;empty%scalar_iterations=result%scalar_iterations
   empty%last_initial_status=result%last_initial_status;empty%last_soil_status=result%last_soil_status;empty%last_phase_status=result%last_phase_status
   if(any(capture_result(result)/=capture_result(empty)))error stop 'FAILED_OPEN_JOINT_PUBLISHED_PARTIAL_CANDIDATE'
   call phase_image('failed_default',empty%phase)
   if(file_bytes(case_path('observed'))/=file_bytes(case_path('failed_default')))error stop 'FAILED_OPEN_JOINT_PHASE_NOT_DEFAULT'
  endif
  call trial_terminal_liquid_soil49(good,gp,gs,gof,gf,1.d-5,greceiver,retry)
  if(any(capture_result(direct)/=capture_result(retry)))error stop 'ACTUAL_COMPLETE_OPEN_RETRY_CHANGED'
  call phase_image('retry',retry%phase)
  if(file_bytes('DIRECT_REFERENCE_PHASE.bin')/=file_bytes(case_path('retry')))error stop 'ACTUAL_COMPLETE_OPEN_PHASE_RETRY_CHANGED'
  write(*,'(a,10(1x,i0),2(1x,l1))')'CASE',index,mode,result%status,result%initial_calls,result%soil_calls,result%phase_calls, &
   result%scalar_iterations,result%last_initial_status,result%last_soil_status,result%last_phase_status,result%produced,result%whole_swap_energy_qualified
  call write_energy08_request(6,r)
  if(result%produced)then
   write(*,'(a,4(1x,l1),1x,es26.17e3,1x,es52.35e4,1x,es26.17e3,1x,es52.35e4)')'INTERFACE49', &
    result%interface_temperature_available,result%empty_phase_after,result%internal_receiver_validated, &
    result%phase%candidate%temperature_available,result%interface_temperature_c,result%water_residual_kg_m2, &
    result%phase_heat_used_j_m2,result%phase_source_closure_j_m2
   write(*,'(a,2(1x,es26.17e3),2(1x,es52.35e4))')'TRANSFER49',result%soil_liquid_receive_energy_j_m2, &
    result%combined_exterior_energy_j_m2,result%internal_mass_residual_kg_m2,result%internal_enthalpy_residual_j_m2
   write(*,'(a,22(1x,es26.17e3))')'JOINT',result%phase%candidate%water%liquid,result%phase%candidate%water%ice,result%phase%candidate%water%temperature, &
    result%contact_temperature_used,result%contact_into_phase_j_m2,result%contact_law_residual_j_m2, &
    result%heat_rounding_residual_j_m2,result%soil_inventory_change_j_m2,result%phase_inventory_change_j_m2, &
    result%soil_boundary_energy_j_m2,result%external_phase_heat_j_m2,result%combined_residual_j_m2, &
    result%absorbed_shortwave_j_m2,result%absorbed_longwave_j_m2,result%outgoing_longwave_j_m2,result%sensible_air_j_m2, &
    result%atmosphere_law_residual_j_m2,result%combined_temperature_law_residual_j_m2, &
    result%incoming_phase_energy_j_m2,result%vapor_export_energy_j_m2,result%liquid_export_energy_j_m2,result%phase_boundary_energy_j_m2
   final_request=r;final_request%water_boundary_t(1)=result%phase%liquid_export_t;final_request%water_boundary_available(1)=.true.
   final_request%contact(1)=k;final_request%contact_t(1)=result%contact_temperature_used;final_request%contact_available(1)=.true.
   call write_energy08_request(6,final_request);call write_energy08_result(6,result%soil)
  endif
 enddo
contains
 function case_path(label)result(path)
  character(*),intent(in)::label
  character(128)::path
  write(path,'(a,i0,a,a,a)')'CASE49-',index,'-',trim(label),'.bin'
 end function
 subroutine phase_image(label,value)
  character(*),intent(in)::label
  type(open_water33_result_t),intent(in)::value
  call save(trim(case_path(label)),value)
 end subroutine
 function file_bytes(path)result(body)
  character(*),intent(in)::path
  character(:),allocatable::body
  integer::unit,n
  inquire(file=trim(path),size=n);allocate(character(n)::body)
  open(newunit=unit,file=trim(path),status='old',access='stream',form='unformatted');read(unit)body;close(unit)
 end function
 subroutine observe(stage,request,soil,properties,prior,open_forcing,initial,phase)
  integer,intent(in)::stage
  type(soil_energy08_request_t),intent(in)::request
  type(soil_energy08_result_t),intent(in)::soil
  type(pure_water31_properties_t),intent(in)::properties
  type(open_water33_state_t),intent(in)::prior
  type(open_water33_forcing_t),intent(in)::open_forcing
  type(pure_water31_result_t),intent(in)::initial
  type(open_water33_result_t),intent(in)::phase
  integer::serial
  if(stage==1)then
   ordinal=ordinal+1;write(soil_unit,'(a,2(1x,i0))')'ENERGY08_STEP',ordinal,1
   call write_energy08_request(soil_unit,request);call write_energy08_result(soil_unit,soil);flush(soil_unit)
  endif
  serial=ordinal;if(stage==0.or.stage==3.or.stage==4)serial=0
  if(stage==0)then
   write(filename,'(a,i0,a)')'INITIAL49-',index,'.bin'
   open(newunit=u,file=trim(filename),status='new',access='stream',form='unformatted');call save_initial(u,initial);close(u)
  endif
  if(stage==2.or.stage==3.or.stage==4)then
   phase_serial=phase_serial+1;write(filename,'(a,i0,a,i0,a)')'OPEN49-',index,'-',phase_serial,'.bin';call save(trim(filename),phase)
   write(forcing_unit,'(3(i0,1x),7(es26.17e3,1x),3(l1,1x))')index,phase_serial,serial, &
    open_forcing%snow,open_forcing%rain,open_forcing%snow_t,open_forcing%rain_t,open_forcing%heat,open_forcing%sublimation,open_forcing%retention, &
    open_forcing%available,open_forcing%snow_t_known,open_forcing%rain_t_known
   flush(forcing_unit)
  endif
  write(role_unit,'(7(i0,1x),3(l1,1x))')index,stage,serial,phase_serial,soil%status,initial%status,phase%status, &
   soil%produced,initial%candidate_available,phase%candidate_available
  flush(role_unit)
 end subroutine
 subroutine fixture(which,q)
  integer,intent(in)::which
  type(soil_energy08_request_t),intent(out)::q
  integer::i,status
  q=soil_energy08_request_t();allocate(q%material(2))
  do i=1,2
   call initialize_linear_mixture_sensible_storage_parameters(.5d0,1.1d0+real(i,real64)*.1d0, &
    4.18d0,.001212d0,0d0,q%material(i),status)
   if(status/=0)error stop 'MANUFACTURED48_MATERIAL_INVALID'
  enddo
  q%dz=[5d0,10d0];q%water0=[.25d0,.25d0];q%water1=q%water0;q%temperature0=[15d0,15d0]
  q%conductance=[.00004d0];q%water_face=[0d0,0d0,0d0];q%gas_face=q%water_face
  q%water_in=[0d0,0d0];q%water_out=q%water_in;q%gas_in=q%water_in;q%gas_out=q%water_in
  q%water_source_t=[15d0,15d0];q%gas_source_t=q%water_source_t
  q%water_source_available=[.true.,.true.];q%gas_source_available=q%water_source_available
  q%water_boundary_t=[15d0,15d0];q%gas_boundary_t=q%water_boundary_t
  q%water_boundary_available=.true.;q%gas_boundary_available=.true.
  q%heat_available=.true.;q%contact_available=.true.;q%contact=[0d0,.00002d0];q%contact_t=[15d0,15d0]
  q%water_face(1)=.0001d0;q%water1(1)=q%water0(1)+q%water_face(1)/q%dz(1)
  q%water_boundary_available(1)=.false.;q%water_boundary_t(1)=0d0
  if(which==1)then
   q%water_face(1)=.00008d0;q%water1(1)=q%water0(1)+q%water_face(1)/q%dz(1)
  endif
  if(which==4)q%water_face(1)=q%water_face(1)+1.d-11
  if(which==5)q%water_boundary_available(1)=.true.
  if(which==6)q%water1=q%water1+1.e-14_real64
  if(which==7)then
   q%water_face(1)=.1d0;q%water1(1)=q%water0(1)+q%water_face(1)/q%dz(1)
  endif
  q%gas_in=max(-q%dz*(q%water1-q%water0),0d0);q%gas_out=max(q%dz*(q%water1-q%water0),0d0)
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
  type(terminal_liquid_soil49_result_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[int([q%status,q%initial_calls,q%soil_calls,q%phase_calls,q%scalar_iterations,q%last_initial_status,q%last_soil_status,q%last_phase_status],int64), &
   merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%whole_swap_energy_qualified),capture_soil(q%soil), &
   merge(1_int64,0_int64,q%interface_temperature_available),merge(1_int64,0_int64,q%empty_phase_after), &
   merge(1_int64,0_int64,q%internal_receiver_validated),bits([q%interface_temperature_c,q%phase_heat_used_j_m2]),transfer(q%phase_source_closure_j_m2,[0_int64],2), &
   transfer(q%water_residual_kg_m2,[0_int64],2), &
   transfer([q%internal_mass_residual_kg_m2,q%internal_enthalpy_residual_j_m2],[0_int64],4), &
   bits([q%soil_liquid_receive_energy_j_m2,q%combined_exterior_energy_j_m2]), &
   bits([q%contact_temperature_used,q%contact_into_phase_j_m2,q%contact_law_residual_j_m2,q%heat_rounding_residual_j_m2, &
    q%soil_inventory_change_j_m2,q%phase_inventory_change_j_m2,q%soil_boundary_energy_j_m2,q%external_phase_heat_j_m2,q%combined_residual_j_m2, &
    q%absorbed_shortwave_j_m2,q%absorbed_longwave_j_m2,q%outgoing_longwave_j_m2,q%sensible_air_j_m2, &
    q%atmosphere_law_residual_j_m2,q%combined_temperature_law_residual_j_m2,q%incoming_phase_energy_j_m2,q%vapor_export_energy_j_m2,q%liquid_export_energy_j_m2,q%phase_boundary_energy_j_m2])]
 end function
 function capture_input()result(v)
  integer(int64),allocatable::v(:)
  v=[bits([r%material%theta_sat,r%material%solid_heat_capacity_j_cm3_k,r%material%liquid_heat_capacity_j_cm3_k, &
    r%material%gas_heat_capacity_j_cm3_k,r%material%reference_temperature_c]),merge(1_int64,0_int64,r%material%initialized), &
   bits([r%water_boundary_t,r%gas_boundary_t,r%heat_into,r%contact,r%contact_t]), &
   merge(1_int64,0_int64,r%water_boundary_available),merge(1_int64,0_int64,r%gas_boundary_available), &
   merge(1_int64,0_int64,r%heat_available),merge(1_int64,0_int64,r%contact_available), &
   merge(1_int64,0_int64,r%phase_change_active),merge(1_int64,0_int64,r%vapor_active),merge(1_int64,0_int64,r%snow_active), &
   merge(1_int64,0_int64,r%macro_active),merge(1_int64,0_int64,r%mechanical_active), &
   merge(1_int64,0_int64,r%water_source_available),merge(1_int64,0_int64,r%gas_source_available), &
   bits([p%ice_cp,p%tmin,p%tmax,s%water%liquid,s%water%ice,s%water%temperature,k,f%shortwave_j_m2,f%longwave_down_j_m2, &
    f%duration_seconds,f%albedo,f%emissivity,f%sigma_j_m2_s_K4,f%air_contact_j_m2_K,f%air_temperature_c]),merge(1_int64,0_int64,p%available), &
   int([hknown,oknown,fowner,phase_tk,open_known,open_owner,snow_known,rain_known],int64),bits([of%snow,of%rain,of%snow_t,of%rain_t,of%heat,of%sublimation,of%retention]),transfer(of%owner,[0_int64],16),merge(1_int64,0_int64,of%available),merge(1_int64,0_int64,of%snow_t_known),merge(1_int64,0_int64,of%rain_t_known),merge(1_int64,0_int64,s%temperature_available),transfer(p%owner,[0_int64],16),transfer(f%owner,[0_int64],16), &
   merge(1_int64,0_int64,f%forcing_available),merge(1_int64,0_int64,f%properties_available), &
   merge(1_int64,0_int64,receiver%available),int(receiver%kind,int64),bits([receiver%expected_export_kg_m2]),transfer(receiver%owner,[0_int64],16)]
  call append(v,r%dz);call append(v,r%water0);call append(v,r%water1);call append(v,r%temperature0);call append(v,r%conductance)
  call append(v,r%water_face);call append(v,r%gas_face);call append(v,r%water_in);call append(v,r%water_out)
  call append(v,r%gas_in);call append(v,r%gas_out);call append(v,r%water_source_t);call append(v,r%gas_source_t)
 end function
end program
