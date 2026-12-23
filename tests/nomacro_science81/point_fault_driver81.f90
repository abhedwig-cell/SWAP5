! Fault injection only. This is not a new qualified constitutive law.
module point_fault_fixture81
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_frozen_liquid_hydraulics75
 use mod_b110_dynamic_top_boundary_provider,only:B110_DYN_TOP_ATMOSPHERIC_HEAD_CM
 implicit none
 type,extends(frozen_liquid75_provider_t)::ghost_fault_law81_t
  real(real64)::fault_atmospheric=0,fault_saturated=0
 contains
  procedure::evaluate_point_conductivity=>fault_point81
 end type
contains
 subroutine fault_point81(self,node_index,pressure_head,water_content,conductivity,available)
  class(ghost_fault_law81_t),intent(in)::self
  integer,intent(in)::node_index
  real(real64),intent(in)::pressure_head,water_content
  real(real64),intent(out)::conductivity
  logical,intent(out)::available
  if(pressure_head==B110_DYN_TOP_ATMOSPHERIC_HEAD_CM)then
   conductivity=self%fault_atmospheric;available=ieee_is_finite(conductivity)
  elseif(pressure_head==0d0)then
   conductivity=self%fault_saturated;available=ieee_is_finite(conductivity)
  else
   call self%frozen_liquid75_provider_t%evaluate_point_conductivity(node_index,pressure_head,water_content,conductivity,available)
  endif
 end subroutine
end module

