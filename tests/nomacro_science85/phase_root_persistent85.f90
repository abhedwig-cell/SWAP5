! Isolated research carrier: actual Reference / literal SG63 melt delivery.
! Existing mixed phase retention only; no new kernel, original/default change, hydraulic pond or rain.
module mod_frozen_phase_delivery85
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_frozen_liquid_hydraulics75
 use mod_b110_source_sink_provider
 use mod_fixed_flux_top_boundary_provider
 use mod_reference_richards_legacy_binding,only:reference_richards_legacy_solver_t,reference_richards_legacy_workspace_t
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_EXPLICIT_FLUX
 use mod_reference_water_energy_observer66,only:observe_reference_water_energy75
 use mod_reference_root_energy_observer85,only:observe_reference_root_energy85
 use mod_b110_root_sink_provider,only:b110_root_sink_provider_t,bind_b110_root_sink_provider
 use mod_water_energy_observation66
 use mod_surface_gas_energy63
 use mod_open_water_phase33,only:open_water33_state_t
 use mod_profile_gas_soil_energy62
 use mod_closed_soil_freezing57
 use mod_phase_energy13
 use mod_soil_phase_inventory_binding56
 implicit none
 private
 integer,parameter,public::FP85_OK=0,FP85_INPUT=8511,FP85_STATE=8512,FP85_WATER=8513, &
  FP85_HEAT=8514,FP85_BINDING=8515,FP85_NATIVE=8516,FP85_COUPLING=8517
 integer(int64),parameter::MAGIC=int(z'5335465254303835',int64)
 real(real128),parameter::ML=1e-12_real128
 type,public::frozen_phase85_context_t
  private
  logical::ready=.false.
  integer::n=0
  character(64)::identity=''
  real(real64)::omega=0
  type(soil_water_parameter_set_t)::geometry
  type(b110_default_mvg_parameters_t)::hydraulic
  type(profile_gas62_parameters_t)::material
  type(surface_gas63_context_t)::thermal
  integer(int64),allocatable::material_image(:)
 end type
 type,public::frozen_phase85_state_t
  private
  type(surface_gas63_state_t)::thermal
  real(real64),allocatable::head(:),reference_head(:),ice(:)
  integer(int64),allocatable::material_image(:)
 end type
 type,public::frozen_phase85_observation_t
  logical::available=.false.
  integer::status=FP85_INPUT,water_status=SW_SOLVE_NOT_RUN,packet_status=WE66_ROUTE,heat_status=SG63_INPUT
  integer::heat_iterations=0,heat_attempts=0,heat_evaluations=0
  integer::coupling_iterations=0,water_calls=0,heat_calls=0
  integer::observer_bindings_refused=0
  integer::closed75_root_status=-1
  logical::closed75_root_packet_ready=.false.
  real(real64),allocatable::native_root_rate(:),requested_root_rate(:)
  real(real128)::surface_mass_interface_error=0
  type(surface_gas63_observation_t)::surface
  type(water_energy_packet66_t)::water
  type(phase_energy13_request_t)::caloric
  type(phase_energy13_result_t),allocatable::ledgers(:)
  real(real128)::interface_error=0,cumulative_residual(3)=0,energy_exterior_increment=0
  real(real128),allocatable::hydraulic_thermal_inventory_error(:)
 end type
 type,public::frozen_phase85_trial_t
  private
  type(frozen_phase85_state_t)::before,candidate
  type(frozen_phase85_observation_t)::observation
 end type
 public::create_frozen_phase85,seed_frozen_phase85,trial_frozen_phase85,commit_frozen_phase85
 public::export_frozen_phase85,import_frozen_phase85,inspect_frozen_phase85,inspect_trial_frozen_phase85
