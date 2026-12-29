program driver
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_atmosphere_phase_soil39
 use mod_soil_energy08
 use mod_soil_energy08_packet
 use mod_pure_water_phase31
 use mod_linear_mixture_sensible_storage,only:initialize_linear_mixture_sensible_storage_parameters
 implicit none
 type(soil_energy08_request_t)::r,good,final_request
 type(pure_water31_properties_t)::p,gp
 type(pure_water31_state_t)::s,gs
 type(atmosphere_phase_soil39_result_t)::result,plain,direct,retry,empty
 type(atmosphere39_forcing_t)::f,gf
 real(real64)::k
 integer::count,index,mode,known,owner,hknown,oknown,fowner,soil_unit,role_unit,phase_unit,ordinal=0
 integer(int64),allocatable::before(:)
 read(*,*)count
 open(newunit=soil_unit,file='SOIL_PARENT.txt',status='new',action='write')
 open(newunit=role_unit,file='PARENT_ROLES.txt',status='new',action='write')
 open(newunit=phase_unit,file='PHASE_PARENT.txt',status='new',action='write')
 call fixture(0,good);gp=pure_water31_properties_t(2100d0,-50d0,50d0,.true.,'LABELLED_CONTROL_NOT_HISTORICAL')
 gs=pure_water31_state_t(0d0,10d0,-5d0)
 gf=atmosphere39_forcing_t(400000d0,1080000d0,3600d0,.4d0,.98d0,5.67d-8,5000d0,8d0,.true.,.true.,'EXPLICIT_CONTROL_NOT_HISTORICAL')
 call trial_atmosphere_phase_soil39(good,gp,gs,gf,.02d0,direct)
 if(.not.direct%produced)error stop 'ACTUAL_JOINT_BASELINE_REFUSED'
 do index=1,count
  read(*,*)mode,p%ice_cp,p%tmin,p%tmax,known,owner,s%liquid,s%ice,s%temperature,k, &
   f%shortwave_j_m2,f%longwave_down_j_m2,f%duration_seconds,f%albedo,f%emissivity,f%sigma_j_m2_s_K4, &
   f%air_contact_j_m2_K,f%air_temperature_c,hknown,oknown,fowner
  p%available=known==1;p%owner=''
  if(owner==1)p%owner='LABELLED_CONTROL_NOT_HISTORICAL'
  f%forcing_available=hknown==1;f%properties_available=oknown==1;f%owner=''
  if(fowner==1)f%owner='EXPLICIT_OPTICAL_AND_ATMOSPHERIC_CONTROL_NOT_HISTORICAL'
  call fixture(mode,r);before=capture_input()
  call trial_atmosphere_phase_soil39(r,p,s,f,k,result,observe)
  if(any(before/=capture_input()))error stop 'ACTUAL_JOINT_INPUT_MUTATION'
  call trial_atmosphere_phase_soil39(r,p,s,f,k,plain)
  if(any(before/=capture_input()))error stop 'ACTUAL_UNOBSERVED_JOINT_INPUT_MUTATION'
  if(any(capture_result(result)/=capture_result(plain)))error stop 'READ_ONLY_OBSERVER_CHANGED_RESULT'
  if(.not.result%produced)then
   empty=atmosphere_phase_soil39_result_t();empty%status=result%status;empty%soil_calls=result%soil_calls
   empty%phase_calls=result%phase_calls;empty%scalar_iterations=result%scalar_iterations
   empty%last_soil_status=result%last_soil_status;empty%last_phase_status=result%last_phase_status
   if(any(capture_result(result)/=capture_result(empty)))error stop 'FAILED_JOINT_PUBLISHED_PARTIAL_CANDIDATE'
  endif
  call trial_atmosphere_phase_soil39(good,gp,gs,gf,.02d0,retry)
  if(any(capture_result(direct)/=capture_result(retry)))error stop 'ACTUAL_COMPLETE_JOINT_RETRY_CHANGED'
  write(*,'(a,8(1x,i0),2(1x,l1))')'CASE',index,mode,result%status,result%soil_calls,result%phase_calls, &
   result%scalar_iterations,result%last_soil_status,result%last_phase_status,result%produced,result%whole_swap_energy_qualified
  write(*,'(a,2(1x,i0),7(1x,es26.17e3))')'PHASE_INPUT',known,owner,p%ice_cp,p%tmin,p%tmax,s%liquid,s%ice,s%temperature,k
  write(*,'(a,3(1x,i0),8(1x,es26.17e3))')'FORCING',hknown,oknown,fowner,f%shortwave_j_m2,f%longwave_down_j_m2, &
   f%duration_seconds,f%albedo,f%emissivity,f%sigma_j_m2_s_K4,f%air_contact_j_m2_K,f%air_temperature_c
  call write_energy08_request(6,r)
  if(result%produced)then
   write(*,'(a,18(1x,es26.17e3))')'JOINT',result%phase%candidate%liquid,result%phase%candidate%ice,result%phase%candidate%temperature, &
    result%contact_temperature_used,result%contact_into_phase_j_m2,result%contact_law_residual_j_m2, &
    result%heat_rounding_residual_j_m2,result%soil_inventory_change_j_m2,result%phase_inventory_change_j_m2, &
    result%external_soil_energy_j_m2,result%external_phase_heat_j_m2,result%combined_residual_j_m2, &
    result%absorbed_shortwave_j_m2,result%absorbed_longwave_j_m2,result%outgoing_longwave_j_m2,result%sensible_air_j_m2, &
    result%atmosphere_law_residual_j_m2,result%combined_temperature_law_residual_j_m2
   final_request=r;final_request%contact(1)=k;final_request%contact_t(1)=result%contact_temperature_used
   final_request%contact_available(1)=.true.
   call write_energy08_request(6,final_request);call write_energy08_result(6,result%soil)
  endif
 enddo
 close(soil_unit);close(role_unit);close(phase_unit)
 contains
 subroutine fixture(which,q)
  integer,intent(in)::which
  type(soil_energy08_request_t),intent(out)::q
  integer::i,status
  real(real64)::change
  q=soil_energy08_request_t();allocate(q%material(3))
  do i=1,3
   call initialize_linear_mixture_sensible_storage_parameters(.5d0,1.1d0+real(i,real64)*.1d0, &
    4.18d0,.001212d0,0d0,q%material(i),status)
   if(status/=0)error stop 'LABELLED_MATERIAL_INVALID'
  enddo
  q%dz=[2d0,3d0,5d0];q%water0=[.25d0,.25d0,.25d0];q%water1=q%water0
  q%temperature0=[15d0,10d0,8d0];q%conductance=[.3d0,.4d0]
  q%water_face=[0d0,0d0,0d0,0d0];q%gas_face=q%water_face
  q%water_in=[0d0,0d0,0d0];q%water_out=q%water_in;q%gas_in=q%water_in;q%gas_out=q%water_in
  q%water_source_t=[12d0,20d0,15d0];q%gas_source_t=[8d0,14d0,20d0]
  q%water_source_available=[.true.,.true.,.true.];q%gas_source_available=q%water_source_available
  q%water_boundary_t=[11d0,7d0];q%gas_boundary_t=[9d0,8d0]
  q%water_boundary_available=.true.;q%gas_boundary_available=.true.
  q%heat_available=.true.;q%contact_available=.true.
  if(which==1.or.which==6)then
   q%water_face=[.04d0,.02d0,.01d0,.03d0];q%water_in=[.01d0,.02d0,0d0];q%water_out=[0d0,.01d0,.01d0]
   do i=1,3
    q%water1(i)=q%water0(i)+(q%water_face(i)-q%water_face(i+1)+q%water_in(i)-q%water_out(i))/q%dz(i)
    change=-q%dz(i)*(q%water1(i)-q%water0(i))
    q%gas_in(i)=max(change,0d0)+.002d0;q%gas_out(i)=max(-change,0d0)+.002d0
   enddo
  endif
  if(which==2)then
   q%contact(2)=.15d0;q%contact_t(2)=12d0;q%heat_into=[2d0,-1d0]
  endif
  if(which==3)then
   q%contact_available(2)=.false.;q%contact_t(2)=ieee_value(0d0,ieee_quiet_nan)
  endif
  if(which==4)q%phase_change_active=.true.
  if(which==5)q%contact(1)=.1d0
  if(which==6)q%water_source_available(1)=.false.
 end subroutine
 subroutine observe(stage,request,soil,properties,prior,amount,phase)
  integer,intent(in)::stage
  type(soil_energy08_request_t),intent(in)::request
  type(soil_energy08_result_t),intent(in)::soil
  type(pure_water31_properties_t),intent(in)::properties
  type(pure_water31_state_t),intent(in)::prior
  real(real64),intent(in)::amount
  type(pure_water31_result_t),intent(in)::phase
  integer::serial
  if(stage==1)then
   ordinal=ordinal+1
   ! Ordinal protocol only: these are scalar probes, not original model days.
   write(soil_unit,'(a,1x,i0,1x,i0)')'ENERGY08_STEP',ordinal,1
   call write_energy08_request(soil_unit,request);call write_energy08_result(soil_unit,soil)
  endif
  serial=ordinal
  if(stage==0)serial=0 ! Initial phase validation has no associated soil trial.
  write(role_unit,'(5(i0,1x),2(l1,1x))')index,stage,serial,soil%status,phase%status,soil%produced,phase%candidate_available
  if(stage==0.or.stage==2)then
   write(phase_unit,'(a,4(1x,i0),4(1x,l1),10(1x,es26.17e3))')'PHASE',index,stage,serial,phase%status, &
    properties%available,phase%evaluated,phase%candidate_available,phase%whole_swap_energy_qualified, &
    properties%ice_cp,properties%tmin,properties%tmax,prior%liquid,prior%ice,prior%temperature,amount, &
    phase%candidate%liquid,phase%candidate%ice,phase%candidate%temperature
   write(phase_unit,'(a,1x,i0,3(1x,l1),3(1x,es26.17e3))')'LEDGER',phase%ledger%status, &
    phase%ledger%evaluated,phase%ledger%admissible,allocated(phase%ledger%u0), &
    phase%ledger%water_column,phase%ledger%dry_gas_column,phase%ledger%energy_column
   if(allocated(phase%ledger%u0))write(phase_unit,'(*(es26.17e3,1x))')phase%ledger%u0,phase%ledger%u1
  endif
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
   bits([p%ice_cp,p%tmin,p%tmax,s%liquid,s%ice,s%temperature,k,f%shortwave_j_m2,f%longwave_down_j_m2, &
    f%duration_seconds,f%albedo,f%emissivity,f%sigma_j_m2_s_K4,f%air_contact_j_m2_K,f%air_temperature_c]),merge(1_int64,0_int64,p%available), &
   int([hknown,oknown,fowner],int64),transfer(p%owner,[0_int64],16),transfer(f%owner,[0_int64],16), &
   merge(1_int64,0_int64,f%forcing_available),merge(1_int64,0_int64,f%properties_available)]
  call append(v,r%dz);call append(v,r%water0);call append(v,r%water1);call append(v,r%temperature0);call append(v,r%conductance)
  call append(v,r%water_face);call append(v,r%gas_face);call append(v,r%water_in);call append(v,r%water_out)
  call append(v,r%gas_in);call append(v,r%gas_out);call append(v,r%water_source_t);call append(v,r%gas_source_t)
 end function
end program
