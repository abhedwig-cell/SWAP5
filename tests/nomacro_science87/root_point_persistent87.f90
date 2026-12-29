! Isolated research carrier: actual frozen Reference / positive liquid-skin SG87.
! No production native schema or public application route is added by this fixture.
module fixture_frozen_surface87
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_frozen_liquid_hydraulics75
 use mod_b110_source_sink_provider
 use mod_b110_dynamic_top_boundary_solver_adapter
 use mod_surface_water_observation71
 use mod_reference_richards_legacy_binding,only:reference_richards_legacy_solver_t,reference_richards_legacy_workspace_t
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_DYNAMIC_PROVIDER
 use mod_reference_root_surface_energy_observer87,only:observe_reference_root_surface_energy87
 use mod_reference_water_energy_observer66,only:observe_reference_water_energy81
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
 integer,parameter,public::FS87_OK=0,FS87_INPUT=8711,FS87_STATE=8712,FS87_WATER=8713, &
  FS87_HEAT=8714,FS87_BINDING=8715,FS87_NATIVE=8716
 integer(int64),parameter::MAGIC=int(z'5335465347323837',int64)
 real(real128),parameter::ML=1e-12_real128
 type,public::frozen_surface87_context_t
  private
  logical::ready=.false.
  integer::n=0
  character(64)::identity=''
  real(real64)::omega=0,ponding_max_cm=0,runoff_resistance_day=0,runoff_exponent=1
  type(soil_water_parameter_set_t)::geometry
  type(b110_default_mvg_parameters_t)::hydraulic
  type(profile_gas62_parameters_t)::material
  type(surface_gas63_context_t)::thermal
  integer(int64),allocatable::material_image(:)
 end type
 type,public::frozen_surface87_state_t
  private
  type(surface_gas63_state_t)::thermal
  real(real64),allocatable::head(:),reference_head(:),ice(:)
  integer(int64),allocatable::material_image(:)
 end type
 type,public::frozen_surface87_observation_t
  logical::available=.false.
  integer::status=FS87_INPUT,water_status=SW_SOLVE_NOT_RUN,packet_status=WE66_ROUTE,heat_status=SG63_INPUT
  integer::heat_iterations=0,heat_attempts=0,heat_evaluations=0
  type(surface_gas63_observation_t)::surface
  type(water_energy_packet66_t)::water
  type(surface_water71_t)::actual_surface
  type(phase_energy13_request_t)::caloric
  type(phase_energy13_result_t),allocatable::ledgers(:)
  real(real128)::interface_error=0,cumulative_residual(3)=0,energy_exterior_increment=0
  real(real128),allocatable::hydraulic_thermal_inventory_error(:)
  real(real64),allocatable::native_root_rate(:),requested_root_rate(:)
  integer::closed81_root_status=-1,closed85_surface_status=-1
  integer::same_solve_binding_refusals=0,binding_refusal_statuses(6)=0
 end type
 type,public::frozen_surface87_trial_t
  private
  type(frozen_surface87_state_t)::before,candidate
  type(frozen_surface87_observation_t)::observation
 end type
 public::create_frozen_surface87,seed_frozen_surface87,trial_frozen_surface87,commit_frozen_surface87
 public::export_frozen_surface87,import_frozen_surface87,inspect_frozen_surface87,inspect_trial_frozen_surface87