contains
 logical function mixed_ice_surface85(s)result(ok)
  type(open_water33_state_t),intent(in)::s
  ok=.false.
  if(.not.s%temperature_available)return
  if(any(.not.ieee_is_finite([s%water%liquid,s%water%ice,s%water%temperature])))return
  if(s%water%liquid<0.or.s%water%ice<=0.or.s%water%temperature>0)return
  if(s%water%liquid>0.and.s%water%temperature/=0)return
  ok=.true.
 end function
 subroutine derive_heads85(c,s,head,reference_head,ice,status)
  type(frozen_phase85_context_t),target,intent(in)::c
  type(surface_gas63_state_t),intent(in)::s
  real(real64),allocatable,intent(out)::head(:),reference_head(:),ice(:)
  integer,intent(out)::status
  type(soil_freezing57_parameters_t)::p
  type(soil_freezing57_initial_t)::initial
  type(soil_freezing57_context_t)::phase
  type(frozen_liquid75_provider_t)::provider
  real(real64),allocatable::t(:),water(:),theta(:),liquid(:),k(:),cap(:),dk(:),check(:)
  real(real128)::origins(3)
  type(open_water33_state_t)::surface
  real(real128)::exterior(3),threshold
  real(real64)::time,l,i,total
  integer(int64)::generation
  integer::j,code
  logical::ready
  allocate(head(c%n),reference_head(c%n),ice(c%n),liquid(c%n),k(c%n),cap(c%n),dk(c%n),check(c%n))
  status=FP85_BINDING
  call inspect_surface_gas63(c%thermal,s,ready,generation,time,surface,t,water,theta,origins,exterior)
  if(.not.ready)return
  if(.not.mixed_ice_surface85(surface))return
  call invert_liquid_content75(c%hydraulic,1d0,theta,reference_head,code);if(code/=FH75_OK)return
  initial%known=.true.;initial%owner='ACTUAL_REFERENCE_TOTAL_TO_LITERAL57';initial%time=time
  do j=1,c%n
   p=c%material%material(j)%soil;p%psi0=reference_head(j)/100;initial%temperature=t(j)
   call create_soil_freezing57(p,initial,c%identity,phase,code);if(code/=SF57_OK)return
   call partition_soil_freezing57(phase,t(j),l,i,total,threshold,code);if(code/=SF57_OK)return
   if(abs(real(total,real128)-real(water(j),real128))>ML/16)return
   liquid(j)=l/(10*c%geometry%dz(j));ice(j)=i/(10*c%geometry%dz(j))
  enddo
  call invert_liquid_content75(c%hydraulic,1d0,liquid,head,code);if(code/=FH75_OK)return
  call bind_frozen_liquid75(provider,c%hydraulic,1d0,ice,c%omega,code);if(code/=FH75_OK)return
  call provider%evaluate(head,check,k,cap,dk)
  if(any(abs(10*real(c%geometry%dz,real128)*(real(check,real128)-real(theta,real128)))>ML/16))return
  status=FP85_OK
 end subroutine
 subroutine create_frozen_phase85(geometry,hydraulic,thermal_parameters,initial,omega,identity,soil_identity,c,status)
  type(soil_water_parameter_set_t),intent(in)::geometry
  type(b110_default_mvg_parameters_t),intent(in)::hydraulic
  type(surface_gas63_parameters_t),intent(in)::thermal_parameters
  type(surface_gas63_initial_t),intent(in)::initial
  type(profile_gas62_parameters_t)::material
  real(real64),intent(in)::omega
  character(*),intent(in)::identity,soil_identity
  type(frozen_phase85_context_t),target,intent(out)::c
  integer,intent(out)::status
  type(frozen_phase85_context_t),target::v
  type(frozen_phase85_state_t)::seed
  type(frozen_liquid75_provider_t)::check
  real(real64),allocatable::image(:)
  integer::n,j,k,at
  c=frozen_phase85_context_t();status=FP85_INPUT;n=geometry%active_nodes
  material=thermal_parameters%soil
  if(thermal_parameters%seconds_per_time_unit/=86400.or.thermal_parameters%retention/=1e-3_real64)return
  if(.not.mixed_ice_surface85(initial%surface))return
  if(n<2.or.n>256.or.hydraulic%active_nodes/=n)return
  if(.not.allocated(geometry%z).or..not.allocated(geometry%dz).or..not.allocated(geometry%node_distance))return
  if(size(geometry%z)/=n.or.size(geometry%dz)/=n.or.size(geometry%node_distance)/=n)return
  if(any(.not.ieee_is_finite([geometry%z,geometry%dz,geometry%node_distance])))return
  if(any(geometry%dz<=0).or.any(geometry%node_distance<=0))return
  if(.not.allocated(material%material))return
  if(size(material%material)/=n)return
  if(.not.allocated(hydraulic%cofgen))return
  if(size(hydraulic%cofgen,1)/=42)return
  call bind_frozen_liquid75(check,hydraulic,1d0,spread(0d0,1,n),omega,k);if(k/=FH75_OK)return
  do j=1,n
   associate(m=>material%material(j))
    if(m%soil%rho/=1000.or.m%soil%dz/=geometry%dz(j)/100)return
    if(any([m%soil%theta_r,m%soil%theta_s,m%soil%alpha,m%soil%n,m%soil%m]/= &
     [hydraulic%cofgen(1,j),hydraulic%cofgen(2,j),100*hydraulic%cofgen(4,j),hydraulic%cofgen(6,j),hydraulic%cofgen(7,j)]))return
   end associate
  enddo
  v%geometry=geometry;v%hydraulic=hydraulic;v%material=material;v%omega=omega;v%identity=identity;v%n=n
  call create_surface_gas63(thermal_parameters,initial,identity,soil_identity,v%thermal,k);if(k/=SG63_OK)return
  ! Full numeric material binding; PG62 separately validates all flags/domains.
  allocate(image(14+67*n));image(1)=omega;at=2
  do j=1,n
   associate(m=>material%material(j),p=>material%material(j)%soil)
    image(at:at+65)=[geometry%z(j),geometry%dz(j),geometry%node_distance(j),hydraulic%cofgen(:,j), &
     p%theta_r,p%theta_s,p%alpha,p%n,p%m,p%psi0,p%rho,p%dz,p%tm,p%g,p%latent,p%water_cp,p%ice_cp, &
     p%background_capacity,p%tmin,p%tmax,m%gas_density,m%gas_cp,m%saturated_reference, &
     real(merge(1,0,m%saturated_reference_known),real64),real(geometry%parameter_set_id,real64)]
   end associate
   at=at+66
  enddo
  image(at:at+n-2)=thermal_parameters%interior_conductance;at=at+n-1
  image(at:at+9)=[thermal_parameters%surface_conductance,thermal_parameters%retention,thermal_parameters%albedo, &
   thermal_parameters%emissivity,thermal_parameters%sigma,thermal_parameters%air_contact_W_m2_K, &
   thermal_parameters%seconds_per_time_unit,thermal_parameters%surface%ice_cp, &
   thermal_parameters%surface%tmin,thermal_parameters%surface%tmax]
  image(at+10:at+13)=[initial%surface%water%liquid,initial%surface%water%ice, &
   initial%surface%water%temperature,real(merge(1,0,initial%surface%temperature_available),real64)]
  v%material_image=transfer(image,spread(0_int64,1,size(image)));v%ready=.true.
  do j=1,n
   v%material_image(1+66*j)=geometry%parameter_set_id
  enddo
  call seed_frozen_phase85(v,seed,k);if(k/=FP85_OK)return
  c=v;status=FP85_OK
 end subroutine
 subroutine seed_frozen_phase85(c,s,status)
  type(frozen_phase85_context_t),target,intent(in)::c
  type(frozen_phase85_state_t),intent(out)::s
  integer,intent(out)::status
  integer::k
  s=frozen_phase85_state_t();status=FP85_STATE;if(.not.c%ready)return
  call seed_surface_gas63(c%thermal,s%thermal,k);if(k/=SG63_OK)return
  call derive_heads85(c,s%thermal,s%head,s%reference_head,s%ice,k);if(k/=FP85_OK)return
  s%material_image=c%material_image;status=FP85_OK
 end subroutine
 logical function valid85(c,s)result(ok)
  type(frozen_phase85_context_t),target,intent(in)::c
  type(frozen_phase85_state_t),intent(in)::s
  real(real64),allocatable::h(:),r(:),i(:)
  integer::k
  ok=.false.;if(.not.c%ready)return
  if(.not.allocated(s%material_image))return
  if(size(s%material_image)/=size(c%material_image))return
  if(any(s%material_image/=c%material_image))return
  if(.not.allocated(s%head).or..not.allocated(s%reference_head).or..not.allocated(s%ice))return
  if(size(s%head)/=c%n.or.size(s%reference_head)/=c%n.or.size(s%ice)/=c%n)return
  call derive_heads85(c,s%thermal,h,r,i,k);if(k/=FP85_OK)return
  ! Exact deterministic feedback belongs to this new state, never to warm frames.
  if(any(transfer([s%head,s%reference_head,s%ice],spread(0_int64,1,3*c%n))/= &
         transfer([h,r,i],spread(0_int64,1,3*c%n))))return
  ok=.true.
 end function
 subroutine trial_frozen_phase85(c,s,dt,thermal_forcing,root_rate,water_policy,heat_policy,out,check_binding)
  type(frozen_phase85_context_t),target,intent(in)::c
  type(frozen_phase85_state_t),intent(in)::s
  real(real64),intent(in)::dt
  type(surface_gas63_forcing_t),intent(in)::thermal_forcing
  real(real64),target,intent(in)::root_rate(:)
  type(soil_water_numerical_config_t),intent(in)::water_policy
  type(surface_gas63_numerics_t),intent(in)::heat_policy
  type(frozen_phase85_trial_t),intent(out)::out
  logical,optional,intent(in)::check_binding
  type(soil_water_solve_request_t)::q,badq85
  type(soil_water_solve_result_t)::r,badr85
  type(reference_richards_legacy_solver_t)::solver
  type(reference_richards_legacy_workspace_t)::workspace
  type(frozen_liquid75_provider_t),target::hyd
  type(b110_source_sink_provider_t),target::sources
  type(b110_root_sink_provider_t),target::root_port,badroot85
  real(real64),target::badrates85(c%n)
  type(water_energy_packet66_t)::closed_packet85,badpacket85
  type(fixed_flux_top_boundary_provider_t),target::top
  real(real64),target::drain(1,c%n),irrigation(c%n),root(c%n)
  type(surface_gas63_forcing_t)::f
  type(surface_gas63_water_t)::water_receipt
  type(surface_gas63_interval_t)::interval
  type(surface_gas63_trial_t)::heat
  type(profile_gas62_trial_t)::child
  type(surface_gas63_state_t)::candidate
  type(profile_gas62_state_t)::child_candidate
  type(soil_phase_binding56_result_t)::binding
  type(phase_energy13_request_t),allocatable::leaves(:)
  integer,allocatable::cell_status(:),root_calls(:)
  real(real64),allocatable::t(:),water(:),theta(:),used(:),cu(:),cf(:)
  real(real128)::origins(3)
  type(open_water33_state_t)::surface
  real(real128)::exterior(3)
  real(real64)::time,gas_change(c%n),actual_dt
  real(real128)::next_rate
  integer::pass,closed_status85
  character(32)::tag
  integer(int64)::generation
  integer::k,j
  logical::ready
  out=frozen_phase85_trial_t();out%observation%status=FP85_STATE;if(.not.valid85(c,s))return
  out%observation%status=FP85_INPUT
  if(.not.ieee_is_finite(dt))return
  ! Ordered comparisons occur only after a finite input is established.
  if(dt<=0)return
  if(size(root_rate)/=c%n)return
  if(any(.not.ieee_is_finite(root_rate)))return
  if(any(root_rate<0).or..not.any(root_rate>0))return
  if(any(.not.ieee_is_finite([thermal_forcing%rain,thermal_forcing%snow, &
   thermal_forcing%evaporation,thermal_forcing%sublimation, &
   thermal_forcing%snow_temperature])))return
  if(thermal_forcing%rain/=0.or.thermal_forcing%evaporation/=0)return
  if(thermal_forcing%snow<0.or.thermal_forcing%sublimation<0)return
  if(thermal_forcing%snow>0.and..not.thermal_forcing%snow_temperature_known)return
  if(water_policy%conductivity_implicit_mode/=0.or.water_policy%conductivity_mean_method/=1)return
  call inspect_surface_gas63(c%thermal,s%thermal,ready,generation,time,surface,t,water,theta,origins,exterior)
  actual_dt=(time+dt)-time
  if(.not.ieee_is_finite(actual_dt).or.actual_dt<=0)return
  q%parameters=>c%geometry;q%base_state%active_nodes=c%n;q%base_state%pressure_head=s%head;q%base_state%water_content=theta
  q%base_state%ponding_depth=0;q%base_state%groundwater_level=-200
  q%boundary%top_mode=FSI_TOP_MODE_EXPLICIT_FLUX;q%boundary%bottom_mode=2
  q%boundary%top_flux=0;q%boundary%bottom_flux=0;q%step_duration=actual_dt;q%numerical=water_policy
  call bind_frozen_liquid75(hyd,c%hydraulic,actual_dt,s%ice,c%omega,k);if(k/=FH75_OK)return
  drain=0;irrigation=0;root=0;call bind_b110_source_sink_provider(sources,drain,irrigation,root)
  call bind_b110_root_sink_provider(root_port,root_rate);q%evaluation%root_sink=>root_port
  q%evaluation%constitutive=>hyd;q%evaluation%source_sink=>sources;q%evaluation%top_boundary=>top
  f=thermal_forcing
  interval%ready=.true.;interval%context=c%identity;interval%generation=generation+1
  interval%t0=time;interval%t1=time+dt
  water_receipt%known=.true.;water_receipt%liquid_only_known=.true.
  water_receipt%owner='ACTUAL_REFERENCE_FROZEN_PHASE_DELIVERY85'
  allocate(water_receipt%source_in(c%n),water_receipt%source_out(c%n))
  water_receipt%source_in=0;water_receipt%source_out=0
  do pass=1,16
   out%observation%coupling_iterations=pass
   out%observation%water_calls=out%observation%water_calls+1
   call solver%solve(q,workspace,r)
   out%observation%water_status=r%status;out%observation%status=FP85_WATER
   if(r%status/=SW_SOLVE_CONVERGED)return
   call observe_reference_water_energy75(q,r,workspace,closed_packet85,closed_status85)
   out%observation%closed75_root_status=closed_status85;out%observation%closed75_root_packet_ready=closed_packet85%ready
   if(closed_status85/=WE66_ROUTE.or.closed_packet85%ready)then
    out%observation%status=FP85_BINDING;return
   endif
   call observe_reference_root_energy85(q,r,workspace,out%observation%water,k);out%observation%packet_status=k
   if(k/=WE66_OK)return
   if(present(check_binding))then
    if(check_binding.and.pass==1)then
     badq85=q;nullify(badq85%evaluation%root_sink)
     call observe_reference_root_energy85(badq85,r,workspace,badpacket85,k)
     if(k/=WE66_ROUTE.or.badpacket85%ready)error stop 'missing root observer binding accepted'
     badrates85=root_rate;badrates85(1)=2*root_rate(1)
     call bind_b110_root_sink_provider(badroot85,badrates85)
     badq85=q;badq85%evaluation%root_sink=>badroot85
     call observe_reference_root_energy85(badq85,r,workspace,badpacket85,k)
     if(k/=WE66_BINDING.or.badpacket85%ready)error stop 'changed root observer binding accepted'
     badr85=r;badr85%candidate_state%water_content(1)=badr85%candidate_state%water_content(1)+.001d0
     call observe_reference_root_energy85(q,badr85,workspace,badpacket85,k)
     if(k/=WE66_BINDING.or.badpacket85%ready)error stop 'changed endpoint observer binding accepted'
     badq85=q;nullify(badq85%evaluation%source_sink)
     call observe_reference_root_energy85(badq85,r,workspace,badpacket85,k)
     if(k/=WE66_ROUTE.or.badpacket85%ready)error stop 'missing ordinary provider accepted'
     call observe_reference_root_energy85(q,r,workspace,badpacket85,k)
     if(k/=WE66_OK.or..not.badpacket85%ready)error stop 'observer checks changed actual binding'
     if(any(badpacket85%root_sink_kg_m2/=out%observation%water%root_sink_kg_m2).or. &
       any(badpacket85%theta_end/=out%observation%water%theta_end))error stop 'observer checks changed actual receipt'
     out%observation%observer_bindings_refused=4
    endif
   endif
   out%observation%native_root_rate=workspace%richards%provider_root_sink(1:c%n)
   out%observation%requested_root_rate=root_rate
   water_receipt%source_in=out%observation%water%source_kg_m2
   water_receipt%source_out=out%observation%water%sink_kg_m2
   water_receipt%interior_face=out%observation%water%face_kg_m2(2:c%n)
   water_receipt%bottom_face=out%observation%water%face_kg_m2(c%n+1)
   if(out%observation%water%face_kg_m2(c%n+1)/=0)return
   out%observation%heat_calls=out%observation%heat_calls+1
   call trial_surface_gas63(c%thermal,s%thermal,interval,water_receipt,f,heat_policy,heat)
   call inspect_trial_surface_gas63(heat,out%observation%surface,candidate)
   out%observation%heat_status=out%observation%surface%status;out%observation%status=FP85_HEAT
   if(.not.out%observation%surface%available.or.out%observation%heat_status/=SG63_OK)return
   if(.not.ieee_is_finite(out%observation%surface%liquid_face))return
   if(out%observation%surface%liquid_face<0)return
   out%observation%surface_mass_interface_error=real(out%observation%surface%liquid_face,real128)- &
     out%observation%water%face_kg_m2(1)
   write(tag,'(a,i0)')'MELT_ITERATION_',pass
   write(*,'(a,1x,i0,*(1x,z16.16))')trim(tag),pass, &
    transfer([q%boundary%top_flux,actual_dt,out%observation%surface%liquid_face],[0_int64]), &
    transfer(out%observation%water%face_kg_m2(1),[0_int64])
   if(abs(out%observation%surface_mass_interface_error)<=ML/16)exit
   out%observation%status=FP85_COUPLING
   if(pass==16)return
   ! Legacy Reference qtop is outward-positive: observed downward mass=-10*dt*qtop.
   next_rate=-real(out%observation%surface%liquid_face,real128)/(10*real(actual_dt,real128))
   if(.not.ieee_is_finite(next_rate).or.abs(next_rate)>real(huge(1d0),real128))return
   q%boundary%top_flux=real(next_rate,real64)
  enddo
  out%observation%status=FP85_BINDING
  ! Generic63 forms new stock from the actual faces. Keep the actual Reference
  ! endpoint independent and require their local representation difference to
  ! fit the unchanged subbudget; never infer or alter a missing face.
  call inspect_surface_gas63(c%thermal,candidate,ready,generation,time,surface,t,water,theta,origins,exterior)
  out%observation%status=FP85_BINDING;if(.not.ready)return
  out%observation%hydraulic_thermal_inventory_error=10*real(c%geometry%dz,real128)* &
   (real(theta,real128)-real(r%candidate_state%water_content,real128))
  if(any(abs(out%observation%hydraulic_thermal_inventory_error)>ML/16))return
  out%observation%status=FP85_HEAT
  call observe_surface_gas63_child(heat,child,k);if(k/=SG63_OK)return
  call inspect_trial_profile_gas62(child,k,ready,out%observation%heat_iterations, &
   out%observation%heat_attempts,out%observation%heat_evaluations,cell_status,root_calls, &
   out%observation%interface_error,out%observation%cumulative_residual,out%observation%energy_exterior_increment, &
   used,cu,cf,child_candidate,out%observation%caloric,binding,leaves,out%observation%ledgers)
  if(.not.ready.or.k/=PG62_OK)return
  out%before=s;out%candidate=s
  call commit_surface_gas63(c%thermal,out%candidate%thermal,heat,k);if(k/=SG63_OK)return
  out%observation%status=FP85_BINDING
  call derive_heads85(c,out%candidate%thermal,out%candidate%head,out%candidate%reference_head,out%candidate%ice,k)
  if(k/=FP85_OK)return
  if(.not.valid85(c,out%candidate))return
  out%observation%available=.true.;out%observation%status=FP85_OK
 end subroutine
 subroutine export_frozen_phase85(c,s,words,status)
  type(frozen_phase85_context_t),target,intent(in)::c
  type(frozen_phase85_state_t),intent(in)::s
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  integer(int64),allocatable::child(:)
  integer::k,m,n
  allocate(words(0));status=FP85_NATIVE;if(.not.valid85(c,s))return
  call export_surface_gas63(c%thermal,s%thermal,child,k);if(k/=SG63_OK)return
  m=size(c%material_image);n=c%n;deallocate(words);allocate(words(4+m+3*n+size(child)))
  words(1:4)=[MAGIC,1_int64,int(n,int64),int(m,int64)];words(5:4+m)=c%material_image
  words(5+m:4+m+3*n)=transfer([s%head,s%reference_head,s%ice],words(5+m:4+m+3*n))
  words(5+m+3*n:)=child;status=FP85_OK
 end subroutine
 subroutine import_frozen_phase85(c,words,s,status)
  type(frozen_phase85_context_t),target,intent(in)::c
  integer(int64),intent(in)::words(:)
  type(frozen_phase85_state_t),intent(inout)::s
  integer,intent(out)::status
  type(frozen_phase85_state_t)::v
  real(real64),allocatable::physical(:)
  integer::m,n,k
  status=FP85_NATIVE;if(.not.c%ready)return
  m=size(c%material_image);n=c%n
  if(size(words)/=4+m+3*n+surface_gas63_words(c%thermal))return
  if(any(words(1:4)/=[MAGIC,1_int64,int(n,int64),int(m,int64)]))return
  if(any(words(5:4+m)/=c%material_image))return
  physical=transfer(words(5+m:4+m+3*n),spread(0d0,1,3*n))
  v%head=physical(:n);v%reference_head=physical(n+1:2*n);v%ice=physical(2*n+1:);v%material_image=c%material_image
  call import_surface_gas63(c%thermal,words(5+m+3*n:),v%thermal,k);if(k/=SG63_OK)return
  if(.not.valid85(c,v))return
  s=v;status=FP85_OK
 end subroutine
 subroutine commit_frozen_phase85(c,s,trial,status)
  type(frozen_phase85_context_t),target,intent(in)::c
  type(frozen_phase85_state_t),intent(inout)::s
  type(frozen_phase85_trial_t),intent(in)::trial
  integer,intent(out)::status
  integer(int64),allocatable::actual(:),before(:),candidate(:)
  integer::k
  status=FP85_STATE;if(.not.trial%observation%available.or.trial%observation%status/=FP85_OK)return
  call export_frozen_phase85(c,s,actual,k);if(k/=FP85_OK)return
  call export_frozen_phase85(c,trial%before,before,k);if(k/=FP85_OK)return
  if(size(actual)/=size(before))return
  if(any(actual/=before))return
  call export_frozen_phase85(c,trial%candidate,candidate,k);if(k/=FP85_OK)return
  s=trial%candidate;status=FP85_OK
 end subroutine
 subroutine inspect_frozen_phase85(c,s,ready,generation,time,head,reference_head,ice,t,theta,surface,origins,exterior)
  type(frozen_phase85_context_t),target,intent(in)::c
  type(frozen_phase85_state_t),intent(in)::s
  logical,intent(out)::ready
  integer(int64),intent(out)::generation
  real(real64),intent(out)::time
  real(real64),allocatable,intent(out)::head(:),reference_head(:),ice(:),t(:),theta(:)
  type(open_water33_state_t),intent(out)::surface
  real(real128),intent(out)::origins(3),exterior(3)
  real(real64),allocatable::water(:)
  ready=valid85(c,s);generation=0;time=0;exterior=0;origins=0;surface=open_water33_state_t()
  allocate(head(0),reference_head(0),ice(0),t(0),theta(0));if(.not.ready)return
  call inspect_surface_gas63(c%thermal,s%thermal,ready,generation,time,surface,t,water,theta,origins,exterior)
  head=s%head;reference_head=s%reference_head;ice=s%ice
 end subroutine
 subroutine inspect_trial_frozen_phase85(trial,observation,candidate)
  type(frozen_phase85_trial_t),intent(in)::trial
  type(frozen_phase85_observation_t),intent(out)::observation
  type(frozen_phase85_state_t),intent(out)::candidate
  observation=trial%observation;candidate=trial%candidate
 end subroutine
