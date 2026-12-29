! Isolated research transaction. Existing87 soil and89 leaf entries remain literal.
module fixture_joint_soil_leaf90
 use iso_fortran_env,only:int64,real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use fixture_frozen_surface87
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_surface_gas_energy63
 use mod_profile_gas_soil_energy62
 use mod_open_water_phase33,only:open_water33_state_t
 use mod_pure_water_phase31,only:pure_water31_properties_t,pure_water31_result_t,trial_pure_water31
 use mod_cold_root_warm_leaf89
 use mod_phase_energy13,only:PE_LIQUID,PE_ICE,PE_DRY_GAS
 implicit none
 private
 integer,parameter,public::J90_OK=0,J90_INPUT=9001,J90_STATE=9002,J90_SOIL=9003,J90_BINDING=9004,J90_LEAF=9005,J90_ENERGY=9006,J90_NATIVE=9007
 integer(int64),parameter::MAGIC=int(z'53354A4F494E5439',int64)
 real(real128),parameter::EL=1e-5_real128,ML=1e-12_real128
 type,public::joint90_context_t
  private
  logical::ready=.false.
  character(64)::identity=''
  type(frozen_surface87_context_t)::soil
  type(profile_gas62_parameters_t)::material
  type(pure_water31_properties_t)::surface
 end type
 type,public::joint90_state_t
  private
  type(frozen_surface87_state_t)::soil
  ! root heat, leaf own exterior heat, root mass, leaf vapor mass: all integrated.
  real(real128)::book(4)=0
  real(real64)::last_leaf_temperature=0
  logical::has_leaf=.false.
 end type
 type,public::joint90_observation_t
  logical::available=.false.,soil_trial_succeeded=.false.,leaf_trial_attempted=.false.
  logical::whole_crop_energy_complete=.false.,full_swap_energy_complete=.false.
  integer::status=J90_INPUT,soil_status=FS87_INPUT,leaf_status=CL89_INPUT
  type(frozen_surface87_observation_t)::soil
  type(cold_root_leaf89_request_t)::leaf_request
  type(cold_root_leaf89_result_t)::leaf
  real(real128)::increment(4)=0,combined_exterior(3)=0,combined_residual(3)=0
 end type
 type,public::joint90_trial_t
  private
  type(joint90_state_t)::before,candidate
  type(joint90_observation_t)::observation
 end type
 public::create_joint90,seed_joint90,trial_joint90,commit_joint90
 public::export_joint90,import_joint90,inspect_trial_joint90,inspect_joint90,export_joint90_soil
