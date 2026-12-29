! Controlled operator grid from the existing FVQ58 test; not a historical case.
! Both temperature fields come from actual production providers.
program original_and_current_analytical_temperature
 use iso_fortran_env,only:real64,int64
 use MOD_grid,only:numnod,z
 use MOD_swap_base,only:swcalt,swpfilnam,unit_swp,unit_err
 use variables,only:daynr
 use MOD_SoilTemperature,only:SoilTemperature,tsoil
 use mod_restricted_soil_temperature,only:soil_temperature_parameters_t, &
  initialize_soil_temperature_parameters,evaluate_b111_analytical_temperature_profile, &
  SOIL_TEMP_OK,SOIL_TEMP_SOLUTION_ANALYTIC
 implicit none
 integer,parameter::n=5
 integer::status,j,i
 character(len=32)::mode
 logical::diagnostic
 integer,parameter::days(6)=[1,15,35,90,180,366]
 real(real64),parameter::dz(n)=[2d0,5d0,8d0,12d0,20d0]
 real(real64),parameter::dist(n)=[1d0,3.5d0,6.5d0,10d0,16d0]
 real(real64),parameter::sat(n)=[.42d0,.45d0,.50d0,.38d0,.55d0]
 real(real64),parameter::fq(n)=[.48d0,.35d0,.20d0,.45d0,.10d0]
 real(real64),parameter::fc(n)=[.08d0,.15d0,.25d0,.14d0,.23d0]
 real(real64),parameter::fo(n)=[.02d0,.05d0,.05d0,.03d0,.12d0]
 real(real64)::mean,amplitude,refday,damping,actual(n),original(n)
 type(soil_temperature_parameters_t)::parameters
 call get_command_argument(2,mode)
 diagnostic=trim(mode)=='DIAGNOSTIC'
 call get_command_argument(1,swpfilnam)
 if(len_trim(swpfilnam)==0)error stop 'Missing real original input'
 unit_swp=31;unit_err=6
 call rdinit(unit_swp,unit_err,trim(swpfilnam))
 call rdsdor('tampli',0d0,50d0,amplitude)
 call rdsdor('tmean',-10d0,30d0,mean)
 call rdsdor('timref',0d0,366d0,refday)
 call rdsdor('ddamp',1d0,500d0,damping)
 close(unit_swp)
 call initialize_soil_temperature_parameters(dz,dist,sat,fq,fc,fo,parameters,status, &
  SOIL_TEMP_SOLUTION_ANALYTIC,mean,amplitude,refday,damping)
 if(status/=SOIL_TEMP_OK)error stop 'Current analytical parameter contract refused original data'
 numnod=n;z(1:n)=parameters%node_depth_cm;swcalt=1;daynr=1
 call SoilTemperature(1)
 do j=1,size(days)
  daynr=days(j)
  call SoilTemperature(2)
  original=tsoil(1:n)
  call evaluate_b111_analytical_temperature_profile(parameters,daynr,actual,status)
  if(status/=SOIL_TEMP_OK)error stop 'Current production analytical profile refused'
  if(any(transfer(original,[0_int64],n)/=transfer(actual,[0_int64],n)))then
   do i=1,n
    if(transfer(original(i),0_int64)/=transfer(actual(i),0_int64)) &
     write(*,'(a,2(1x,i0),2(1x,z16.16),2(1x,es26.18e3))') &
      'ORIGINAL_MIXED_COMPONENT_WORD_DIFFERENCE',daynr,i,transfer(original(i),0_int64), &
      transfer(actual(i),0_int64),original(i),actual(i)
   end do
   if(.not.diagnostic)error stop 'Actual same-policy original/current analytical profile differs'
  end if
  ! Reinitialize from the real original reader after destroying the mutable field.
  tsoil(1:n)=-999d0
  call SoilTemperature(1)
  if(any(transfer(original,[0_int64],n)/=transfer(tsoil(1:n),[0_int64],n))) &
   error stop 'Original analytical reader initialization is not exact'
  do i=1,n
   if(diagnostic)then
    write(*,'(a,2(1x,i0),2(1x,z16.16))')'ORIGINAL_MIXED_PROFILE_DIAGNOSTIC', &
     daynr,i,transfer(original(i),0_int64),transfer(actual(i),0_int64)
   else
    write(*,'(a,2(1x,i0),1x,z16.16)')'ACTUAL_ANALYTICAL_PROFILE_EXACT',daynr,i,transfer(original(i),0_int64)
   end if
  end do
 end do
 if(diagnostic)then
  write(*,'(a)')'ORIGINAL_MIXED_PROFILE_DIAGNOSTIC_COMPLETE_NOT_A_QUALIFICATION_PASS'
  stop
 end if
 call evaluate_b111_analytical_temperature_profile(parameters,0,actual,status)
 if(status==SOIL_TEMP_OK)error stop 'Current invalid day zero accepted'
 call evaluate_b111_analytical_temperature_profile(parameters,367,actual,status)
 if(status==SOIL_TEMP_OK)error stop 'Current invalid day367 accepted'
 write(*,'(a)')'ORIGINAL_CURRENT_ANALYTICAL_COMPONENT_30_EXACT_ROWS_TWO_INVALID_DAYS_REFUSED'
end program
