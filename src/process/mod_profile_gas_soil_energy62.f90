! Opt-in prescribed liquid/dry-gas rigid-soil thermal owner. No B1 activation.
! Literal57 owns partition, E13 owns calorics, E56 binds actual hydraulic water.
module mod_profile_gas_soil_energy62
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_phase_energy13
 use mod_soil_phase_inventory_binding56
 use mod_closed_soil_freezing57
 implicit none
 private
 integer,parameter,public::PG62_OK=0,PG62_INPUT=6201,PG62_CONTEXT=6202,PG62_STATE=6203, &
  PG62_PHASE=6204,PG62_WATER=6205,PG62_CALORIC=6206,PG62_DOMAIN=6207,PG62_NUMERIC=6208, &
  PG62_COUPLING=6209,PG62_GLOBAL=6210,PG62_NATIVE=6211,PG62_MAX_CELLS=256
 integer(int64),parameter::MAGIC=int(z'5335504745303632',int64)
 type,public::profile_gas62_material_t
  type(soil_freezing57_parameters_t)::soil
  real(real64)::gas_density=0,gas_cp=0,saturated_reference=0
  logical::saturated_reference_known=.false.
 end type
 type,public::profile_gas62_parameters_t
  logical::known=.false.
  logical::extended_phase_domain=.false.
  character(128)::owner=''
  type(profile_gas62_material_t),allocatable::material(:)
 end type
 type,public::profile_gas62_initial_t
  logical::known=.false.
  character(128)::owner=''
  real(real64)::time=0
  real(real64),allocatable::temperature(:),water(:),theta(:)
 end type
 type,public::profile_gas62_forcing_t
  logical::known=.false.,conductance_known=.false.
  character(128)::owner=''
  character(64)::context=''
  integer(int64)::generation=0
  real(real64)::t0=0,t1=0,boundary_t(2,2)=0,boundary_heat(2)=0,boundary_contact(2)=0,boundary_contact_t(2)=0
  logical::boundary_known(2,2)=.false.,boundary_heat_known(2)=.false.,boundary_contact_known(2)=.false.
  real(real64),allocatable::water0(:),water1(:),theta0(:),theta1(:),face(:,:),source_in(:,:),source_out(:,:), &
   source_t(:,:),conductance(:),heat(:)
  logical,allocatable::source_known(:,:),heat_known(:)
 end type
 type,public::profile_gas62_numerics_t
  integer::max_iterations=64
  real(real64)::relaxation=1
 end type
 type,public::profile_gas62_context_t
  private
  logical::ready=.false.
  integer::n=0
  character(64)::identity=''
  type(profile_gas62_parameters_t)::p
  type(profile_gas62_initial_t)::initial
  real(real128),allocatable::origin(:,:)
 end type
 type,public::profile_gas62_state_t
  private
  logical::ready=.false.
  character(64)::context=''
  integer(int64)::generation=0
  real(real64)::time=0
  real(real64),allocatable::temperature(:),water(:),theta(:)
  real(real128),allocatable::cell_exterior(:,:)
  real(real128)::exterior(3)=0
 end type
 type,public::profile_gas62_trial_t
  private
  integer::status=PG62_INPUT,parent_status=PE_INPUT,iterations=0,cell_attempts=0,root_evaluations=0
  integer,allocatable::cell_status(:),root_calls(:)
  logical::available=.false.
  type(profile_gas62_state_t)::before,candidate
  type(phase_energy13_request_t),allocatable::leaf_request(:)
  type(phase_energy13_result_t),allocatable::leaf_ledger(:)
  type(phase_energy13_request_t)::request
  type(soil_phase_binding56_result_t)::binding
  real(real64),allocatable::used_temperature(:),conductive_used(:),conductive_final(:)
  real(real128)::interface_error=0,energy_residual=0,water_residual=0,gas_residual=0,exterior_increment=0
 end type
 ! Caller-local immutable SF57 preparation; no accepted state or global cache.
 type,public::profile_gas62_prepared_prior_t
  private
  logical::ready=.false.
  real(real128),allocatable::signature(:)
  character(128),allocatable::owners(:)
  type(soil_freezing57_context_t),allocatable::reference0(:)
  real(real64),allocatable::m0(:,:)
 end type
 type,public::profile_gas62_prepared_t
  private
  logical::ready=.false.
  real(real128),allocatable::signature(:)
  character(128),allocatable::owners(:)
  type(soil_freezing57_context_t),allocatable::reference0(:),reference1(:)
  real(real64),allocatable::m0(:,:),gas1(:)
  type(profile_gas62_context_t)::context
  type(profile_gas62_state_t)::prior
  type(profile_gas62_forcing_t)::forcing
 end type
 public::create_profile_gas62,seed_profile_gas62,trial_profile_gas62,commit_profile_gas62
 public::export_profile_gas62,import_profile_gas62,inspect_profile_gas62,inspect_trial_profile_gas62
 public::profile_gas62_words,profile_gas62_cells
 public::observe_profile_gas62_stocks
 public::evaluate_profile_gas62_temperature_trial,evaluate_profile_gas62_cell_trial
 public::evaluate_prepared_profile_gas62_temperature_trial,evaluate_prepared_profile_gas62_cell_trial
 public::prepare_profile_gas62_temperature_trial
 public::prepare_profile_gas62_prior
