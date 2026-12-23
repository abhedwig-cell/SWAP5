! Experimental B2 bridge to actual PG62/SF57/E13 phase-energy owners.
! Water fields are TOTAL liquid-equivalent content; liquid/ice are diagnosed.
module mod_b2_winter_heat
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_water_solver_contract,only:soil_water_parameter_set_t
 use mod_b110_default_mvg_provider,only:b110_default_mvg_parameters_t
 use mod_soil_energy08,only:soil_energy08_request_t,soil_energy08_result_t,trial_soil_energy08
 use mod_profile_gas_soil_energy62
 use mod_soil_phase_inventory_binding56
 use mod_phase_energy13
 use mod_b2_newton_phase_heat
 implicit none
 private
 integer,parameter,public::B2_WH_OK=0,B2_WH_INPUT=1,B2_WH_PHASE=2,B2_WH_SOLVE=3
 ! Numerical workspace only. One caller-owned immutable interval, never restart.
 type,public::b2_winter_heat_origin_t
  private
  logical::ready=.false.
  integer(int64),allocatable::key(:)
  character(:),allocatable::identity
  real(real64)::tmin=0,tmax=0
  real(real64),allocatable::water0(:)
  type(profile_gas62_context_t)::context
  type(profile_gas62_state_t)::prior
  type(profile_gas62_prepared_prior_t)::prepared_prior
 end type
 type,public::b2_winter_heat_result_t
  integer::status=B2_WH_INPUT,native_status=0,iterations=0
  integer::solver_native_status=0
  integer,allocatable::cell_status(:),root_calls(:)
  logical::produced=.false.
  logical::initial_temperature_attempted=.false.,initial_temperature_accepted=.false.
  real(real64),allocatable::temperature_c(:),liquid_theta(:),ice_theta(:)
  type(phase_energy13_request_t)::caloric
  type(phase_energy13_result_t)::ledger
  real(real128)::water_residual=0,gas_residual=0,energy_residual=0
  real(real64),allocatable::solver_temperature(:),solver_step(:)
  real(real128),allocatable::solver_residual(:)
  real(real64)::solver_history(25)=0
 end type
 type,public::b2_ground_heat_probe_t
  logical::produced=.false.,phase_active=.false.
  integer::status=B2_WH_INPUT
  real(real64)::g_down_j_m2=0,top_liquid_down_j_m2=0
  real(real64),allocatable::temperature_c(:),liquid_theta(:),ice_theta(:)
  type(soil_energy08_result_t)::warm
  type(b2_winter_heat_result_t)::frozen
 end type
 public::trial_b2_winter_heat,probe_b2_ground_heat,clear_b2_winter_heat_origin,inspect_b2_winter_heat_origin