contains
 subroutine create_joint90(geometry,hydraulic,p,initial,omega,pondmax,resistance,exponent,identity,soil_identity,c,status)
  type(soil_water_parameter_set_t),intent(in)::geometry
  type(b110_default_mvg_parameters_t),intent(in)::hydraulic
  type(surface_gas63_parameters_t),intent(in)::p
  type(surface_gas63_initial_t),intent(in)::initial
  real(real64),intent(in)::omega,pondmax,resistance,exponent
  character(*),intent(in)::identity,soil_identity
  type(joint90_context_t),intent(out)::c
  integer,intent(out)::status
  type(joint90_context_t),target::v
  integer::k
  c=joint90_context_t();status=J90_INPUT
  if(len_trim(identity)/=64.or.geometry%active_nodes/=2)return
  if(.not.allocated(p%soil%material))return
  if(size(p%soil%material)/=2)return
  if(any(p%soil%material%soil%water_cp/=4180d0))return
  call create_frozen_surface87(geometry,hydraulic,p,initial,omega,pondmax,resistance,exponent,identity,soil_identity,v%soil,k)
  if(k/=FS87_OK)return
  v%identity=identity;v%material=p%soil;v%surface=p%surface;v%ready=.true.;c=v;status=J90_OK
 end subroutine

 subroutine stocks90(c,s,stock,origins,old_exterior,status,actual_generation)
  type(joint90_context_t),target,intent(in)::c
  type(joint90_state_t),intent(in)::s
  real(real128),intent(out)::stock(3),origins(3),old_exterior(3)
  integer,intent(out)::status
  integer(int64),optional,intent(out)::actual_generation
  type(profile_gas62_context_t)::probe
  type(profile_gas62_initial_t)::initial
  type(profile_gas62_state_t)::value
  type(open_water33_state_t)::skin
  type(pure_water31_result_t)::water
  real(real64),allocatable::head(:),ref(:),ice(:),t(:),theta(:)
  real(real128),allocatable::u(:),w(:),g(:)
  real(real64)::time
  integer(int64)::generation
  integer::j,k
  logical::ready
  stock=0;origins=0;old_exterior=0;status=J90_STATE
  if(present(actual_generation))actual_generation=-1
  if(.not.c%ready)return
  call inspect_frozen_surface87(c%soil,s%soil,ready,generation,time,head,ref,ice,t,theta,skin,origins,old_exterior)
  if(.not.ready)return
  if(present(actual_generation))actual_generation=generation
  ! Literal62 stocks are functions of actual public T/theta and the SAME material
  ! used by this factory to create87. A fresh value-only62 context provides its
  ! public stock query; no evolution, inferred flux or altered persistent origin.
  initial%known=.true.;initial%owner=c%material%owner;initial%time=time
  initial%temperature=t;initial%theta=theta;allocate(initial%water(size(theta)))
  do j=1,size(theta)
   initial%water(j)=c%material%material(j)%soil%rho*c%material%material(j)%soil%dz*theta(j)
  enddo
  call create_profile_gas62(c%material,initial,c%identity,probe,k);if(k/=PG62_OK)return
  call seed_profile_gas62(probe,value,k);if(k/=PG62_OK)return
  call observe_profile_gas62_stocks(probe,value,u,w,g,k);if(k/=PG62_OK)return
  stock=[sum(u),sum(w),sum(g)]
  if(skin%water%liquid==0.and.skin%water%ice==0)then
   if(skin%temperature_available.or.skin%water%temperature/=0)return
  else
   if(.not.skin%temperature_available)return
   call trial_pure_water31(c%surface,skin%water,0d0,.true.,water)
   if(.not.water%candidate_available.or..not.water%ledger%admissible)return
   stock(1)=stock(1)+real(water%ledger%u0(1),real128)
   stock(2)=stock(2)+real(skin%water%liquid,real128)+real(skin%water%ice,real128)
  endif
  status=J90_OK
 end subroutine

 logical function valid90(c,s)result(ok)
  type(joint90_context_t),target,intent(in)::c
  type(joint90_state_t),intent(in)::s
  real(real128)::stock(3),origin(3),old(3),ext(3)
  integer::k
  integer(int64)::generation
  ok=.false.;if(.not.c%ready)return
  if(any(.not.ieee_is_finite(s%book)).or..not.ieee_is_finite(s%last_leaf_temperature))return
  if(minval(s%book(3:4))<0)return
  if(.not.s%has_leaf)then
   if(any(s%book/=0).or.s%last_leaf_temperature/=0)return
  else
   if(s%last_leaf_temperature<0.or.s%last_leaf_temperature>50)return
  endif
  if(abs(s%book(1)+s%book(2))>EL/16.or.abs(s%book(3)-s%book(4))>ML/16)return
  call stocks90(c,s,stock,origin,old,k,generation);if(k/=J90_OK)return
  if(s%has_leaf.neqv.(generation>0))return
  if(s%has_leaf.and.minval(s%book(3:4))<=0)return
  ext=old+[s%book(1)+s%book(2),s%book(3)-s%book(4),0._real128]
  if(any(abs(stock-origin-ext)>[EL,ML,ML]))return
  ok=.true.
 end function

 subroutine seed_joint90(c,s,status)
  type(joint90_context_t),target,intent(in)::c
  type(joint90_state_t),intent(out)::s
  integer,intent(out)::status
  integer::k
  s=joint90_state_t();status=J90_STATE;if(.not.c%ready)return
  call seed_frozen_surface87(c%soil,s%soil,k);if(k/=FS87_OK)return
  if(.not.valid90(c,s))return
  status=J90_OK
 end subroutine

 subroutine trial_joint90(c,s,dt,rain,evap,forcing,wp,hp,out,radiation,air_contact,air_temperature,forcing_known,check_binding)
  type(joint90_context_t),target,intent(in)::c
  type(joint90_state_t),intent(in)::s
  real(real64),intent(in)::dt,rain,evap
  type(surface_gas63_forcing_t),intent(in)::forcing
  type(soil_water_numerical_config_t),intent(in)::wp
  type(surface_gas63_numerics_t),intent(in)::hp
  type(joint90_trial_t),intent(out)::out
  real(real64),optional,intent(in)::radiation,air_contact,air_temperature
  logical,optional,intent(in)::forcing_known,check_binding
  type(frozen_surface87_trial_t)::soil_trial
  type(frozen_surface87_state_t)::soil_candidate
  type(frozen_surface87_observation_t)::o
  type(cold_root_leaf89_request_t)::q
  type(cold_root_leaf89_result_t)::leaf
  type(open_water33_state_t)::skin
  real(real64),allocatable::head(:),ref(:),ice(:),t(:),theta(:)
  real(real64)::time
  real(real128)::origin(3),old(3),stock(3),inc(4)
  integer(int64)::generation
  integer::j,k
  logical::ready,known,binding
  out=joint90_trial_t();out%observation%status=J90_STATE;if(.not.valid90(c,s))return
  known=.true.;if(present(forcing_known))known=forcing_known
  out%observation%status=J90_INPUT;if(.not.known)return
  binding=.false.;if(present(check_binding))binding=check_binding
  call trial_frozen_surface87(c%soil,s%soil,dt,rain,evap,forcing,wp,hp,soil_trial,check_binding=binding)
  call inspect_trial_frozen_surface87(soil_trial,o,soil_candidate)
  out%observation%soil_status=o%status;out%observation%status=J90_SOIL
  if(.not.o%available.or.o%status/=FS87_OK)return
  out%observation%soil_trial_succeeded=.true.;out%observation%status=J90_BINDING
  if(.not.o%water%ready.or..not.allocated(o%water%root_sink_kg_m2))return
  if(size(o%water%root_sink_kg_m2)/=2)return
  if(.not.allocated(o%caloric%phase).or..not.allocated(o%caloric%source_out))return
  if(size(o%caloric%phase)/=3)return
  if(any(o%caloric%phase/=[PE_LIQUID,PE_ICE,PE_DRY_GAS]))return
  if(any(shape(o%caloric%source_out)/=[3,2]))return
  if(any(o%caloric%source_out(1,:)/=o%water%root_sink_kg_m2))return
  if(o%caloric%cp(1)/=4180d0.or.o%caloric%href(1)/=0.or.o%caloric%tref/=0)return
  call inspect_frozen_surface87(c%soil,soil_candidate,ready,generation,time,head,ref,ice,t,theta,skin,origin,old)
  if(.not.ready)return
  if(any(t/=o%caloric%t1))return
  q%leaf%forcing_available=known;q%leaf%actual_water_owned=.true.;q%leaf%donors_available=.true.
  q%leaf%caloric_range_available=.true.;q%leaf%dry_massless_warm_leaf_declared=.true.
  q%instantaneous_liquid_root_transport_declared=.true.;q%donor_liquid_known=[.true.,.true.]
  q%leaf%temperature_range=[0d0,50d0];q%donor_temperature_range_C=[-20d0,20d0]
  q%leaf%root_withdrawal=real(real(o%water%root_sink_kg_m2,real128)/10,real64)
  q%leaf%soil_withdrawal=q%leaf%root_withdrawal;q%leaf%donor_temperature=t
  q%leaf%transpiration=real(sum(real(q%leaf%root_withdrawal,real128)),real64)
  q%leaf%radiation=.1d0;q%leaf%air_contact=.01d0;q%leaf%air_temperature=15d0
  if(present(radiation))q%leaf%radiation=radiation
  if(present(air_contact))q%leaf%air_contact=air_contact
  if(present(air_temperature))q%leaf%air_temperature=air_temperature
  out%observation%leaf_trial_attempted=.true.
  call trial_cold_root_leaf89(q,leaf)
  out%observation%leaf_status=leaf%status;out%observation%status=J90_LEAF
  if(leaf%status/=CL89_OK.or..not.leaf%produced)return
  inc=0
  do j=1,2
   inc(1)=inc(1)+real(o%water%root_sink_kg_m2(j),real128)*4180*real(t(j),real128)
  enddo
  inc(2)=10000*(real(q%leaf%radiation,real128)+real(leaf%leaf%air_energy,real128)-real(leaf%leaf%vapor_energy,real128))
  inc(3)=sum(real(o%water%root_sink_kg_m2,real128));inc(4)=10*real(q%leaf%transpiration,real128)
  out%candidate=s
  call commit_frozen_surface87(c%soil,out%candidate%soil,soil_trial,k)
  out%observation%status=J90_SOIL;if(k/=FS87_OK)return
  out%candidate%book=s%book+inc;out%candidate%last_leaf_temperature=leaf%leaf%leaf_temperature;out%candidate%has_leaf=.true.
  out%observation%status=J90_ENERGY;if(.not.valid90(c,out%candidate))return
  call stocks90(c,out%candidate,stock,origin,old,k);if(k/=J90_OK)return
  out%observation%soil=o;out%observation%leaf_request=q;out%observation%leaf=leaf;out%observation%increment=inc
  out%observation%combined_exterior=old+[out%candidate%book(1)+out%candidate%book(2),out%candidate%book(3)-out%candidate%book(4),0._real128]
  out%observation%combined_residual=stock-origin-out%observation%combined_exterior
  out%before=s;out%observation%available=.true.;out%observation%status=J90_OK
 end subroutine

 integer(int64) function check_words90(words)result(value)
  integer(int64),intent(in)::words(:)
  integer::j
  value=MAGIC
  do j=1,size(words)
   value=ieor(ishftc(value,7),words(j))
  enddo
 end function

 subroutine export_joint90(c,s,words,status)
  type(joint90_context_t),target,intent(in)::c
  type(joint90_state_t),intent(in)::s
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  integer(int64),allocatable::soil(:)
  integer::k,n
  allocate(words(0));status=J90_STATE;if(.not.valid90(c,s))return
  call export_frozen_surface87(c%soil,s%soil,soil,k);if(k/=FS87_OK)return
  n=size(soil);deallocate(words);allocate(words(n+22))
  words(1:5)=[MAGIC,1_int64,int(n,int64),int(merge(1,0,s%has_leaf),int64),transfer(s%last_leaf_temperature,0_int64)]
  words(6:13)=transfer(s%book,[0_int64],8);words(14:21)=transfer(c%identity,[0_int64],8)
  words(22:21+n)=soil;words(22+n)=check_words90(words(:21+n));status=J90_OK
 end subroutine

 subroutine import_joint90(c,words,s,status)
  type(joint90_context_t),target,intent(in)::c
  integer(int64),intent(in)::words(:)
  type(joint90_state_t),intent(inout)::s
  integer,intent(out)::status
  type(joint90_state_t)::v
  integer(int64),allocatable::seed(:)
  integer::k,n
  status=J90_NATIVE;if(.not.c%ready.or.size(words)<23)return
  call seed_joint90(c,v,k);if(k/=J90_OK)return
  call export_frozen_surface87(c%soil,v%soil,seed,k);if(k/=FS87_OK)return
  n=size(seed);if(size(words)/=n+22)return
  if(any(words(1:3)/=[MAGIC,1_int64,int(n,int64)]))return
  if(words(4)/=0.and.words(4)/=1)return
  if(any(words(14:21)/=transfer(c%identity,[0_int64],8)))return
  if(words(22+n)/=check_words90(words(:21+n)))return
  v%has_leaf=words(4)==1;v%last_leaf_temperature=transfer(words(5),0d0);v%book=transfer(words(6:13),v%book)
  call import_frozen_surface87(c%soil,words(22:21+n),v%soil,k);if(k/=FS87_OK)return
  if(.not.valid90(c,v))return
  s=v;status=J90_OK
 end subroutine

 subroutine commit_joint90(c,s,trial,status)
  type(joint90_context_t),target,intent(in)::c
  type(joint90_state_t),intent(inout)::s
  type(joint90_trial_t),intent(in)::trial
  integer,intent(out)::status
  integer(int64),allocatable::a(:),b(:)
  integer::k
  status=J90_STATE;if(.not.trial%observation%available.or.trial%observation%status/=J90_OK)return
  call export_joint90(c,s,a,k);if(k/=J90_OK)return
  call export_joint90(c,trial%before,b,k);if(k/=J90_OK)return
  if(size(a)/=size(b))return
  if(any(a/=b).or..not.valid90(c,trial%candidate))return
  s=trial%candidate;status=J90_OK
 end subroutine

 subroutine inspect_trial_joint90(trial,o,candidate)
  type(joint90_trial_t),intent(in)::trial
  type(joint90_observation_t),intent(out)::o
  type(joint90_state_t),intent(out)::candidate
  o=trial%observation;candidate=joint90_state_t()
  if(o%available.and.o%status==J90_OK)candidate=trial%candidate
 end subroutine

 subroutine export_joint90_soil(c,s,words,status)
  type(joint90_context_t),target,intent(in)::c
  type(joint90_state_t),intent(in)::s
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  integer::k
  allocate(words(0));status=J90_STATE;if(.not.valid90(c,s))return
  deallocate(words);call export_frozen_surface87(c%soil,s%soil,words,k)
  if(k==FS87_OK)status=J90_OK
 end subroutine

 subroutine inspect_joint90(c,s,ready,generation,time,head,reference_head,ice,t,theta,surface,origins,exterior,book,combined,stocks)
  type(joint90_context_t),target,intent(in)::c
  type(joint90_state_t),intent(in)::s
  logical,intent(out)::ready
  integer(int64),intent(out)::generation
  real(real64),intent(out)::time
  real(real64),allocatable,intent(out)::head(:),reference_head(:),ice(:),t(:),theta(:)
  type(open_water33_state_t),intent(out)::surface
  real(real128),intent(out)::origins(3),exterior(3)
  real(real128),optional,intent(out)::book(4),combined(3),stocks(3)
  real(real128)::stock(3),origin(3),old(3)
  integer::k
  call inspect_frozen_surface87(c%soil,s%soil,ready,generation,time,head,reference_head,ice,t,theta,surface,origins,exterior)
  ready=ready.and.valid90(c,s)
  if(present(book))book=s%book
  if(present(combined))combined=exterior+[s%book(1)+s%book(2),s%book(3)-s%book(4),0._real128]
  if(present(stocks))then
   call stocks90(c,s,stock,origin,old,k);stocks=stock;if(k/=J90_OK)ready=.false.
  endif
 end subroutine
end module