contains
 ! Exact dependency image, not a hash: no collision or tolerance can admit a
 ! different request. Allocation/padding bytes and derived-type pointers are
 ! deliberately excluded. All material, prior, forcing and ownership fields
 ! participate; preparation is never a capability to alter the request.
 subroutine signature62(c,s,f,values,owners,prior_only)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  type(profile_gas62_forcing_t),intent(in)::f
  real(real128),allocatable,intent(out)::values(:)
  character(128),allocatable,intent(out)::owners(:)
  logical,optional,intent(in)::prior_only
  type(soil_freezing57_parameters_t)::p
  real(real128)::material_values(24,c%n)
  integer::j
  values=[real([c%n],real128),real(c%initial%time,real128),real(c%initial%temperature,real128), &
   real(c%initial%water,real128),real(c%initial%theta,real128),reshape(c%origin,[3*c%n]), &
   real(s%generation,real128),real(s%time,real128),real(s%temperature,real128),real(s%water,real128), &
   real(s%theta,real128),reshape(s%cell_exterior,[3*c%n]),s%exterior, &
   real(merge(1,0,[c%ready,c%p%known,c%initial%known,s%ready,c%p%extended_phase_domain]),real128)]
  allocate(owners(5+c%n));owners(:5)=[character(128)::c%identity,c%p%owner,c%initial%owner,s%context,'']
  do j=1,c%n
   p=c%p%material(j)%soil;owners(5+j)=p%owner
   material_values(:,j)=[real([p%theta_r,p%theta_s,p%alpha,p%n,p%m,p%psi0,p%rho,p%dz,p%tm,p%g,p%latent, &
    p%water_cp,p%ice_cp,p%background_capacity,p%tmin,p%tmax,c%p%material(j)%gas_density, &
    c%p%material(j)%gas_cp,c%p%material(j)%saturated_reference],real128), &
    real(merge(1,0,[p%known,p%vapor_active,p%solute_active,p%expansion_active, &
     c%p%material(j)%saturated_reference_known]),real128)]
  enddo
  values=[values,reshape(material_values,[24*c%n])]
  if(present(prior_only))then
   if(prior_only)return
  endif
  values=[values,real(f%generation,real128), &
   real([f%t0,f%t1],real128),real(reshape(f%boundary_t,[4]),real128),real(f%boundary_heat,real128), &
   real(f%boundary_contact,real128),real(f%boundary_contact_t,real128), &
   real(f%water0,real128),real(f%water1,real128),real(f%theta0,real128),real(f%theta1,real128), &
   real(reshape(f%face,[2*(c%n+1)]),real128),real(reshape(f%source_in,[2*c%n]),real128), &
   real(reshape(f%source_out,[2*c%n]),real128),real(reshape(f%source_t,[2*c%n]),real128), &
   real(f%conductance,real128),real(f%heat,real128), &
   real(merge(1,0,[c%ready,c%p%known,c%initial%known,s%ready,f%known,f%conductance_known,c%p%extended_phase_domain]),real128), &
   real(merge(1,0,reshape(f%boundary_known,[4])),real128), &
   real(merge(1,0,f%boundary_heat_known),real128),real(merge(1,0,f%boundary_contact_known),real128), &
   real(merge(1,0,reshape(f%source_known,[2*c%n])),real128),real(merge(1,0,f%heat_known),real128)]
  owners=[character(128)::owners,f%owner,f%context]
 end subroutine
 logical function matches_prepared62(c,s,f,prepared)result(ok)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  type(profile_gas62_forcing_t),intent(in)::f
  type(profile_gas62_prepared_t),intent(in)::prepared
  real(real128),allocatable::values(:)
  character(128),allocatable::owners(:)
  ok=.false.
  if(.not.prepared%ready.or..not.c%ready.or..not.s%ready)return
  if(c%n/=size(prepared%reference1).or.s%context/=c%identity)return
  if(.not.allocated(s%temperature).or..not.allocated(s%theta).or..not.allocated(s%water))return
  if(size(s%temperature)/=c%n.or.size(s%theta)/=c%n.or.size(s%water)/=c%n)return
  if(.not.allocated(s%cell_exterior))return
  if(any(shape(s%cell_exterior)/=[3,c%n]))return
  if(.not.valid_forcing(c,s,f))return
  call signature62(c,s,f,values,owners)
  if(size(values)/=size(prepared%signature).or.size(owners)/=size(prepared%owners))return
  ok=all(values==prepared%signature).and.all(owners==prepared%owners)
 end function
 ! Immutable prior preparation is scoped by the caller to one interval. The
 ! exact dependency image refuses reuse after any context/material/prior change.
 subroutine prepare_profile_gas62_prior(c,s,prior,status)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  type(profile_gas62_prepared_prior_t),intent(out)::prior
  integer,intent(out)::status
  type(profile_gas62_prepared_prior_t)::v
  real(real128)::threshold
  real(real64)::gas,total
  integer::j,k
  prior=profile_gas62_prepared_prior_t();status=PG62_STATE
  if(.not.valid_state(c,s))return
  allocate(v%reference0(c%n),v%m0(3,c%n))
  do j=1,c%n
   call reference62(c,j,s%theta(j),v%reference0(j),gas,k);status=k;if(k/=PG62_OK)return
   v%m0(3,j)=gas
   call partition_soil_freezing57(v%reference0(j),s%temperature(j),v%m0(1,j),v%m0(2,j),total,threshold,k)
   status=PG62_PHASE;if(k/=SF57_OK)return
   if(any(.not.ieee_is_finite(v%m0(:,j))).or.any(v%m0(:,j)<0))return
  enddo
  call signature62(c,s,profile_gas62_forcing_t(),v%signature,v%owners,prior_only=.true.)
  v%ready=.true.;prior=v;status=PG62_OK
 end subroutine
 subroutine prepare_profile_gas62_temperature_trial(c,s,f,prepared,status,prior)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  type(profile_gas62_forcing_t),intent(in)::f
  type(profile_gas62_prepared_t),intent(out)::prepared
  integer,intent(out)::status
  type(profile_gas62_prepared_prior_t),optional,intent(in)::prior
  type(profile_gas62_prepared_t)::v
  type(profile_gas62_prepared_prior_t)::base
  real(real128),allocatable::values(:)
  character(128),allocatable::owners(:)
  integer::j,k
  prepared=profile_gas62_prepared_t();status=PG62_STATE
  if(present(prior))then
   status=PG62_CONTEXT
   if(.not.prior%ready.or..not.c%ready.or..not.s%ready)return
   if(c%n/=size(prior%reference0))return
   call signature62(c,s,profile_gas62_forcing_t(),values,owners,prior_only=.true.)
   if(size(values)/=size(prior%signature).or.size(owners)/=size(prior%owners))return
   if(any(values/=prior%signature).or.any(owners/=prior%owners))return
   base=prior
  else
   call prepare_profile_gas62_prior(c,s,base,status);if(status/=PG62_OK)return
  endif
  status=PG62_INPUT;if(.not.valid_forcing(c,s,f))return
  v%reference0=base%reference0;v%m0=base%m0
  allocate(v%reference1(c%n),v%gas1(c%n))
  do j=1,c%n
   call reference62(c,j,f%theta1(j),v%reference1(j),v%gas1(j),k);status=k;if(k/=PG62_OK)return
  enddo
  call signature62(c,s,f,v%signature,v%owners)
  v%context=c;v%prior=s;v%forcing=f
  v%ready=.true.;prepared=v;status=PG62_OK
 end subroutine
 ! Prepared-only probes evaluate the handle's PRIVATE immutable request.
 ! They accept no replacement context/state/forcing, so stale rebinding is
 ! impossible by construction. The bound optional API below still checks every
 ! dependency exactly when a caller supplies external c/s/f again.
 subroutine evaluate_prepared_profile_gas62_cell_trial(prepared,j,t,q,ledger,residual,status)
  type(profile_gas62_prepared_t),intent(in)::prepared
  integer,intent(in)::j
  real(real64),intent(in)::t(:)
  type(phase_energy13_request_t),intent(out)::q
  type(phase_energy13_result_t),intent(out)::ledger
  real(real128),intent(out)::residual
  integer,intent(out)::status
  q=phase_energy13_request_t();ledger=phase_energy13_result_t();residual=0;status=PG62_CONTEXT
  if(.not.prepared%ready)return
  call cell_trial62(prepared%context,prepared%prior,prepared%forcing,j,t,q,ledger,residual,status,prepared,.true.)
 end subroutine
 subroutine evaluate_profile_gas62_cell_trial(c,s,f,j,t,q,ledger,residual,status,prepared)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  type(profile_gas62_forcing_t),intent(in)::f
  integer,intent(in)::j
  real(real64),intent(in)::t(:)
  type(phase_energy13_request_t),intent(out)::q
  type(phase_energy13_result_t),intent(out)::ledger
  real(real128),intent(out)::residual
  integer,intent(out)::status
  type(profile_gas62_prepared_t),optional,intent(in)::prepared
  call cell_trial62(c,s,f,j,t,q,ledger,residual,status,prepared)
 end subroutine
 subroutine evaluate_prepared_profile_gas62_temperature_trial(prepared,t,q,ledger,binding,residual,status)
  type(profile_gas62_prepared_t),intent(in)::prepared
  real(real64),intent(in)::t(:)
  type(phase_energy13_request_t),intent(out)::q
  type(phase_energy13_result_t),intent(out)::ledger
  type(soil_phase_binding56_result_t),intent(out)::binding
  real(real128),allocatable,intent(out)::residual(:)
  integer,intent(out)::status
  q=phase_energy13_request_t();ledger=phase_energy13_result_t();binding=soil_phase_binding56_result_t();status=PG62_CONTEXT
  if(.not.prepared%ready)return
  call temperature_trial62(prepared%context,prepared%prior,prepared%forcing,t,q,ledger,binding,residual,status,prepared,.true.)
 end subroutine
 subroutine evaluate_profile_gas62_temperature_trial(c,s,f,t,q,ledger,binding,residual,status,prepared)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  type(profile_gas62_forcing_t),intent(in)::f
  real(real64),intent(in)::t(:)
  type(phase_energy13_request_t),intent(out)::q
  type(phase_energy13_result_t),intent(out)::ledger
  type(soil_phase_binding56_result_t),intent(out)::binding
  real(real128),allocatable,intent(out)::residual(:)
  integer,intent(out)::status
  type(profile_gas62_prepared_t),optional,intent(in)::prepared
  call temperature_trial62(c,s,f,t,q,ledger,binding,residual,status,prepared)
 end subroutine
 ! Additive read-only probes for a caller-owned Newton method. The incumbent
 ! PG62 iterative solver below is unchanged; these expose its exact native
 ! SF57 partition, E13 residuals and E56 binding at an explicit temperature.
 subroutine cell_trial62(c,s,f,j,t,q,ledger,residual,status,prepared,immutable)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  type(profile_gas62_forcing_t),intent(in)::f
  integer,intent(in)::j
  real(real64),intent(in)::t(:)
  type(phase_energy13_request_t),intent(out)::q
  type(phase_energy13_result_t),intent(out)::ledger
  real(real128),intent(out)::residual
  integer,intent(out)::status
  type(profile_gas62_prepared_t),optional,intent(in)::prepared
  logical,optional,intent(in)::immutable
  logical::owned
  owned=.false.;if(present(immutable))owned=immutable
  status=PG62_STATE;residual=0;q=phase_energy13_request_t();ledger=phase_energy13_result_t()
  if(.not.c%ready.or..not.s%ready)return
  if(s%context/=c%identity)return
  status=PG62_INPUT
  if(j<1.or.j>c%n.or.size(t)/=c%n)return
  if(any(.not.ieee_is_finite(t)))return
  if(.not.owned)then
   if(.not.valid_forcing(c,s,f))return
  endif
  if(present(prepared).and..not.owned)then
   status=PG62_CONTEXT;if(.not.matches_prepared62(c,s,f,prepared))return
  endif
  call residual62(c,s,f,j,t(j),t,q,ledger,residual,status,prepared)
 end subroutine
 subroutine temperature_trial62(c,s,f,t,q,ledger,binding,residual,status,prepared,immutable)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  type(profile_gas62_forcing_t),intent(in)::f
  real(real64),intent(in)::t(:)
  type(phase_energy13_request_t),intent(out)::q
  type(phase_energy13_result_t),intent(out)::ledger
  type(soil_phase_binding56_result_t),intent(out)::binding
  real(real128),allocatable,intent(out)::residual(:)
  integer,intent(out)::status
  type(profile_gas62_prepared_t),optional,intent(in)::prepared
  logical,optional,intent(in)::immutable
  logical::owned
  type(phase_energy13_request_t),allocatable::leaves(:)
  type(hydraulic_inventory56_t)::h
  type(soil_phase_observation56_t)::phase
  integer::j,k
  owned=.false.;if(present(immutable))owned=immutable
  status=PG62_STATE;q=phase_energy13_request_t();ledger=phase_energy13_result_t();binding=soil_phase_binding56_result_t()
  if(.not.owned)then
   if(present(prepared))then
    status=PG62_CONTEXT;if(.not.matches_prepared62(c,s,f,prepared))return
   else
    if(.not.valid_state(c,s))return
   endif
  endif
  status=PG62_INPUT
  if(size(t)/=c%n)return
  if(any(.not.ieee_is_finite(t)))return
  if(.not.owned)then
   if(.not.valid_forcing(c,s,f))return
  endif
  allocate(leaves(c%n),residual(c%n))
  do j=1,c%n
   call leaf_request62(c,s,f,j,t(j),t,leaves(j),k,prepared)
   status=k;if(k/=PG62_OK)return
  enddo
  call parent_request62(c,s,f,t,leaves,q)
  call evaluate_phase_energy13(q,ledger);status=PG62_CALORIC
  if(.not.ledger%evaluated)return
  if(ledger%status/=PE_OK.and.ledger%status/=PE_ENERGY)return
  residual=real(ledger%u1,real128)-c%origin(1,:)-s%cell_exterior(1,:)-real(ledger%net_energy,real128)
  if(any(.not.ieee_is_finite(residual)))return
  if(ledger%admissible)then
   h%ready=.true.;h%ports_known=.true.;h%context=c%identity;h%owner=f%owner;h%generation=int(f%generation)
   h%water_convention=SP56_ALL_WATER_PHASES;h%t0=f%t0;h%t1=f%t1
   h%water0=f%water0;h%water1=f%water1;h%face=f%face(1,:)
   h%source_in=f%source_in(1,:);h%source_out=f%source_out(1,:)
   phase%ready=.true.;phase%partition_known=.true.;phase%context=c%identity;phase%owner=f%owner
   phase%generation=h%generation;phase%t0=h%t0;phase%t1=h%t1;phase%caloric=q
   call evaluate_soil_phase_binding56(h,phase,binding)
  endif
  status=PG62_OK
 end subroutine
 integer function profile_gas62_cells(c)result(n)
  type(profile_gas62_context_t),intent(in)::c
  n=0;if(c%ready)n=c%n
 end function
 integer function profile_gas62_words(c)result(n)
  type(profile_gas62_context_t),intent(in)::c
  n=0;if(c%ready)n=25+9*c%n
 end function
 logical function hex_identity(s)result(ok)
  character(*),intent(in)::s
  integer::j
  ok=.false.;if(len_trim(s)/=64)return
  do j=1,64
   if(index('0123456789abcdef',s(j:j))==0)return
  enddo
  ok=.true.
 end function
 subroutine reference62(c,j,theta,reference,gas,status)
  type(profile_gas62_context_t),intent(in)::c
  integer,intent(in)::j
  real(real64),intent(in)::theta
  type(soil_freezing57_context_t),intent(out)::reference
  real(real64),intent(out)::gas
  integer,intent(out)::status
  type(soil_freezing57_parameters_t)::p
  type(soil_freezing57_initial_t)::initial
  real(real128)::se,psi
  integer::k
  gas=0;status=PG62_PHASE;p=c%p%material(j)%soil
  if(.not.ieee_is_finite(theta))return
  if(theta<=p%theta_r.or.theta>p%theta_s)return
  if(theta==p%theta_s)then
   if(.not.c%p%material(j)%saturated_reference_known)return
   if(c%p%material(j)%saturated_reference/=0)return
   p%psi0=0
  else
   se=(real(theta,real128)-real(p%theta_r,real128))/(real(p%theta_s,real128)-real(p%theta_r,real128))
   psi=-((se**(-1/real(p%m,real128))-1)**(1/real(p%n,real128)))/real(p%alpha,real128)
   if(.not.ieee_is_finite(psi))return
   p%psi0=real(psi,real64)
  endif
  initial%known=.true.;initial%owner='EXPLICIT_REFERENCE_AND_VOLUME_FRACTION62';initial%temperature=0;initial%time=0
  if(c%p%extended_phase_domain)then
   call create_extended_soil_freezing57(p,initial,c%identity,reference,k)
  else
   call create_soil_freezing57(p,initial,c%identity,reference,k)
  endif
  if(k/=SF57_OK)return
  gas=real(real(c%p%material(j)%gas_density,real128)*real(p%dz,real128)* &
   (real(p%theta_s,real128)-real(theta,real128)),real64)
  if(.not.ieee_is_finite(gas).or.gas<0)return
  status=PG62_OK
 end subroutine
 subroutine partition62(c,j,theta,t,masses,status)
  type(profile_gas62_context_t),intent(in)::c
  integer,intent(in)::j
  real(real64),intent(in)::theta,t
  real(real64),intent(out)::masses(3)
  integer,intent(out)::status
  type(soil_freezing57_context_t)::reference
  real(real128)::threshold
  real(real64)::total
  integer::k
  masses=0;status=PG62_PHASE
  if(.not.ieee_is_finite(t))return
  call reference62(c,j,theta,reference,masses(3),k);if(k/=PG62_OK)return
  call partition_soil_freezing57(reference,t,masses(1),masses(2),total,threshold,k);if(k/=SF57_OK)return
  if(any(.not.ieee_is_finite(masses)).or.any(masses<0))return
  status=PG62_OK
 end subroutine
 subroutine empty_request(c,n,q)
  type(profile_gas62_context_t),intent(in)::c
  integer,intent(in)::n
  type(phase_energy13_request_t),intent(out)::q
  type(profile_gas62_material_t)::p
  p=c%p%material(1);q=phase_energy13_request_t()
  q%phase=[PE_LIQUID,PE_ICE,PE_DRY_GAS];q%cp=[p%soil%water_cp,p%soil%ice_cp,p%gas_cp]
  q%href=[0d0,-p%soil%latent,0d0];q%tref=0;q%tmin=p%soil%tmin;q%tmax=p%soil%tmax
  q%properties_available=.true.;q%phase_owner=c%p%owner;q%conduction_owner='PRESCRIBED_LIQUID_DRY_GAS_RIGID_SOIL62'
  q%solid_role=PE_SENSIBLE_SOLID;q%conduction_role=PE_PURE_CONDUCTION
  allocate(q%t0(n),q%t1(n),q%solid(n),q%m0(3,n),q%m1(3,n),q%face(3,n+1),q%source_in(3,n), &
   q%source_out(3,n),q%source_t(3,n),q%boundary_t(3,2),q%transfer(3,3,n),q%inventory_known(3,2), &
   q%source_t_known(3,n),q%boundary_t_known(3,2),q%conduction(n+1),q%heat(n),q%solid_known(n), &
   q%conduction_known(n+1),q%heat_known(n),q%transfer_known(n))
  q%t0=0;q%t1=0;q%solid=0;q%m0=0;q%m1=0;q%face=0;q%source_in=0;q%source_out=0
  q%source_t=0;q%boundary_t=0;q%transfer=0;q%inventory_known=.true.;q%source_t_known=.false.
  q%boundary_t_known=.false.;q%conduction=0;q%heat=0;q%solid_known=.true.;q%conduction_known=.true.
  q%heat_known=.true.;q%transfer_known=.true.
 end subroutine
 subroutine stocks62(c,t,theta,u,water,gas,status)
  type(profile_gas62_context_t),intent(in)::c
  real(real64),intent(in)::t(:),theta(:)
  real(real128),intent(out)::u(:),water(:),gas(:)
  integer,intent(out)::status
  type(phase_energy13_request_t)::q
  type(phase_energy13_result_t)::ledger
  integer::j,k
  u=0;water=0;gas=0;status=PG62_INPUT
  if(size(t)/=c%n.or.size(theta)/=c%n)return
  if(size(u)/=c%n.or.size(water)/=c%n.or.size(gas)/=c%n)return
  call empty_request(c,c%n,q);q%t0=t;q%t1=t
  do j=1,c%n
   call partition62(c,j,theta(j),t(j),q%m0(:,j),k);status=k;if(k/=PG62_OK)return
   q%m1(:,j)=q%m0(:,j);q%solid(j)=c%p%material(j)%soil%background_capacity
  enddo
  call evaluate_phase_energy13(q,ledger);status=PG62_CALORIC;if(.not.ledger%admissible)return
  u=real(ledger%u0,real128);water=sum(real(q%m0(1:2,:),real128),dim=1);gas=real(q%m0(3,:),real128);status=PG62_OK
 end subroutine
 subroutine create_profile_gas62(p,initial,identity,c,status)
  type(profile_gas62_parameters_t),intent(in)::p
  type(profile_gas62_initial_t),intent(in)::initial
  character(*),intent(in)::identity
  type(profile_gas62_context_t),intent(out)::c
  integer,intent(out)::status
  type(profile_gas62_context_t)::v
  type(profile_gas62_material_t)::m,common
  type(soil_freezing57_parameters_t)::check
  type(soil_freezing57_initial_t)::reference_initial
  type(soil_freezing57_context_t)::reference
  integer::n,j,k
  c=profile_gas62_context_t();status=PG62_INPUT
  if(.not.p%known.or..not.initial%known.or.len_trim(p%owner)==0.or.len_trim(initial%owner)==0)return
  if(.not.hex_identity(identity).or..not.ieee_is_finite(initial%time))return
  if(.not.allocated(p%material))return
  n=size(p%material);if(n<1.or.n>PG62_MAX_CELLS)return
  if(.not.allocated(initial%temperature))return
  if(.not.allocated(initial%water))return
  if(.not.allocated(initial%theta))return
  if(size(initial%temperature)/=n.or.size(initial%water)/=n.or.size(initial%theta)/=n)return
  if(any(.not.ieee_is_finite(initial%temperature)).or.any(.not.ieee_is_finite(initial%water)).or. &
   any(.not.ieee_is_finite(initial%theta)))return
  if(any(initial%water<=0))return
  common=p%material(1)
  do j=1,n
   m=p%material(j);check=m%soil
   if(check%psi0/=0)return
   if(any(.not.ieee_is_finite([m%gas_density,m%gas_cp,m%saturated_reference])))return
   if(m%gas_density<=0.or.m%gas_density>1000.or.m%gas_cp<=0.or.m%gas_cp>1e6)return
   if(m%saturated_reference/=0)return
   if(any([m%soil%rho,m%soil%water_cp,m%soil%ice_cp,m%soil%latent,m%soil%tm,m%soil%g, &
    m%soil%tmin,m%soil%tmax,m%gas_density,m%gas_cp]/=[common%soil%rho,common%soil%water_cp, &
    common%soil%ice_cp,common%soil%latent,common%soil%tm,common%soil%g,common%soil%tmin,common%soil%tmax, &
    common%gas_density,common%gas_cp]))return
   check%psi0=-1;reference_initial%known=.true.;reference_initial%owner=initial%owner
   reference_initial%time=initial%time;reference_initial%temperature=initial%temperature(j)
   if(p%extended_phase_domain)then
    call create_extended_soil_freezing57(check,reference_initial,identity,reference,k)
   else
    call create_soil_freezing57(check,reference_initial,identity,reference,k)
   endif
   if(k/=SF57_OK)return
  enddo
  v%p=p;v%initial=initial;v%identity=identity;v%n=n;allocate(v%origin(3,n))
  call stocks62(v,initial%temperature,initial%theta,v%origin(1,:),v%origin(2,:),v%origin(3,:),k)
  status=k;if(k/=PG62_OK)return
  status=PG62_WATER;if(any(abs(v%origin(2,:)-real(initial%water,real128))>real(PE_MASS_LIMIT,real128)))return
  v%ready=.true.;c=v;status=PG62_OK
 end subroutine
 logical function valid_state(c,s)result(ok)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  real(real128)::u(c%n),w(c%n),g(c%n),totals(3)
  integer::k
  ok=.false.;if(.not.c%ready.or..not.s%ready.or.s%context/=c%identity)return
  if(s%generation<0.or..not.ieee_is_finite(s%time))return
  if(.not.allocated(s%temperature))return
  if(.not.allocated(s%water))return
  if(.not.allocated(s%theta))return
  if(.not.allocated(s%cell_exterior))return
  if(size(s%temperature)/=c%n.or.size(s%water)/=c%n.or.size(s%theta)/=c%n)return
  if(any(shape(s%cell_exterior)/=[3,c%n]))return
  if(any(.not.ieee_is_finite(s%temperature)).or.any(.not.ieee_is_finite(s%water)).or. &
   any(.not.ieee_is_finite(s%theta)).or.any(.not.ieee_is_finite(s%cell_exterior)).or. &
   any(.not.ieee_is_finite(s%exterior)))return
  if(s%generation==0)then
   if(s%time/=c%initial%time.or.any(s%temperature/=c%initial%temperature).or. &
    any(s%water/=c%initial%water).or.any(s%theta/=c%initial%theta))return
   if(any(s%cell_exterior/=0).or.any(s%exterior/=0))return
  else
   if(s%time<=c%initial%time)return
  endif
  call stocks62(c,s%temperature,s%theta,u,w,g,k);if(k/=PG62_OK)return
  if(any(abs(w-real(s%water,real128))>real(PE_MASS_LIMIT,real128)))return
  if(any(abs(u-c%origin(1,:)-s%cell_exterior(1,:))>real(PE_ENERGY_LIMIT,real128)))return
  if(any(abs(w-c%origin(2,:)-s%cell_exterior(2,:))>real(PE_MASS_LIMIT,real128)))return
  if(any(abs(g-c%origin(3,:)-s%cell_exterior(3,:))>real(PE_MASS_LIMIT,real128)))return
  totals=[sum(u),sum(w),sum(g)]-sum(c%origin,dim=2)-s%exterior
  if(abs(totals(1))>real(PE_ENERGY_LIMIT,real128).or.any(abs(totals(2:3))>real(PE_MASS_LIMIT,real128)))return
  ok=.true.
 end function
 subroutine seed_profile_gas62(c,s,status)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(out)::s
  integer,intent(out)::status
  s=profile_gas62_state_t();status=PG62_CONTEXT;if(.not.c%ready)return
  s%ready=.true.;s%context=c%identity;s%time=c%initial%time;s%temperature=c%initial%temperature
  s%water=c%initial%water;s%theta=c%initial%theta;allocate(s%cell_exterior(3,c%n));s%cell_exterior=0
  status=PG62_STATE;if(.not.valid_state(c,s))then
   s=profile_gas62_state_t();return
  endif
  status=PG62_OK
 end subroutine
 logical function valid_forcing(c,s,f)result(ok)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  type(profile_gas62_forcing_t),intent(in)::f
  real(real128)::balance(c%n)
  integer::n
  ok=.false.;n=c%n
  if(.not.f%known.or..not.f%conductance_known.or.len_trim(f%owner)==0.or.f%context/=c%identity)return
  if(s%generation==huge(s%generation))return
  if(f%generation/=s%generation+1.or.f%t0/=s%time.or.f%t1<=f%t0)return
  if(f%generation>int(huge(0),int64))return
  if(any(.not.ieee_is_finite([f%t0,f%t1])).or.any(.not.ieee_is_finite(f%boundary_t)).or. &
   any(.not.ieee_is_finite(f%boundary_heat)).or.any(.not.ieee_is_finite(f%boundary_contact)).or. &
   any(.not.ieee_is_finite(f%boundary_contact_t)))return
  if(any(f%boundary_contact<0).or..not.all(f%boundary_heat_known))return
  ! Zero constitutive contact disables this contact channel. Direct boundary
  ! heat remains independently known, including zero; active contact still
  ! requires its own temperature availability. Literal E08 has this same rule.
  if(any(f%boundary_contact>0.and..not.f%boundary_contact_known))return
  if(.not.allocated(f%water0))return
  if(.not.allocated(f%water1))return
  if(.not.allocated(f%theta0))return
  if(.not.allocated(f%theta1))return
  if(.not.allocated(f%face))return
  if(.not.allocated(f%source_in))return
  if(.not.allocated(f%source_out))return
  if(.not.allocated(f%source_t))return
  if(.not.allocated(f%source_known))return
  if(.not.allocated(f%conductance))return
  if(.not.allocated(f%heat))return
  if(.not.allocated(f%heat_known))return
  if(size(f%water0)/=n.or.size(f%water1)/=n.or.size(f%theta0)/=n.or.size(f%theta1)/=n)return
  if(any(shape(f%face)/=[2,n+1]).or.any(shape(f%source_in)/=[2,n]).or.any(shape(f%source_out)/=[2,n]))return
  if(any(shape(f%source_t)/=[2,n]).or.any(shape(f%source_known)/=[2,n]))return
  if(size(f%conductance)/=n-1.or.size(f%heat)/=n.or.size(f%heat_known)/=n)return
  if(any(.not.ieee_is_finite(f%water0)).or.any(.not.ieee_is_finite(f%water1)).or. &
   any(.not.ieee_is_finite(f%theta0)).or.any(.not.ieee_is_finite(f%theta1)).or. &
   any(.not.ieee_is_finite(f%face)).or.any(.not.ieee_is_finite(f%source_in)).or. &
   any(.not.ieee_is_finite(f%source_out)).or.any(.not.ieee_is_finite(f%source_t)).or. &
   any(.not.ieee_is_finite(f%conductance)).or.any(.not.ieee_is_finite(f%heat)))return
  if(any(f%water1<=0).or.any(f%source_in<0).or.any(f%source_out<0).or.any(f%conductance<0))return
  if(any(f%water0/=s%water).or.any(f%theta0/=s%theta).or..not.all(f%heat_known))return
  if(any(f%source_in>0.and..not.f%source_known))return
  if(any(f%face(:,1)>0.and..not.f%boundary_known(:,1)))return
  if(any(f%face(:,n+1)<0.and..not.f%boundary_known(:,2)))return
  balance=real(f%water1,real128)-real(f%water0,real128)-real(f%face(1,1:n),real128) &
   +real(f%face(1,2:n+1),real128)-real(f%source_in(1,:),real128)+real(f%source_out(1,:),real128)
  if(any(abs(balance)>real(PE_MASS_LIMIT,real128)))return
  ok=.true.
 end function
 subroutine leaf_request62(c,s,f,j,t,guess,q,status,prepared)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  type(profile_gas62_forcing_t),intent(in)::f
  integer,intent(in)::j
  real(real64),intent(in)::t,guess(:)
  type(phase_energy13_request_t),intent(out)::q
  integer,intent(out)::status
  type(profile_gas62_prepared_t),optional,intent(in)::prepared
  real(real128)::threshold
  real(real64)::total
  real(real128)::value
  integer::k,a,phase
  call empty_request(c,1,q);status=PG62_PHASE
  if(present(prepared))then
   q%m0(:,1)=prepared%m0(:,j);q%m1(3,1)=prepared%gas1(j)
   call partition_soil_freezing57(prepared%reference1(j),t,q%m1(1,1),q%m1(2,1),total,threshold,k)
   if(k/=SF57_OK)return
   if(any(.not.ieee_is_finite(q%m1)).or.any(q%m1<0))return
  else
   call partition62(c,j,s%theta(j),s%temperature(j),q%m0(:,1),k);if(k/=PG62_OK)return
   call partition62(c,j,f%theta1(j),t,q%m1(:,1),k);if(k/=PG62_OK)return
  endif
  if(abs(sum(real(q%m1(1:2,1),real128))-real(f%water1(j),real128))>real(PE_MASS_LIMIT,real128))return
  q%t0=[s%temperature(j)];q%t1=[t];q%solid=[c%p%material(j)%soil%background_capacity]
  do a=1,2
   phase=merge(1,3,a==1);q%face(phase,:)=f%face(a,j:j+1)
   q%source_in(phase,1)=f%source_in(a,j);q%source_out(phase,1)=f%source_out(a,j)
   q%source_t(phase,1)=f%source_t(a,j);q%source_t_known(phase,1)=f%source_known(a,j)
   if(j==1)then
    q%boundary_t(phase,1)=f%boundary_t(a,1);q%boundary_t_known(phase,1)=f%boundary_known(a,1)
   else
    q%boundary_t(phase,1)=guess(j-1);q%boundary_t_known(phase,1)=.true.
   endif
   if(j==c%n)then
    q%boundary_t(phase,2)=f%boundary_t(a,2);q%boundary_t_known(phase,2)=f%boundary_known(a,2)
   else
    q%boundary_t(phase,2)=guess(j+1);q%boundary_t_known(phase,2)=.true.
   endif
  enddo
  if(q%m1(2,1)>=q%m0(2,1))then
   q%transfer(1,2,1)=q%m1(2,1)-q%m0(2,1)
  else
   q%transfer(2,1,1)=q%m0(2,1)-q%m1(2,1)
  endif
  if(j==1)then
   value=real(f%boundary_heat(1),real128)+real(f%boundary_contact(1),real128)* &
    (real(f%boundary_contact_t(1),real128)-real(t,real128))
  else
   value=real(f%conductance(j-1),real128)*(real(guess(j-1),real128)-real(t,real128))
  endif
  q%conduction(1)=real(value,real64)
  if(j==c%n)then
   value=-real(f%boundary_heat(2),real128)-real(f%boundary_contact(2),real128)* &
    (real(f%boundary_contact_t(2),real128)-real(t,real128))
  else
   value=real(f%conductance(j),real128)*(real(t,real128)-real(guess(j+1),real128))
  endif
  q%conduction(2)=real(value,real64);q%heat=[f%heat(j)];q%heat_known=[f%heat_known(j)];status=PG62_OK
 end subroutine
 subroutine residual62(c,s,f,j,t,guess,q,ledger,res,status,prepared)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  type(profile_gas62_forcing_t),intent(in)::f
  integer,intent(in)::j
  real(real64),intent(in)::t,guess(:)
  type(phase_energy13_request_t),intent(out)::q
  type(phase_energy13_result_t),intent(out)::ledger
  real(real128),intent(out)::res
  integer,intent(out)::status
  type(profile_gas62_prepared_t),optional,intent(in)::prepared
  res=0;ledger=phase_energy13_result_t();call leaf_request62(c,s,f,j,t,guess,q,status,prepared);if(status/=PG62_OK)return
  call evaluate_phase_energy13(q,ledger);status=PG62_CALORIC
  if(.not.ledger%evaluated)return
  if(ledger%status/=PE_OK.and.ledger%status/=PE_ENERGY)return
  res=real(ledger%u1(1),real128)-c%origin(1,j)-s%cell_exterior(1,j)-real(ledger%net_energy(1),real128)
  if(.not.ieee_is_finite(res))return
  status=PG62_OK
 end subroutine
 subroutine root62(c,s,f,j,guess,t,q,ledger,calls,status)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  type(profile_gas62_forcing_t),intent(in)::f
  integer,intent(in)::j
  real(real64),intent(in)::guess(:)
  real(real64),intent(out)::t
  type(phase_energy13_request_t),intent(out)::q
  type(phase_energy13_result_t),intent(out)::ledger
  integer,intent(out)::calls,status
  real(real64)::lo,hi,previous
  real(real128)::res,left,right
  integer::k,i
  calls=0;t=0;lo=c%p%material(j)%soil%tmin;hi=c%p%material(j)%soil%tmax
  call residual62(c,s,f,j,lo,guess,q,ledger,left,k);calls=calls+1;status=k;if(k/=PG62_OK)return
  call residual62(c,s,f,j,hi,guess,q,ledger,right,k);calls=calls+1;status=k;if(k/=PG62_OK)return
  status=PG62_DOMAIN;if(left>0.or.right<0)return
  previous=huge(previous);status=PG62_NUMERIC
  do i=1,256
   t=real((real(lo,real128)+real(hi,real128))/2,real64)
   call residual62(c,s,f,j,t,guess,q,ledger,res,k);calls=calls+1;status=k;if(k/=PG62_OK)return
   status=PG62_NUMERIC
   if(abs(res)<=real(PE_ENERGY_LIMIT,real128)/1024)exit
   if(t==previous)return
   previous=t
   if(res<0)then
    lo=t
   else
    hi=t
   endif
  enddo
  if(i>256)return
  if(.not.ledger%admissible)then
   status=PG62_CALORIC;return
  endif
  status=PG62_OK
 end subroutine
 subroutine parent_request62(c,s,f,t,leaves,q)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  type(profile_gas62_forcing_t),intent(in)::f
  real(real64),intent(in)::t(:)
  type(phase_energy13_request_t),intent(in)::leaves(:)
  type(phase_energy13_request_t),intent(out)::q
  real(real128)::value
  integer::j,a,phase
  call empty_request(c,c%n,q);q%t0=s%temperature;q%t1=t;q%heat=f%heat;q%heat_known=f%heat_known
  do j=1,c%n
   q%solid(j)=leaves(j)%solid(1);q%m0(:,j)=leaves(j)%m0(:,1);q%m1(:,j)=leaves(j)%m1(:,1)
   q%transfer(:,:,j)=leaves(j)%transfer(:,:,1)
  enddo
  do a=1,2
   phase=merge(1,3,a==1);q%face(phase,:)=f%face(a,:);q%source_in(phase,:)=f%source_in(a,:)
   q%source_out(phase,:)=f%source_out(a,:);q%source_t(phase,:)=f%source_t(a,:)
   q%source_t_known(phase,:)=f%source_known(a,:);q%boundary_t(phase,:)=f%boundary_t(a,:)
   q%boundary_t_known(phase,:)=f%boundary_known(a,:)
  enddo
  value=real(f%boundary_heat(1),real128)+real(f%boundary_contact(1),real128)* &
   (real(f%boundary_contact_t(1),real128)-real(t(1),real128));q%conduction(1)=real(value,real64)
  do j=1,c%n-1
   value=real(f%conductance(j),real128)*(real(t(j),real128)-real(t(j+1),real128))
   q%conduction(j+1)=real(value,real64)
  enddo
  value=-real(f%boundary_heat(2),real128)-real(f%boundary_contact(2),real128)* &
   (real(f%boundary_contact_t(2),real128)-real(t(c%n),real128));q%conduction(c%n+1)=real(value,real64)
 end subroutine
 subroutine trial_profile_gas62(c,s,f,numerics,out)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  type(profile_gas62_forcing_t),intent(in)::f
  type(profile_gas62_numerics_t),intent(in)::numerics
  type(profile_gas62_trial_t),intent(out)::out
  type(profile_gas62_trial_t)::v
  type(phase_energy13_request_t),allocatable::leaves(:)
  type(phase_energy13_result_t),allocatable::ledgers(:)
  type(phase_energy13_request_t)::q
  type(phase_energy13_result_t)::parent
  type(hydraulic_inventory56_t)::h
  type(soil_phase_observation56_t)::phase
  type(soil_phase_binding56_result_t)::binding
  real(real64),allocatable::guess(:),t(:),used(:,:)
  real(real128)::err,exterior,dm(2),residuals(3)
  integer::n,i,j,k,calls,a
  out=profile_gas62_trial_t();allocate(out%cell_status(0),out%root_calls(0));out%status=PG62_STATE
  if(.not.valid_state(c,s))return
  n=c%n;out%cell_status=spread(PG62_INPUT,1,n);out%root_calls=spread(0,1,n)
  out%status=PG62_WATER;if(.not.valid_forcing(c,s,f))return
  out%status=PG62_INPUT
  if(numerics%max_iterations<1.or.numerics%max_iterations>4096)return
  if(.not.ieee_is_finite(numerics%relaxation))return
  if(numerics%relaxation<=0.or.numerics%relaxation>1)return
  allocate(leaves(n),ledgers(n),guess(n),t(n),used(2,n));guess=s%temperature
  do i=1,numerics%max_iterations
   out%iterations=i;out%cell_status=PG62_INPUT
   do j=1,n
    out%cell_attempts=out%cell_attempts+1
    call root62(c,s,f,j,guess,t(j),leaves(j),ledgers(j),calls,k)
    out%root_evaluations=out%root_evaluations+calls;out%root_calls(j)=out%root_calls(j)+calls;out%cell_status(j)=k
    out%status=k;out%parent_status=ledgers(j)%status;if(k/=PG62_OK)return
    used(:,j)=leaves(j)%conduction
   enddo
   call parent_request62(c,s,f,t,leaves,q);call evaluate_phase_energy13(q,parent)
   out%status=PG62_CALORIC;out%parent_status=parent%status
   if(.not.parent%evaluated)return
   if(parent%status/=PE_OK.and.parent%status/=PE_ENERGY)return
   err=0
   do j=1,n
    err=max(err,maxval(abs(real(leaves(j)%conduction,real128)-real(q%conduction(j:j+1),real128))))
    do a=1,3
     err=max(err,maxval(abs(real(ledgers(j)%phase_energy_face(a,:),real128)- &
      real(parent%phase_energy_face(a,j:j+1),real128))))
    enddo
   enddo
   out%interface_error=err
   if(parent%admissible.and.err<=real(PE_ENERGY_LIMIT,real128)/1024)then
    h%ready=.true.;h%ports_known=.true.;h%context=c%identity;h%owner=f%owner;h%generation=int(f%generation)
    h%water_convention=SP56_ALL_WATER_PHASES;h%t0=f%t0;h%t1=f%t1
    h%water0=f%water0;h%water1=f%water1;h%face=f%face(1,:)
    h%source_in=f%source_in(1,:);h%source_out=f%source_out(1,:)
    phase%ready=.true.;phase%partition_known=.true.;phase%context=c%identity;phase%owner=f%owner
    phase%generation=h%generation;phase%t0=h%t0;phase%t1=h%t1;phase%caloric=q
    call evaluate_soil_phase_binding56(h,phase,binding);out%parent_status=binding%parent_status
    if(.not.binding%admissible)return
    call observe_exterior_phase_energy13(q,exterior,k);if(k/=PE_OK)return
    do a=1,2
     dm(a)=real(f%face(a,1),real128)-real(f%face(a,n+1),real128)+ &
      sum(real(f%source_in(a,:),real128))-sum(real(f%source_out(a,:),real128))
    enddo
    v%candidate=s;v%candidate%generation=f%generation;v%candidate%time=f%t1
    v%candidate%temperature=t;v%candidate%water=f%water1;v%candidate%theta=f%theta1
    v%candidate%exterior=s%exterior+[exterior,dm]
    do j=1,n
     v%candidate%cell_exterior(1,j)=s%cell_exterior(1,j)+real(ledgers(j)%net_energy(1),real128)
     do a=1,2
      v%candidate%cell_exterior(a+1,j)=s%cell_exterior(a+1,j)+real(f%face(a,j),real128)- &
       real(f%face(a,j+1),real128)+real(f%source_in(a,j),real128)-real(f%source_out(a,j),real128)
     enddo
    enddo
    residuals=[sum(real(parent%u1,real128)),sum(real(q%m1(1:2,:),real128)),sum(real(q%m1(3,:),real128))] &
     -sum(c%origin,dim=2)-v%candidate%exterior
    out%status=PG62_GLOBAL
    if(abs(residuals(1))>real(PE_ENERGY_LIMIT,real128).or.any(abs(residuals(2:3))>real(PE_MASS_LIMIT,real128)))return
    if(.not.valid_state(c,v%candidate))return
    v%before=s;v%request=q;v%binding=binding;v%leaf_request=leaves;v%leaf_ledger=ledgers
    v%used_temperature=guess;v%conductive_used=reshape(used,[2*n]);v%conductive_final=q%conduction
    v%interface_error=err;v%energy_residual=residuals(1);v%water_residual=residuals(2);v%gas_residual=residuals(3)
    v%exterior_increment=exterior;v%iterations=i;v%cell_attempts=out%cell_attempts
    v%root_evaluations=out%root_evaluations;v%root_calls=out%root_calls;v%cell_status=out%cell_status
    v%parent_status=binding%parent_status;v%status=PG62_OK;v%available=.true.;out=v;return
   endif
   guess=real(real(guess,real128)+real(numerics%relaxation,real128)*(real(t,real128)-real(guess,real128)),real64)
  enddo
  out%status=PG62_COUPLING
 end subroutine
 subroutine export_profile_gas62(c,s,words,status)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  integer::j,at
  allocate(words(0));status=PG62_STATE;if(.not.valid_state(c,s))return
  deallocate(words);allocate(words(25+9*c%n));words=0;words(1:4)=[MAGIC,1_int64,int(c%n,int64),s%generation]
  words(5)=transfer(s%time,words(5));words(6:13)=transfer(c%identity,words(6:13))
  words(14:19)=transfer(sum(c%origin,dim=2),words(14:19));words(20:25)=transfer(s%exterior,words(20:25))
  do j=1,c%n
   at=26+9*(j-1);words(at)=transfer(s%temperature(j),words(at));words(at+1)=transfer(s%water(j),words(at+1))
   words(at+2)=transfer(s%theta(j),words(at+2));words(at+3:at+8)=transfer(s%cell_exterior(:,j),words(at+3:at+8))
  enddo
  status=PG62_OK
 end subroutine
 subroutine import_profile_gas62(c,words,s,status)
  type(profile_gas62_context_t),intent(in)::c
  integer(int64),intent(in)::words(:)
  type(profile_gas62_state_t),intent(inout)::s
  integer,intent(out)::status
  type(profile_gas62_state_t)::v
  character(64)::identity
  integer(int64)::origins(6)
  integer::j,at
  status=PG62_NATIVE;if(.not.c%ready)return
  if(size(words)/=25+9*c%n)return
  if(words(1)/=MAGIC.or.words(2)/=1.or.words(3)/=int(c%n,int64))return
  identity=transfer(words(6:13),identity);if(identity/=c%identity)return
  origins=transfer(sum(c%origin,dim=2),origins);if(any(words(14:19)/=origins))return
  v%ready=.true.;v%context=c%identity;v%generation=words(4);v%time=transfer(words(5),v%time)
  v%exterior=transfer(words(20:25),v%exterior)
  allocate(v%temperature(c%n),v%water(c%n),v%theta(c%n),v%cell_exterior(3,c%n))
  do j=1,c%n
   at=26+9*(j-1);v%temperature(j)=transfer(words(at),v%temperature(j));v%water(j)=transfer(words(at+1),v%water(j))
   v%theta(j)=transfer(words(at+2),v%theta(j));v%cell_exterior(:,j)=transfer(words(at+3:at+8),v%cell_exterior(:,j))
  enddo
  if(.not.valid_state(c,v))return
  s=v;status=PG62_OK
 end subroutine
 subroutine commit_profile_gas62(c,s,trial,status)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(inout)::s
  type(profile_gas62_trial_t),intent(in)::trial
  integer,intent(out)::status
  integer(int64),allocatable::actual(:),before(:),candidate(:)
  integer::k
  status=PG62_STATE
  if(.not.trial%available.or.trial%status/=PG62_OK.or..not.trial%binding%admissible)return
  call export_profile_gas62(c,s,actual,k);if(k/=PG62_OK)return
  call export_profile_gas62(c,trial%before,before,k);if(k/=PG62_OK)return
  if(size(actual)/=size(before))return
  if(any(actual/=before))return
  call export_profile_gas62(c,trial%candidate,candidate,k);if(k/=PG62_OK)return
  s=trial%candidate;status=PG62_OK
 end subroutine
 subroutine inspect_profile_gas62(c,s,ready,generation,time,t,water,theta,cell_exterior,exterior,origins)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  logical,intent(out)::ready
  integer(int64),intent(out)::generation
  real(real64),intent(out)::time
  real(real64),allocatable,intent(out)::t(:),water(:),theta(:)
  real(real128),allocatable,intent(out)::cell_exterior(:,:),origins(:,:)
  real(real128),intent(out)::exterior(3)
  allocate(t(0),water(0),theta(0),cell_exterior(0,0),origins(0,0));generation=0;time=0;exterior=0
  ready=valid_state(c,s);if(.not.ready)return
  generation=s%generation;time=s%time;t=s%temperature;water=s%water;theta=s%theta
  cell_exterior=s%cell_exterior;exterior=s%exterior;origins=c%origin
 end subroutine
 subroutine inspect_trial_profile_gas62(trial,status,available,iterations,attempts,evaluations,cell_status,root_calls, &
   interface_error,residuals,exterior,used_t,conductive_used,conductive_final,candidate,request,binding,leaves,ledgers)
  type(profile_gas62_trial_t),intent(in)::trial
  integer,intent(out)::status,iterations,attempts,evaluations
  logical,intent(out)::available
  integer,allocatable,intent(out)::cell_status(:),root_calls(:)
  real(real128),intent(out)::interface_error,residuals(3),exterior
  real(real64),allocatable,intent(out)::used_t(:),conductive_used(:),conductive_final(:)
  type(profile_gas62_state_t),intent(out)::candidate
  type(phase_energy13_request_t),intent(out)::request
  type(soil_phase_binding56_result_t),intent(out)::binding
  type(phase_energy13_request_t),allocatable,intent(out)::leaves(:)
  type(phase_energy13_result_t),allocatable,intent(out)::ledgers(:)
  status=trial%status;available=trial%available;iterations=trial%iterations
  attempts=trial%cell_attempts;evaluations=trial%root_evaluations;interface_error=trial%interface_error
  residuals=[trial%energy_residual,trial%water_residual,trial%gas_residual];exterior=trial%exterior_increment
  candidate=profile_gas62_state_t();request=phase_energy13_request_t();binding=soil_phase_binding56_result_t()
  allocate(cell_status(0),root_calls(0),used_t(0),conductive_used(0),conductive_final(0),leaves(0),ledgers(0))
  if(allocated(trial%cell_status))cell_status=trial%cell_status
  if(allocated(trial%root_calls))root_calls=trial%root_calls
  if(.not.trial%available)return
  candidate=trial%candidate;request=trial%request;binding=trial%binding;leaves=trial%leaf_request;ledgers=trial%leaf_ledger
  used_t=trial%used_temperature;conductive_used=trial%conductive_used;conductive_final=trial%conductive_final
 end subroutine
 subroutine observe_profile_gas62_stocks(c,s,energy,water,gas,status)
  type(profile_gas62_context_t),intent(in)::c
  type(profile_gas62_state_t),intent(in)::s
  real(real128),allocatable,intent(out)::energy(:),water(:),gas(:)
  integer,intent(out)::status
  allocate(energy(0),water(0),gas(0));status=PG62_STATE
  if(.not.valid_state(c,s))return
  deallocate(energy,water,gas);allocate(energy(c%n),water(c%n),gas(c%n))
  call stocks62(c,s%temperature,s%theta,energy,water,gas,status)
 end subroutine
end module