contains
 subroutine derive_heads87(c,s,head,reference_head,ice,status)
  type(frozen_surface87_context_t),target,intent(in)::c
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
  status=FS87_BINDING
  call inspect_surface_gas63(c%thermal,s,ready,generation,time,surface,t,water,theta,origins,exterior)
  if(.not.ready)return
  if(any(.not.ieee_is_finite([surface%water%liquid,surface%water%ice,surface%water%temperature])))return
  if(surface%water%liquid<0.or.surface%water%ice/=0)return
  if(surface%water%liquid>0)then
   if(.not.surface%temperature_available.or.surface%water%temperature<=0)return
  else
   if(surface%temperature_available.or.surface%water%temperature/=0)return
  endif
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
  status=FS87_OK
 end subroutine
 subroutine create_frozen_surface87(geometry,hydraulic,thermal_parameters,initial,omega,ponding_max_cm,runoff_resistance_day,runoff_exponent,identity,soil_identity,c,status)
  type(soil_water_parameter_set_t),intent(in)::geometry
  type(b110_default_mvg_parameters_t),intent(in)::hydraulic
  type(surface_gas63_parameters_t),intent(in)::thermal_parameters
  type(surface_gas63_initial_t),intent(in)::initial
  type(profile_gas62_parameters_t)::material
  real(real64),intent(in)::omega,ponding_max_cm,runoff_resistance_day,runoff_exponent
  character(*),intent(in)::identity,soil_identity
  type(frozen_surface87_context_t),target,intent(out)::c
  integer,intent(out)::status
  type(frozen_surface87_context_t),target::v
  type(frozen_surface87_state_t)::seed
  type(frozen_liquid75_provider_t)::check
  real(real64),allocatable::image(:)
  integer::n,j,k,at
  c=frozen_surface87_context_t();status=FS87_INPUT;n=geometry%active_nodes
  material=thermal_parameters%soil
  if(thermal_parameters%seconds_per_time_unit/=86400.or.thermal_parameters%retention/=0)return
  if(any(.not.ieee_is_finite([initial%surface%water%liquid,initial%surface%water%ice,initial%surface%water%temperature, &
   ponding_max_cm,runoff_resistance_day,runoff_exponent])))return
  if(initial%surface%water%liquid<=0.or.initial%surface%water%ice/=0.or..not.initial%surface%temperature_available)return
  if(initial%surface%water%temperature<=0.or.ponding_max_cm<0.or.runoff_resistance_day<=0.or.runoff_exponent<1)return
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
  v%ponding_max_cm=ponding_max_cm;v%runoff_resistance_day=runoff_resistance_day;v%runoff_exponent=runoff_exponent
  call create_surface_gas63(thermal_parameters,initial,identity,soil_identity,v%thermal,k);if(k/=SG63_OK)return
  ! Full numeric material binding; PG62 separately validates all flags/domains.
  allocate(image(18+67*n));image(1)=omega;at=2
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
  image(at+10:at+16)=[initial%surface%water%liquid,initial%surface%water%ice,initial%surface%water%temperature, &
   real(merge(1,0,initial%surface%temperature_available),real64),ponding_max_cm,runoff_resistance_day,runoff_exponent]
  image(at+17)=1d0 ! Frozen point law also owns both boundary ghost conductivities.
  v%material_image=transfer(image,spread(0_int64,1,size(image)));v%ready=.true.
  do j=1,n
   v%material_image(1+66*j)=geometry%parameter_set_id
  enddo
  call seed_frozen_surface87(v,seed,k);if(k/=FS87_OK)return
  c=v;status=FS87_OK
 end subroutine
 subroutine seed_frozen_surface87(c,s,status)
  type(frozen_surface87_context_t),target,intent(in)::c
  type(frozen_surface87_state_t),intent(out)::s
  integer,intent(out)::status
  integer::k
  s=frozen_surface87_state_t();status=FS87_STATE;if(.not.c%ready)return
  call seed_surface_gas63(c%thermal,s%thermal,k);if(k/=SG63_OK)return
  call derive_heads87(c,s%thermal,s%head,s%reference_head,s%ice,k);if(k/=FS87_OK)return
  s%material_image=c%material_image;status=FS87_OK
 end subroutine
 logical function valid87(c,s)result(ok)
  type(frozen_surface87_context_t),target,intent(in)::c
  type(frozen_surface87_state_t),intent(in)::s
  real(real64),allocatable::h(:),r(:),i(:)
  integer::k
  ok=.false.;if(.not.c%ready)return
  if(.not.allocated(s%material_image))return
  if(size(s%material_image)/=size(c%material_image))return
  if(any(s%material_image/=c%material_image))return
  if(.not.allocated(s%head).or..not.allocated(s%reference_head).or..not.allocated(s%ice))return
  if(size(s%head)/=c%n.or.size(s%reference_head)/=c%n.or.size(s%ice)/=c%n)return
  call derive_heads87(c,s%thermal,h,r,i,k);if(k/=FS87_OK)return
  ! Exact deterministic feedback belongs to this new state, never to warm frames.
  if(any(transfer([s%head,s%reference_head,s%ice],spread(0_int64,1,3*c%n))/= &
         transfer([h,r,i],spread(0_int64,1,3*c%n))))return
  ok=.true.
 end function
 subroutine trial_frozen_surface87(c,s,dt,rain_rate,pond_evaporation_rate,thermal_forcing,water_policy,heat_policy,out,check_binding)
  type(frozen_surface87_context_t),target,intent(in)::c
  type(frozen_surface87_state_t),intent(in)::s
  real(real64),intent(in)::dt,rain_rate,pond_evaporation_rate
  type(surface_gas63_forcing_t),intent(in)::thermal_forcing
  type(soil_water_numerical_config_t),intent(in)::water_policy
  type(surface_gas63_numerics_t),intent(in)::heat_policy
  type(frozen_surface87_trial_t),intent(out)::out
  type(soil_water_solve_request_t)::q
  type(soil_water_solve_result_t)::r
  type(reference_richards_legacy_solver_t)::solver
  type(reference_richards_legacy_workspace_t)::workspace
  type(frozen_liquid75_provider_t),target::hyd
  type(b110_source_sink_provider_t),target::sources
  type(b110_root_sink_provider_t),target::root_port,bad_root87
  type(point_law_dynamic_top81_provider_t),target::bad_top87
  type(soil_water_solve_request_t)::bad_q87
  type(soil_water_solve_result_t)::bad_r87
  logical,optional,intent(in)::check_binding
  real(real64),target::bad_rates87(2)
  type(water_energy_packet66_t)::closed_packet87
  type(surface_water71_t)::closed_surface87
  real(real64),target::root_rates87(2)
  integer::closed_status87
  type(point_law_dynamic_top81_provider_t),target::top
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
  real(real64)::time,gas_change(c%n),actual_dt,top_theta(c%n),top_k(c%n),top_cap(c%n),top_dk(c%n)
  integer(int64)::generation
  integer::k,j
  logical::ready
  out=frozen_surface87_trial_t();out%observation%status=FS87_STATE;if(.not.valid87(c,s))return
  out%observation%status=FS87_INPUT
  if(any(.not.ieee_is_finite([dt,rain_rate,pond_evaporation_rate])))return
  ! Ordered comparisons occur only after a finite input is established.
  if(dt<=0.or.rain_rate<0.or.pond_evaporation_rate<0)return
  if(any(.not.ieee_is_finite([thermal_forcing%rain,thermal_forcing%snow, &
   thermal_forcing%evaporation,thermal_forcing%sublimation])))return
  if(any([thermal_forcing%rain,thermal_forcing%snow,thermal_forcing%evaporation,thermal_forcing%sublimation]/=0))return
  if(water_policy%conductivity_implicit_mode/=0.or.water_policy%conductivity_mean_method/=1)return
  call inspect_surface_gas63(c%thermal,s%thermal,ready,generation,time,surface,t,water,theta,origins,exterior)
  actual_dt=(time+dt)-time
  q%parameters=>c%geometry;q%base_state%active_nodes=c%n;q%base_state%pressure_head=s%head;q%base_state%water_content=theta
  q%base_state%ponding_depth=surface%water%liquid/10;q%base_state%groundwater_level=-200
  q%boundary%top_mode=FSI_TOP_MODE_DYNAMIC_PROVIDER;q%boundary%bottom_mode=2
  q%boundary%bottom_flux=0;q%step_duration=actual_dt;q%numerical=water_policy
  call bind_frozen_liquid75(hyd,c%hydraulic,actual_dt,s%ice,c%omega,k);if(k/=FH75_OK)return
  call hyd%evaluate(s%head,top_theta,top_k,top_cap,top_dk)
  call bind_point_law_dynamic_top81(top,c%geometry,c%hydraulic,hyd,theta(1),1,q%base_state%ponding_depth,actual_dt, &
   rain_rate,0d0,0d0,0d0,0d0,pond_evaporation_rate,c%ponding_max_cm,c%runoff_resistance_day,c%runoff_exponent,top_k(1),k)
  if(k/=POINT81_OK)return
  if(c%n/=2)return
  drain=0;irrigation=0;root=0;call bind_b110_source_sink_provider(sources,drain,irrigation,root)
  root_rates87=[.001d0,.002d0];call bind_b110_root_sink_provider(root_port,root_rates87)
  q%evaluation%root_sink=>root_port
  q%evaluation%constitutive=>hyd;q%evaluation%source_sink=>sources;q%evaluation%dynamic_top_boundary=>top
  call solver%solve(q,workspace,r);out%observation%water_status=r%status;out%observation%status=FS87_WATER
  if(r%status/=SW_SOLVE_CONVERGED)return
  call observe_reference_water_energy81(q,r,workspace,closed_packet87,closed_surface87,closed_status87)
  out%observation%closed81_root_status=closed_status87
  if(closed_status87/=WE66_ROUTE.or.closed_packet87%ready.or.closed_surface87%ready)error stop 'closed81 accepted combined root route'
  call observe_reference_root_energy85(q,r,workspace,closed_packet87,closed_status87)
  out%observation%closed85_surface_status=closed_status87
  if(closed_status87/=WE66_ROUTE.or.closed_packet87%ready)error stop 'closed85 accepted dynamic root route'
  call observe_reference_root_surface_energy87(q,r,workspace,out%observation%water,out%observation%actual_surface,k);out%observation%packet_status=k
  if(k/=WE66_OK)return
  if(present(check_binding))then
   if(check_binding)then
    bad_q87=q;nullify(bad_q87%evaluation%root_sink)
    call observe_reference_root_surface_energy87(bad_q87,r,workspace,closed_packet87,closed_surface87,k)
    out%observation%binding_refusal_statuses(1)=k
    if(k/=WE66_ROUTE.or.closed_packet87%ready.or.closed_surface87%ready)error stop 'missing root binding accepted'
    bad_rates87=root_rates87;bad_rates87(1)=2*root_rates87(1);call bind_b110_root_sink_provider(bad_root87,bad_rates87)
    bad_q87=q;bad_q87%evaluation%root_sink=>bad_root87
    call observe_reference_root_surface_energy87(bad_q87,r,workspace,closed_packet87,closed_surface87,k)
    out%observation%binding_refusal_statuses(2)=k
    if(k/=WE66_BINDING.or.closed_packet87%ready.or.closed_surface87%ready)error stop 'changed root binding accepted'
    bad_r87=r;bad_r87%candidate_state%water_content(1)=bad_r87%candidate_state%water_content(1)+1d-8
    call observe_reference_root_surface_energy87(q,bad_r87,workspace,closed_packet87,closed_surface87,k)
    out%observation%binding_refusal_statuses(3)=k
    if(k/=WE66_BINDING.or.closed_packet87%ready.or.closed_surface87%ready)error stop 'changed result binding accepted'
    bad_q87=q;bad_q87%base_state%pressure_head(1)=bad_q87%base_state%pressure_head(1)+1d-8
    call observe_reference_root_surface_energy87(bad_q87,r,workspace,closed_packet87,closed_surface87,k)
    out%observation%binding_refusal_statuses(4)=k
    if(k/=WE66_ROUTE.or.closed_packet87%ready.or.closed_surface87%ready)error stop 'changed point starting-head binding accepted'
    bad_top87=top;bad_top87%precipitation_rate=bad_top87%precipitation_rate+.1d0
    bad_q87=q;bad_q87%evaluation%dynamic_top_boundary=>bad_top87
    call observe_reference_root_surface_energy87(bad_q87,r,workspace,closed_packet87,closed_surface87,k)
    out%observation%binding_refusal_statuses(5)=k
    if(k/=WE66_ROUTE.or.closed_packet87%ready.or.closed_surface87%ready)error stop 'changed actual surface forcing binding accepted'
    bad_top87=top;bad_top87%fixed_top_node_conductivity=1.1d0*bad_top87%fixed_top_node_conductivity
    bad_q87=q;bad_q87%evaluation%dynamic_top_boundary=>bad_top87
    call observe_reference_root_surface_energy87(bad_q87,r,workspace,closed_packet87,closed_surface87,k)
    out%observation%binding_refusal_statuses(6)=k
    if(k/=WE66_ROUTE.or.closed_packet87%ready.or.closed_surface87%ready)error stop 'changed frozen point conductivity accepted'
    call observe_reference_root_surface_energy87(q,r,workspace,closed_packet87,closed_surface87,k)
    if(k/=WE66_OK.or..not.closed_packet87%ready.or..not.closed_surface87%ready)error stop 'original observer receipt lost after negatives'
    if(any(closed_packet87%root_sink_kg_m2/=out%observation%water%root_sink_kg_m2).or. &
       any(closed_packet87%face_kg_m2/=out%observation%water%face_kg_m2).or. &
       closed_surface87%qtop_cm_day/=out%observation%actual_surface%qtop_cm_day.or. &
       closed_surface87%rain_kg_m2/=out%observation%actual_surface%rain_kg_m2)error stop 'observer negatives mutated actual receipt'
    out%observation%same_solve_binding_refusals=6
   endif
  endif
  f=thermal_forcing
  interval%ready=.true.;interval%context=c%identity;interval%generation=generation+1
  interval%t0=time;interval%t1=time+dt
  water_receipt%known=.true.;water_receipt%liquid_only_known=.true.
  water_receipt%owner='ACTUAL_REFERENCE_FROZEN_SURFACE87'
  water_receipt%interior_face=out%observation%water%face_kg_m2(2:c%n)
  water_receipt%bottom_face=out%observation%water%face_kg_m2(c%n+1)
  allocate(water_receipt%source_in(c%n),water_receipt%source_out(c%n))
  water_receipt%source_in=out%observation%water%source_kg_m2
  water_receipt%source_out=out%observation%water%sink_kg_m2
  out%observation%native_root_rate=workspace%richards%provider_root_sink(1:c%n)
  out%observation%requested_root_rate=root_rates87
  ! Native surface mass packet is the only selected rain/infiltration/pond owner.
  if(out%observation%water%face_kg_m2(c%n+1)/=0)return
  f%rain=out%observation%actual_surface%rain_kg_m2
  call trial_surface_gas81_liquid_skin(c%thermal,s%thermal,interval,water_receipt, &
   out%observation%actual_surface,f,heat_policy,heat)
  call inspect_trial_surface_gas63(heat,out%observation%surface,candidate)
  out%observation%heat_status=out%observation%surface%status
  out%observation%status=FS87_HEAT
  if(.not.out%observation%surface%available.or.out%observation%heat_status/=SG63_OK)return
  ! Generic63 forms new stock from the actual faces. Keep the actual Reference
  ! endpoint independent and require their local representation difference to
  ! fit the unchanged subbudget; never infer or alter a missing face.
  call inspect_surface_gas63(c%thermal,candidate,ready,generation,time,surface,t,water,theta,origins,exterior)
  out%observation%status=FS87_BINDING;if(.not.ready)return
  out%observation%hydraulic_thermal_inventory_error=10*real(c%geometry%dz,real128)* &
   (real(theta,real128)-real(r%candidate_state%water_content,real128))
  if(any(abs(out%observation%hydraulic_thermal_inventory_error)>ML/16))return
  out%observation%status=FS87_HEAT
  call observe_surface_gas63_child(heat,child,k);if(k/=SG63_OK)return
  call inspect_trial_profile_gas62(child,k,ready,out%observation%heat_iterations, &
   out%observation%heat_attempts,out%observation%heat_evaluations,cell_status,root_calls, &
   out%observation%interface_error,out%observation%cumulative_residual,out%observation%energy_exterior_increment, &
   used,cu,cf,child_candidate,out%observation%caloric,binding,leaves,out%observation%ledgers)
  if(.not.ready.or.k/=PG62_OK)return
  out%before=s;out%candidate=s
  call commit_surface_gas63(c%thermal,out%candidate%thermal,heat,k);if(k/=SG63_OK)return
  out%observation%status=FS87_BINDING
  call derive_heads87(c,out%candidate%thermal,out%candidate%head,out%candidate%reference_head,out%candidate%ice,k)
  if(k/=FS87_OK)return
  if(.not.valid87(c,out%candidate))return
  out%observation%available=.true.;out%observation%status=FS87_OK
 end subroutine
 subroutine export_frozen_surface87(c,s,words,status)
  type(frozen_surface87_context_t),target,intent(in)::c
  type(frozen_surface87_state_t),intent(in)::s
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  integer(int64),allocatable::child(:)
  integer::k,m,n
  allocate(words(0));status=FS87_NATIVE;if(.not.valid87(c,s))return
  call export_surface_gas63(c%thermal,s%thermal,child,k);if(k/=SG63_OK)return
  m=size(c%material_image);n=c%n;deallocate(words);allocate(words(4+m+3*n+size(child)))
  words(1:4)=[MAGIC,1_int64,int(n,int64),int(m,int64)];words(5:4+m)=c%material_image
  words(5+m:4+m+3*n)=transfer([s%head,s%reference_head,s%ice],words(5+m:4+m+3*n))
  words(5+m+3*n:)=child;status=FS87_OK
 end subroutine
 subroutine import_frozen_surface87(c,words,s,status)
  type(frozen_surface87_context_t),target,intent(in)::c
  integer(int64),intent(in)::words(:)
  type(frozen_surface87_state_t),intent(inout)::s
  integer,intent(out)::status
  type(frozen_surface87_state_t)::v
  real(real64),allocatable::physical(:)
  integer::m,n,k
  status=FS87_NATIVE;if(.not.c%ready)return
  m=size(c%material_image);n=c%n
  if(size(words)/=4+m+3*n+surface_gas63_words(c%thermal))return
  if(any(words(1:4)/=[MAGIC,1_int64,int(n,int64),int(m,int64)]))return
  if(any(words(5:4+m)/=c%material_image))return
  physical=transfer(words(5+m:4+m+3*n),spread(0d0,1,3*n))
  v%head=physical(:n);v%reference_head=physical(n+1:2*n);v%ice=physical(2*n+1:);v%material_image=c%material_image
  call import_surface_gas63(c%thermal,words(5+m+3*n:),v%thermal,k);if(k/=SG63_OK)return
  if(.not.valid87(c,v))return
  s=v;status=FS87_OK
 end subroutine
 subroutine commit_frozen_surface87(c,s,trial,status)
  type(frozen_surface87_context_t),target,intent(in)::c
  type(frozen_surface87_state_t),intent(inout)::s
  type(frozen_surface87_trial_t),intent(in)::trial
  integer,intent(out)::status
  integer(int64),allocatable::actual(:),before(:),candidate(:)
  integer::k
  status=FS87_STATE;if(.not.trial%observation%available.or.trial%observation%status/=FS87_OK)return
  call export_frozen_surface87(c,s,actual,k);if(k/=FS87_OK)return
  call export_frozen_surface87(c,trial%before,before,k);if(k/=FS87_OK)return
  if(size(actual)/=size(before))return
  if(any(actual/=before))return
  call export_frozen_surface87(c,trial%candidate,candidate,k);if(k/=FS87_OK)return
  s=trial%candidate;status=FS87_OK
 end subroutine
 subroutine inspect_frozen_surface87(c,s,ready,generation,time,head,reference_head,ice,t,theta,surface,origins,exterior)
  type(frozen_surface87_context_t),target,intent(in)::c
  type(frozen_surface87_state_t),intent(in)::s
  logical,intent(out)::ready
  integer(int64),intent(out)::generation
  real(real64),intent(out)::time
  real(real64),allocatable,intent(out)::head(:),reference_head(:),ice(:),t(:),theta(:)
  type(open_water33_state_t),intent(out)::surface
  real(real128),intent(out)::origins(3),exterior(3)
  real(real64),allocatable::water(:)
  ready=valid87(c,s);generation=0;time=0;exterior=0;origins=0;surface=open_water33_state_t()
  allocate(head(0),reference_head(0),ice(0),t(0),theta(0));if(.not.ready)return
  call inspect_surface_gas63(c%thermal,s%thermal,ready,generation,time,surface,t,water,theta,origins,exterior)
  head=s%head;reference_head=s%reference_head;ice=s%ice
 end subroutine
 subroutine inspect_trial_frozen_surface87(trial,observation,candidate)
  type(frozen_surface87_trial_t),intent(in)::trial
  type(frozen_surface87_observation_t),intent(out)::observation
  type(frozen_surface87_state_t),intent(out)::candidate
  observation=trial%observation;candidate=trial%candidate
 end subroutine
