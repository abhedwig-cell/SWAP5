program actual_joint121
 use iso_fortran_env,only:int8,int64,real64
 use mod_joint_soil_tissue_state121
 use mod_finite_tissue_state118
 use mod_soil_tissue_energy119
 use mod_soil_canopy_energy20,only:soil_canopy20_request_t
 use mod_soil_energy08,only:soil_energy08_request_t,soil_energy08_result_t
 use mod_bare_surface_energy15,only:bare_surface15_forcing_t
 use mod_pmdirect_swetr0_process,only:pmdirect_swetr0_weather_t,pmdirect_swetr0_site_t,pmdirect_swetr0_canopy_t
 use fixture_energy20
 implicit none
 include 'fixture_identity.inc'
 character(64),parameter::CLOCK121='9785950225d8693ba732393a78057ecedd11cf7ef762b07d6652c806d4fd5112'
 type(joint_parameters121_t)::parameters
 type(tissue_material118_t)::material
 type(tissue_state118_t)::initial_tissue
 type(joint_state121_t)::state,reference_state
 type(soil_energy08_request_t)::initial_soil
 type(bare_surface15_forcing_t)::initial_skin
 type(soil_tissue119_request_t)::request
 type(soil_tissue119_result_t)::result
 type(joint_candidate121_t)::candidate
 type(joint_view121_t)::view,before_view
 integer(int8),allocatable::body(:),before(:),after(:),parameter_body(:)
 integer(int64),allocatable::input_before(:)
 real(real64)::roots(2),transpiration
 integer::status,unit,k,start,ios
 integer(int64)::length
 character(32)::mode
 character(1024)::input_path
 character(64)::trusted_sha,key
 call get_command_argument(1,mode)
 call soil_fixture(1,initial_soil,initial_skin,roots,transpiration)
 call declare_parameters121(initial_soil%material,initial_soil%dz,ID_MATERIAL,ID_GEOMETRY,parameters,status)
 if(status/=0)error stop 'PARAMETERS'
 call declare_material118(ID_TISSUE,2d0,[0d0,80d0],material,status)
 if(status/=0)error stop 'MATERIAL'
 call initialize_state118(material,.5d0,10d0,29222d0,initial_tissue,status)
 if(status/=0)error stop 'INITIAL_TISSUE'
 call initialize_joint121(parameters,initial_tissue,initial_soil%water0,initial_soil%temperature0,.001d0,12d0, &
  ID_ORIGIN,ID_COLUMN,CLOCK121,state,status)
 if(status/=0)error stop 'INITIAL_JOINT'
 call encode_parameters121(parameters,parameter_body,status)
 if(status/=0)error stop 'PARAMETER_BYTES'
 call parameters_key121(parameters,key,status)
 if(status/=0.or.sha256121(parameter_body)/=key)error stop 'PARAMETER_DIGEST'
 call write_body('PARAMETERS.bin',parameter_body)
 write(*,'(a,1x,a)')'PARAMETER121',key
 call encode_joint121(state,body,status)
 if(status/=0)error stop 'INITIAL_BYTES'
 call write_body('STATE_INITIAL.bin',body)
 start=1
 if(trim(mode)=='warm')then
  call controls(state)
  call write_state(0,state)
 else
  call get_command_argument(2,input_path);call get_command_argument(3,trusted_sha)
  inquire(file=trim(input_path),size=length,iostat=ios)
  if(ios/=0.or.length<0.or.length>16000440_int64)error stop 'INPUT_SIZE'
  deallocate(body);allocate(body(int(length)))
  open(newunit=unit,file=trim(input_path),access='stream',form='unformatted',status='old',action='read')
  if(length>0)read(unit)body
  close(unit)
  if(trim(mode)=='omitted')then
   ! Decode only an independent request-context object. Live state remains
   ! its real fresh initial column; no assignment/restore publishes to it.
   reference_state=state
   call restore_joint121(body,parameters,material,ID_ORIGIN,ID_COLUMN,CLOCK121,trusted_sha,reference_state,status)
   if(status/=0)error stop 'OMISSION_CONTEXT'
   call make_request(reference_state,5,request)
   call encode_joint121(state,before,status);call view_joint121(state,before_view,status)
   call trial_joint121(parameters,state,request,candidate,result,status)
   if(status/=JT121_TIME.or.result%produced.or.result%soil_trial_produced)error stop 'OMITTED_LIVE_RESTORE_ACCEPTED'
   call encode_joint121(state,after,ios);call view_joint121(state,view,ios)
   if(any(before/=after).or.view%runtime_epoch/=before_view%runtime_epoch)error stop 'OMITTED_STATE_MUTATED'
   call commit_joint121(state,candidate,ios)
   if(ios/=JT121_STALE)error stop 'OMITTED_CANDIDATE_COMMITTED'
   call write_body('STATE_OMITTED_AFTER.bin',after)
   write(*,'(a,1x,i0,2(1x,a))')'OMITTED121',status,sha256121(before),sha256121(after)
   stop
  endif
  if(trim(mode)/='cold'.and.trim(mode)/='decode')error stop 'UNKNOWN_MODE'
  call encode_joint121(state,before,status);call view_joint121(state,before_view,status)
  call restore_joint121(body,parameters,material,ID_ORIGIN,ID_COLUMN,CLOCK121,trusted_sha,state,status)
  write(*,'(a,1x,i0)')'RESTORE121',status
  if(trim(mode)=='decode')then
   call encode_joint121(state,after,ios);call view_joint121(state,view,ios)
   if(status/=0)then
    if(any(before/=after).or.view%runtime_epoch/=before_view%runtime_epoch)error stop 'FAILED_DECODE_MUTATION'
   endif
   call write_body('STATE_DECODE_AFTER.bin',after)
   write(*,'(a,2(1x,a),2(1x,i0))')'DECODE121',sha256121(before),sha256121(after),before_view%runtime_epoch,view%runtime_epoch
   if(status==0.and.view%tissue%generation==huge(0_int64))then
    call make_request(state,5,request)
    call trial_joint121(parameters,state,request,candidate,result,ios)
    if(ios/=JT121_EXHAUSTED.or.result%produced.or.result%soil_trial_produced)error stop 'GENERATION_OVERFLOW'
    call encode_joint121(state,body,ios)
    if(ios/=0.or.any(body/=after))error stop 'EXHAUSTION_MUTATED_STATE'
    write(*,*)'EXHAUSTED121',JT121_EXHAUSTED
   endif
   stop
  endif
  if(status/=0)error stop 'COLD_RESTORE'
  call encode_joint121(state,after,status)
  if(status/=0.or.any(body/=after))error stop 'COLD_BYTES_NOT_EXACT'
  call write_body('STATE_RESTORED.bin',after);start=5;call write_state(4,state)
 endif
 do k=start,8
  call make_request(state,k,request);call encode_joint121(state,before,status)
  call view_joint121(state,before_view,status);input_before=capture_input119(request)
  call trial_joint121(parameters,state,request,candidate,result,status)
  if(status/=0.or..not.result%produced)then
   write(*,*)'STEP_FAILURE',k,status,result%status,result%soil_status,result%tissue_status
   error stop 'VALID_JOINT_PREFIX_REFUSED'
  endif
  call encode_joint121(state,after,status);call view_joint121(state,view,status)
  if(any(before/=after).or.view%runtime_epoch/=before_view%runtime_epoch)error stop 'TRIAL_CHANGED_JOINT_STATE'
  if(any(input_before/=capture_input119(request)))error stop 'TRIAL_CHANGED_COMPLETE_REQUEST'
  call partial_refusal(result,before)
  write(*,*)'JOINT121',k,result%status,result%produced,result%soil_trial_produced,result%tissue_trial_attempted, &
   result%soil_status,result%tissue_status
  write(*,'(a,2(1x,es26.17e3))')'TIME121',request%time0,request%time1
  call emit(request,result)
  call commit_joint121(state,candidate,status)
  if(status/=0)error stop 'JOINT_COMMIT'
  call encode_joint121(state,after,status);call view_joint121(state,view,status)
  if(status/=0.or.view%runtime_epoch/=before_view%runtime_epoch+1_int64)error stop 'COMMIT_EPOCH'
  if(any(view%soil_water/=request%coupled%soil%water1).or.any(view%soil_temperature/=result%soil%temperature)) &
   error stop 'COMMIT_SOIL_NOT_ACTUAL'
  if(view%canopy_water/=request%tissue%water%water1.or.view%canopy_temperature/=result%tissue%temperature_C.or. &
   view%tissue%temperature/=result%tissue%temperature_C.or.view%tissue%mass/=request%tissue%mass1_g_cm2.or. &
   view%tissue%clock/=request%time1.or.view%tissue%generation/=int(k,int64))error stop 'COMMIT_OTHER_STOCKS_NOT_ACTUAL'
  call write_state(k,state)
  write(*,'(a,1x,i0,2(1x,a),2(1x,i0))')'STATE121',k,sha256121(before),sha256121(after), &
   before_view%runtime_epoch,view%runtime_epoch
  call commit_joint121(state,candidate,status)
  if(status/=JT121_STALE)error stop 'DUPLICATE_JOINT_COMMIT'
 enddo