contains
 pure logical function valid_soil_phase_domain(domain)result(ok)
  real(real64),intent(in)::domain(:)
  ok=.false.
  if(size(domain)/=2)return
  if(.not.all(ieee_is_finite(domain)))return
  ok=domain(1)>=-50.and.domain(1)<0.and.domain(2)>0.and.domain(2)<=65
 end function
 ! Imposed actual surface T; full nonlinear thermal trial, never affine ice heat.
 ! Positive warm candidates use E08 without imposing SF57's bounded winter range.
 subroutine probe_b2_ground_heat(geometry,hydraulic,request,seconds,identity,skin_c,out,prepared_enabled,soil_phase_domain_c,origin_cache,initial_temperature_c)
  type(soil_water_parameter_set_t),intent(in)::geometry
  type(b110_default_mvg_parameters_t),intent(in)::hydraulic
  type(soil_energy08_request_t),intent(in)::request
  real(real64),intent(in)::seconds,skin_c
  character(*),intent(in)::identity
  type(b2_ground_heat_probe_t),intent(out)::out
  logical,intent(in),optional::prepared_enabled
  real(real64),intent(in),optional::soil_phase_domain_c(:)
  type(b2_winter_heat_origin_t),intent(inout),target,optional::origin_cache
  real(real64),intent(in),optional::initial_temperature_c(:)
  integer(int64),allocatable::origin_key(:)
  logical::origin_valid
  type(soil_energy08_request_t)::r
  integer::n
  out=b2_ground_heat_probe_t()
  if(present(soil_phase_domain_c))then
   if(.not.valid_soil_phase_domain(soil_phase_domain_c))return
  endif
  if(.not.ieee_is_finite(skin_c).or..not.ieee_is_finite(seconds).or.seconds<=0)return
  if(.not.allocated(request%temperature0).or..not.allocated(request%water1))return
  n=size(request%temperature0)
  if(n/=geometry%active_nodes.or.n<2)return
  if(present(origin_cache))then
   if(origin_cache%ready)then
    call make_heat_origin_key(geometry,hydraulic,request,seconds,soil_phase_domain_c,origin_key,origin_valid)
    if(.not.origin_valid)return
    if(.not.matches_heat_origin(origin_cache,origin_key,identity))return
   endif
  endif
  r=request;r%contact_t(1)=skin_c;r%contact_available(1)=.true.
  if(.not.allocated(r%water_face).or..not.allocated(r%gas_face))return
  if(size(r%water_face)/=n+1.or.size(r%gas_face)/=n+1)return
  if(r%water_face(1)>0)then
   r%water_boundary_t(1)=skin_c;r%water_boundary_available(1)=.true.
  endif
  if(r%gas_face(1)>0)then
   r%gas_boundary_t(1)=skin_c;r%gas_boundary_available(1)=.true.
  endif
  ! E08 is accepted only if its actual candidate and initial T are strictly warm.
  ! Thus no ice inventory is suppressed; the cold path remains PG62/SF57.
  if(all(r%temperature0>0))then
   r%phase_change_active=.false.;r%snow_active=.false.
   call trial_soil_energy08(r,out%warm)
   if(out%warm%produced)then
    if(all(out%warm%temperature>0))then
     out%temperature_c=out%warm%temperature;out%liquid_theta=r%water1
     allocate(out%ice_theta(n));out%ice_theta=0
     out%g_down_j_m2=out%warm%conductive_energy(1)*1d4
     out%top_liquid_down_j_m2=out%warm%water_energy(1)*1d4
     out%status=B2_WH_OK;out%produced=.true.;return
    endif
   endif
  endif
  call trial_b2_winter_heat(geometry,hydraulic,r,seconds,identity,out%frozen,prepared_enabled=prepared_enabled, &
   soil_phase_domain_c=soil_phase_domain_c,origin_cache=origin_cache,initial_temperature_c=initial_temperature_c)
  out%status=out%frozen%status
  if(.not.out%frozen%produced)return
  out%temperature_c=out%frozen%temperature_c;out%liquid_theta=out%frozen%liquid_theta;out%ice_theta=out%frozen%ice_theta
  out%phase_active=any(out%ice_theta>0).or.any(r%temperature0<=0)
  out%g_down_j_m2=out%frozen%caloric%conduction(1)
  out%top_liquid_down_j_m2=out%frozen%ledger%phase_energy_face(1,1)
  out%status=B2_WH_OK;out%produced=.true.
 end subroutine
 subroutine trial_b2_winter_heat(geometry,hydraulic,r,seconds,identity,out,reference_iteration,prepared_enabled,soil_phase_domain_c,origin_cache,adaptive_fd,initial_temperature_c)
  type(soil_water_parameter_set_t),intent(in)::geometry
  type(b110_default_mvg_parameters_t),intent(in)::hydraulic
  type(soil_energy08_request_t),intent(in)::r
  real(real64),intent(in)::seconds
  character(*),intent(in)::identity
  type(b2_winter_heat_result_t),intent(out)::out
  logical,intent(in),optional::reference_iteration
  logical,intent(in),optional::prepared_enabled
  real(real64),intent(in),optional::soil_phase_domain_c(:)
  type(b2_winter_heat_origin_t),intent(inout),target,optional::origin_cache
  integer(int64),allocatable::origin_key(:)
  logical::origin_valid,use_origin
  real(real64)::origin_tmin,origin_tmax
  type(profile_gas62_prepared_prior_t),target::local_prepared_prior
  type(profile_gas62_prepared_prior_t),pointer::active_prepared_prior
  type(profile_gas62_context_t),pointer::active_context
  type(profile_gas62_state_t),pointer::active_prior
  type(b2_newton_heat_result_t)::newton
  logical,intent(in),optional::adaptive_fd
  real(real64),intent(in),optional::initial_temperature_c(:)
  logical::use_initial_temperature
  type(profile_gas62_parameters_t)::p
  type(profile_gas62_initial_t)::initial
  type(profile_gas62_context_t),target::context
  type(profile_gas62_state_t),target::prior
  type(profile_gas62_state_t)::candidate
  type(profile_gas62_forcing_t)::f
  type(profile_gas62_numerics_t)::policy
  type(profile_gas62_trial_t)::trial
  type(soil_phase_binding56_result_t)::binding
  type(phase_energy13_request_t),allocatable::leaves(:)
  type(phase_energy13_result_t),allocatable::ledgers(:)
  real(real64),allocatable::used(:),cu(:),cf(:)
  integer,allocatable::cell_status(:),root_calls(:)
  real(real128)::interface_error,residuals(3),external
  integer::n,i,status,attempts,evaluations
  logical::available,use_old
  out=b2_winter_heat_result_t();n=geometry%active_nodes
  nullify(active_context,active_prior,active_prepared_prior)
  if(n<2.or.n>PG62_MAX_CELLS.or.hydraulic%active_nodes/=n)return
  if(.not.ieee_is_finite(seconds).or.seconds<=0)return
  if(.not.allocated(r%water0).or..not.allocated(r%water1).or..not.allocated(r%temperature0))return
  if(.not.allocated(r%material).or..not.allocated(r%dz))return
  if(size(r%material)/=n.or.size(r%dz)/=n.or.size(r%water0)/=n.or.size(r%water1)/=n.or.size(r%temperature0)/=n)return
  if(.not.allocated(geometry%dz).or..not.allocated(hydraulic%cofgen))return
  if(size(geometry%dz)/=n.or.size(hydraulic%cofgen,2)/=n)return
  if(any(r%dz/=geometry%dz))return
  if(r%vapor_active.or.r%macro_active.or.r%mechanical_active)return
  if(.not.allocated(r%conductance).or..not.allocated(r%water_face).or..not.allocated(r%gas_face))return
  if(size(r%conductance)/=n-1.or.size(r%water_face)/=n+1.or.size(r%gas_face)/=n+1)return
  if(.not.allocated(r%water_in).or..not.allocated(r%water_out).or..not.allocated(r%gas_in).or..not.allocated(r%gas_out))return
  if(.not.allocated(r%water_source_t).or..not.allocated(r%gas_source_t))return
  if(.not.allocated(r%water_source_available).or..not.allocated(r%gas_source_available))return
  if(any([size(r%water_in),size(r%water_out),size(r%gas_in),size(r%gas_out),size(r%water_source_t), &
   size(r%gas_source_t),size(r%water_source_available),size(r%gas_source_available)]/=n))return
  ! PG62 owns inversion of actual TOTAL theta to its unfrozen reference.
  ! An unrelated liquid-head inverse is neither needed nor a valid admission
  ! test for arbitrary accepted total-water inventories.
  use_origin=.false.
  if(present(origin_cache))then
   call make_heat_origin_key(geometry,hydraulic,r,seconds,soil_phase_domain_c,origin_key,origin_valid)
   if(.not.origin_valid)return
   if(origin_cache%ready)then
    if(.not.matches_heat_origin(origin_cache,origin_key,identity))return
    use_origin=.true.
   endif
  endif
  if(use_origin)then
   active_context=>origin_cache%context;active_prior=>origin_cache%prior
   active_prepared_prior=>origin_cache%prepared_prior
   origin_tmin=origin_cache%tmin;origin_tmax=origin_cache%tmax
   out%status=B2_WH_PHASE;out%native_status=PG62_OK
  else
  p%known=.true.;p%owner='B2_ACTUAL_TOTAL_WATER_AND_NATIVE_PHASE62'
  if(present(soil_phase_domain_c))then
   if(.not.valid_soil_phase_domain(soil_phase_domain_c))return
   p%extended_phase_domain=.true.
  endif
  allocate(p%material(n))
  do i=1,n
   if(.not.r%material(i)%ready())return
   if(r%material(i)%reference_temperature_c/=0d0.or.r%material(i)%liquid_heat_capacity_j_cm3_k/=4.18d0)return
   if(r%material(i)%theta_sat/=hydraulic%cofgen(2,i))return
   associate(m=>p%material(i),s=>p%material(i)%soil)
    s%known=.true.;s%owner='NATIVE_SF57_RIGID_PORE_FREEZING'
    s%theta_r=hydraulic%cofgen(1,i);s%theta_s=hydraulic%cofgen(2,i)
    s%alpha=100*hydraulic%cofgen(4,i);s%n=hydraulic%cofgen(6,i);s%m=hydraulic%cofgen(7,i)
    ! PG62 owns inversion of each actual theta to its unfrozen reference head.
    s%psi0=0;s%rho=1000;s%dz=r%dz(i)/100
    s%tm=273.15d0;s%g=9.81d0;s%latent=333580;s%water_cp=4180;s%ice_cp=2100
    s%background_capacity=r%material(i)%solid_heat_capacity_j_cm3_k*r%dz(i)*1d4
    s%tmin=-20;s%tmax=20
    if(present(soil_phase_domain_c))then
     s%tmin=soil_phase_domain_c(1);s%tmax=soil_phase_domain_c(2)
    endif
    m%gas_density=1.2d0;m%gas_cp=r%material(i)%gas_heat_capacity_j_cm3_k*1d6/1.2d0
    m%saturated_reference_known=.true.;m%saturated_reference=0
   end associate
  enddo
  initial%known=.true.;initial%owner='ACCEPTED_B2_WATER_TEMPERATURE';initial%time=0
  initial%temperature=r%temperature0;initial%theta=r%water0;initial%water=10*r%dz*r%water0
  out%status=B2_WH_PHASE
  call create_profile_gas62(p,initial,identity,context,status)
  out%native_status=status;if(status/=PG62_OK)return
  call seed_profile_gas62(context,prior,status);out%native_status=status;if(status/=PG62_OK)return
   active_context=>context;active_prior=>prior
   origin_tmin=p%material(1)%soil%tmin;origin_tmax=p%material(1)%soil%tmax
   if(present(origin_cache))then
    call prepare_profile_gas62_prior(context,prior,local_prepared_prior,status)
    out%native_status=status;if(status/=PG62_OK)return
    active_prepared_prior=>local_prepared_prior
   endif
  endif
  f%known=.true.;f%owner='ACTUAL_B2_ACCEPTED_WATER_FACE_AND_ROOT_RECEIPTS';f%conductance_known=.true.
  f%context=identity;f%generation=1;f%t0=0;f%t1=seconds
  if(use_origin)then
   f%water0=origin_cache%water0
  else
   f%water0=initial%water
  endif
  f%water1=10*r%dz*r%water1;f%theta0=r%water0;f%theta1=r%water1
  allocate(f%face(2,n+1),f%source_in(2,n),f%source_out(2,n),f%source_t(2,n),f%source_known(2,n))
  f%face(1,:)=10*r%water_face;f%face(2,:)=.012d0*r%gas_face
  f%source_in(1,:)=10*r%water_in;f%source_out(1,:)=10*r%water_out
  f%source_in(2,:)=.012d0*r%gas_in;f%source_out(2,:)=.012d0*r%gas_out
  f%source_t(1,:)=r%water_source_t;f%source_t(2,:)=r%gas_source_t
  f%source_known(1,:)=r%water_source_available;f%source_known(2,:)=r%gas_source_available
  f%boundary_t(1,:)=r%water_boundary_t;f%boundary_t(2,:)=r%gas_boundary_t
  f%boundary_known(1,:)=r%water_boundary_available;f%boundary_known(2,:)=r%gas_boundary_available
  f%conductance=r%conductance*1d4;f%heat=spread(0d0,1,n);f%heat_known=spread(.true.,1,n)
  f%boundary_heat=r%heat_into*1d4;f%boundary_heat_known=r%heat_available
  f%boundary_contact=r%contact*1d4;f%boundary_contact_t=r%contact_t;f%boundary_contact_known=r%contact_available
  out%status=B2_WH_SOLVE
  use_old=.false.
  if(present(reference_iteration))use_old=reference_iteration
  if(.not.use_old)then
   use_initial_temperature=.false.
   if(present(initial_temperature_c))then
    if(size(initial_temperature_c)==n)then
     if(all(ieee_is_finite(initial_temperature_c)))then
      use_initial_temperature=all(initial_temperature_c>=origin_tmin).and.all(initial_temperature_c<=origin_tmax)
     endif
    endif
   endif
   if(use_initial_temperature)then
    out%initial_temperature_attempted=.true.
    call solve_newton_from(initial_temperature_c)
    out%initial_temperature_accepted=newton%produced
    if(.not.newton%produced)call solve_newton_from(r%temperature0)
   else
    call solve_newton_from(r%temperature0)
   endif
   out%iterations=newton%iterations;out%native_status=newton%native_status
   out%solver_native_status=newton%native_status
   if(.not.newton%produced)then
    out%solver_history=newton%residual_history
    if(allocated(newton%last_temperature))out%solver_temperature=newton%last_temperature
    if(allocated(newton%last_step))out%solver_step=newton%last_step
    if(allocated(newton%residual))out%solver_residual=newton%residual
    out%native_status=9000+newton%status;return
   endif
   out%caloric=newton%caloric;out%ledger=newton%ledger
   out%temperature_c=out%caloric%t1
   out%ice_theta=out%caloric%m1(2,:)/(10*r%dz)
   ! Preserve the actual hydraulic total exactly across SI mass -> theta
   ! representation. Independent E13 masses/ledger remain untouched.
   out%liquid_theta=r%water1-out%ice_theta
   out%energy_residual=sum(newton%residual);out%water_residual=out%ledger%water_column;out%gas_residual=out%ledger%dry_gas_column
   out%status=B2_WH_OK;out%produced=.true.
   if(present(origin_cache).and..not.use_origin)call store_heat_origin(origin_cache,origin_key,identity, &
    context,prior,local_prepared_prior,initial%water,origin_tmin,origin_tmax)
   return
  endif
  policy%max_iterations=96;policy%relaxation=1d0
  call trial_profile_gas62(active_context,active_prior,f,policy,trial)
  call inspect_trial_profile_gas62(trial,status,available,out%iterations,attempts,evaluations,cell_status,root_calls, &
   interface_error,residuals,external,used,cu,cf,candidate,out%caloric,binding,leaves,ledgers)
  out%cell_status=cell_status;out%root_calls=root_calls
  out%native_status=status;if(.not.available.or.status/=PG62_OK)return
  call evaluate_phase_energy13(out%caloric,out%ledger)
  if(.not.out%ledger%admissible)return
  out%temperature_c=out%caloric%t1
  out%ice_theta=out%caloric%m1(2,:)/(10*r%dz)
  out%liquid_theta=r%water1-out%ice_theta
  out%energy_residual=residuals(1);out%water_residual=residuals(2);out%gas_residual=residuals(3)
  out%produced=.true.;out%status=B2_WH_OK
  if(present(origin_cache).and..not.use_origin)call store_heat_origin(origin_cache,origin_key,identity, &
   context,prior,local_prepared_prior,initial%water,origin_tmin,origin_tmax)
 contains
  ! Only the numerical initial iterate varies. The physical initial state,
  ! native SF0 context and complete forcing are the same in both attempts.
  subroutine solve_newton_from(guess)
   real(real64),intent(in)::guess(:)
   if(present(origin_cache))then
    call trial_b2_newton_phase_heat(active_context,active_prior,f,guess,origin_tmin,origin_tmax,newton, &
     prepared_enabled,prepared_prior=active_prepared_prior,adaptive_fd=adaptive_fd)
   else
    call trial_b2_newton_phase_heat(active_context,active_prior,f,guess,origin_tmin,origin_tmax,newton, &
     prepared_enabled,adaptive_fd=adaptive_fd)
   endif
  end subroutine
 end subroutine
 subroutine clear_b2_winter_heat_origin(cache)
  type(b2_winter_heat_origin_t),intent(out)::cache
  cache=b2_winter_heat_origin_t()
 end subroutine
 subroutine inspect_b2_winter_heat_origin(cache,available)
  type(b2_winter_heat_origin_t),intent(in)::cache
  logical,intent(out)::available
  available=cache%ready
 end subroutine
 subroutine make_heat_origin_key(g,h,r,seconds,domain,key,available)
  type(soil_water_parameter_set_t),intent(in)::g
  type(b110_default_mvg_parameters_t),intent(in)::h
  type(soil_energy08_request_t),intent(in)::r
  real(real64),intent(in)::seconds
  real(real64),intent(in),optional::domain(:)
  integer(int64),allocatable,intent(out)::key(:)
  logical,intent(out)::available
  real(real64),allocatable::values(:)
  real(real64)::lo,hi
  integer::i,n
  available=.false.;n=g%active_nodes
  if(n<2.or.h%active_nodes/=n.or..not.ieee_is_finite(seconds).or.seconds<=0)return
  if(.not.allocated(g%dz).or..not.allocated(h%cofgen))return
  if(.not.allocated(r%dz).or..not.allocated(r%material).or..not.allocated(r%water0).or..not.allocated(r%temperature0))return
  if(size(g%dz)/=n.or.size(h%cofgen,2)/=n.or.size(h%cofgen,1)<7)return
  if(any([size(r%dz),size(r%material),size(r%water0),size(r%temperature0)]/=n))return
  if(any(r%dz/=g%dz))return
  do i=1,n
   if(.not.r%material(i)%ready())return
   if(r%material(i)%reference_temperature_c/=0d0.or.r%material(i)%liquid_heat_capacity_j_cm3_k/=4.18d0)return
   if(r%material(i)%theta_sat/=h%cofgen(2,i))return
  enddo
  lo=-20;hi=20
  if(present(domain))then
   if(.not.valid_soil_phase_domain(domain))return
   lo=domain(1);hi=domain(2)
  endif
  values=[seconds,lo,hi,r%dz,r%water0,r%temperature0,reshape(h%cofgen,[size(h%cofgen)]), &
   (r%material(i)%theta_sat,r%material(i)%reference_temperature_c,r%material(i)%liquid_heat_capacity_j_cm3_k, &
    r%material(i)%solid_heat_capacity_j_cm3_k,r%material(i)%gas_heat_capacity_j_cm3_k,i=1,n)]
  if(any(.not.ieee_is_finite(values)))return
  key=[g%parameter_set_id,int(n,int64),int(size(h%cofgen,1),int64), &
   merge(1_int64,0_int64,present(domain)),transfer(values,[0_int64],size(values))]
  available=.true.
 end subroutine
 logical function matches_heat_origin(cache,key,identity)result(ok)
  type(b2_winter_heat_origin_t),intent(in)::cache
  integer(int64),intent(in)::key(:)
  character(*),intent(in)::identity
  ok=.false.
  if(.not.cache%ready.or..not.allocated(cache%key).or..not.allocated(cache%identity))return
  if(size(cache%key)/=size(key).or.len(cache%identity)/=len(identity))return
  if(cache%identity/=identity)return
  ok=all(cache%key==key)
 end function
 subroutine store_heat_origin(cache,key,identity,context,prior,prepared_prior,water0,tmin,tmax)
  type(b2_winter_heat_origin_t),intent(inout)::cache
  integer(int64),intent(in)::key(:)
  character(*),intent(in)::identity
  type(profile_gas62_context_t),intent(in)::context
  type(profile_gas62_state_t),intent(in)::prior
  type(profile_gas62_prepared_prior_t),intent(in)::prepared_prior
  real(real64),intent(in)::water0(:),tmin,tmax
  ! Only called AFTER a successful thermal trial. Rejected calls never rebind.
  cache%context=context;cache%prior=prior;cache%prepared_prior=prepared_prior
  cache%water0=water0;cache%tmin=tmin;cache%tmax=tmax
  cache%key=key;cache%identity=identity;cache%ready=.true.
 end subroutine
end module