end module

program coupled_surface_driver87
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_profile_gas_soil_energy62
 use mod_surface_gas_energy63
 use mod_open_water_phase33,only:open_water33_state_t
 use fixture_frozen_surface87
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
 type(frozen_surface87_context_t),target::c
 type(frozen_surface87_state_t)::s,candidate,pristine,refused
 type(frozen_surface87_trial_t)::trial,badtrial,retry
 type(frozen_surface87_observation_t)::o,bado,ro
 type(open_water33_state_t)::surface
 real(real64),allocatable::coeff(:,:),heads(:),refs(:),ice(:),t(:),theta(:),v(:),k(:),cap(:),dk(:)
 real(real128)::origins(3),exterior(3)
 real(real128)::actual_seconds
 real(real64),parameter::dt=1e-3_real64,heats(3)=[500d0,-200d0,300d0],sw(3)=[1d0,2d0,.5d0],rain(3)=[.1d0,100d0,.1d0],pond_evap(3)=[.0001d0,.0002d0,.0001d0]
 real(real64)::time
 integer(int64)::generation
 integer(int64),allocatable::before(:),after(:),accepted(:),direct(:),damaged(:),old_policy_frame(:)
 integer::j,step,first,last,status,u,code,at,file_bytes
 logical::ready
 character(64),parameter::identity='8721872187218721872187218721872187218721872187218721872187218721'
 character(64),parameter::soil_id='8755875587558755875587558755875587558755875587558755875587558755'
 character(1024)::checkpoint
 character(16)::mode,arg,stem,scenario
 call get_command_argument(1,scenario);call get_command_argument(2,mode);call get_command_argument(3,checkpoint)
 if(trim(scenario)/='frozen'.and.trim(scenario)/='mixed')error stop 'unselected scenario'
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
 p%known=.true.;p%owner='RESEARCH_DYNAMIC_LIQUID_SKIN_FROZEN_REFERENCE87';p%soil=material
 p%surface_conductance=2;p%retention=0;p%albedo=.2d0;p%emissivity=.95d0
 p%sigma=5.670374419e-8_real64;p%air_contact_W_m2_K=5;p%seconds_per_time_unit=86400
 p%interior_conductance=spread(.02d0,1,n-1)
 p%surface%available=.true.;p%surface%owner=p%owner;p%surface%ice_cp=2100
 p%surface%tmin=-20;p%surface%tmax=20
 si%known=.true.;si%owner=p%owner;si%soil=initial
 si%surface%water%liquid=1;si%surface%water%temperature=5;si%surface%temperature_available=.true.
 call create_frozen_surface87(geometry,hydraulic,p,si,7d0,.1d0,.001d0,1d0,identity,soil_id,c,status)
 write(*,*)'CONSTRUCTOR',status;if(status/=FS87_OK)error stop 'bare context'
 call seed_frozen_surface87(c,s,status);if(status/=FS87_OK)error stop 'bare seed'
 if(trim(mode)=='reject-old')then
  inquire(file=trim(checkpoint),size=file_bytes)
  if(file_bytes<=0.or.mod(file_bytes,8)/=0)error stop 'invalid old policy fixture bytes'
  allocate(old_policy_frame(file_bytes/8))
  open(newunit=u,file=trim(checkpoint),access='stream',form='unformatted',status='old');read(u)old_policy_frame;close(u)
  call export_frozen_surface87(c,s,before,status);if(status/=FS87_OK)error stop 'policy initial export'
  call import_frozen_surface87(c,old_policy_frame,s,status);if(status==FS87_OK)error stop 'old warm ghost policy accepted'
  call export_frozen_surface87(c,s,after,status);if(status/=FS87_OK.or.any(before/=after))error stop 'old policy mutated state'
  write(*,*)'OLD_POLICY_FRAME_REFUSED_WITHOUT_MODEL',file_bytes/8,size(before),0
  goto 999
 endif
 first=1;last=3 ! Prospectively contracted persistent continuation
 if(trim(mode)=='cold')then
  call get_command_argument(4,arg);read(arg,*)first;last=first
  call export_frozen_surface87(c,s,before,status)
  open(newunit=u,file=trim(checkpoint),access='stream',form='unformatted',status='old');read(u)before;close(u)
  call import_frozen_surface87(c,before,s,status);if(status/=FS87_OK)error stop 'own cold import'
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
 f%rain_temperature=10;f%rain_temperature_known=.true.
 f%bottom_conduction=0;f%bottom_conduction_known=.true.
 f%bottom_temperature=0;f%bottom_temperature_known=.false.
 allocate(f%soil_heat(n),f%soil_source_temperature(n),f%gas_source_temperature(n), &
  f%soil_heat_known(n),f%soil_source_known(n),f%gas_source_known(n))
 f%soil_heat_known=.true.;f%soil_source_known=.true.;f%gas_source_known=.true.
 f%soil_source_temperature=0;f%gas_source_temperature=-.02d0
 do step=first,last
  write(stem,'(a,i0)')'step',step
  call export_frozen_surface87(c,s,before,status);if(status/=FS87_OK)error stop 'before export'
  call save(trim(stem)//'-before.bin',before)
  call inspect_frozen_surface87(c,s,ready,generation,time,heads,refs,ice,t,theta,surface,origins,exterior)
  if(.not.ready.or.ice(1)<=0)error stop 'missing frozen top cell'
  write(*,*)'STEP',step,n,generation
  write(*,'(a,1x,a)')'SCENARIO',trim(scenario)
  call bits('RAIN_POND_EVAPORATION_RATES_CM_DAY',[rain(step),pond_evap(step)]);call bits('DT',[dt]);call bits('HEAD0',heads);call bits('REFERENCE0',refs);call bits('ICE0',ice)
  call bits('T0',t);call bits('THETA0',theta);call quads('GLOBAL_ORIGINS',origins);call quads('GLOBAL_EXTERIOR0',exterior)
  actual_seconds=(real(time+dt,real128)-real(time,real128))*86400
  f%soil_heat=heats(step);f%shortwave=real(real(sw(step),real128)*actual_seconds,real64)
  f%longwave_down=real(310._real128*actual_seconds,real64)
  call bits('ATMOSPHERE_RATES_W_M2',[sw(step),310d0])
  call quads('ACTUAL_DURATION_SECONDS',[actual_seconds])
  call bits('ATMOSPHERE_FORCING',[f%shortwave,f%longwave_down,f%air_temperature])
  call trial_frozen_surface87(c,s,dt,rain(step),pond_evap(step),f,wp,hp,trial,check_binding=trim(mode)=='hot'.and.step==2)
  call inspect_trial_frozen_surface87(trial,o,candidate)
  write(*,*)'STATUS',o%status,o%water_status,o%packet_status,o%heat_status,o%heat_iterations,o%heat_evaluations
  write(*,*)'PARENT_DIAGNOSTIC',o%surface%status,o%surface%soil_status,o%surface%iterations
  if(.not.o%available.or.o%status/=FS87_OK)error stop 'bare cold coupled trial'
  call export_frozen_surface87(c,s,after,status);if(any(after/=before))error stop 'trial mutated committed state'
  if(trim(mode)=='hot'.and.step==2)then
   ! Independent malformed mass-owner/rate probes never enter a physical solve.
   badf=f;badf%evaporation=.001d0
   call trial_frozen_surface87(c,s,dt,rain(step),pond_evap(step),badf,wp,hp,badtrial)
   call inspect_trial_frozen_surface87(badtrial,bado,refused)
   if(bado%available.or.bado%status/=FS87_INPUT.or.bado%water_status/=SW_SOLVE_NOT_RUN)error stop 'duplicate evaporation owner accepted'
   call commit_frozen_surface87(c,s,badtrial,status);if(status==FS87_OK)error stop 'duplicate owner committed'
   call export_frozen_surface87(c,s,after,status);if(any(after/=before))error stop 'duplicate owner mutated state'
   call trial_frozen_surface87(c,s,dt,-rain(step),pond_evap(step),f,wp,hp,badtrial)
   call inspect_trial_frozen_surface87(badtrial,bado,refused)
   if(bado%available.or.bado%status/=FS87_INPUT.or.bado%water_status/=SW_SOLVE_NOT_RUN)error stop 'negative evaporation accepted'
   call commit_frozen_surface87(c,s,badtrial,status);if(status==FS87_OK)error stop 'negative rate committed'
   call export_frozen_surface87(c,s,after,status);if(any(after/=before))error stop 'negative rate mutated state'
   call trial_frozen_surface87(c,s,dt,ieee_value(dt,ieee_quiet_nan),pond_evap(step),f,wp,hp,badtrial)
   call inspect_trial_frozen_surface87(badtrial,bado,refused)
   if(bado%available.or.bado%status/=FS87_INPUT.or.bado%water_status/=SW_SOLVE_NOT_RUN)error stop 'nonfinite evaporation accepted'
   call commit_frozen_surface87(c,s,badtrial,status);if(status==FS87_OK)error stop 'nonfinite rate committed'
   call export_frozen_surface87(c,s,after,status);if(any(after/=before))error stop 'nonfinite rate mutated state'
   write(*,*)'DUPLICATE_OWNER_NEGATIVE_NONFINITE_RATE_REFUSALS',3
   badwp=wp;badwp%max_iterations=1
   call trial_frozen_surface87(c,s,dt,rain(step),pond_evap(step),f,badwp,hp,badtrial)
   call inspect_trial_frozen_surface87(badtrial,bado,refused)
   write(*,*)'ACTUAL_ONE_NEWTON_OUTCOME',bado%status,bado%water_status,merge(1,0,bado%available)
   if(.not.bado%available)then
    if(bado%status/=FS87_WATER.or.bado%water_status==SW_SOLVE_CONVERGED)error stop 'unexpected single Newton outcome'
    call commit_frozen_surface87(c,s,badtrial,status);if(status==FS87_OK)error stop 'water refusal committed'
   endif
   call export_frozen_surface87(c,s,after,status);if(any(after/=before))error stop 'single Newton probe mutated state'
   badhp=hp;badhp%max_iterations=1
   call trial_frozen_surface87(c,s,dt,rain(step),pond_evap(step),f,wp,badhp,badtrial)
   call inspect_trial_frozen_surface87(badtrial,bado,refused)
   if(bado%available.or.bado%status/=FS87_HEAT.or.bado%water_status/=SW_SOLVE_CONVERGED)error stop 'outer heat refusal absent'
   call commit_frozen_surface87(c,s,badtrial,status);if(status==FS87_OK)error stop 'heat refusal committed'
   call export_frozen_surface87(c,s,after,status);if(any(after/=before))error stop 'heat refusal mutated state'
   write(*,*)'ACTUAL_OUTER_HEAT_REFUSAL',bado%status,bado%heat_status,bado%surface%iterations
   if(maxval(o%surface%active_soil%source_in(2,:))>0)then
   badf=f;badf%gas_source_known=.false.
   call trial_frozen_surface87(c,s,dt,rain(step),pond_evap(step),badf,wp,hp,badtrial)
   call inspect_trial_frozen_surface87(badtrial,bado,refused)
   if(bado%available.or.bado%water_status/=SW_SOLVE_CONVERGED.or.bado%status/=FS87_HEAT.or. &
    bado%surface%soil_status/=PG62_WATER)error stop 'late actual gas donor refusal absent'
   call commit_frozen_surface87(c,s,badtrial,status);if(status==FS87_OK)error stop 'gas refusal committed'
   call export_frozen_surface87(c,s,after,status);if(any(after/=before))error stop 'gas refusal mutated state'
   write(*,*)'ACTUAL_ACTIVE_GAS_DONOR_REFUSAL',bado%status,bado%heat_status,bado%surface%soil_status
   else
    write(*,*)'INCOMING_GAS_DONOR_PROBE_NOT_SELECTED_NO_ACTIVE_INCOMING_GAS'
   endif
   call trial_frozen_surface87(c,s,dt,rain(step),pond_evap(step),f,wp,hp,retry)
   call inspect_trial_frozen_surface87(retry,ro,pristine);if(.not.ro%available)error stop 'direct retry refused'
   call export_frozen_surface87(c,pristine,direct,status)
   call export_frozen_surface87(c,candidate,accepted,status);if(any(direct/=accepted))error stop 'retry differs'
   write(*,*)'EXACT_DIRECT_RETRY_AFTER_SELECTED_REFUSALS',bado%status,bado%heat_status,bado%surface%soil_status
  endif
  call bits('WATER_HEAD1',o%water%head_end_cm);call bits('WATER_THETA1',o%water%theta_end)
  write(*,*)'ACTUAL_SAME_SOLVE_ROOT_POINT_BINDING_REFUSALS',o%same_solve_binding_refusals
  write(*,*)'ACTUAL_SAME_SOLVE_BINDING_STATUSES',o%binding_refusal_statuses
  call bits('ROOT_REQUEST_RATE',o%requested_root_rate)
  call bits('NATIVE_ROOT_PROVIDER_RATE',o%native_root_rate)
  call bits('ACTUAL_ROOT_SINK_MASS',o%water%root_sink_kg_m2)
  write(*,*)'ACTUAL_CLOSED81_85_COMBINED_REFUSALS',o%closed81_root_status,o%closed85_surface_status
  call bits('FACE',o%water%face_kg_m2);call bits('KMEAN',o%water%actual_kmean_cm_day);call bits('GRADIENT',o%water%actual_head_gradient)
  call quads('LOCAL_WATER',o%water%local_mass_kg_m2);call quads('NATIVE_LOCAL_WATER',o%water%native_local_mass_kg_m2)
  call quads('HYDRAULIC_THERMAL_INVENTORY_ERROR',o%hydraulic_thermal_inventory_error)
  call bits('CALORIC_T0',o%caloric%t0);call bits('CALORIC_T1',o%caloric%t1);call bits('CALORIC_SOLID',o%caloric%solid)
  call bits('CALORIC_M0',reshape(o%caloric%m0,[3*n]));call bits('CALORIC_M1',reshape(o%caloric%m1,[3*n]))
  call bits('CALORIC_FACE',reshape(o%caloric%face,[3*(n+1)]))
  call bits('CALORIC_SOURCE_IN',reshape(o%caloric%source_in,[3*n]));call bits('CALORIC_SOURCE_OUT',reshape(o%caloric%source_out,[3*n]))
  call bits('CALORIC_SOURCE_T',reshape(o%caloric%source_t,[3*n]));call bits('CALORIC_BOUNDARY_T',reshape(o%caloric%boundary_t,[6]))
  call bits('CALORIC_CONDUCTION',o%caloric%conduction);call bits('CALORIC_HEAT',o%caloric%heat)
  call bits('ACTUAL_SURFACE_MASS',[o%actual_surface%pond0_kg_m2,o%actual_surface%pond1_kg_m2, &
   o%actual_surface%rain_kg_m2,o%actual_surface%infiltration_kg_m2,o%actual_surface%bare_evaporation_kg_m2, &
   o%actual_surface%pond_evaporation_kg_m2,o%actual_surface%runoff_kg_m2])
  call bits('ACTUAL_SURFACE_NATIVE',[o%actual_surface%dt_day,o%actual_surface%pond0_cm,o%actual_surface%pond1_cm, &
   o%actual_surface%qtop_cm_day,o%actual_surface%rain_cm_day,o%actual_surface%pond_evaporation_cm_day,o%actual_surface%runoff_cm])
  call quads('ACTUAL_SURFACE_MASS_RESIDUAL',[o%actual_surface%surface_mass_residual_kg_m2])
  call bits('RAIN_TEMPERATURE',[f%rain_temperature])
  call bits('SKIN_T',[o%surface%surface_temperature_used])
  call quads('ATMOSPHERE_PARTS',o%surface%atmosphere_parts);call quads('ATMOSPHERE_HEAT',[o%surface%atmosphere])
  call quads('SKIN_CONTACT',[o%surface%contact]);call quads('SKIN_INTERFACE',[o%surface%contact_residual, &
   o%surface%atmosphere_residual,o%surface%skin_residual,o%surface%interface_error])
  call quads('GLOBAL_INCREMENT',[o%surface%exterior_increment,o%surface%water_increment,o%surface%gas_increment])
  do j=1,n
   write(*,*)'CELL',j
   call bits('U0',o%ledgers(j)%u0);call bits('U1',o%ledgers(j)%u1);call bits('NET',o%ledgers(j)%net_energy)
  enddo
  call commit_frozen_surface87(c,s,trial,status);if(status/=FS87_OK)error stop 'commit rejected'
  call export_frozen_surface87(c,s,accepted,status);call save(trim(stem)//'-accepted.bin',accepted)
  call commit_frozen_surface87(c,s,trial,status);if(status==FS87_OK)error stop 'stale commit accepted'
  call export_frozen_surface87(c,s,after,status);if(any(after/=accepted))error stop 'stale changed state'
  do j=1,3
   damaged=accepted
   if(j==1)at=5
   if(j==2)at=5+18+67*n
   if(j==3)at=size(damaged)
   damaged(at)=ieor(damaged(at),shiftl(1_int64,50))
   call import_frozen_surface87(c,damaged,s,status);if(status==FS87_OK)error stop 'forged frame accepted'
   call export_frozen_surface87(c,s,after,status);if(any(after/=accepted))error stop 'bad import mutated state'
  enddo
  call inspect_frozen_surface87(c,s,ready,generation,time,heads,refs,ice,t,theta,surface,origins,exterior)
  call bits('HEAD1',heads);call bits('REFERENCE1',refs);call bits('ICE1',ice);call bits('T1',t);call bits('THETA1',theta)
  call bits('SURFACE_MASS',[surface%water%liquid,surface%water%ice,surface%water%temperature])
  write(*,*)'SURFACE_T_AVAILABLE',surface%temperature_available
  call quads('GLOBAL_EXTERIOR1',exterior);write(*,*)'STALE_AND_FORGED_REFUSALS',1,3
 enddo
999 continue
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