contains
 subroutine write_body(path,value)
  character(*),intent(in)::path
  integer(int8),intent(in)::value(:)
  integer::u
  open(newunit=u,file=path,access='stream',form='unformatted',status='new',action='write')
  write(u)value
  close(u)
 end subroutine
 subroutine write_state(index,value)
  integer,intent(in)::index
  type(joint_state121_t),intent(in)::value
  integer(int8),allocatable::b(:)
  integer::s
  character(64)::path
  call encode_joint121(value,b,s)
  if(s/=0)error stop 'WRITE_STATE'
  write(path,'(a,i0,a)')'STATE_',index,'.bin'
  call write_body(trim(path),b)
 end subroutine
 subroutine make_request(value,index,r)
  type(joint_state121_t),intent(in)::value
  integer,intent(in)::index
  type(soil_tissue119_request_t),intent(out)::r
  type(joint_view121_t)::v
  integer::s,i
  real(real64)::root(2),evap,scale,change,gas
  call view_joint121(value,v,s)
  if(s/=0)error stop 'REQUEST_STATE'
  r=soil_tissue119_request_t();call soil_fixture(6,r%coupled%soil,r%coupled%skin,root,evap)
  r%time0=v%tissue%clock;r%time1=r%time0+.04d0
  r%coupled%duration_days=.04d0;scale=r%coupled%duration_days/.01d0
  r%coupled%soil%water0=v%soil_water;r%coupled%soil%temperature0=v%soil_temperature
  r%coupled%soil%conductance=r%coupled%soil%conductance*scale
  r%coupled%soil%water_face=r%coupled%soil%water_face*scale
  r%coupled%soil%water_out=r%coupled%soil%water_out*scale
  r%coupled%soil%water_face(3)=-.00005d0*scale;r%coupled%soil%gas_face(3)=.00002d0*scale
  r%coupled%soil%contact(2)=.2d0*scale;r%coupled%soil%contact_t(2)=18d0;r%coupled%soil%heat_into(2)=.005d0*scale
  r%coupled%root_withdrawal=root*scale;r%coupled%transpiration=evap*scale
  r%coupled%soil%water1=r%coupled%soil%water0+ &
   ([r%coupled%soil%water_face(1)-r%coupled%soil%water_face(2),r%coupled%soil%water_face(2)-r%coupled%soil%water_face(3)]- &
    r%coupled%soil%water_out)/r%coupled%soil%dz
  do i=1,2
   change=r%coupled%soil%dz(i)*(r%coupled%soil%water1(i)-r%coupled%soil%water0(i))
   gas=-change-(r%coupled%soil%gas_face(i)-r%coupled%soil%gas_face(i+1))
   r%coupled%soil%gas_in(i)=max(gas,0d0);r%coupled%soil%gas_out(i)=max(-gas,0d0)
  enddo
  r%coupled%skin%rain=r%coupled%skin%rain*scale;r%coupled%skin%evaporation=r%coupled%skin%evaporation*scale
  r%coupled%skin%runoff=r%coupled%skin%runoff*scale;r%coupled%skin%soil_contact=r%coupled%skin%soil_contact*scale
  r%coupled%weather=pmdirect_swetr0_weather_t(150,18d6,10d0,22d0,1.4d0,2d0,0d0)
  r%coupled%site=pmdirect_swetr0_site_t(52d0,7d0,2d0,2d0,.25d0,.5d0,1d0,100d0)
  r%coupled%canopy=pmdirect_swetr0_canopy_t(.true.,2d0,.4d0,0d0,.23d0,70d0,0d0,1d0,.false.,0d0)
  r%coupled%temperature_range=[0d0,80d0];r%coupled%actual_root_water_owned=.true.
  r%coupled%caloric_range_available=.true.;r%declared_warm_soil_skin_tissue_domain=.true.
  r%tissue%finite_tissue_domain_declared=.true.;r%tissue%material_inventory_owned=.true.
  r%tissue%material_ports_owned=.true.;r%tissue%caloric_properties_available=.true.
  r%tissue%caloric_identity=ID_TISSUE;r%tissue%inventory_caloric_identity=ID_TISSUE;r%tissue%port_caloric_identity=ID_TISSUE
  r%tissue%heat_capacity_J_g_K=2d0;r%tissue%mass0_g_cm2=v%tissue%mass;r%tissue%mass1_g_cm2=v%tissue%mass
  r%tissue%temperature0_C=v%tissue%temperature;r%tissue%in_temperature_C=20d0
  if(index==1.or.index==6)r%tissue%in_g_cm2=.03125d0
  if(index==2.or.index==4)r%tissue%out_g_cm2=.015625d0
  r%tissue%mass1_g_cm2=v%tissue%mass+r%tissue%in_g_cm2-r%tissue%out_g_cm2
  r%tissue%water%water0=v%canopy_water;r%tissue%water%temperature0=v%canopy_temperature
  r%tissue%water%interception_in=.00005d0*scale;r%tissue%water%interception_vapor=.00002d0*scale
  r%tissue%water%water1=v%canopy_water+r%tissue%water%interception_in-r%tissue%water%interception_vapor
  r%tissue%water%rain_temperature=18d0;r%tissue%water%actual_interception_owned=.true.
  r%tissue%water%rain_donor_available=.true.;r%tissue%water%actual_inventory_owned=.true.
  r%tissue%water%initial_temperature_available=.true.;r%tissue%water%finite_water_warm_leaf_declared=.true.
 end subroutine
 subroutine partial_refusal(q,parent)
  type(soil_tissue119_result_t),intent(inout)::q
  integer(int8),intent(in)::parent(:)
  type(tissue_state118_t)::partial
  integer(int8),allocatable::check(:)
  integer::s
  call restore_state118(parent(size(parent)-135:),material,partial,s)
  if(s/=0)error stop 'PARTIAL_CONTEXT'
  call commit_state118(partial,q%tissue_candidate,s)
  if(s/=TS118_STALE)error stop 'PARTIAL_TISSUE_PROPOSAL_ESCAPED'
  call encode_state118(partial,check,s)
  if(s/=0.or.any(check/=parent(size(parent)-135:)))error stop 'PARTIAL_REFUSAL_MUTATION'
 end subroutine
 subroutine controls(initial)
  type(joint_state121_t),intent(in)::initial
  type(joint_state121_t)::copy_state,foreign_soil,foreign_water,foreign_column,foreign_clock
  type(joint_parameters121_t)::other_parameters
  type(joint_candidate121_t)::good_candidate,c
  type(soil_tissue119_request_t)::good,bad
  type(soil_tissue119_result_t)::direct,q
  type(joint_view121_t)::v0,v1
  type(soil_energy08_request_t)::other_soil
  integer(int8),allocatable::initial_body(:),expected(:),current(:),b0(:),b1(:),param_before(:),param_after(:)
  character(64)::other_key
  integer::s
  real(real64)::t(2),water(2)
  call encode_joint121(initial,initial_body,s);call make_request(initial,1,good)
  call trial_joint121(parameters,initial,good,good_candidate,direct,s)
  if(s/=0.or..not.direct%produced)error stop 'CONTROL_BASE'
  copy_state=initial;c=good_candidate;call commit_joint121(copy_state,c,s)
  if(s/=0)error stop 'CONTROL_ACCEPT'
  call encode_joint121(copy_state,expected,s)
  c=good_candidate;call discard_joint121(c);copy_state=initial;call commit_joint121(copy_state,c,s)
  if(s/=JT121_STALE)error stop 'DISCARDED_COMMIT'
  write(*,*)'CONTROL121 DISCARDED',s
  t=initial_soil%temperature0;t(1)=nearest(t(1),1d0)
  call initialize_joint121(parameters,initial_tissue,initial_soil%water0,t,.001d0,12d0, &
   ID_ORIGIN,ID_COLUMN,CLOCK121,foreign_soil,s)
  if(s/=0)error stop 'FOREIGN_SOIL_CONTEXT'
  call foreign_parent('FOREIGN_SOIL',foreign_soil,good_candidate)
  water=initial_soil%water0;water(1)=nearest(water(1),1d0)
  call initialize_joint121(parameters,initial_tissue,water,initial_soil%temperature0,.001d0,12d0, &
   ID_ORIGIN,ID_COLUMN,CLOCK121,foreign_water,s)
  if(s/=0)error stop 'FOREIGN_WATER_CONTEXT'
  call foreign_parent('FOREIGN_WATER',foreign_water,good_candidate)
  call initialize_joint121(parameters,initial_tissue,initial_soil%water0,initial_soil%temperature0,.001d0,12d0, &
   ID_ORIGIN,ID_FOREIGN_COLUMN,CLOCK121,foreign_column,s)
  if(s/=0)error stop 'FOREIGN_COLUMN_CONTEXT'
  call foreign_parent('FOREIGN_COLUMN',foreign_column,good_candidate)
  call initialize_joint121(parameters,initial_tissue,initial_soil%water0,initial_soil%temperature0,.001d0,12d0, &
   ID_ORIGIN,ID_COLUMN,ID_FOREIGN_CLOCK,foreign_clock,s)
  if(s/=0)error stop 'FOREIGN_CLOCK_CONTEXT'
  call foreign_parent('FOREIGN_CLOCK',foreign_clock,good_candidate)
  copy_state=initial;call view_joint121(copy_state,v0,s)
  call restore_joint121(initial_body,parameters,material,ID_ORIGIN,ID_COLUMN,CLOCK121,sha256121(initial_body),copy_state,s)
  if(s/=0)error stop 'ABA_RESTORE'
  call encode_joint121(copy_state,current,s);call view_joint121(copy_state,v1,s)
  if(any(current/=initial_body).or.v1%runtime_epoch/=v0%runtime_epoch+1_int64)error stop 'ABA_NOT_REAL_RESTORE'
  c=good_candidate;call commit_joint121(copy_state,c,s)
  if(s/=JT121_STALE)error stop 'OLD_PROPOSAL_SURVIVED_RESTORE'
  write(*,*)'CONTROL121 REAL_ABA_RESTORE',s,v0%runtime_epoch,v1%runtime_epoch
  call trial_joint121(parameters,copy_state,good,c,q,s)
  if(s/=0.or.any(capture_result(q)/=capture_result(direct)))error stop 'ABA_EXACT_RETRY_RESULT'
  call commit_joint121(copy_state,c,s);call encode_joint121(copy_state,current,s)
  if(s/=0.or.any(current/=expected))error stop 'ABA_EXACT_RETRY_STATE'
  copy_state=initial;call view_joint121(copy_state,v0,s)
  call restore_joint121(initial_body,parameters,material,ID_ORIGIN,ID_COLUMN,CLOCK121,repeat('0',64),copy_state,s)
  if(s/=JT121_DIGEST)error stop 'WRONG_TRUSTED_DIGEST'
  call encode_joint121(copy_state,current,s);call view_joint121(copy_state,v1,s)
  if(any(current/=initial_body).or.v1%runtime_epoch/=v0%runtime_epoch)error stop 'WRONG_DIGEST_MUTATED_STATE'
  write(*,*)'CONTROL121 WRONG_TRUSTED_DIGEST',JT121_DIGEST
  copy_state=initial
  call initialize_joint121(parameters,initial_tissue,initial_soil%water0,initial_soil%temperature0,.001d0,12d0, &
   ID_ORIGIN,ID_COLUMN,CLOCK121,copy_state,s)
  if(s/=JT121_STATE)error stop 'REINITIALIZED_ACCEPTED_STATE'
  call encode_joint121(copy_state,current,s)
  if(any(current/=initial_body))error stop 'REINITIALIZE_CHANGED_STATE'
  write(*,*)'CONTROL121 REINITIALIZE',JT121_STATE
  other_soil=initial_soil;other_soil%material(1)%solid_heat_capacity_j_cm3_k= &
   nearest(other_soil%material(1)%solid_heat_capacity_j_cm3_k,1d0)
  call encode_parameters121(parameters,param_before,s)
  call declare_parameters121(other_soil%material,other_soil%dz,ID_MATERIAL,ID_GEOMETRY,parameters,s)
  if(s/=JT121_PARAMETERS)error stop 'MUTATED_SHARED_PARAMETERS'
  call encode_parameters121(parameters,param_after,s)
  if(any(param_before/=param_after))error stop 'SHARED_PARAMETERS_CHANGED'
  write(*,*)'CONTROL121 IMMUTABLE_PARAMETERS',JT121_PARAMETERS
  call declare_parameters121(other_soil%material,other_soil%dz,ID_MATERIAL,ID_GEOMETRY,other_parameters,s)
  if(s/=0)error stop 'FOREIGN_PARAMETERS_CONTEXT'
  call parameters_key121(other_parameters,other_key,s)
  if(other_key==key)error stop 'LABEL_ONLY_PARAMETER_BINDING'
  call refuse_request('FOREIGN_PARAMETER_BODY',good,JT121_STATE,.false.,initial,other_parameters,direct,expected)
  bad=good;bad%coupled%soil%temperature0(1)=nearest(bad%coupled%soil%temperature0(1),1d0)
  call refuse_request('SOIL_T0',bad,JT121_BINDING,.false.,initial,parameters,direct,expected)
  bad=good;bad%coupled%soil%water0(1)=nearest(bad%coupled%soil%water0(1),1d0)
  call refuse_request('SOIL_WATER0',bad,JT121_BINDING,.false.,initial,parameters,direct,expected)
  bad=good;bad%tissue%water%water0=nearest(bad%tissue%water%water0,1d0)
  call refuse_request('CANOPY_WATER0',bad,JT121_BINDING,.false.,initial,parameters,direct,expected)
  bad=good;bad%tissue%water%temperature0=nearest(bad%tissue%water%temperature0,1d0)
  call refuse_request('CANOPY_T0',bad,JT121_BINDING,.false.,initial,parameters,direct,expected)
  bad=good;bad%coupled%soil%dz(1)=nearest(bad%coupled%soil%dz(1),1d0)
  call refuse_request('GEOMETRY',bad,JT121_BINDING,.false.,initial,parameters,direct,expected)
  bad=good;bad%coupled%soil%material=other_soil%material
  call refuse_request('MATERIAL_BODY',bad,JT121_BINDING,.false.,initial,parameters,direct,expected)
  bad=good;bad%tissue%material_ports_owned=.false.
  call refuse_request('LATE_MATERIAL_PORT',bad,ST119_TISSUE,.true.,initial,parameters,direct,expected)
  bad=good;bad%tissue%chemical_energy_active=.true.
  call refuse_request('LATE_UNDECLARED_CHEMISTRY',bad,ST119_TISSUE,.true.,initial,parameters,direct,expected)
  bad=good;bad%coupled%transpiration=bad%coupled%transpiration*1.25d0
  call refuse_request('LATE_ROOT_MASS',bad,ST119_TISSUE,.true.,initial,parameters,direct,expected)
  bad=good;bad%tissue%heat_capacity_J_g_K=nearest(bad%tissue%heat_capacity_J_g_K,1d0)
  call refuse_request('LATE_TISSUE_CALORICS',bad,ST119_TISSUE,.true.,initial,parameters,direct,expected)
  bad=good;bad%time0=bad%time0+1d0/128d0;bad%time1=bad%time1+1d0/128d0
  call refuse_request('WRONG_CLOCK',bad,JT121_TIME,.false.,initial,parameters,direct,expected)
  call partial_refusal(direct,initial_body)
  write(*,*)'CONTROL121 NO_PARTIAL_PUBLICATION',TS118_STALE
 end subroutine
 subroutine foreign_parent(label,value,proposal)
  character(*),intent(in)::label
  type(joint_state121_t),intent(inout)::value
  type(joint_candidate121_t),intent(in)::proposal
  type(joint_candidate121_t)::c
  type(joint_view121_t)::v0,v1
  integer(int8),allocatable::a(:),b(:)
  integer::s
  call encode_joint121(value,a,s);call view_joint121(value,v0,s);c=proposal;call commit_joint121(value,c,s)
  if(s/=JT121_STALE)error stop 'FOREIGN_PARENT_COMMIT'
  call encode_joint121(value,b,s);call view_joint121(value,v1,s)
  if(any(a/=b).or.v0%runtime_epoch/=v1%runtime_epoch)error stop 'FOREIGN_PARENT_MUTATED'
  write(*,'(a,1x,a,1x,i0)')'CONTROL121',label,JT121_STALE
 end subroutine
 subroutine refuse_request(label,bad,expected_status,soil_attempted,initial,p,baseline,expected_body)
  character(*),intent(in)::label
  type(soil_tissue119_request_t),intent(in)::bad
  integer,intent(in)::expected_status
  logical,intent(in)::soil_attempted
  type(joint_state121_t),intent(in)::initial
  type(joint_parameters121_t),intent(in)::p
  type(soil_tissue119_result_t),intent(in)::baseline
  integer(int8),intent(in)::expected_body(:)
  type(joint_state121_t)::live
  type(joint_view121_t)::v0,v1
  type(joint_candidate121_t)::c
  type(soil_tissue119_request_t)::good
  type(soil_tissue119_result_t)::q
  integer(int8),allocatable::a(:),b(:)
  integer(int64),allocatable::input(:)
  integer::s
  live=initial;input=capture_input119(bad);call encode_joint121(live,a,s);call view_joint121(live,v0,s)
  call trial_joint121(p,live,bad,c,q,s)
  if(s/=expected_status.or.q%produced.or.(q%soil_trial_produced.neqv.soil_attempted))then
   write(*,*)'REFUSAL_CONTROL_FAILURE',label,s,expected_status,q%produced,q%soil_trial_produced,q%tissue_status
   error stop 'WRONG_REFUSAL'
  endif
  if(allocated(q%soil%temperature).or.q%tissue%produced)error stop 'PARTIAL_REFUSAL_RESULT'
  if(any(input/=capture_input119(bad)))error stop 'REFUSAL_INPUT_MUTATED'
  call encode_joint121(live,b,s);call view_joint121(live,v1,s)
  if(any(a/=b).or.v0%runtime_epoch/=v1%runtime_epoch)error stop 'REFUSAL_JOINT_MUTATION'
  call commit_joint121(live,c,s)
  if(s/=JT121_STALE)error stop 'REFUSED_PROPOSAL_COMMITTED'
  call make_request(live,1,good);call trial_joint121(parameters,live,good,c,q,s)
  if(s/=0.or.any(capture_result(q)/=capture_result(baseline)))error stop 'REFUSAL_DIRECT_RETRY_RESULT'
  call commit_joint121(live,c,s);call encode_joint121(live,b,s)
  if(s/=0.or.any(b/=expected_body))error stop 'REFUSAL_DIRECT_RETRY_FULL_STATE'
  write(*,'(a,1x,a,1x,i0,1x,l1)')'CONTROL121',label,expected_status,soil_attempted
 end subroutine
 include '../nomacro_science119/capture119.inc'
 include 'emit119.inc'
end program
