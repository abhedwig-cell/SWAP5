program finite_tissue_state118_driver
 use iso_fortran_env,only:int8,int64,real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_finite_canopy_tissue117
 use mod_finite_tissue_state118
 implicit none
 character(512)::mode,path,arg
 character(32)::label
 character(64),parameter::IDENTITY='8b145bbc97f0ab362b5358c7b7c04a25e448416a73a6d884778a2a4cbfb8563d'
 type(tissue_material118_t)::material
 type(tissue_state118_t)::s,other,prefix
 type(tissue_candidate118_t)::c,first,aborted,foreign
 type(finite_tissue117_request_t)::r
 type(finite_tissue117_result_t)::result,direct
 type(tissue_view118_t)::v
 integer(int8),allocatable::body(:),before(:),after(:)
 integer::status,expected,i
 call get_command_argument(1,mode);call get_command_argument(2,path);call get_command_argument(3,arg)
 call declare_material118(IDENTITY,2d0,[0d0,80d0],material,status)
 if(status/=0)error stop 'No explicit manufactured material'
 call initialize_state118(material,.5d0,10d0,0d0,s,status)
 if(status/=0)error stop 'No initial state'
 write(*,*)'FORMAT118',storage_size(0d0),storage_size(.true.),TS118_BYTE_COUNT
 select case(trim(mode))
 case('warm')
  call snapshot('STATE_INITIAL',s)
  call request(s,r);call stage('PREVIEW',s,0d0,1d0,r,first,direct,0)
  aborted=first;call discard_candidate118(aborted);call commit('DROPPED',s,aborted,TS118_STALE)
  r%other_heat_or_storage_active=.true.
  call stage('PHYSICAL_REFUSAL',s,0d0,1d0,r,c,result,11702);call commit('REFUSED',s,c,TS118_STALE)
  call request(s,r);call stage('DIRECT_RETRY',s,0d0,1d0,r,c,result,0)
  if(any(transfer(physical(result),[0_int64],17)/=transfer(physical(direct),[0_int64],17)))error stop 'Direct retry differs'
  call commit('ACCEPTED',s,c,0);call snapshot('STATE_ACCEPTED',s)
  call commit('DUPLICATE',s,c,TS118_STALE);call commit('STALE_PARENT',s,first,TS118_STALE)
  call request(s,r);r%heat_capacity_J_g_K=3d0
  call stage('FOREIGN_CP',s,1d0,2d0,r,c,result,TS118_BINDING)
  call request(s,r);r%caloric_identity=repeat('b',64)
  call stage('FOREIGN_ID',s,1d0,2d0,r,c,result,TS118_BINDING)
  call request(s,r);r%water%leaf%temperature_range(2)=81d0
  call stage('FOREIGN_RANGE',s,1d0,2d0,r,c,result,TS118_BINDING)
  call request(s,r);r%mass0_g_cm2=.25d0
  call stage('FOREIGN_MASS',s,1d0,2d0,r,c,result,TS118_BINDING)
  call request(s,r);r%temperature0_C=12d0
  call stage('FOREIGN_TEMPERATURE',s,1d0,2d0,r,c,result,TS118_BINDING)
  call request(s,r)
  call stage('STALE_CLOCK',s,0d0,2d0,r,c,result,TS118_TIME)
  call stage('REVERSED_INTERVAL',s,1d0,.5d0,r,c,result,TS118_TIME)
  call stage('NAN_CLOCK',s,ieee_value(0d0,ieee_quiet_nan),2d0,r,c,result,TS118_TIME)
  call encode_state118(s,before,status);if(status/=0)error stop 'No initial private bytes'
  call initialize_state118(material,-.5d0,10d0,0d0,s,status)
  if(status/=TS118_INPUT)error stop 'Bad initialization accepted'
  write(*,*)'INITIALIZE118 INVALID',status
  call encode_state118(s,after,status);if(status/=0.or.any(before/=after))error stop 'Failed initialization mutated state'
  call bytes_file('INITIALIZE_BEFORE.bin',before);call bytes_file('INITIALIZE_AFTER.bin',after)
  call declare_material118(IDENTITY,0d0,[0d0,80d0],material,status)
  if(status/=TS118_INPUT)error stop 'Bad material declaration accepted'
  write(*,*)'MATERIAL118 INVALID',status
  call initialize_state118(material,.25d0,10d0,0d0,other,status)
  if(status/=0)error stop 'Failed law declaration destroyed good law'
  call request(other,r);r%water%leaf%radiation=.5d0
  call stage('OTHER_ROOT',other,0d0,1d0,r,foreign,result,0);call commit('OTHER_ROOT',other,foreign,0)
  call request(s,r);call stage('CONTINUATION',s,1d0,2d0,r,c,result,0)
  call commit('FOREIGN_PARENT',other,c,TS118_STALE);call commit('CONTINUED',s,c,0)
  call snapshot('STATE_CONTINUED',s)
  call request(s,r);r%mass1_g_cm2=0d0;r%out_g_cm2=.5d0;r%water%leaf%radiation=0d0
  call stage('COMPLETE_EXPORT',s,2d0,3d0,r,c,result,0);call commit('EXPORTED',s,c,0)
  call request(s,r);r%mass1_g_cm2=.25d0;r%in_g_cm2=.25d0;r%in_temperature_C=20d0;r%water%leaf%radiation=0d0
  call stage('MATERIAL_IN',s,3d0,4d0,r,c,result,0);call commit('MATERIAL_IN',s,c,0)
  call initialize_state118(material,.5d0,10d0,0d0,prefix,status)
  if(status/=0)error stop 'No thermal prefix state'
  do i=1,8
   write(label,'(a,i0)')'PREFIX_',i
   call request(prefix,r);r%water%leaf%radiation=.125d0
   call stage(trim(label),prefix,real(i-1,real64)/8d0,real(i,real64)/8d0,r,c,result,0)
   call commit(trim(label),prefix,c,0)
  enddo
  call view_state118(prefix,v,status)
  if(status/=0.or.v%temperature/=11d0.or.v%generation/=8_int64)error stop 'Wrong thermal prefix'
 case('cold','omitted')
  call read_bytes(trim(path),body);call snapshot('RESTORE_BEFORE',s)
  if(trim(mode)=='cold')then
   call restore_state118(body,material,s,status)
   if(status/=0)error stop 'Actual cold restore failed'
   write(*,*)'RESTORE118 COLD',status
   call snapshot('STATE_COLD_RESTORED',s);call request(s,r)
   call stage('COLD_CONTINUATION',s,1d0,2d0,r,c,result,0);call commit('COLD_CONTINUED',s,c,0)
   call snapshot('STATE_COLD_CONTINUED',s)
  else
   ! Actual negative control: bytes read, deliberately not restored, original state retained.
   call request(s,r);r%temperature0_C=11d0
   call stage('ACTUAL_OMITTED_RESTORE',s,1d0,2d0,r,c,result,TS118_TIME)
   call commit('OMITTED_RESTORE',s,c,TS118_STALE);call snapshot('OMITTED_AFTER',s)
  endif
 case('restore')
  read(arg,*)expected;call read_bytes(trim(path),body);call encode_state118(s,before,status)
  if(status/=0)error stop 'No restore origin'
  call bytes_file('RESTORE_BEFORE.bin',before)
  call restore_state118(body,material,s,status);write(*,*)'RESTORE118 EXTERNAL',status
  if(status/=expected)error stop 'Wrong external cold disposition'
  call encode_state118(s,after,status);if(status/=0)error stop 'Restore left invalid state'
  call bytes_file('RESTORE_AFTER.bin',after)
  if(expected/=0.and.any(before/=after))error stop 'Refused cold input mutated committed state'
  if(expected==0)then
   if(size(body)/=size(after))error stop 'Wrong successful cold bytes'
   if(any(body/=after))error stop 'Cold state normalized actual IEEE bytes'
   call view_state118(s,v,status)
   if(v%generation==huge(0_int64))then
    call request(s,r);call stage('GENERATION_EXHAUSTED',s,v%clock,v%clock+1d0,r,c,result,TS118_EXHAUSTED)
    call commit('EXHAUSTED',s,c,TS118_STALE)
   endif
  endif
 case default
  error stop 'Unknown directed state trial mode'
 end select
 write(*,*)'DONE118 ',trim(mode)