end module

program phase_delivery_driver85
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_profile_gas_soil_energy62
 use mod_surface_gas_energy63
 use mod_open_water_phase33,only:open_water33_state_t
 use mod_frozen_phase_delivery85
 implicit none
 integer,parameter::n=2
 type(soil_water_parameter_set_t)::geometry
 type(b110_default_mvg_parameters_t)::hydraulic
 type(b110_default_mvg_provider_t)::warm
 type(profile_gas62_parameters_t)::material
 type(profile_gas62_initial_t)::initial
 type(surface_gas63_parameters_t)::p
 type(surface_gas63_initial_t)::si
 type(surface_gas63_forcing_t)::f,badf
 type(surface_gas63_numerics_t)::hp,badhp
 type(soil_water_numerical_config_t)::wp,badwp
 type(frozen_phase85_context_t),target::c
 type(frozen_phase85_state_t)::s,candidate,pristine,refused
 type(frozen_phase85_trial_t)::trial,badtrial,retry
 type(frozen_phase85_observation_t)::o,bado,ro
 type(open_water33_state_t)::surface
 real(real64),allocatable::coeff(:,:),heads(:),refs(:),ice(:),t(:),theta(:),v(:),k(:),cap(:),dk(:)
 real(real128)::origins(3),exterior(3)
 real(real128)::actual_seconds
 real(real64),parameter::dt=1e-3_real64,heats(3)=[500d0,-200d0,300d0],sw(3)=[400d0,1d0,400d0]
 real(real64)::time
 real(real64),target::root_rates(n)
 integer(int64)::generation
 integer(int64),allocatable::before(:),after(:),accepted(:),direct(:),damaged(:)
 integer::j,step,first,last,status,u,code,at
 logical::ready
 character(64),parameter::identity='8511851185118511851185118511851185118511851185118511851185118511'
 character(64),parameter::soil_id='8555855585558555855585558555855585558555855585558555855585558555'
 character(1024)::checkpoint
 character(16)::mode,arg,stem,scenario
 call get_command_argument(1,scenario);call get_command_argument(2,mode);call get_command_argument(3,checkpoint)
 if(trim(scenario)/='frozen')error stop 'unselected pilot scenario'
 allocate(coeff(24,n),v(n),k(n),cap(n),dk(n));coeff=0
 do j=1,n
  coeff(1:7,j)=[.05d0,.45d0,1d0,.02d0,.5d0,1.5d0,1d0/3]
  coeff(8,j)=.02d0;coeff(10,j)=1;coeff(11,j)=.999d0;coeff(12,j)=.99d0
  coeff(22,j)=-1e6;coeff(23,j)=1e-12
 enddo
 call initialize_column_context(spread(10d0,1,n))
 geometry%active_nodes=n;geometry%parameter_set_id=7500+n;geometry%z=z;geometry%dz=dz;geometry%node_distance=disnod(:n)
 call initialize_b110_default_mvg_parameters(hydraulic,coeff)
 call bind_b110_default_mvg_provider(warm,hydraulic,dt);call warm%evaluate(spread(-100d0,1,n),v,k,cap,dk)
 material%known=.true.;material%owner='MANUFACTURED57_MATERIAL_KSAT1_OMEGA7_NO_FIELD_CALIBRATION'
 allocate(material%material(n))
 do j=1,n
  associate(m=>material%material(j),p=>material%material(j)%soil)
   p%known=.true.;p%owner=material%owner;p%theta_r=.05d0;p%theta_s=.45d0;p%alpha=2
   p%n=1.5d0;p%m=1d0/3;p%psi0=0;p%rho=1000;p%dz=.1d0;p%tm=273.15d0;p%g=9.81d0
   p%latent=333580;p%water_cp=4180;p%ice_cp=2100;p%background_capacity=10000;p%tmin=-20;p%tmax=20
   m%gas_density=1.2d0;m%gas_cp=1005;m%saturated_reference_known=.true.;m%saturated_reference=0
  end associate
 enddo
 initial%known=.true.;initial%owner=material%owner;initial%time=.125d0
 initial%temperature=spread(-.02d0,1,n);if(n==2)initial%temperature(2)=-.03d0
 initial%theta=v;initial%water=10*dz*v
 ! New initial mixed case is explicitly separate from the literal frozen75 factory.
 if(trim(scenario)=='mixed')initial%temperature(2)=.02d0
 p%known=.true.;p%owner='DECLARED_MELT_DELIVERY_FROZEN_REFERENCE85';p%soil=material
 p%surface_conductance=2;p%retention=1e-3_real64;p%albedo=.2d0;p%emissivity=.95d0
 p%sigma=5.670374419e-8_real64;p%air_contact_W_m2_K=5;p%seconds_per_time_unit=86400
 p%interior_conductance=spread(.02d0,1,n-1)
 p%surface%available=.true.;p%surface%owner=p%owner;p%surface%ice_cp=2100
 p%surface%tmin=-20;p%surface%tmax=20
 si%known=.true.;si%owner=p%owner;si%soil=initial
 si%surface%water%liquid=0;si%surface%water%ice=10;si%surface%water%temperature=-1
 si%surface%temperature_available=.true.
 call create_frozen_phase85(geometry,hydraulic,p,si,7d0,identity,soil_id,c,status)
 write(*,*)'CONSTRUCTOR',status;if(status/=FP85_OK)error stop 'pure ice context'
 call seed_frozen_phase85(c,s,status);if(status/=FP85_OK)error stop 'pure ice seed'
 root_rates=[.001d0,.002d0]
 first=1;last=2
 if(trim(mode)=='cold')then
  call get_command_argument(4,arg);read(arg,*)first;last=first
  if(first/=2)error stop 'unselected cold interval'
  call export_frozen_phase85(c,s,before,status)
  open(newunit=u,file=trim(checkpoint),access='stream',form='unformatted',status='old');read(u)before;close(u)
  call import_frozen_phase85(c,before,s,status);if(status/=FP85_OK)error stop 'own cold import'
 elseif(trim(mode)/='hot')then
  error stop 'unselected process mode'
 endif
 wp%max_iterations=64;wp%max_backtracking=24;wp%conductivity_implicit_mode=0;wp%conductivity_mean_method=1
 wp%compartment_balance_tolerance=1e-11_real64;wp%total_balance_tolerance=1e-11_real64
 wp%head_abs_tolerance=1e-13_real64;wp%head_rel_tolerance=1e-13_real64;wp%ponding_tolerance=1e-13_real64
 wp%min_step_duration=1e-12_real64
 hp%max_iterations=128;hp%max_bare_iterations=128;hp%relaxation=.5d0
 hp%soil%max_iterations=128;hp%soil%relaxation=.5d0
 f%known=.true.;f%owner=p%owner;f%atmosphere_known=.true.
 f%longwave_down=0;f%air_temperature=0
 f%rain=0;f%snow=0;f%evaporation=0;f%sublimation=0
 f%bottom_conduction=0;f%bottom_conduction_known=.true.
 f%bottom_temperature=0;f%bottom_temperature_known=.false.
 allocate(f%soil_heat(n),f%soil_source_temperature(n),f%gas_source_temperature(n), &
  f%soil_heat_known(n),f%soil_source_known(n),f%gas_source_known(n))
 f%soil_heat_known=.true.;f%soil_source_known=.true.;f%gas_source_known=.true.
 f%soil_source_temperature=0;f%gas_source_temperature=-.02d0
 do step=first,last
  write(stem,'(a,i0)')'step',step
  call export_frozen_phase85(c,s,before,status);if(status/=FP85_OK)error stop 'before export'
  call save(trim(stem)//'-before.bin',before)
  call inspect_frozen_phase85(c,s,ready,generation,time,heads,refs,ice,t,theta,surface,origins,exterior)
  if(.not.ready.or.ice(1)<=0)error stop 'missing frozen top cell'
  write(*,*)'STEP',step,n,generation
  write(*,'(a,1x,a)')'SCENARIO',trim(scenario)
  call bits('DT',[dt]);call bits('HEAD0',heads);call bits('REFERENCE0',refs);call bits('ICE0',ice)
  call bits('T0',t);call bits('THETA0',theta);
  call bits('SURFACE0',[surface%water%liquid,surface%water%ice,surface%water%temperature]);call quads('GLOBAL_ORIGINS',origins);call quads('GLOBAL_EXTERIOR0',exterior)
  actual_seconds=(real(time+dt,real128)-real(time,real128))*86400
  if(step==1)then
   f%snow=.001d0;f%snow_temperature=-2;f%snow_temperature_known=.true.;f%sublimation=.00001d0
  else
   f%snow=0;f%snow_temperature=0;f%snow_temperature_known=.false.;f%sublimation=0
  endif
  write(*,*)'SNOW_DONOR_KNOWN',merge(1,0,f%snow_temperature_known)
  write(*,*)'VAPOR_DONOR_SELECTED',merge(1,0,f%sublimation>0)
  call bits('SNOW_SOURCE',[f%snow,f%snow_temperature]);call bits('SUBLIMATION_MASS',[f%sublimation])
  f%soil_heat=heats(step);f%shortwave=real(real(sw(step),real128)*actual_seconds,real64)
  f%longwave_down=real(310._real128*actual_seconds,real64)
  call bits('ATMOSPHERE_RATES_W_M2',[sw(step),310d0])
  call quads('ACTUAL_DURATION_SECONDS',[actual_seconds])
  call bits('ATMOSPHERE_FORCING',[f%shortwave,f%longwave_down,f%air_temperature])
  call trial_frozen_phase85(c,s,dt,f,root_rates,wp,hp,trial,trim(mode)=='hot'.and.step==2)
  call inspect_trial_frozen_phase85(trial,o,candidate)
  write(*,*)'STATUS',o%status,o%water_status,o%packet_status,o%heat_status,o%heat_iterations,o%heat_evaluations
  write(*,*)'PARENT_DIAGNOSTIC',o%surface%status,o%surface%soil_status,o%surface%iterations
  if(.not.o%available.or.o%status/=FP85_OK)error stop 'pure ice cold coupled trial'
  if(step==1.and.(o%surface%liquid_face<=0.or.o%surface%phase%liquid_export<=0))error stop 'actual melt delivery absent'
  if(o%surface%surface_temperature_used/=0)error stop 'melt donor is not coexistence zero'
  if(o%surface%phase%candidate%water%liquid<=0.or.o%surface%phase%candidate%water%ice<=0.or. &
    o%surface%phase%candidate%water%temperature/=0.or..not.o%surface%phase%candidate%temperature_available) &
    error stop 'actual retained mixed phase absent'
  if(step==1)then
   if(o%surface%phase%liquid_export<=0)error stop 'actual remaining melt export absent'
   write(*,*)'ACTUAL_MIXED_PHASE_RETENTION_EXPORT',1
  else
   if(o%surface%phase%liquid_export/=0.or.o%surface%liquid_face/=0)error stop 'unexpected cooling export'
   write(*,*)'ACTUAL_MIXED_PHASE_COOLING_NO_EXPORT',1
  endif
  write(*,*)'ACTUAL_MELT_COUPLING',o%coupling_iterations,o%water_calls,o%heat_calls
  write(*,*)'ACTUAL_CLOSED75_ROOT_SCOPE_REFUSAL',o%closed75_root_status,merge(1,0,o%closed75_root_packet_ready)
  call bits('ROOT_REQUEST_RATE',o%requested_root_rate)
  call bits('NATIVE_ROOT_PROVIDER_RATE',o%native_root_rate)
  call bits('ACTUAL_ROOT_SINK_MASS',o%water%root_sink_kg_m2)
  call bits('ACTUAL_GROSS_LIQUID_SOURCE',o%water%source_kg_m2)
  call bits('ACTUAL_GROSS_LIQUID_SINK',o%water%sink_kg_m2)
  if(any(o%water%root_sink_kg_m2<=0).or.any(o%water%sink_kg_m2<=0))error stop 'actual root port absent'
  write(*,*)'ACTUAL_FROZEN_ROOT_PORT',1
  write(*,*)'ACTUAL_SAME_SOLVE_OBSERVER_BINDING_REFUSALS',o%observer_bindings_refused
  if(trim(mode)=='hot'.and.step==2.and.o%observer_bindings_refused/=4)error stop 'observer binding controls absent'
  call quads('MELT_MASS_INTERFACE',[o%surface_mass_interface_error])
  call export_frozen_phase85(c,s,after,status);if(any(after/=before))error stop 'trial mutated committed state'
  if(trim(mode)=='hot'.and.step==2)then
   ! Independent malformed mass-owner/rate probes never enter a physical solve.
   badf=f;badf%evaporation=.001d0
   call trial_frozen_phase85(c,s,dt,badf,root_rates,wp,hp,badtrial)
   call inspect_trial_frozen_phase85(badtrial,bado,refused)
   if(bado%available.or.bado%status/=FP85_INPUT.or.bado%water_status/=SW_SOLVE_NOT_RUN)error stop 'duplicate evaporation owner accepted'
   call commit_frozen_phase85(c,s,badtrial,status);if(status==FP85_OK)error stop 'duplicate owner committed'
   call export_frozen_phase85(c,s,after,status);if(any(after/=before))error stop 'duplicate owner mutated state'
   call trial_frozen_phase85(c,s,-dt,f,root_rates,wp,hp,badtrial)
   call inspect_trial_frozen_phase85(badtrial,bado,refused)
   if(bado%available.or.bado%status/=FP85_INPUT.or.bado%water_status/=SW_SOLVE_NOT_RUN)error stop 'negative duration accepted'
   call commit_frozen_phase85(c,s,badtrial,status);if(status==FP85_OK)error stop 'negative duration committed'
   call export_frozen_phase85(c,s,after,status);if(any(after/=before))error stop 'negative duration mutated state'
   call trial_frozen_phase85(c,s,ieee_value(dt,ieee_quiet_nan),f,root_rates,wp,hp,badtrial)
   call inspect_trial_frozen_phase85(badtrial,bado,refused)
   if(bado%available.or.bado%status/=FP85_INPUT.or.bado%water_status/=SW_SOLVE_NOT_RUN)error stop 'nonfinite duration accepted'
   call commit_frozen_phase85(c,s,badtrial,status);if(status==FP85_OK)error stop 'nonfinite duration committed'
   call export_frozen_phase85(c,s,after,status);if(any(after/=before))error stop 'nonfinite duration mutated state'
   write(*,*)'UNSELECTED_EVAPORATION_NEGATIVE_NONFINITE_DURATION_REFUSALS',3
   badwp=wp;badwp%max_iterations=1
   call trial_frozen_phase85(c,s,dt,f,root_rates,badwp,hp,badtrial)
   call inspect_trial_frozen_phase85(badtrial,bado,refused)
   write(*,*)'ACTUAL_ONE_NEWTON_OUTCOME',bado%status,bado%water_status,merge(1,0,bado%available)
   write(*,*)'ACTUAL_WATER_REFUSAL_CALL_COUNTS',bado%water_calls,bado%heat_calls
   if(bado%available.or.bado%status/=FP85_WATER.or.bado%water_status==SW_SOLVE_CONVERGED)error stop 'actual one Newton refusal absent'
   call commit_frozen_phase85(c,s,badtrial,status);if(status==FP85_OK)error stop 'water refusal committed'
   call export_frozen_phase85(c,s,after,status);if(any(after/=before))error stop 'single Newton probe mutated state'
   badhp=hp;badhp%max_iterations=1
   call trial_frozen_phase85(c,s,dt,f,root_rates,wp,badhp,badtrial)
   call inspect_trial_frozen_phase85(badtrial,bado,refused)
   if(bado%available.or.bado%status/=FP85_HEAT.or.bado%water_status/=SW_SOLVE_CONVERGED)error stop 'outer heat refusal absent'
   call commit_frozen_phase85(c,s,badtrial,status);if(status==FP85_OK)error stop 'heat refusal committed'
   call export_frozen_phase85(c,s,after,status);if(any(after/=before))error stop 'heat refusal mutated state'
   write(*,*)'ACTUAL_OUTER_HEAT_REFUSAL',bado%status,bado%heat_status,bado%surface%iterations
   write(*,*)'ACTUAL_HEAT_REFUSAL_CALL_COUNTS',bado%water_calls,bado%heat_calls
   if(maxval(o%surface%active_soil%source_in(2,:))>0)then
    badf=f;badf%gas_source_known=.false.
    call trial_frozen_phase85(c,s,dt,badf,root_rates,wp,hp,badtrial)
    call inspect_trial_frozen_phase85(badtrial,bado,refused)
    if(bado%available.or.bado%water_status/=SW_SOLVE_CONVERGED.or.bado%status/=FP85_HEAT.or. &
      bado%surface%soil_status/=PG62_WATER)error stop 'late actual gas donor refusal absent'
    call commit_frozen_phase85(c,s,badtrial,status);if(status==FP85_OK)error stop 'gas refusal committed'
    call export_frozen_phase85(c,s,after,status);if(any(after/=before))error stop 'gas refusal mutated state'
    write(*,*)'ACTUAL_ACTIVE_GAS_DONOR_REFUSAL',bado%status,bado%heat_status,bado%surface%soil_status
    write(*,*)'ACTUAL_GAS_REFUSAL_CALL_COUNTS',bado%water_calls,bado%heat_calls
   else
    write(*,*)'INCOMING_GAS_DONOR_REFUSAL_NOT_SELECTED_INACTIVE',1
   endif
   call trial_frozen_phase85(c,s,dt,f,root_rates,wp,hp,retry)
   call inspect_trial_frozen_phase85(retry,ro,pristine);if(.not.ro%available)error stop 'direct retry refused'
   call export_frozen_phase85(c,pristine,direct,status)
   call export_frozen_phase85(c,candidate,accepted,status);if(any(direct/=accepted))error stop 'retry differs'
   write(*,*)'ACTUAL_REFUSAL_DIRECT_RETRY_EXACT',1
   write(*,*)'ACTUAL_RETRY_CALL_COUNTS',ro%water_calls,ro%heat_calls
  endif
  call bits('WATER_HEAD1',o%water%head_end_cm);call bits('WATER_THETA1',o%water%theta_end)
  call bits('FACE',o%water%face_kg_m2);call bits('KMEAN',o%water%actual_kmean_cm_day);call bits('GRADIENT',o%water%actual_head_gradient)
  call quads('LOCAL_WATER',o%water%local_mass_kg_m2);call quads('NATIVE_LOCAL_WATER',o%water%native_local_mass_kg_m2)
  call quads('HYDRAULIC_THERMAL_INVENTORY_ERROR',o%hydraulic_thermal_inventory_error)
  call bits('CALORIC_T0',o%caloric%t0);call bits('CALORIC_T1',o%caloric%t1);call bits('CALORIC_SOLID',o%caloric%solid)
  call bits('CALORIC_M0',reshape(o%caloric%m0,[3*n]));call bits('CALORIC_M1',reshape(o%caloric%m1,[3*n]))
  call bits('CALORIC_FACE',reshape(o%caloric%face,[3*(n+1)]))
  call bits('CALORIC_SOURCE_IN',reshape(o%caloric%source_in,[3*n]));call bits('CALORIC_SOURCE_OUT',reshape(o%caloric%source_out,[3*n]))
  call bits('CALORIC_SOURCE_T',reshape(o%caloric%source_t,[3*n]));call bits('CALORIC_BOUNDARY_T',reshape(o%caloric%boundary_t,[6]))
  call bits('CALORIC_CONDUCTION',o%caloric%conduction);call bits('CALORIC_HEAT',o%caloric%heat)
  call bits('ACTUAL_EVAPORATED_MASS',[-o%water%face_kg_m2(1)])
  call bits('SKIN_T',[o%surface%surface_temperature_used])
  call bits('PHASE_MIXED',[o%surface%phase%mixed%liquid,o%surface%phase%mixed%ice,o%surface%phase%mixed%temperature])
  call bits('PHASE_AFTER_SUBLIMATION',[o%surface%phase%after_sublimation%liquid, &
   o%surface%phase%after_sublimation%ice,o%surface%phase%after_sublimation%temperature])
  call bits('PHASE_HEATED',[o%surface%phase%heated%liquid,o%surface%phase%heated%ice,o%surface%phase%heated%temperature])
  call bits('PHASE_EXPORTS',[o%surface%phase%liquid_export,o%surface%phase%liquid_export_t, &
   o%surface%phase%vapor_export,o%surface%phase%vapor_export_t])
  call bits('PHASE_RESIDUALS',[o%surface%phase%full_mass_residual,o%surface%phase%full_energy_residual])
  call bits('SURFACE_STAGE_HEAT',[o%surface%active_surface%heat,o%surface%phase%allocated_sublimation_heat, &
   o%surface%phase%remaining_heat])
  call quads('ATMOSPHERE_PARTS',o%surface%atmosphere_parts);call quads('ATMOSPHERE_HEAT',[o%surface%atmosphere])
  call quads('SKIN_CONTACT',[o%surface%contact]);call quads('SKIN_INTERFACE',[o%surface%contact_residual, &
   o%surface%atmosphere_residual,o%surface%skin_residual,o%surface%interface_error])
  call quads('GLOBAL_INCREMENT',[o%surface%exterior_increment,o%surface%water_increment,o%surface%gas_increment])
  do j=1,n
   write(*,*)'CELL',j
   call bits('U0',o%ledgers(j)%u0);call bits('U1',o%ledgers(j)%u1);call bits('NET',o%ledgers(j)%net_energy)
  enddo
  call commit_frozen_phase85(c,s,trial,status);if(status/=FP85_OK)error stop 'commit rejected'
  call export_frozen_phase85(c,s,accepted,status);call save(trim(stem)//'-accepted.bin',accepted)
  call commit_frozen_phase85(c,s,trial,status);if(status==FP85_OK)error stop 'stale commit accepted'
  call export_frozen_phase85(c,s,after,status);if(any(after/=accepted))error stop 'stale changed state'
  do j=1,3
   damaged=accepted
   if(j==1)at=5
   if(j==2)at=5+14+67*n
   if(j==3)at=size(damaged)
   damaged(at)=ieor(damaged(at),shiftl(1_int64,50))
   call import_frozen_phase85(c,damaged,s,status);if(status==FP85_OK)error stop 'forged frame accepted'
   call export_frozen_phase85(c,s,after,status);if(any(after/=accepted))error stop 'bad import mutated state'
  enddo
  call inspect_frozen_phase85(c,s,ready,generation,time,heads,refs,ice,t,theta,surface,origins,exterior)
  call bits('HEAD1',heads);call bits('REFERENCE1',refs);call bits('ICE1',ice);call bits('T1',t);call bits('THETA1',theta)
  call bits('SURFACE_MASS',[surface%water%liquid,surface%water%ice,surface%water%temperature])
  write(*,*)'SURFACE_T_AVAILABLE',surface%temperature_available
  call quads('GLOBAL_EXTERIOR1',exterior);write(*,*)'STALE_AND_FORGED_REFUSALS',1,3
 enddo
contains
 subroutine save(path,words)
  character(*),intent(in)::path
  integer(int64),intent(in)::words(:)
  integer::unit
  open(newunit=unit,file=path,access='stream',form='unformatted',status='new');write(unit)words;close(unit)
 end subroutine
 subroutine bits(label,values)
  character(*),intent(in)::label
  real(real64),intent(in)::values(:)
  write(*,'(a,*(1x,z16.16))')label,transfer(values,spread(0_int64,1,size(values)))
 end subroutine
 subroutine quads(label,values)
  character(*),intent(in)::label
  real(real128),intent(in)::values(:)
  write(*,'(a,*(1x,z16.16))')label,transfer(values,spread(0_int64,1,2*size(values)))
 end subroutine
end program
