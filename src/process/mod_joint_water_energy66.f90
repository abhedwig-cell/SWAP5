! Opt-in warm generic-column transaction. Actual Reference water; literal63 heat.
module mod_joint_water_energy66
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_water_solver_contract
 use mod_reference_richards_legacy_binding,only:reference_richards_legacy_solver_t,reference_richards_legacy_workspace_t
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_EXPLICIT_FLUX,FSI_TOP_MODE_DYNAMIC_PROVIDER
 use mod_b110_default_mvg_provider
 use mod_b110_source_sink_provider
 use mod_b110_root_sink_provider,only:b110_root_sink_provider_t,bind_b110_root_sink_provider
 use mod_fixed_flux_top_boundary_provider
 use mod_b110_dynamic_top_boundary_solver_adapter
 use mod_surface_water_observation71
 use mod_water_energy_observation66
 use mod_reference_water_energy_observer66,only:observe_reference_water_energy66,observe_reference_water_energy70,observe_reference_water_energy71
 use mod_surface_gas_energy63
 use mod_bottom_thermal_contact72,only:bottom_thermal_contact72_t,valid_bottom_thermal_contact72
 use mod_material_transport73
 use mod_open_water_phase33,only:open_water33_state_t
 implicit none
 private
 integer,parameter,public::J66_OK=0,J66_INPUT=6611,J66_STATE=6612,J66_WATER=6613,J66_HEAT=6614,J66_BINDING=6615,J66_BALANCE=6616,J66_NATIVE=6617
 integer(int64),parameter::MAGIC=int(z'53354A5745303636',int64),MAGIC71=int(z'53354A5745303731',int64)
 real(real128),parameter::EL=1e-5_real128,ML=1e-12_real128
 type,public::joint71_surface_parameters_t
  logical::known=.false.
  character(128)::owner=''
  real(real64)::ponding_max_cm=0,runoff_resistance_day=0,runoff_exponent=1
 end type
 type,public::joint71_surface_forcing_t
  logical::known=.false.
  character(128)::owner=''
  real(real64)::potential_bare_evaporation_cm_day=0,potential_pond_evaporation_cm_day=0
 end type
 type,public::joint66_context_t
  private
  logical::ready=.false.,surface71=.false.
  type(joint71_surface_parameters_t)::surface
  integer::n=0
  character(64)::identity='',thermal_id=''
  type(soil_water_parameter_set_t)::geometry
  type(b110_default_mvg_parameters_t)::hydraulic
  type(surface_gas63_parameters_t)::material
  type(surface_gas63_context_t)::thermal
  real(real64),allocatable::head0(:),theta0(:)
  real(real64)::pond0=0,gwl0=0,time0=0
  real(real128)::canonical_origin(3)=0
 end type
 type,public::joint66_state_t
  private
  logical::ready=.false.
  character(64)::context=''
  integer(int64)::generation=0
  real(real64),allocatable::head(:),theta(:)
  real(real64)::time=0,pond=0,gwl=0
  real(real128)::origin(3)=0,exterior(3)=0
  type(surface_gas63_state_t)::thermal
 end type
 type,public::joint66_numerics_t
  type(soil_water_numerical_config_t)::water
  type(surface_gas63_numerics_t)::heat
  logical::surface_guess_available=.false.
  real(real64)::surface_guess_C=0
 end type
 type,public::joint70_water_ports_t
  logical::known=.false.
  character(128)::owner=''
  real(real64),allocatable::irrigation_cm_day(:),drainage_cm_day(:,:),root_cm_day(:)
 end type
 type,public::joint66_observation_t
  logical::available=.false.
  integer::status=J66_INPUT,water_status=SW_SOLVE_NOT_RUN,water_calls=0,packet_status=WE66_ROUTE
  real(real128)::stocks0(3)=0,stocks1(3)=0,exterior_increment(3)=0,interval_residual(3)=0,origin_residual(3)=0
  real(real128),allocatable::water_inventory_difference(:)
  real(real128)::caloric_inventory_difference=0
  type(water_energy_packet66_t)::water
  type(surface_gas63_observation_t)::heat
  type(surface_water71_t)::surface
  real(real128)::requested_native_rain_difference_kg_m2=0
 end type
 type,public::joint66_trial_t
  private
  type(joint66_observation_t)::observation
  type(joint66_state_t)::before,candidate
  type(surface_gas63_trial_t)::heat_trial
 end type
 type,public::joint73_context_t
  private
  logical::ready=.false.
  type(joint66_context_t)::child
  type(material_transport73_t)::material
  integer(int64),allocatable::material_image(:)
 end type
 type,public::joint73_state_t
  private
  type(joint66_state_t)::child
  integer(int64),allocatable::material_image(:)
 end type
 type,public::joint73_trial_t
  private
  type(joint66_trial_t)::child
  type(material_transport73_observation_t)::material
  integer(int64),allocatable::material_image(:)
 end type
 public::create_joint73,seed_joint73,trial_joint73,commit_joint73,inspect_joint73,inspect_trial_joint73
 public::export_joint73,import_joint73,joint73_words,inspect_joint73_surface,observe_joint73_heat_trial
 public::create_joint66,seed_joint66,trial_joint66,commit_joint66,inspect_joint66,inspect_trial_joint66
 public::trial_joint69_with_bottom,trial_joint70_with_ports,create_joint71,trial_joint71,inspect_joint71_surface
 public::trial_joint72_with_bottom_contact
 public::export_joint66,import_joint66,joint66_words,observe_joint66_heat_trial