contains
 subroutine request(state,req)
  type(tissue_state118_t),intent(in)::state
  type(finite_tissue117_request_t),intent(out)::req
  type(tissue_view118_t)::view
  integer::rc
  call view_state118(state,view,rc);if(rc/=0)error stop 'No owned request origin'
  req=finite_tissue117_request_t()
  req%finite_tissue_domain_declared=.true.;req%material_inventory_owned=.true.;req%material_ports_owned=.true.
  req%caloric_properties_available=.true.;req%caloric_identity=view%identity
  req%inventory_caloric_identity=view%identity;req%port_caloric_identity=view%identity
  req%heat_capacity_J_g_K=view%cp;req%mass0_g_cm2=view%mass;req%mass1_g_cm2=view%mass
  req%temperature0_C=view%temperature;req%in_temperature_C=20d0
  req%water%finite_water_warm_leaf_declared=.true.;req%water%actual_interception_owned=.true.
  req%water%rain_donor_available=.true.;req%water%actual_inventory_owned=.true.;req%water%initial_temperature_available=.true.
  req%water%leaf%forcing_available=.true.;req%water%leaf%actual_water_owned=.true.;req%water%leaf%donors_available=.true.
  req%water%leaf%caloric_range_available=.true.;req%water%leaf%temperature_range=view%bounds
  req%water%leaf%root_withdrawal=[0d0,0d0];req%water%leaf%soil_withdrawal=[0d0,0d0]
  req%water%leaf%donor_temperature=[20d0,20d0];req%water%leaf%air_temperature=20d0
  req%water%temperature0=view%temperature;req%water%rain_temperature=30d0;req%water%leaf%radiation=1d0
 end subroutine
 subroutine bytes_file(name,bytes)
  character(*),intent(in)::name
  integer(int8),intent(in)::bytes(:)
  integer::unit
  open(newunit=unit,file=name,status='new',access='stream',form='unformatted');write(unit)bytes;close(unit)
 end subroutine
 subroutine request_bytes(name,bytes)
  character(*),intent(in)::name,bytes
  integer::unit
  open(newunit=unit,file=name,status='new',access='stream',form='unformatted');write(unit)bytes;close(unit)
 end subroutine
 subroutine read_bytes(name,bytes)
  character(*),intent(in)::name
  integer(int8),allocatable,intent(out)::bytes(:)
  integer::unit,n,ios
  inquire(file=name,size=n);if(n<0)error stop 'Cold input unavailable'
  allocate(bytes(n));open(newunit=unit,file=name,status='old',access='stream',form='unformatted')
  read(unit,iostat=ios)bytes;close(unit);if(ios/=0)error stop 'Cold bytes unreadable'
 end subroutine
 subroutine snapshot(name,state)
  character(*),intent(in)::name
  type(tissue_state118_t),intent(in)::state
  integer(int8),allocatable::bytes(:)
  integer::rc
  call encode_state118(state,bytes,rc);if(rc/=0)error stop 'No accepted snapshot'
  call bytes_file(name//'.bin',bytes)
 end subroutine
 subroutine stage(name,state,t0,t1,req,proposal,out,expected)
  character(*),intent(in)::name
  type(tissue_state118_t),intent(in)::state
  real(real64),intent(in)::t0,t1
  type(finite_tissue117_request_t),intent(in)::req
  type(tissue_candidate118_t),intent(out)::proposal
  type(finite_tissue117_result_t),intent(out)::out
  integer,intent(in)::expected
  integer(int8),allocatable::a(:),b(:)
  character(:),allocatable::input
  integer::rc,disposition
  call encode_state118(state,a,rc);if(rc/=0)error stop 'No trial parent'
  input=capture(req);call request_bytes('REQUEST_'//name//'_BEFORE.bin',input)
  call trial_state118(state,t0,t1,req,proposal,out,disposition)
  call encode_state118(state,b,rc);if(rc/=0.or.any(a/=b))error stop 'Trial changed committed state'
  if(input/=capture(req))error stop 'Trial changed request'
  call request_bytes('REQUEST_'//name//'_AFTER.bin',capture(req))
  call bytes_file('TRIAL_'//name//'_BEFORE.bin',a);call bytes_file('TRIAL_'//name//'_AFTER.bin',b)
  write(*,*)'TRIAL118 ',name,disposition,out%produced
  write(*,'(*(es26.17e3,1x))')t0,t1
  write(*,'(*(es26.17e3,1x))')inputs(req)
  write(*,'(*(es26.17e3,1x))')physical(out)
  if(disposition/=expected)error stop 'Wrong state trial disposition'
  if(out%produced.neqv.(expected==0))error stop 'Refused state trial published physics'
 end subroutine
 subroutine commit(name,state,proposal,expected)
  character(*),intent(in)::name
  type(tissue_state118_t),intent(inout)::state
  type(tissue_candidate118_t),intent(inout)::proposal
  integer,intent(in)::expected
  integer(int8),allocatable::a(:),b(:)
  integer::rc,disposition
  call encode_state118(state,a,rc);if(rc/=0)error stop 'No commit parent'
  call commit_state118(state,proposal,disposition)
  call encode_state118(state,b,rc);if(rc/=0)error stop 'Commit left invalid state'
  call bytes_file('COMMIT_'//name//'_BEFORE.bin',a);call bytes_file('COMMIT_'//name//'_AFTER.bin',b)
  write(*,*)'COMMIT118 ',name,disposition
  if(disposition/=expected)error stop 'Wrong commit disposition'
  if(expected/=0.and.any(a/=b))error stop 'Failed commit changed state'
 end subroutine
 function inputs(r)result(v)
  type(finite_tissue117_request_t),intent(in)::r
  real(real64)::v(25)
  v=[r%heat_capacity_J_g_K,r%mass0_g_cm2,r%mass1_g_cm2,r%in_g_cm2,r%out_g_cm2,r%temperature0_C,r%in_temperature_C, &
   r%water%leaf%radiation,r%water%leaf%air_contact,r%water%leaf%air_temperature,r%water%leaf%transpiration, &
   r%water%interception_in,r%water%interception_vapor,r%water%rain_temperature,r%water%water0,r%water%water1,r%water%temperature0, &
   r%water%leaf%temperature_range,0d0,0d0,0d0,0d0,0d0,0d0]
  if(allocated(r%water%leaf%root_withdrawal))v(20:21)=r%water%leaf%root_withdrawal
  if(allocated(r%water%leaf%soil_withdrawal))v(22:23)=r%water%leaf%soil_withdrawal
  v(24:25)=r%water%leaf%donor_temperature
 end function
 function physical(o)result(v)
  type(finite_tissue117_result_t),intent(in)::o
  real(real64)::v(17)
  v=[o%temperature_C,o%root_energy,o%air_energy,o%rain_energy,o%vapor_energy,o%water_storage0,o%water_storage1, &
   o%water_storage_change,o%material_storage0,o%material_storage1,o%material_storage_change,o%material_in_energy, &
   o%material_out_energy,o%root_mass_residual,o%water_mass_residual,o%material_mass_residual,o%energy_residual]
 end function
 function capture(r)result(s)
  type(finite_tissue117_request_t),intent(in)::r
  character(:),allocatable::s
  s=transfer(inputs(r),repeat(' ',8*25))//r%caloric_identity//r%inventory_caloric_identity//r%port_caloric_identity
  s=s//transfer([r%finite_tissue_domain_declared,r%material_inventory_owned,r%material_ports_owned,r%caloric_properties_available, &
   r%chemical_energy_active,r%other_heat_or_storage_active,r%water%finite_water_warm_leaf_declared,r%water%actual_interception_owned, &
   r%water%rain_donor_available,r%water%actual_inventory_owned,r%water%initial_temperature_available,r%water%leaf%forcing_available, &
   r%water%leaf%actual_water_owned,r%water%leaf%donors_available,r%water%leaf%caloric_range_available, &
   r%water%leaf%dry_massless_warm_leaf_declared,r%water%leaf%other_heat_or_storage_active],repeat(' ',17*storage_size(.true.)/8))
  if(allocated(r%water%leaf%root_withdrawal))s=s//transfer(r%water%leaf%root_withdrawal,repeat(' ',8*size(r%water%leaf%root_withdrawal)))
  if(allocated(r%water%leaf%soil_withdrawal))s=s//transfer(r%water%leaf%soil_withdrawal,repeat(' ',8*size(r%water%leaf%soil_withdrawal)))
  if(allocated(r%water%leaf%donor_temperature))s=s//transfer(r%water%leaf%donor_temperature,repeat(' ',8*size(r%water%leaf%donor_temperature)))
 end function
end program
