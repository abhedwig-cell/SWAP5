! Manufactured stocks with an actually observed original absolute-clock pair.
! No original field case or complete SWAP period is selected or executed.
program original_clock121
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
 type(tissue_state118_t)::tissue
 type(joint_state121_t)::state
 type(joint_candidate121_t)::candidate
 type(joint_view121_t)::view
 type(soil_energy08_request_t)::soil
 type(bare_surface15_forcing_t)::skin
 type(soil_tissue119_request_t)::request
 type(soil_tissue119_result_t)::result
 integer(int8),allocatable::before(:),after(:)
 integer(int64),allocatable::input_before(:)
 real(real64)::root(2),evap,anchor,dt
 integer::status,k
 character(48)::path
 anchor=29222d0
 call soil_fixture(1,soil,skin,root,evap)
 call declare_parameters121(soil%material,soil%dz,ID_MATERIAL,ID_GEOMETRY,parameters,status)
 if(status/=0)error stop 'PARAMETERS'
 call declare_material118(ID_TISSUE,2d0,[0d0,80d0],material,status)
 if(status/=0)error stop 'MATERIAL'
 call initialize_state118(material,.5d0,10d0,anchor,tissue,status)
 if(status/=0)error stop 'TISSUE'
 call initialize_joint121(parameters,tissue,soil%water0,soil%temperature0,.001d0,12d0, &
  ID_ORIGIN,ID_COLUMN,CLOCK121,state,status)
 if(status/=0)error stop 'STATE'
 call encode_joint121(state,before,status)
 if(status/=0)error stop 'BEFORE'
 call write_bytes('STATE_INITIAL.bin',before)
 do k=1,4
  call make_request(state,3,request)
  dt=1d0/128d0
  if(k/=1)dt=.04d0
  request%time0=anchor;request%time1=anchor+dt;request%coupled%duration_days=dt
  if(k==3)request%coupled%duration_days=request%time1-request%time0
  if(k==4)request%time1=nearest(request%time1,1d0)
  input_before=capture_input119(request)
  write(path,'(a,i0,a)')'REQUEST_BEFORE_',k,'.bin'
  call write_bytes(trim(path),transfer(input_before,[0_int8],8*size(input_before)))
  call trial_joint121(parameters,state,request,candidate,result,status)
  write(*,'(a,1x,i0,3(1x,z16.16),2(1x,l1),2(1x,i0),3(1x,l1))')'CLOCK121',k, &
   transfer(request%time0,0_int64),transfer(request%time1,0_int64), &
   transfer(request%coupled%duration_days,0_int64), &
   request%time1==request%time0+request%coupled%duration_days, &
   request%coupled%duration_days==request%time1-request%time0,status,result%status, &
   result%produced,result%soil_trial_produced,result%tissue_trial_attempted
  if(k==4)then
   if(status/=11901.or.result%produced.or.result%soil_trial_produced.or.result%tissue_trial_attempted) &
    error stop 'EXPECTED_EXACT_FORWARD_CLOCK_REFUSAL'
  else
   if(status/=0.or..not.result%produced)error stop 'CONTROL_NOT_PRODUCED'
  endif
  if(result%produced)call emit(request,result)
  if(any(input_before/=capture_input119(request)))error stop 'REQUEST_MUTATED'
  write(path,'(a,i0,a)')'REQUEST_AFTER_',k,'.bin'
  call write_bytes(trim(path),transfer(capture_input119(request),[0_int8],8*size(input_before)))
  call encode_joint121(state,after,status);call view_joint121(state,view,status)
  if(status/=0.or.size(after)/=size(before))error stop 'AFTER'
  if(any(after/=before).or.view%runtime_epoch/=1_int64)error stop 'TRIAL_PUBLISHED_STATE'
  write(path,'(a,i0,a)')'STATE_AFTER_',k,'.bin'
  call write_bytes(trim(path),after)
  write(*,'(a,1x,i0,2(1x,a),1x,i0)')'UNCHANGED121',k,sha256121(before),sha256121(after),view%runtime_epoch
  call discard_joint121(candidate)
 enddo
contains
 subroutine write_bytes(path,body)
  character(*),intent(in)::path
  integer(int8),intent(in)::body(:)
  integer::u
  open(newunit=u,file=path,access='stream',form='unformatted',status='new',action='write')
  write(u)body
  close(u)
 end subroutine
 include 'emit119.inc'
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
  r%time0=real(index-1,real64)/128d0;r%time1=real(index,real64)/128d0
  r%coupled%duration_days=r%time1-r%time0;scale=r%coupled%duration_days/.01d0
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
 include '../nomacro_science119/capture119.inc'
end program