contains
 logical function same_material73(c,s)result(ok)
  type(joint73_context_t),intent(in)::c
  type(joint73_state_t),intent(in)::s
  ok=.false.
  if(.not.c%ready.or..not.allocated(s%material_image))return
  if(size(s%material_image)/=size(c%material_image))return
  ok=all(s%material_image==c%material_image)
 end function
 subroutine create_joint73(geometry,hydraulic,head,pond,gwl,material,initial,identity,thermal_id,soil_id,surface,transport,c,status)
  type(soil_water_parameter_set_t),intent(in)::geometry
  type(b110_default_mvg_parameters_t),intent(in)::hydraulic
  real(real64),intent(in)::head(:),pond,gwl
  type(surface_gas63_parameters_t),intent(in)::material
  type(surface_gas63_initial_t),intent(in)::initial
  character(*),intent(in)::identity,thermal_id,soil_id
  type(joint71_surface_parameters_t),intent(in)::surface
  type(material_transport73_t),intent(in)::transport
  type(joint73_context_t),intent(out)::c
  integer,intent(out)::status
  type(joint73_context_t)::v
  character(64)::material_id
  real(real64),allocatable::dz(:),distance(:),phi(:),solid(:)
  real(real128)::expected,bound
  integer::k,j
  status=J66_INPUT
  call inspect_material_transport73(transport,material_id,dz,distance,phi,solid,k)
  if(k/=MT73_OK)return
  if(.not.allocated(geometry%dz).or..not.allocated(geometry%node_distance))return
  if(size(dz)/=geometry%active_nodes.or.size(geometry%dz)/=size(dz))return
  if(size(geometry%node_distance)/=size(distance))return
  if(any(dz/=geometry%dz).or.any(distance/=geometry%node_distance))return
  if(.not.allocated(material%soil%material))return
  if(size(material%soil%material)/=size(dz))return
  bound=0
  do j=1,size(dz)
   associate(m=>material%soil%material(j))
    if(m%soil%theta_s/=phi(j))return
    if(m%soil%water_cp/=4180d0.or.m%gas_density/=1.2d0.or.m%gas_cp/=1010d0)return
    if(.not.ieee_is_finite(m%soil%background_capacity))return
    if(.not.ieee_is_finite(m%soil%tmin).or..not.ieee_is_finite(m%soil%tmax))return
    expected=real(solid(j),real128)*real(dz(j),real128)*10000
    bound=bound+abs(expected-real(m%soil%background_capacity,real128))* &
     max(abs(real(m%soil%tmin,real128)),abs(real(m%soil%tmax,real128)))
   end associate
  enddo
  if(bound>EL/64)return
  call create_joint71(geometry,hydraulic,head,pond,gwl,material,initial,identity,thermal_id,soil_id,surface,v%child,k)
  if(k/=J66_OK)return
  v%material=transport
  call material_transport73_image(transport,v%material_image,k);if(k/=MT73_OK)return
  v%ready=.true.;c=v;status=J66_OK
 end subroutine
 subroutine seed_joint73(c,s,status)
  type(joint73_context_t),intent(in)::c
  type(joint73_state_t),intent(out)::s
  integer,intent(out)::status
  status=J66_STATE;if(.not.c%ready)return
  call seed_joint66(c%child,s%child,status)
  if(status==J66_OK)s%material_image=c%material_image
 end subroutine
 subroutine trial_joint73(c,s,dt,f,n,bottom_flux_cm_day,ports,surface,reservoir_temperature_C,out)
  type(joint73_context_t),target,intent(in)::c
  type(joint73_state_t),intent(in)::s
  real(real64),intent(in)::dt,bottom_flux_cm_day,reservoir_temperature_C
  type(surface_gas63_forcing_t),intent(in)::f
  type(joint66_numerics_t),intent(in)::n
  type(joint70_water_ports_t),intent(in)::ports
  type(joint71_surface_forcing_t),intent(in)::surface
  type(joint73_trial_t),intent(out)::out
  type(bottom_thermal_contact72_t)::bottom
  out=joint73_trial_t();out%child%observation%status=J66_INPUT
  if(.not.same_material73(c,s).or..not.ieee_is_finite(reservoir_temperature_C))return
  out%material_image=c%material_image
  bottom%known=.true.;bottom%owner='IMMUTABLE_MATERIAL73_ACTUAL_REFERENCE_MIDPOINT_ROBIN'
  bottom%reservoir_temperature_C=reservoir_temperature_C
  call trial_joint71_core(c%child,s%child,dt,f,n,bottom_flux_cm_day,ports,surface,out%child,bottom,c%material,out%material)
 end subroutine
 subroutine commit_joint73(c,s,trial,status)
  type(joint73_context_t),intent(in)::c
  type(joint73_state_t),intent(inout)::s
  type(joint73_trial_t),intent(in)::trial
  integer,intent(out)::status
  character(64)::identity
  real(real64),allocatable::dz(:),distance(:),phi(:),solid(:)
  integer::k
  status=J66_STATE;if(.not.same_material73(c,s))return
  if(.not.allocated(trial%material_image))return
  if(size(trial%material_image)/=size(c%material_image))return
  if(any(trial%material_image/=c%material_image))return
  if(.not.trial%material%available.or.trial%material%status/=MT73_OK)return
  call inspect_material_transport73(c%material,identity,dz,distance,phi,solid,k)
  if(k/=MT73_OK.or.trial%material%material_identity/=identity)return
  call commit_joint66(c%child,s%child,trial%child,status)
 end subroutine
 integer function joint73_words(c)result(n)
  type(joint73_context_t),intent(in)::c
  n=0;if(c%ready)n=4+size(c%material_image)+joint66_words(c%child)
 end function
 subroutine export_joint73(c,s,words,status)
  type(joint73_context_t),intent(in)::c
  type(joint73_state_t),intent(in)::s
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  integer(int64),allocatable::child(:)
  integer::k,m
  status=J66_NATIVE;if(.not.same_material73(c,s))return
  call export_joint66(c%child,s%child,child,k);if(k/=J66_OK)return
  m=size(c%material_image);allocate(words(4+m+size(child)))
  words(1:4)=[int(z'53354A5745303733',int64),1_int64,int(m,int64),int(size(child),int64)]
  words(5:4+m)=c%material_image;words(5+m:)=child;status=J66_OK
 end subroutine
 subroutine import_joint73(c,words,s,status)
  type(joint73_context_t),intent(in)::c
  integer(int64),intent(in)::words(:)
  type(joint73_state_t),intent(inout)::s
  integer,intent(out)::status
  integer::m,k
  type(joint73_state_t)::v
  status=J66_NATIVE;if(.not.c%ready)return
  if(size(words)/=joint73_words(c))return
  m=size(c%material_image)
  if(any(words(1:4)/=[int(z'53354A5745303733',int64),1_int64,int(m,int64),int(joint66_words(c%child),int64)]))return
  if(any(words(5:4+m)/=c%material_image))return
  v=s;call import_joint66(c%child,words(5+m:),v%child,k);if(k/=J66_OK)return
  v%material_image=c%material_image;s=v;status=J66_OK
 end subroutine
 subroutine inspect_joint73(c,s,ready,generation,time,head,theta,temperature,origin,exterior)
  type(joint73_context_t),intent(in)::c
  type(joint73_state_t),intent(in)::s
  logical,intent(out)::ready
  integer(int64),intent(out)::generation
  real(real64),intent(out)::time
  real(real64),allocatable,intent(out)::head(:),theta(:),temperature(:)
  real(real128),intent(out)::origin(3),exterior(3)
  ready=.false.;generation=0;time=0;origin=0;exterior=0
  if(.not.same_material73(c,s))return
  call inspect_joint66(c%child,s%child,ready,generation,time,head,theta,temperature,origin,exterior)
 end subroutine
 subroutine inspect_trial_joint73(trial,observation,candidate,material)
  type(joint73_trial_t),intent(in)::trial
  type(joint66_observation_t),intent(out)::observation
  type(joint73_state_t),intent(out)::candidate
  type(material_transport73_observation_t),optional,intent(out)::material
  call inspect_trial_joint66(trial%child,observation,candidate%child)
  if(allocated(trial%material_image))candidate%material_image=trial%material_image
  if(present(material))material=trial%material
 end subroutine
 subroutine inspect_joint73_surface(c,s,surface,status)
  type(joint73_context_t),intent(in)::c
  type(joint73_state_t),intent(in)::s
  type(open_water33_state_t),intent(out)::surface
  integer,intent(out)::status
  status=J66_STATE;surface=open_water33_state_t()
  if(.not.same_material73(c,s))return
  call inspect_joint71_surface(c%child,s%child,surface,status)
 end subroutine
 subroutine observe_joint73_heat_trial(trial,child,status)
  type(joint73_trial_t),intent(in)::trial
  type(surface_gas63_trial_t),intent(out)::child
  integer,intent(out)::status
  call observe_joint66_heat_trial(trial%child,child,status)
 end subroutine
 logical function hex(s)result(ok)
  character(*),intent(in)::s
  integer::i
  ok=.false.;if(len_trim(s)/=64)return
  do i=1,64
   if(index('0123456789abcdef',s(i:i))==0)return
  enddo
  ok=.true.
 end function
 subroutine canonical_parts(c,theta,t,cell)
  type(joint66_context_t),intent(in)::c
  real(real64),intent(in)::theta(c%n),t(c%n)
  real(real128),intent(out)::cell(3,c%n)
  real(real128)::dz,phi,water,gas,background,cw,cg
  integer::j
  do j=1,c%n
   dz=real(c%geometry%dz(j),real128)/100
   phi=real(c%material%soil%material(j)%soil%theta_s,real128)
   water=1000*dz*real(theta(j),real128)
   gas=real(c%material%soil%material(j)%gas_density,real128)*dz*(phi-real(theta(j),real128))
   background=real(c%material%soil%material(j)%soil%background_capacity,real128)
   cw=real(c%material%soil%material(j)%soil%water_cp,real128)
   cg=real(c%material%soil%material(j)%gas_cp,real128)
   cell(:,j)=[(background+water*cw+gas*cg)*real(t(j),real128),water,gas]
  enddo
 end subroutine
 subroutine create_joint66(geometry,hydraulic,head,pond,gwl,material,initial,identity,thermal_id,soil_id,c,status)
  type(soil_water_parameter_set_t),intent(in)::geometry
  type(b110_default_mvg_parameters_t),intent(in)::hydraulic
  real(real64),intent(in)::head(:),pond,gwl
  type(surface_gas63_parameters_t),intent(in)::material
  type(surface_gas63_initial_t),intent(in)::initial
  character(*),intent(in)::identity,thermal_id,soil_id
  type(joint66_context_t),intent(out)::c
  integer,intent(out)::status
  call create_joint71_core(geometry,hydraulic,head,pond,gwl,material,initial,identity,thermal_id,soil_id,c,status)
 end subroutine
 subroutine create_joint71(geometry,hydraulic,head,pond,gwl,material,initial,identity,thermal_id,soil_id,surface,c,status)
  type(soil_water_parameter_set_t),intent(in)::geometry
  type(b110_default_mvg_parameters_t),intent(in)::hydraulic
  real(real64),intent(in)::head(:),pond,gwl
  type(surface_gas63_parameters_t),intent(in)::material
  type(surface_gas63_initial_t),intent(in)::initial
  character(*),intent(in)::identity,thermal_id,soil_id
  type(joint71_surface_parameters_t),intent(in)::surface
  type(joint66_context_t),intent(out)::c
  integer,intent(out)::status
  call create_joint71_core(geometry,hydraulic,head,pond,gwl,material,initial,identity,thermal_id,soil_id,c,status,surface)
 end subroutine
 subroutine create_joint71_core(geometry,hydraulic,head,pond,gwl,material,initial,identity,thermal_id,soil_id,c,status,surface71)
  type(soil_water_parameter_set_t),intent(in)::geometry
  type(b110_default_mvg_parameters_t),intent(in)::hydraulic
  real(real64),intent(in)::head(:),pond,gwl
  type(surface_gas63_parameters_t),intent(in)::material
  type(surface_gas63_initial_t),intent(in)::initial
  character(*),intent(in)::identity,thermal_id,soil_id
  type(joint66_context_t),intent(out)::c
  integer,intent(out)::status
  type(joint71_surface_parameters_t),optional,intent(in)::surface71
  type(joint66_context_t),target::v
  type(b110_default_mvg_provider_t)::provider
  real(real64),allocatable::theta(:),k(:),cap(:),dk(:)
  real(real128),allocatable::initial_parts(:,:)
  integer::j,code,n
  c=joint66_context_t();status=J66_INPUT
  if(.not.hex(identity).or..not.hex(thermal_id).or..not.hex(soil_id))return
  if(identity==thermal_id.or.identity==soil_id.or.thermal_id==soil_id)return
  n=geometry%active_nodes
  if(n<1.or.n>256.or.hydraulic%active_nodes/=n.or.size(head)/=n)return
  allocate(theta(n),k(n),cap(n),dk(n),initial_parts(3,n))
  v%n=n
  if(.not.allocated(geometry%z).or..not.allocated(geometry%dz).or..not.allocated(geometry%node_distance))return
  if(size(geometry%z)/=n.or.size(geometry%dz)/=n.or.size(geometry%node_distance)/=n)return
  if(any(.not.ieee_is_finite([geometry%z,geometry%dz,geometry%node_distance,head,pond,gwl])))return
  if(any(geometry%dz<=0).or.any(geometry%node_distance<=0))return
  if(present(surface71))then
   if(n<2.or.pond<0.or..not.surface71%known.or.len_trim(surface71%owner)==0)return
   if(any(.not.ieee_is_finite([surface71%ponding_max_cm,surface71%runoff_resistance_day,surface71%runoff_exponent])))return
   if(surface71%ponding_max_cm<0.or.surface71%runoff_resistance_day<=0.or.surface71%runoff_exponent<1)return
   v%surface71=.true.;v%surface=surface71
  else
   if(pond/=0)return
  endif
  if(.not.allocated(hydraulic%cofgen))return
  if(size(hydraulic%cofgen,1)<42.or.size(hydraulic%cofgen,2)/=n)return
  if(any(.not.ieee_is_finite(hydraulic%cofgen)))return
  if(any(hydraulic%cofgen(1,:)<0).or.any(hydraulic%cofgen(2,:)<=hydraulic%cofgen(1,:)).or. &
     any(hydraulic%cofgen(2,:)>1).or.any(hydraulic%cofgen(3,:)<=0).or.any(hydraulic%cofgen(4,:)<=0).or. &
     any(hydraulic%cofgen(6,:)<=1).or.any(hydraulic%cofgen(7,:)<=0).or.any(hydraulic%cofgen(7,:)>=1))return
  if(any(abs(head)>1e6_real64))return
  if(hydraulic%elastic_storage_active.or.hydraulic%ksatexm_extension_enabled.or.hydraulic%conductivity_power_tail_enabled)return
  if(hydraulic%continuous_saturation_conductivity)return
  if(.not.allocated(material%soil%material))return
  if(size(material%soil%material)/=n.or.material%retention/=0.or.material%seconds_per_time_unit/=86400d0)return
  if(present(surface71))then
   if(any(.not.ieee_is_finite([initial%surface%water%liquid,initial%surface%water%ice,initial%surface%water%temperature])))return
   if(initial%surface%water%ice/=0)return
   if(abs(real(initial%surface%water%liquid,real128)-10*real(pond,real128))>ML)return
   if(pond>0.and.initial%surface%water%temperature<=0)return
  else
   if(initial%surface%water%liquid/=0.or.initial%surface%water%ice/=0)return
  endif
  if(.not.allocated(initial%soil%temperature).or..not.allocated(initial%soil%theta).or..not.allocated(initial%soil%water))return
  if(size(initial%soil%temperature)/=n.or.size(initial%soil%theta)/=n.or.size(initial%soil%water)/=n)return
  if(present(surface71))then
   if(any(.not.ieee_is_finite([initial%soil%temperature,initial%soil%theta,initial%soil%water])))return
  endif
  if(any(initial%soil%temperature<=0))return
  v%geometry=geometry;v%hydraulic=hydraulic;v%material=material;v%identity=identity;v%thermal_id=thermal_id
  call bind_b110_default_mvg_provider(provider,v%hydraulic,1d0)
  call provider%evaluate(head,theta,k,cap,dk)
  if(any(.not.ieee_is_finite([theta,k,cap,dk])))return
  if(any(abs(10*real(geometry%dz,real128)*(real(initial%soil%theta,real128)-real(theta,real128)))>ML))return
  do j=1,n
   ! Require one explicitly consistent warm material; no pressure projection.
   if(abs(real(material%soil%material(j)%soil%dz,real128)*100-real(geometry%dz(j),real128))>1e-12_real128)return
   if(material%soil%material(j)%soil%rho/=1000d0)return
   if(material%soil%material(j)%soil%theta_r/=hydraulic%cofgen(1,j).or. &
      material%soil%material(j)%soil%theta_s/=hydraulic%cofgen(2,j))return
   if(material%soil%material(j)%soil%alpha/=100d0*hydraulic%cofgen(4,j))return
   if(material%soil%material(j)%soil%n/=hydraulic%cofgen(6,j).or. &
      material%soil%material(j)%soil%m/=hydraulic%cofgen(7,j))return
  enddo
  call create_surface_gas63(material,initial,thermal_id,soil_id,v%thermal,code);if(code/=SG63_OK)return
  v%head0=head;v%theta0=initial%soil%theta;v%pond0=pond;v%gwl0=gwl;v%time0=initial%soil%time
  call canonical_parts(v,v%theta0,initial%soil%temperature,initial_parts)
  v%canonical_origin=0
  do j=1,n
   v%canonical_origin=v%canonical_origin+initial_parts(:,j)
  enddo
  if(v%surface71)then
   v%canonical_origin(1)=v%canonical_origin(1)+10*real(pond,real128)*4180*real(initial%surface%water%temperature,real128)
   v%canonical_origin(2)=v%canonical_origin(2)+10*real(pond,real128)
  endif
  v%ready=.true.;c=v;status=J66_OK
 end subroutine
 subroutine stocks(c,s,total,difference,caloric_difference,status,thermal_exterior)
  type(joint66_context_t),target,intent(in)::c
  type(joint66_state_t),intent(in)::s
  real(real128),intent(out)::total(3),difference(c%n),caloric_difference
  integer,intent(out)::status
  real(real128),intent(out),optional::thermal_exterior(3)
  type(open_water33_state_t)::surface
  real(real64),allocatable::t(:),mass(:),theta(:)
  real(real128)::origins(3),exterior(3),u,m,thermal_u,thermal_g,cw,cg,phi,background,physical(3,c%n)
  integer(int64)::gen
  real(real64)::clock
  integer::j
  logical::ready
  type(b110_default_mvg_provider_t)::provider
  real(real64)::hyd_theta(c%n),hyd_k(c%n),hyd_cap(c%n),hyd_dk(c%n)
  total=0;difference=0;caloric_difference=0;status=J66_STATE
  if(present(thermal_exterior))thermal_exterior=0
  if(.not.c%ready.or..not.s%ready.or.s%context/=c%identity)return
  if(s%generation<0.or.s%generation==huge(0_int64).or.any(.not.ieee_is_finite([s%head,s%theta,s%pond,s%gwl,s%time])))return
  if(any(abs(s%head)>1e6_real64))return
  if(c%surface71)then
   if(s%pond<0)return
  else
   if(s%pond/=0)return
  endif
  call bind_b110_default_mvg_provider(provider,c%hydraulic,1d0)
  call provider%evaluate(s%head,hyd_theta,hyd_k,hyd_cap,hyd_dk)
  if(any(.not.ieee_is_finite(hyd_theta)))return
  if(any(abs(10*real(c%geometry%dz,real128)*(real(s%theta,real128)-real(hyd_theta,real128)))>ML))return
  call inspect_surface_gas63(c%thermal,s%thermal,ready,gen,clock,surface,t,mass,theta,origins,exterior)
  if(.not.ready.or.gen/=s%generation.or.clock/=s%time)return
  if(present(thermal_exterior))thermal_exterior=exterior
  if(any(t<=0).or.surface%water%ice/=0)return
  if(c%surface71)then
   if(abs(real(surface%water%liquid,real128)-10*real(s%pond,real128))>ML)return
   if(s%pond>0.and.surface%water%temperature<=0)return
  else
   if(surface%water%liquid/=0)return
  endif
  call canonical_parts(c,s%theta,t,physical)
  do j=1,c%n
   phi=real(c%material%soil%material(j)%soil%theta_s,real128)
   if(s%theta(j)<=c%material%soil%material(j)%soil%theta_r.or.real(s%theta(j),real128)>phi)return
   cw=real(c%material%soil%material(j)%soil%water_cp,real128)
   cg=real(c%material%soil%material(j)%gas_cp,real128)
   m=physical(2,j)
   background=real(c%material%soil%material(j)%soil%background_capacity,real128)
   u=physical(1,j)
   total=total+physical(:,j)
   difference(j)=m-real(mass(j),real128)
   thermal_g=real(c%material%soil%material(j)%gas_density,real128)* &
    real(c%material%soil%material(j)%soil%dz,real128)*(phi-real(theta(j),real128))
   thermal_u=(background+real(mass(j),real128)*cw+thermal_g*cg)*real(t(j),real128)
   caloric_difference=caloric_difference+u-thermal_u
  enddo
  if(c%surface71)then
   total(1)=total(1)+10*real(s%pond,real128)*4180*real(surface%water%temperature,real128)
   total(2)=total(2)+10*real(s%pond,real128)
   caloric_difference=caloric_difference+(10*real(s%pond,real128)-real(surface%water%liquid,real128)) &
    *4180*real(surface%water%temperature,real128)
  endif
  status=J66_BINDING
  if(any(abs(difference)>ML).or.abs(caloric_difference)>EL/64)return
  status=J66_OK
 end subroutine
 logical function valid(c,s)result(ok)
  type(joint66_context_t),intent(in)::c
  type(joint66_state_t),intent(in)::s
  real(real128)::total(3),difference(c%n),caloric_difference,r(3),thermal_exterior(3)
  integer::code
  ok=.false.;call stocks(c,s,total,difference,caloric_difference,code,thermal_exterior);if(code/=J66_OK)return
  if(any(.not.ieee_is_finite(s%origin)).or.any(.not.ieee_is_finite(s%exterior)))return
  if(any(s%origin/=c%canonical_origin).or.any(s%exterior/=thermal_exterior))return
  r=total-s%origin-s%exterior
  if(abs(r(1))>EL.or.any(abs(r(2:3))>ML))return
  ok=.true.
 end function
 subroutine seed_joint66(c,s,status)
  type(joint66_context_t),intent(in)::c
  type(joint66_state_t),intent(inout)::s
  integer,intent(out)::status
  type(joint66_state_t)::v
  real(real128)::difference(c%n),energy_difference,origin(3)
  integer::code
  status=J66_STATE;if(.not.c%ready.or.s%ready)return
  call seed_surface_gas63(c%thermal,v%thermal,code);if(code/=SG63_OK)return
  v%ready=.true.;v%context=c%identity;v%head=c%head0;v%theta=c%theta0
  v%pond=c%pond0;v%gwl=c%gwl0;v%time=c%time0
  call stocks(c,v,origin,difference,energy_difference,code);if(code/=J66_OK)return
  v%origin=origin
  if(.not.valid(c,v))return
  s=v;status=J66_OK
 end subroutine
 subroutine trial_joint66(c,s,dt,f,n,out)
  type(joint66_context_t),target,intent(in)::c
  type(joint66_state_t),intent(in)::s
  real(real64),intent(in)::dt
  type(surface_gas63_forcing_t),intent(in)::f
  type(joint66_numerics_t),intent(in)::n
  type(joint66_trial_t),intent(out)::out
  call trial_joint69_core(c,s,dt,f,n,0d0,out)
 end subroutine
 subroutine trial_joint69_with_bottom(c,s,dt,f,n,bottom_flux_cm_day,out)
  type(joint66_context_t),target,intent(in)::c
  type(joint66_state_t),intent(in)::s
  real(real64),intent(in)::dt,bottom_flux_cm_day
  type(surface_gas63_forcing_t),intent(in)::f
  type(joint66_numerics_t),intent(in)::n
  type(joint66_trial_t),intent(out)::out
  call trial_joint69_core(c,s,dt,f,n,bottom_flux_cm_day,out)
 end subroutine
 subroutine trial_joint70_with_ports(c,s,dt,f,n,bottom_flux_cm_day,ports,out)
  type(joint66_context_t),target,intent(in)::c
  type(joint66_state_t),intent(in)::s
  real(real64),intent(in)::dt,bottom_flux_cm_day
  type(surface_gas63_forcing_t),intent(in)::f
  type(joint66_numerics_t),intent(in)::n
  type(joint70_water_ports_t),intent(in)::ports
  type(joint66_trial_t),intent(out)::out
  call trial_joint69_core(c,s,dt,f,n,bottom_flux_cm_day,out,ports)
 end subroutine
 subroutine trial_joint71(c,s,dt,f,n,bottom_flux_cm_day,ports,surface,out)
  type(joint66_context_t),target,intent(in)::c
  type(joint66_state_t),intent(in)::s
  real(real64),intent(in)::dt,bottom_flux_cm_day
  type(surface_gas63_forcing_t),intent(in)::f
  type(joint66_numerics_t),intent(in)::n
  type(joint70_water_ports_t),intent(in)::ports
  type(joint71_surface_forcing_t),intent(in)::surface
  type(joint66_trial_t),intent(out)::out
  call trial_joint71_core(c,s,dt,f,n,bottom_flux_cm_day,ports,surface,out)
 end subroutine
 subroutine trial_joint72_with_bottom_contact(c,s,dt,f,n,bottom_flux_cm_day,ports,surface,bottom72,out)
  type(joint66_context_t),target,intent(in)::c
  type(joint66_state_t),intent(in)::s
  real(real64),intent(in)::dt,bottom_flux_cm_day
  type(surface_gas63_forcing_t),intent(in)::f
  type(joint66_numerics_t),intent(in)::n
  type(joint70_water_ports_t),intent(in)::ports
  type(joint71_surface_forcing_t),intent(in)::surface
  type(joint66_trial_t),intent(out)::out
  type(bottom_thermal_contact72_t),intent(in)::bottom72
  call trial_joint71_core(c,s,dt,f,n,bottom_flux_cm_day,ports,surface,out,bottom72)
 end subroutine
 subroutine trial_joint71_core(c,s,dt,f,n,bottom_flux_cm_day,ports,surface,out,bottom72,material73,observation73)
  type(joint66_context_t),target,intent(in)::c
  type(joint66_state_t),intent(in)::s
  real(real64),intent(in)::dt,bottom_flux_cm_day
  type(surface_gas63_forcing_t),intent(in)::f
  type(joint66_numerics_t),intent(in)::n
  type(joint70_water_ports_t),intent(in)::ports
  type(joint71_surface_forcing_t),intent(in)::surface
  type(joint66_trial_t),intent(out)::out
  type(bottom_thermal_contact72_t),optional,intent(in)::bottom72
  type(material_transport73_t),optional,intent(in)::material73
  type(material_transport73_observation_t),optional,intent(out)::observation73
  type(surface_gas63_forcing_t)::active
  out=joint66_trial_t();out%observation%status=J66_INPUT
  if(present(bottom72))then
   if(.not.valid_bottom_thermal_contact72(bottom72))return
  endif
  if(.not.c%ready.or..not.c%surface71)return
  if(.not.surface%known.or.len_trim(surface%owner)==0)return
  if(any(.not.ieee_is_finite([surface%potential_bare_evaporation_cm_day,surface%potential_pond_evaporation_cm_day])))return
  if(min(surface%potential_bare_evaporation_cm_day,surface%potential_pond_evaporation_cm_day)<0)return
  if(any(.not.ieee_is_finite([f%rain,f%evaporation,f%snow,f%sublimation])))return
  if(f%rain<0.or.f%evaporation/=0.or.f%snow/=0.or.f%sublimation/=0)return
  if(n%surface_guess_available)return
  active=f
  if(active%rain==0)active%rain_temperature=0
  active%snow_temperature=0
  call trial_joint69_core(c,s,dt,active,n,bottom_flux_cm_day,out,ports,surface,bottom72,material73,observation73)
 end subroutine
 subroutine inspect_joint71_surface(c,s,surface,status)
  type(joint66_context_t),intent(in)::c
  type(joint66_state_t),intent(in)::s
  type(open_water33_state_t),intent(out)::surface
  integer,intent(out)::status
  real(real64),allocatable::t(:),mass(:),theta(:)
  real(real128)::origin(3),exterior(3)
  real(real64)::clock
  integer(int64)::gen
  logical::ready
  surface=open_water33_state_t();status=J66_STATE
  if(.not.c%surface71.or..not.valid(c,s))return
  call inspect_surface_gas63(c%thermal,s%thermal,ready,gen,clock,surface,t,mass,theta,origin,exterior)
  if(ready)status=J66_OK
 end subroutine
 subroutine trial_joint69_core(c,s,dt,f,n,bottom_flux_cm_day,out,ports,surface71,bottom72,material73,observation73)
  type(joint66_context_t),target,intent(in)::c
  type(joint66_state_t),intent(in)::s
  real(real64),intent(in)::dt,bottom_flux_cm_day
  type(surface_gas63_forcing_t),intent(in)::f
  type(joint66_numerics_t),intent(in)::n
  type(joint66_trial_t),intent(out)::out
  type(joint70_water_ports_t),optional,intent(in)::ports
  type(joint71_surface_forcing_t),optional,intent(in)::surface71
  type(bottom_thermal_contact72_t),optional,intent(in)::bottom72
  type(material_transport73_t),optional,intent(in)::material73
  type(material_transport73_observation_t),optional,intent(out)::observation73
  type(material_transport73_observation_t)::transport73
  type(bottom_thermal_contact72_t)::active_bottom73
  type(surface_water71_t)::surface_water
  type(surface_gas63_forcing_t)::actual_forcing
  type(b110_dynamic_top_boundary_solver_provider_t),target::dynamic_top
  real(real64)::top_theta(c%n),top_k(c%n),top_cap(c%n),top_dk(c%n)
  type(joint66_state_t)::v
  type(soil_water_solve_request_t)::q
  type(soil_water_solve_result_t)::r
  type(reference_richards_legacy_solver_t)::solver
  type(reference_richards_legacy_workspace_t)::workspace
  type(b110_default_mvg_provider_t),target::hyd
  type(b110_source_sink_provider_t),target::sources
  type(b110_root_sink_provider_t),target::roots70
  real(real64),allocatable,target::drain70(:,:),root70(:)
  type(fixed_flux_top_boundary_provider_t),target::top
  real(real64),target::drain(1,c%n),irrigation(c%n),root(c%n)
  type(surface_gas63_interval_t)::interval
  type(surface_gas63_water_t)::water
  type(surface_gas63_state_t)::candidate
  type(water_energy_packet66_t)::packet
  real(real128)::difference(c%n),coherence
  real(real64)::actual_dt
  integer::code
  out=joint66_trial_t();out%observation%status=J66_STATE
  if(.not.valid(c,s))return
  if(c%surface71.neqv.present(surface71))return
  if(present(bottom72))then
   if(.not.present(surface71))return
   if(.not.valid_bottom_thermal_contact72(bottom72))return
  endif
  allocate(out%observation%water_inventory_difference(c%n));out%observation%water_inventory_difference=0
  out%observation%status=J66_INPUT
  if(.not.ieee_is_finite(bottom_flux_cm_day))return
  if(.not.ieee_is_finite(dt).or.dt<=0.or.dt>1.or.s%time+dt<=s%time)return
  actual_dt=(s%time+dt)-s%time
  if(any(.not.ieee_is_finite([f%rain,f%rain_temperature])).or.f%rain>10)return
  if(present(ports))then
   if(.not.ports%known.or.len_trim(ports%owner)==0)return
   if(.not.allocated(ports%irrigation_cm_day).or..not.allocated(ports%drainage_cm_day).or..not.allocated(ports%root_cm_day))return
   if(size(ports%irrigation_cm_day)/=c%n.or.size(ports%root_cm_day)/=c%n)return
   if(size(ports%drainage_cm_day,1)<1.or.size(ports%drainage_cm_day,2)/=c%n)return
   if(any(.not.ieee_is_finite(ports%irrigation_cm_day)).or.any(.not.ieee_is_finite(ports%drainage_cm_day)).or.any(.not.ieee_is_finite(ports%root_cm_day)))return
   if(any(ports%irrigation_cm_day<0).or.any(ports%drainage_cm_day<0).or.any(ports%root_cm_day<0))return
   if(.not.ieee_is_finite(f%evaporation))return
   if(f%rain<0.or.f%evaporation<0.or.f%snow/=0.or.f%sublimation/=0)return
   if(f%rain>0.and.f%evaporation>0)return
   if(f%rain>0.and.(.not.f%rain_temperature_known.or.f%rain_temperature<=0))return
  else
   if(f%rain<=0.or.f%snow/=0.or.f%sublimation/=0.or.f%evaporation/=0)return
   if(.not.f%rain_temperature_known.or.f%rain_temperature<=0)return
  endif
  q%parameters=>c%geometry;q%base_state%active_nodes=c%n;q%base_state%pressure_head=s%head;q%base_state%water_content=s%theta
  q%base_state%ponding_depth=s%pond;q%base_state%groundwater_level=s%gwl
  q%boundary%top_mode=FSI_TOP_MODE_EXPLICIT_FLUX;q%boundary%bottom_mode=2
  q%boundary%top_flux=-f%rain/(10d0*actual_dt);q%boundary%bottom_flux=bottom_flux_cm_day
  if(present(ports))q%boundary%top_flux=-(f%rain-f%evaporation)/(10d0*actual_dt)
  q%physical%macropore_active=.false.;q%numerical=n%water;q%step_duration=actual_dt
  call bind_b110_default_mvg_provider(hyd,c%hydraulic,actual_dt)
  drain=0;irrigation=0;root=0;call bind_b110_source_sink_provider(sources,drain,irrigation,root)
  if(present(ports))then
   drain70=ports%drainage_cm_day;irrigation=ports%irrigation_cm_day;root70=ports%root_cm_day
   call bind_b110_source_sink_provider(sources,drain70,irrigation,root)
   if(any(root70>0))then
    call bind_b110_root_sink_provider(roots70,root70);q%evaluation%root_sink=>roots70
   endif
  endif
  q%evaluation%constitutive=>hyd;q%evaluation%source_sink=>sources;q%evaluation%top_boundary=>top
  if(present(surface71))then
   call hyd%evaluate(s%head,top_theta,top_k,top_cap,top_dk)
   if(any(.not.ieee_is_finite(top_k)).or.any(top_k<0))return
   q%boundary%top_mode=FSI_TOP_MODE_DYNAMIC_PROVIDER;q%boundary%top_flux=0
   nullify(q%evaluation%top_boundary)
   call bind_b110_dynamic_top_boundary_solver_provider(dynamic_top,c%geometry,c%hydraulic,1,s%pond,actual_dt, &
    f%rain/(10d0*actual_dt),0d0,0d0,0d0,surface71%potential_bare_evaporation_cm_day, &
    surface71%potential_pond_evaporation_cm_day,c%surface%ponding_max_cm,c%surface%runoff_resistance_day, &
    c%surface%runoff_exponent,top_k(1))
   q%evaluation%dynamic_top_boundary=>dynamic_top
  endif
  call solver%solve(q,workspace,r)
  out%observation%water_status=r%status;out%observation%water_calls=r%diagnostics%headcalc_calls
  out%observation%status=J66_WATER;if(r%status/=SW_SOLVE_CONVERGED)return
  if(present(surface71))then
   call observe_reference_water_energy71(q,r,workspace,packet,surface_water,code)
   out%observation%surface=surface_water
  elseif(present(ports))then
   call observe_reference_water_energy70(q,r,workspace,packet,code)
  else
   call observe_reference_water_energy66(q,r,workspace,packet,code)
  endif
  out%observation%packet_status=code;if(code/=WE66_OK)return
  out%observation%water=packet
  if(present(material73))then
   if(.not.present(surface71).or..not.present(bottom72))return
   call query_material_transport73(material73,packet%theta_start,packet%theta_end,actual_dt,transport73)
   if(present(observation73))observation73=transport73
   out%observation%status=J66_BINDING
   if(.not.transport73%available.or.transport73%status/=MT73_OK)return
   active_bottom73=bottom72;active_bottom73%conductance_J_m2_K=transport73%bottom_J_m2_K
  endif
  interval%ready=.true.;interval%context=c%thermal_id;interval%generation=s%generation+1
  interval%t0=s%time;interval%t1=s%time+dt
  water%known=.true.;water%liquid_only_known=.true.;water%owner='ACTUAL_REFERENCE_WATER_PACKET66'
  water%interior_face=packet%face_kg_m2(2:c%n);water%bottom_face=packet%face_kg_m2(c%n+1)
  water%source_in=packet%source_kg_m2;water%source_out=packet%sink_kg_m2
  if(present(surface71))then
   out%observation%requested_native_rain_difference_kg_m2=real(surface_water%rain_kg_m2,real128)-real(f%rain,real128)
   if(abs(out%observation%requested_native_rain_difference_kg_m2)>ML)return
   actual_forcing=f;actual_forcing%rain=surface_water%rain_kg_m2
   if(present(material73))then
    call trial_surface_gas73_with_transport(c%thermal,s%thermal,interval,water,surface_water,actual_forcing,n%heat, &
     active_bottom73,transport73%interior_W_m2_K,out%heat_trial)
   elseif(present(bottom72))then
    call trial_surface_gas72_with_bottom_contact(c%thermal,s%thermal,interval,water,surface_water,actual_forcing,n%heat,bottom72,out%heat_trial)
   else
   call trial_surface_gas71(c%thermal,s%thermal,interval,water,surface_water,actual_forcing,n%heat,out%heat_trial)
   endif
  elseif(n%surface_guess_available)then
   call trial_surface_gas63_with_guess(c%thermal,s%thermal,interval,water,f,n%heat,n%surface_guess_C,out%heat_trial)
  else
   call trial_surface_gas63(c%thermal,s%thermal,interval,water,f,n%heat,out%heat_trial)
  endif
  call inspect_trial_surface_gas63(out%heat_trial,out%observation%heat,candidate)
  out%observation%status=J66_HEAT;if(.not.out%observation%heat%available.or.out%observation%heat%status/=SG63_OK)return
  out%observation%status=J66_BINDING
  if(abs(real(out%observation%heat%liquid_face,real128)-real(packet%face_kg_m2(1),real128))>ML)return
  v=s;call commit_surface_gas63(c%thermal,v%thermal,out%heat_trial,code);if(code/=SG63_OK)return
  v%head=r%candidate_state%pressure_head;v%theta=r%candidate_state%water_content
  v%pond=r%candidate_state%ponding_depth;v%gwl=r%candidate_state%groundwater_level
  v%time=s%time+dt;v%generation=s%generation+1
  call stocks(c,s,out%observation%stocks0,difference,coherence,code);if(code/=J66_OK)return
  call stocks(c,v,out%observation%stocks1,out%observation%water_inventory_difference, &
   out%observation%caloric_inventory_difference,code);if(code/=J66_OK)return
  out%observation%exterior_increment=[out%observation%heat%exterior_increment, &
    out%observation%heat%water_increment,out%observation%heat%gas_increment]
  v%exterior=s%exterior+out%observation%exterior_increment
  out%observation%interval_residual=out%observation%stocks1-out%observation%stocks0-out%observation%exterior_increment
  out%observation%origin_residual=out%observation%stocks1-v%origin-v%exterior
  out%observation%status=J66_BALANCE
  if(abs(out%observation%interval_residual(1))>EL.or.any(abs(out%observation%interval_residual(2:3))>ML))return
  if(.not.valid(c,v))return
  out%before=s;out%candidate=v;out%observation%available=.true.;out%observation%status=J66_OK
 end subroutine
 integer function joint66_words(c)result(n)
  type(joint66_context_t),intent(in)::c
  n=0;if(c%ready)n=28+2*c%n+surface_gas63_words(c%thermal)
 end function
 subroutine export_joint66(c,s,words,status)
  type(joint66_context_t),intent(in)::c
  type(joint66_state_t),intent(in)::s
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  integer(int64),allocatable::child(:)
  integer::code,n
  status=J66_NATIVE;if(.not.valid(c,s))return
  call export_surface_gas63(c%thermal,s%thermal,child,code);if(code/=SG63_OK)return
  n=joint66_words(c);allocate(words(n))
  words(1:4)=[MAGIC,1_int64,int(c%n,int64),int(size(child),int64)]
  if(c%surface71)words(1)=MAGIC71
  words(5:12)=transfer(c%identity,words(5:12));words(13)=s%generation;words(14)=transfer(s%time,words(14))
  words(15:16+2*c%n)=transfer([s%head,s%theta,s%pond,s%gwl],words(15:16+2*c%n))
  words(17+2*c%n:22+2*c%n)=transfer(s%origin,words(17+2*c%n:22+2*c%n))
  words(23+2*c%n:28+2*c%n)=transfer(s%exterior,words(23+2*c%n:28+2*c%n))
  words(29+2*c%n:)=child;status=J66_OK
 end subroutine
 subroutine import_joint66(c,words,s,status)
  type(joint66_context_t),intent(in)::c
  integer(int64),intent(in)::words(:)
  type(joint66_state_t),intent(inout)::s
  integer,intent(out)::status
  type(joint66_state_t)::v
  real(real64)::physical(2*c%n+2)
  integer::code
  status=J66_NATIVE;if(.not.c%ready.or.size(words)/=joint66_words(c))return
  if(any(words(1:4)/=[merge(MAGIC71,MAGIC,c%surface71),1_int64,int(c%n,int64),int(surface_gas63_words(c%thermal),int64)]))return
  if(transfer(words(5:12),v%context)/=c%identity)return
  v%context=c%identity;v%ready=.true.;v%generation=words(13);v%time=transfer(words(14),v%time)
  physical=transfer(words(15:16+2*c%n),physical);v%head=physical(1:c%n);v%theta=physical(c%n+1:2*c%n)
  v%pond=physical(2*c%n+1);v%gwl=physical(2*c%n+2)
  v%origin=transfer(words(17+2*c%n:22+2*c%n),v%origin)
  v%exterior=transfer(words(23+2*c%n:28+2*c%n),v%exterior)
  call import_surface_gas63(c%thermal,words(29+2*c%n:),v%thermal,code);if(code/=SG63_OK)return
  if(.not.valid(c,v))return
  s=v;status=J66_OK
 end subroutine
 subroutine commit_joint66(c,s,trial,status)
  type(joint66_context_t),intent(in)::c
  type(joint66_state_t),intent(inout)::s
  type(joint66_trial_t),intent(in)::trial
  integer,intent(out)::status
  integer(int64),allocatable::actual(:),before(:)
  integer::code
  status=J66_STATE;if(.not.trial%observation%available.or.trial%observation%status/=J66_OK)return
  call export_joint66(c,s,actual,code);if(code/=J66_OK)return
  call export_joint66(c,trial%before,before,code);if(code/=J66_OK)return
  if(size(actual)/=size(before))return
  if(any(actual/=before).or..not.valid(c,trial%candidate))return
  s=trial%candidate;status=J66_OK
 end subroutine
 subroutine inspect_joint66(c,s,ready,generation,time,head,theta,temperature,origin,exterior)
  type(joint66_context_t),intent(in)::c
  type(joint66_state_t),intent(in)::s
  logical,intent(out)::ready
  integer(int64),intent(out)::generation
  real(real64),intent(out)::time
  real(real64),allocatable,intent(out)::head(:),theta(:)
  real(real64),allocatable,intent(out)::temperature(:)
  real(real128),intent(out)::origin(3),exterior(3)
  real(real64),allocatable::mass(:),thermal_theta(:)
  type(open_water33_state_t)::surface
  logical::ok
  allocate(head(c%n),theta(c%n))
  ready=.false.;generation=0;time=0;head=0;theta=0;origin=0;exterior=0
  if(.not.valid(c,s))return
  call inspect_surface_gas63(c%thermal,s%thermal,ok,generation,time,surface,temperature,mass,thermal_theta,origin,exterior)
  if(.not.ok)return
  head=s%head;theta=s%theta;origin=s%origin;exterior=s%exterior;ready=.true.
 end subroutine
 subroutine inspect_trial_joint66(trial,observation,candidate)
  type(joint66_trial_t),intent(in)::trial
  type(joint66_observation_t),intent(out)::observation
  type(joint66_state_t),intent(out)::candidate
  observation=trial%observation;candidate=trial%candidate
 end subroutine
 subroutine observe_joint66_heat_trial(trial,child,status)
  type(joint66_trial_t),intent(in)::trial
  type(surface_gas63_trial_t),intent(out)::child
  integer,intent(out)::status
  child=surface_gas63_trial_t();status=J66_STATE
  if(.not.trial%observation%available)return
  child=trial%heat_trial;status=J66_OK
 end subroutine
end module