program point_fault_driver81
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use solute_column_context,only:initialize_column_context
 use point_fault_fixture81,only:ghost_fault_law81_t
 use MOD_grid,only:z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_DYNAMIC_PROVIDER
 use mod_reference_richards_legacy_binding
 use mod_b110_default_mvg_provider
 use mod_frozen_liquid_hydraulics75
 use mod_b110_source_sink_provider
 use mod_b110_dynamic_top_boundary_solver_adapter
 use mod_water_energy_observation66
 use mod_surface_water_observation71
 use mod_reference_water_energy_observer66,only:observe_reference_water_energy71,observe_reference_water_energy75,observe_reference_water_energy81
 implicit none
 type(soil_water_parameter_set_t),target::geometry
 type(b110_default_mvg_parameters_t),target::hydraulic,alternate
 type(frozen_liquid75_provider_t),target::hyd,wrong_hyd
 type(b110_source_sink_provider_t),target::sources
 type(point_law_dynamic_top81_provider_t),target::top,wrong_top,fault_top(2)
 type(ghost_fault_law81_t)::fault_law(2)
 type(b110_dynamic_top_boundary_solver_provider_t),target::warm_top
 type(reference_richards_legacy_solver_t)::solver
 type(reference_richards_legacy_workspace_t)::workspace
 type(soil_water_solve_request_t)::q
 type(soil_water_solve_result_t)::r
 type(water_energy_packet66_t)::packet
 type(surface_water71_t)::surface
 real(real64),allocatable,target::drain(:,:),irrigation(:),root(:)
 real(real64),allocatable::coeff(:,:),depth(:),head(:),theta(:),k(:),cap(:),dk(:)
 integer(int64),allocatable::before(:),after(:)
 real(real64),parameter::dt=1d-4
 real(real64)::p0,rain,bare,pond_evap,pmax,rsro,saved,nan
 real(real64),allocatable::ice(:)
 integer::old71_status,old75_status
 logical::point_ready
 real(real64)::point_atmospheric,point_saturated
 integer::grid,n,i,j,status,calls,positive=0,negative=0
 character(16)::grid_arg
 call get_command_argument(1,grid_arg);read(grid_arg,*)n
 if(n/=2)error stop 'isolated point fault probe requires N2'
 nan=ieee_value(0d0,ieee_quiet_nan)
 write(*,'(a)')'SCIENCE81_ISOLATED_ATMOSPHERIC_AND_SATURATED_GHOST_FAULTS_V1'
  allocate(coeff(24,n),depth(n),head(n),theta(n),k(n),cap(n),dk(n),drain(1,n),irrigation(n),root(n))
  depth=10;depth(2:n:2)=20;head=-100;coeff=0
  ! Literal71 hydraulic material; a declared fixed-ice snapshot selects the new interface.
  do j=1,n
   coeff(1,j)=.02d0;coeff(2,j)=.427494d0;coeff(3,j)=31.225016d0
   coeff(4,j)=.021659d0;coeff(5,j)=.98087d0;coeff(6,j)=1.734737d0
   coeff(7,j)=1-1/coeff(6,j);coeff(8,j)=coeff(4,j);coeff(10,j)=coeff(3,j)
   coeff(11,j)=.999d0;coeff(12,j)=.99d0*coeff(3,j);coeff(22,j)=-1e6;coeff(23,j)=1e-12
  enddo
  call initialize_column_context(depth)
  geometry%active_nodes=n;geometry%parameter_set_id=int(7100+n,int64)
  geometry%z=z;geometry%dz=dz;geometry%node_distance=disnod(1:n)
  call initialize_b110_default_mvg_parameters(hydraulic,coeff)
  allocate(ice(n));ice=.01d0;ice(2:n:2)=.02d0
  call bind_frozen_liquid75(hyd,hydraulic,dt,ice,2d0,status)
  if(status/=FH75_OK)error stop 'frozen provider'
  alternate=hydraulic
  call hyd%evaluate(head,theta,k,cap,dk)
  drain=0;irrigation=0;root=0;call bind_b110_source_sink_provider(sources,drain,irrigation,root)
  do i=1,1
   p0=0;rain=1;bare=0;pond_evap=0;pmax=.1d0;rsro=.01d0
   select case(i)
   case(2);p0=.1d0
   case(3);p0=.1d0;pond_evap=.1d0
   case(4);p0=.2d0;rain=100;pmax=.001d0;rsro=.001d0
   case(5);rain=0;bare=.1d0
   case(6);rain=0
   end select
   q=soil_water_solve_request_t();q%parameters=>geometry;q%base_state%active_nodes=n
   q%base_state%pressure_head=head;q%base_state%water_content=theta
   q%base_state%ponding_depth=p0;q%base_state%groundwater_level=-200
   q%boundary%top_mode=FSI_TOP_MODE_DYNAMIC_PROVIDER;q%boundary%bottom_mode=2;q%boundary%bottom_flux=0
   q%physical%macropore_active=.false.;q%step_duration=dt
   q%numerical%max_iterations=64;q%numerical%max_backtracking=24
   q%numerical%conductivity_implicit_mode=0;q%numerical%conductivity_mean_method=1
   q%numerical%compartment_balance_tolerance=1d-10;q%numerical%total_balance_tolerance=1d-10
   q%numerical%head_abs_tolerance=1d-13;q%numerical%head_rel_tolerance=1d-13
   q%numerical%ponding_tolerance=1d-13;q%numerical%min_step_duration=1d-12
   call bind_point_law_dynamic_top81(top,geometry,hydraulic,hyd,theta(1),1,p0,dt, &
    rain,0d0,0d0,0d0,bare,pond_evap,pmax,rsro,1d0,k(1),status)
   if(status/=POINT81_OK)error stop 'point boundary bind'
   call bind_frozen_liquid75(wrong_hyd,hydraulic,dt,ice,0d0,status)
   if(status/=FH75_OK)error stop 'wrong ghost probe provider'
   call bind_point_law_dynamic_top81(wrong_top,geometry,hydraulic,wrong_hyd,theta(1),1,p0,dt, &
    rain,0d0,0d0,0d0,bare,pond_evap,pmax,rsro,1d0,k(1),status)
   if(status/=POINT81_OK)error stop 'wrong ghost probe bind'
   call bind_b110_dynamic_top_boundary_solver_provider(warm_top,geometry,hydraulic,1,p0,dt, &
    rain,0d0,0d0,0d0,bare,pond_evap,pmax,rsro,1d0,k(1))
   q%evaluation%constitutive=>hyd;q%evaluation%source_sink=>sources;q%evaluation%dynamic_top_boundary=>top
   call solver%solve(q,workspace,r)
   write(*,'(a,2(1x,i0))')'CASE',n,i
   write(*,'(a,2(1x,i0))')'SOLVE',r%status,r%diagnostics%headcalc_calls
   if(r%status/=SW_SOLVE_CONVERGED.or.r%diagnostics%headcalc_calls<1)error stop 'native water refused'
   calls=workspace%legacy_worker%diagnostics%headcalc_calls
   call observe_reference_water_energy71(q,r,workspace,packet,surface,old71_status)
   if(old71_status==WE66_OK.or.packet%ready.or.surface%ready)error stop 'closed71 accepted frozen'
   call observe_reference_water_energy75(q,r,workspace,packet,old75_status)
   if(old75_status==WE66_OK.or.packet%ready)error stop 'closed75 accepted dynamic'
   write(*,'(a,2(1x,i0))')'OLD_GUARD_REFUSALS',old71_status,old75_status
   before=transfer([q%base_state%pressure_head,q%base_state%water_content,r%candidate_state%pressure_head, &
    r%candidate_state%water_content,workspace%state_binding%h,workspace%state_binding%theta, &
    r%candidate_state%ponding_depth,r%top_flux,r%bottom_flux],0_int64,6*n+3)
   call observe_reference_water_energy81(q,r,workspace,packet,surface,status)
   after=transfer([q%base_state%pressure_head,q%base_state%water_content,r%candidate_state%pressure_head, &
    r%candidate_state%water_content,workspace%state_binding%h,workspace%state_binding%theta, &
    r%candidate_state%ponding_depth,r%top_flux,r%bottom_flux],0_int64,6*n+3)
   if(any(before/=after).or.workspace%legacy_worker%diagnostics%headcalc_calls/=calls)error stop 'observer changed physical data'
   write(*,'(a,1x,i0,2(1x,l1))')'OBSERVE',status,packet%ready,surface%ready
   if(status/=WE66_OK.or..not.packet%ready.or..not.surface%ready)error stop 'surface packet refused'
   call bits('FORCING',[dt,p0,rain,bare,pond_evap,pmax,rsro,1d0])
   call bits('ICE',ice);call bits('OMEGA_TOPK',[2d0,k(1)])
   call inspect_point_law_dynamic_top81(top,point_ready,point_atmospheric,point_saturated)
   if(.not.point_ready)error stop 'point trace unavailable'
   call bits('BOUNDARY_POINT_K',[point_atmospheric,point_saturated])
   write(*,'(a,1x,i0)')'SURFACE_REGIME',surface%regime
   call bits('HYDRAULIC',coeff(1:7,1))
   call bits('DZ',geometry%dz);call bits('DISTANCE',geometry%node_distance)
   call bits('HEAD0',q%base_state%pressure_head);call bits('THETA0',q%base_state%water_content)
   call bits('HEAD1',r%candidate_state%pressure_head);call bits('THETA1',r%candidate_state%water_content)
   call bits('NATIVE_SURFACE',[surface%pond0_cm,surface%pond1_cm,surface%qtop_cm_day,r%bottom_flux,surface%rain_cm_day, &
    surface%bare_evaporation_cm_day,surface%pond_evaporation_cm_day,surface%runoff_cm])
   call bits('SURFACE_MASS',[surface%pond0_kg_m2,surface%pond1_kg_m2,surface%rain_kg_m2, &
    surface%infiltration_kg_m2,surface%bare_evaporation_kg_m2,surface%pond_evaporation_kg_m2,surface%runoff_kg_m2])
   call bits('FACE',packet%face_kg_m2);call bits('KMEAN',packet%actual_kmean_cm_day)
   call bits('GRADIENT',packet%actual_head_gradient)
   call bits('SOURCE',packet%source_kg_m2);call bits('SINK',packet%sink_kg_m2)
   call bits('NATIVE_RESIDUAL',workspace%richards%residual(1:n))
   write(*,'(a,*(1x,es46.35e4))')'LOCAL_MASS',packet%local_mass_kg_m2
   write(*,'(a,1x,es46.35e4)')'SURFACE_RESIDUAL',surface%surface_mass_residual_kg_m2
   positive=positive+1
   do j=1,14
    select case(j)
    case(1);workspace%gross_surface_sources_available=.false.
    case(2);saved=workspace%precipitation_rate_cm_day;workspace%precipitation_rate_cm_day=saved+1
    case(3);saved=workspace%precipitation_rate_cm_day;workspace%precipitation_rate_cm_day=nan
    case(4);workspace%converged_surface_result%status=SW_TOP_BOUNDARY_NOT_RUN
    case(5);saved=workspace%converged_surface_result%actual_top_flux;workspace%converged_surface_result%actual_top_flux=saved+1
    case(6);saved=workspace%converged_surface_result%candidate_ponding_depth;workspace%converged_surface_result%candidate_ponding_depth=saved+.001d0
    case(7);saved=workspace%converged_surface_result%ponded_water_evaporation;workspace%converged_surface_result%ponded_water_evaporation=saved+1
    case(8);saved=workspace%richards%source(1);workspace%richards%source(1)=saved+1
    case(9);saved=top%fixed_top_node_conductivity;top%fixed_top_node_conductivity=saved+1
    case(10);alternate=hydraulic;alternate%cofgen(3,1)=alternate%cofgen(3,1)+1;top%hydraulics=>alternate
    case(11);alternate=hydraulic;alternate%cofgen(3,1)=nan;top%hydraulics=>alternate
    case(12);saved=q%base_state%water_content(1);q%base_state%water_content(1)=saved+1d-6
    case(13);q%evaluation%dynamic_top_boundary=>wrong_top
    case(14);q%evaluation%dynamic_top_boundary=>warm_top
    end select
    call observe_reference_water_energy81(q,r,workspace,packet,surface,status)
    if(status==WE66_OK.or.packet%ready.or.surface%ready)error stop 'altered native witness accepted'
    if(workspace%legacy_worker%diagnostics%headcalc_calls/=calls)error stop 'observer called water'
    write(*,'(a,2(1x,i0))')'NEGATIVE_METADATA',j,status;negative=negative+1
    select case(j)
    case(1);workspace%gross_surface_sources_available=.true.
    case(2:3);workspace%precipitation_rate_cm_day=saved
    case(4);workspace%converged_surface_result%status=SW_TOP_BOUNDARY_AVAILABLE
    case(5);workspace%converged_surface_result%actual_top_flux=saved
    case(6);workspace%converged_surface_result%candidate_ponding_depth=saved
    case(7);workspace%converged_surface_result%ponded_water_evaporation=saved
    case(8);workspace%richards%source(1)=saved
    case(9);top%fixed_top_node_conductivity=saved
    case(10:11);top%hydraulics=>hydraulic
    case(12);q%base_state%water_content(1)=saved
    case(13:14);q%evaluation%dynamic_top_boundary=>top
    end select
   enddo
   do j=1,2
    call bind_frozen_liquid75(fault_law(j)%frozen_liquid75_provider_t,hydraulic,dt,ice,2d0,status)
    if(status/=FH75_OK)error stop 'fault parent bind'
    fault_law(j)%fault_atmospheric=point_atmospheric;fault_law(j)%fault_saturated=point_saturated
    if(j==1)fault_law(j)%fault_atmospheric=2*point_atmospheric
    if(j==2)fault_law(j)%fault_saturated=2*point_saturated
    call bind_point_law_dynamic_top81(fault_top(j),geometry,hydraulic,fault_law(j),theta(1),1,p0,dt, &
     rain,0d0,0d0,0d0,bare,pond_evap,pmax,rsro,1d0,k(1),status)
    if(status/=POINT81_OK)error stop 'isolated ghost fault constructor'
    q%evaluation%dynamic_top_boundary=>fault_top(j)
    call observe_reference_water_energy81(q,r,workspace,packet,surface,status)
    if(status/=WE66_ROUTE.or.packet%ready.or.surface%ready)error stop 'isolated ghost fault accepted'
    if(workspace%legacy_worker%diagnostics%headcalc_calls/=calls)error stop 'ghost fault observer called backend'
    write(*,'(a,2(1x,i0))')'ISOLATED_POINT_GHOST_REFUSAL',j,status;negative=negative+1
   enddo
   q%evaluation%dynamic_top_boundary=>top
   call observe_reference_water_energy81(q,r,workspace,packet,surface,status)
   if(status/=WE66_OK.or..not.packet%ready.or..not.surface%ready)error stop 'recovery observation failed'
   after=transfer([q%base_state%pressure_head,q%base_state%water_content,r%candidate_state%pressure_head, &
    r%candidate_state%water_content,workspace%state_binding%h,workspace%state_binding%theta, &
    r%candidate_state%ponding_depth,r%top_flux,r%bottom_flux],0_int64,6*n+3)
   if(any(before/=after))error stop 'isolated point fault mutated accepted witness'
   write(*,'(a,1x,i0)')'RECOVERED_NATIVE_WITNESS',status
   deallocate(before,after)
  enddo
  deallocate(coeff,depth,head,theta,k,cap,dk,drain,irrigation,root,ice)
 write(*,'(a,2(1x,i0))')'COMPLETE',positive,negative
contains
 subroutine bits(label,v)
  character(*),intent(in)::label
  real(real64),intent(in)::v(:)
  integer::j
  write(*,'(a)',advance='no')trim(label)
  do j=1,size(v)
   write(*,'(1x,z16.16)',advance='no')transfer(v(j),0_int64)
  enddo
  write(*,*)
 end subroutine
end program
