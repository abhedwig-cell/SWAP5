! Opt-in staged surface/atmosphere and rigid prescribed-flux frozen soil.
! Separate variable-profile owner; all E33/E39/58/59/60 bodies remain literal.
module mod_surface_profile_energy61
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_phase_energy13
 use mod_pure_water_phase31
 use mod_open_water_phase33
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t,query_atmosphere_heat39,AP39_OK
 use mod_soil_phase_inventory_binding56
 use mod_open_soil_energy58,only:open_soil58_context_t,open_soil58_initial_t,open_soil58_trial_t, &
  create_open_soil58,query_open_soil58,OS58_OK
 use mod_profile_soil_energy61
 implicit none
 private
 integer,parameter,public::SP61_OK=0,SP61_INPUT=6151,SP61_CONTEXT=6152,SP61_STATE=6153, &
  SP61_PHASE=6154,SP61_SOIL=6155,SP61_ATMOSPHERE=6156,SP61_COUPLING=6157,SP61_CALORIC=6158, &
  SP61_GLOBAL=6159,SP61_NATIVE=6160,SP61_NUMERIC=6161
 integer(int64),parameter::MAGIC=int(z'5335535052303631',int64)
 type,public::surface_profile61_parameters_t
  logical::known=.false.
  character(128)::owner=''
  type(profile_soil61_parameters_t)::soil
  type(pure_water31_properties_t)::surface
  real(real64)::surface_conductance=0,retention=0,albedo=0,emissivity=0,sigma=0,air_contact_W_m2_K=0
 end type
 type,public::surface_profile61_initial_t
  logical::known=.false.
  character(128)::owner=''
  type(profile_soil61_initial_t)::soil
  type(open_water33_state_t)::surface
 end type
 type,public::surface_profile61_interval_t
  logical::ready=.false.
  character(64)::context=''
  integer(int64)::generation=0
  real(real64)::t0=0,t1=0
 end type
 type,public::surface_profile61_water_t
  logical::known=.false.,liquid_only_known=.false.
  character(128)::owner=''
  real(real64)::bottom_face=0
  real(real64),allocatable::interior_face(:),source_in(:),source_out(:)
 end type
 type,public::surface_profile61_forcing_t
  logical::known=.false.
  character(128)::owner=''
  real(real64)::shortwave=0,longwave_down=0,air_temperature=0
  logical::atmosphere_known(3)=.false.
  real(real64)::rain=0,snow=0,rain_temperature=0,snow_temperature=0,sublimation=0,evaporation=0
  logical::rain_temperature_known=.false.,snow_temperature_known=.false.
  real(real64)::bottom_temperature=0,bottom_conduction=0
  real(real64),allocatable::soil_heat(:),soil_source_temperature(:)
  logical::bottom_temperature_known=.false.
  logical,allocatable::soil_heat_known(:),soil_source_known(:)
  logical::bottom_conduction_known=.false.
 end type
 type,public::surface_profile61_numerics_t
  integer::max_iterations=64,max_bare_iterations=128
  real(real64)::relaxation=1
  type(profile_soil61_numerics_t)::soil
 end type
 type,public::surface_profile61_context_t
  private
  logical::ready=.false.
  integer::ncells=0
  character(64)::identity='',soil_id=''
  character(64),allocatable::cell_ids(:)
  type(surface_profile61_parameters_t)::p
  type(surface_profile61_initial_t)::initial
  type(profile_soil61_context_t)::soil
  type(open_soil58_context_t),allocatable::query(:)
  type(phase_energy13_request_t)::caloric_material
  real(real128)::energy_origin=0,mass_origin=0
 end type
 type,public::surface_profile61_state_t
  private
  logical::ready=.false.
  character(64)::context=''
  type(profile_soil61_state_t)::soil
  type(open_water33_state_t)::surface
  real(real128)::exterior=0,water=0
 end type
 type,public::surface_profile61_observation_t
  integer::status=SP61_INPUT,iterations=0,phase_calls=0,soil_calls=0,soil_cell_calls=0
  integer::phase_status=-1,phase_stages=0,soil_status=-1,soil_iterations=0
  integer,allocatable::soil_cell_status(:)
  integer::parent_status=PE_INPUT,bare_evaluations=0,atmosphere_queries=0,caloric_queries=0
  logical::available=.false.,bare=.false.,liquid_donor_known=.false.
  real(real64)::surface_temperature_used=0,liquid_face=0,liquid_donor_temperature=0
  real(real128)::contact=0,atmosphere=0,atmosphere_parts(4)=0,interface_error=0
  real(real128)::contact_residual=0,atmosphere_residual=0,skin_residual=0,heat_rounding=0
  real(real128)::energy_residual=0,mass_residual=0,exterior_increment=0,water_increment=0
  type(open_water33_forcing_t)::active_surface
  type(open_water33_result_t)::phase
  type(hydraulic_inventory56_t)::hydraulic
  type(soil_phase_observation56_t)::soil_phase
  type(soil_phase_binding56_result_t)::soil_binding
 end type
 type,public::surface_profile61_trial_t
  private
  type(surface_profile61_observation_t)::observation
  type(surface_profile61_state_t)::before,candidate
  type(profile_soil61_trial_t)::soil_trial
 end type
 public::create_surface_profile61,seed_surface_profile61,trial_surface_profile61,commit_surface_profile61
 public::inspect_surface_profile61,inspect_trial_surface_profile61,export_surface_profile61,import_surface_profile61
 public::surface_profile61_words,surface_profile61_cells
 public::observe_surface_profile61_leaf_trials
contains
 subroutine observe_surface_profile61_leaf_trials(trial,children,used_t,conductive_used,conductive_final,status)
  type(surface_profile61_trial_t),intent(in)::trial
  type(open_soil58_trial_t),allocatable,intent(out)::children(:)
  real(real64),allocatable,intent(out)::used_t(:),conductive_used(:),conductive_final(:)
  integer,intent(out)::status
  integer::k
  allocate(children(0),used_t(0),conductive_used(0),conductive_final(0));status=SP61_STATE
  if(.not.trial%observation%available.or.trial%observation%status/=SP61_OK)return
  call observe_profile_soil61_leaf_trials(trial%soil_trial,children,used_t,conductive_used,conductive_final,k)
  if(k/=PF61_OK)then
   if(allocated(children))deallocate(children)
   if(allocated(used_t))deallocate(used_t)
   if(allocated(conductive_used))deallocate(conductive_used)
   if(allocated(conductive_final))deallocate(conductive_final)
   allocate(children(0),used_t(0),conductive_used(0),conductive_final(0));return
  endif
  status=SP61_OK
 end subroutine
 integer function surface_profile61_cells(c)result(n)
  type(surface_profile61_context_t),intent(in)::c
  n=0;if(c%ready)n=c%ncells
 end function
 integer function surface_profile61_words(c)result(n)
  type(surface_profile61_context_t),intent(in)::c
  n=0;if(c%ready)n=23+profile_soil61_words(c%soil)
 end function
 logical function hex_id(id)result(ok)
  character(*),intent(in)::id
  integer::i
  ok=.false.;if(len_trim(id)/=64)return
  do i=1,64
   if(index('0123456789abcdef',id(i:i))==0)return
  enddo
  ok=.true.
 end function
 subroutine surface_stock(properties,s,energy,mass,status)
  type(pure_water31_properties_t),intent(in)::properties
  type(open_water33_state_t),intent(in)::s
  real(real128),intent(out)::energy,mass
  integer,intent(out)::status
  type(pure_water31_result_t)::q
  energy=0;mass=0;status=SP61_STATE
  if(any(.not.ieee_is_finite([s%water%liquid,s%water%ice,s%water%temperature])))return
  if(min(s%water%liquid,s%water%ice)<0)return
  if(s%water%liquid==0.and.s%water%ice==0)then
   if(s%temperature_available.or.s%water%temperature/=0)return
   status=SP61_OK;return
  endif
  if(.not.s%temperature_available)return
  ! Public unchanged31 and its real E13 ledger own physical state/stock validation.
  call trial_pure_water31(properties,s%water,0d0,.true.,q)
  if(.not.q%candidate_available.or..not.q%ledger%admissible)return
  energy=real(q%ledger%u0(1),real128)
  mass=real(s%water%liquid,real128)+real(s%water%ice,real128);status=SP61_OK
 end subroutine
 subroutine atmosphere_forcing(c,f,dt,a)
  type(surface_profile61_context_t),intent(in)::c
  type(surface_profile61_forcing_t),intent(in)::f
  real(real128),intent(in)::dt
  type(atmosphere39_forcing_t),intent(out)::a
  a%owner=f%owner;a%forcing_available=f%known.and.all(f%atmosphere_known);a%properties_available=c%p%known
  a%shortwave_j_m2=f%shortwave;a%longwave_down_j_m2=f%longwave_down;a%air_temperature_c=f%air_temperature
  a%duration_seconds=real(dt,real64);a%albedo=c%p%albedo;a%emissivity=c%p%emissivity;a%sigma_j_m2_s_K4=c%p%sigma
  a%air_contact_j_m2_K=real(real(c%p%air_contact_W_m2_K,real128)*dt,real64)
 end subroutine
 subroutine create_surface_profile61(p,initial,identity,soil_id,cell_ids,c,status)
  type(surface_profile61_parameters_t),intent(in)::p
  type(surface_profile61_initial_t),intent(in)::initial
  character(*),intent(in)::identity,soil_id,cell_ids(:)
  type(surface_profile61_context_t),intent(out)::c
  integer,intent(out)::status
  type(surface_profile61_context_t)::v
  type(profile_soil61_state_t)::seed
  type(open_soil58_initial_t)::qi
  type(open_water33_state_t)::empty
  type(open_water33_forcing_t)::zero
  type(open_water33_result_t)::material
  type(atmosphere39_forcing_t)::a
  type(surface_profile61_forcing_t)::f
  real(real128)::eo,mo,ex,wa,se,sm,value,parts(4)
  real(real64)::time
  real(real64),allocatable::t(:),mass(:)
  integer(int64)::gen
  integer::i,j,k,nc
  logical::ready
  c=surface_profile61_context_t();status=SP61_INPUT
  if(.not.p%known.or.len_trim(p%owner)==0.or..not.initial%known.or.len_trim(initial%owner)==0)return
  if(.not.hex_id(identity).or..not.hex_id(soil_id).or.identity==soil_id)return
  if(.not.allocated(p%soil%soil))return
  nc=size(p%soil%soil);if(nc<1.or.nc>PF61_MAX_CELLS)return
  if(size(cell_ids)/=nc)return
  do i=1,nc
   if(.not.hex_id(cell_ids(i)).or.cell_ids(i)==identity.or.cell_ids(i)==soil_id)return
   do j=1,i-1
    if(cell_ids(i)==cell_ids(j))return
   enddo
  enddo
  if(any(.not.ieee_is_finite([p%surface_conductance,p%retention,p%albedo,p%emissivity,p%sigma,p%air_contact_W_m2_K])))return
  if(p%surface_conductance<=0.or.p%retention<0.or.p%retention>1.or.p%air_contact_W_m2_K<0)return
  if(p%soil%soil(1)%water_cp/=PW31_LIQUID_CP.or.p%soil%soil(1)%latent/=PW31_FUSION)return
  if(p%surface%ice_cp/=p%soil%soil(1)%ice_cp.or.p%soil%soil(1)%tm/=273.15d0)return
  if(p%surface%tmin/=p%soil%soil(1)%tmin.or.p%surface%tmax/=p%soil%soil(1)%tmax)return
  if(p%surface%tmin<=-273.15d0)return
  call surface_stock(p%surface,initial%surface,se,sm,k);if(k/=SP61_OK)return
  v%p=p;v%initial=initial;v%identity=identity;v%soil_id=soil_id;v%cell_ids=cell_ids;v%ncells=nc;allocate(v%query(nc))
  call create_profile_soil61(p%soil,initial%soil,soil_id,cell_ids,v%soil,k);if(k/=PF61_OK)return
  call seed_profile_soil61(v%soil,seed,k);if(k/=PF61_OK)return
  call inspect_profile_soil61(v%soil,seed,ready,gen,time,t,mass,eo,mo,ex,wa);if(.not.ready)return
  do i=1,nc
   qi%known=.true.;qi%owner=initial%owner;qi%temperature=initial%soil%temperature(i)
   qi%time=initial%soil%time;qi%total_water=initial%soil%total_water(i)
   call create_open_soil58(p%soil%soil(i),qi,cell_ids(i),v%query(i),k);if(k/=OS58_OK)return
  enddo
  ! Empty E33 material observation provides the real three-phase caloric schema.
  ! It is not a seed, stored surface inventory, or an origin reset.
  zero%available=.true.;zero%owner=p%owner;zero%retention=p%retention
  call trial_open_water33(p%surface,empty,zero,material)
  if(.not.material%candidate_available.or..not.material%mix_ledger%admissible)return
  v%caloric_material=material%mix_request
  f%known=.true.;f%owner=p%owner;f%atmosphere_known=.true.
  call atmosphere_forcing(v,f,1._real128,a);call query_atmosphere_heat39(a,0d0,.true.,value,parts,k)
  if(k/=AP39_OK)return
  v%energy_origin=eo+se;v%mass_origin=mo+sm;v%ready=.true.;c=v;status=SP61_OK
 end subroutine
 subroutine physical_stocks(c,s,energy,mass,status)
  type(surface_profile61_context_t),intent(in)::c
  type(surface_profile61_state_t),intent(in)::s
  real(real128),intent(out)::energy,mass
  integer,intent(out)::status
  integer(int64)::gen
  real(real64)::clock,l,ice
  real(real64),allocatable::t(:),m(:)
  real(real128)::eo,mo,ex,wa,u,total,se,sm
  logical::ready
  integer::i,k
  energy=0;mass=0;status=SP61_STATE
  if(.not.c%ready.or..not.s%ready.or.s%context/=c%identity)return
  call inspect_profile_soil61(c%soil,s%soil,ready,gen,clock,t,m,eo,mo,ex,wa);if(.not.ready)return
  call surface_stock(c%p%surface,s%surface,se,sm,k);if(k/=SP61_OK)return
  energy=se;mass=sm
  do i=1,c%ncells
   call query_open_soil58(c%query(i),m(i),t(i),l,ice,total,u,k);if(k/=OS58_OK)return
   energy=energy+u;mass=mass+total
  enddo
  status=SP61_OK
 end subroutine
 logical function valid_state(c,s)result(ok)
  type(surface_profile61_context_t),intent(in)::c
  type(surface_profile61_state_t),intent(in)::s
  real(real128)::energy,mass
  integer::k
  ok=.false.
  if(any(.not.ieee_is_finite([s%exterior,s%water])))return
  call physical_stocks(c,s,energy,mass,k);if(k/=SP61_OK)return
  if(abs(energy-c%energy_origin-s%exterior)>real(PE_ENERGY_LIMIT,real128))return
  if(abs(mass-c%mass_origin-s%water)>real(PE_MASS_LIMIT,real128))return
  ok=.true.
 end function
 subroutine seed_surface_profile61(c,s,status)
  type(surface_profile61_context_t),intent(in)::c
  type(surface_profile61_state_t),intent(inout)::s
  integer,intent(out)::status
  type(surface_profile61_state_t)::v
  integer::k
  status=SP61_STATE;if(.not.c%ready.or.s%ready)return
  call seed_profile_soil61(c%soil,v%soil,k);if(k/=PF61_OK)return
  v%surface=c%initial%surface;v%context=c%identity;v%ready=.true.
  if(.not.valid_state(c,v))return
  s=v;status=SP61_OK
 end subroutine
 logical function valid_input(c,s,interval,water,f,n)result(ok)
  type(surface_profile61_context_t),intent(in)::c
  type(surface_profile61_state_t),intent(in)::s
  type(surface_profile61_interval_t),intent(in)::interval
  type(surface_profile61_water_t),intent(in)::water
  type(surface_profile61_forcing_t),intent(in)::f
  type(surface_profile61_numerics_t),intent(in)::n
  logical::ready,bare
  integer(int64)::gen
  real(real64)::clock
  real(real64),allocatable::t(:),mass(:)
  real(real128)::eo,mo,ex,wa,dt
  ok=.false.
  if(.not.interval%ready.or.interval%context/=c%identity.or..not.water%known.or..not.water%liquid_only_known)return
  if(.not.f%known.or.len_trim(f%owner)==0.or.len_trim(water%owner)==0)return
  if(.not.allocated(water%interior_face).or..not.allocated(water%source_in).or..not.allocated(water%source_out))return
  if(size(water%interior_face)/=c%ncells-1.or.size(water%source_in)/=c%ncells.or.size(water%source_out)/=c%ncells)return
  if(.not.allocated(f%soil_heat).or..not.allocated(f%soil_source_temperature))return
  if(.not.allocated(f%soil_heat_known).or..not.allocated(f%soil_source_known))return
  if(size(f%soil_heat)/=c%ncells.or.size(f%soil_source_temperature)/=c%ncells)return
  if(size(f%soil_heat_known)/=c%ncells.or.size(f%soil_source_known)/=c%ncells)return
  if(any(.not.f%atmosphere_known).or.any(.not.f%soil_heat_known).or..not.f%bottom_conduction_known)return
  if(any(.not.ieee_is_finite([interval%t0,interval%t1,water%interior_face,water%bottom_face,water%source_in,water%source_out, &
   f%shortwave,f%longwave_down,f%air_temperature,f%rain,f%snow,f%rain_temperature,f%snow_temperature,f%sublimation,f%evaporation, &
   f%soil_heat,f%soil_source_temperature,f%bottom_temperature,f%bottom_conduction,n%relaxation])))return
  if(minval([water%source_in,water%source_out,f%rain,f%snow,f%sublimation,f%evaporation])<0)return
  if(any(water%source_in>0.and..not.f%soil_source_known))return
  if(water%bottom_face<0.and..not.f%bottom_temperature_known)return
  if(f%rain>0.and..not.f%rain_temperature_known)return
  if(f%snow>0.and..not.f%snow_temperature_known)return
  if(n%max_iterations<1.or.n%max_iterations>256.or.n%max_bare_iterations<1.or.n%max_bare_iterations>256)return
  if(n%relaxation<=0.or.n%relaxation>1)return
  call inspect_profile_soil61(c%soil,s%soil,ready,gen,clock,t,mass,eo,mo,ex,wa);if(.not.ready)return
  if(interval%generation/=gen+1.or.interval%generation>int(huge(1),int64))return
  if(interval%t0/=clock.or.interval%t1<=clock)return
  dt=(real(interval%t1,real128)-real(interval%t0,real128))*real(c%p%soil%seconds_per_time_unit,real128)
  if(.not.ieee_is_finite(dt).or.dt<=0.or.dt>real(huge(1d0),real128))return
  bare=s%surface%water%liquid==0.and.s%surface%water%ice==0.and.f%rain==0.and.f%snow==0
  if(bare.and.f%sublimation/=0)return
  if(.not.bare.and.f%evaporation/=0)return
  ok=.true.
 end function
 subroutine bare_temperature(c,a,evap,soil_t,dt,n,t,calls,caloric_calls,status)
  type(surface_profile61_context_t),intent(in)::c
  type(atmosphere39_forcing_t),intent(in)::a
  real(real64),intent(in)::evap,soil_t
  real(real128),intent(in)::dt
  type(surface_profile61_numerics_t),intent(in)::n
  real(real64),intent(out)::t
  integer,intent(out)::calls,caloric_calls,status
  real(real64)::lo,hi,mid,previous
  real(real128)::hl,left,right,res
  integer::j,k
  t=0;calls=0;caloric_calls=0;status=SP61_CALORIC
  call observe_specific_enthalpy_phase_energy13(c%caloric_material,1,soil_t,.true.,hl,k);caloric_calls=caloric_calls+1
  if(k/=PE_OK)return
  lo=c%p%surface%tmin;hi=c%p%surface%tmax
  call residual(lo,left,k)
  if(k/=SP61_OK)then
   status=k;return
  endif
  call residual(hi,right,k)
  if(k/=SP61_OK)then
   status=k;return
  endif
  status=SP61_ATMOSPHERE;if(left<0.or.right>0)return
  previous=huge(previous);status=SP61_NUMERIC
  do j=1,n%max_bare_iterations
   mid=real((real(lo,real128)+real(hi,real128))/2,real64)
   call residual(mid,res,k)
   if(k/=SP61_OK)then
    status=k;return
   endif
   if(abs(res)<=real(PE_ENERGY_LIMIT,real128)/16384)then
    t=mid;status=SP61_OK;return
   endif
   if(mid==previous)return
   previous=mid
   if(res>0)then
    lo=mid
   else
    hi=mid
   endif
  enddo
 contains
  subroutine residual(x,value,code)
   real(real64),intent(in)::x
   real(real128),intent(out)::value
   integer,intent(out)::code
   real(real128)::heat,parts(4),hv
   integer::q
   value=0;code=SP61_ATMOSPHERE
   call query_atmosphere_heat39(a,x,.true.,heat,parts,q);calls=calls+1;if(q/=AP39_OK)return
   code=SP61_CALORIC
   call observe_specific_enthalpy_phase_energy13(c%caloric_material,2,x,.true.,hv,q);caloric_calls=caloric_calls+1
   if(q/=PE_OK)return
   value=heat-real(c%p%surface_conductance,real128)*dt*(real(x,real128)-real(soil_t,real128))-real(evap,real128)*(hv-hl)
   code=SP61_NUMERIC;if(.not.ieee_is_finite(value))return
   code=SP61_OK
  end subroutine
 end subroutine
 subroutine trial_surface_profile61(c,s,interval,water,f,n,out)
  type(surface_profile61_context_t),intent(in)::c
  type(surface_profile61_state_t),intent(in)::s
  type(surface_profile61_interval_t),intent(in)::interval
  type(surface_profile61_water_t),intent(in)::water
  type(surface_profile61_forcing_t),intent(in)::f
  type(surface_profile61_numerics_t),intent(in)::n
  type(surface_profile61_trial_t),intent(out)::out
  type(surface_profile61_trial_t)::v
  type(surface_profile61_observation_t)::obs
  type(atmosphere39_forcing_t)::a
  type(open_water33_forcing_t)::phase_f
  type(open_water33_result_t)::phase
  type(profile_soil61_forcing_t)::sf
  type(profile_soil61_state_t)::candidate_soil
  type(hydraulic_inventory56_t)::h,observed
  type(soil_phase_observation56_t)::pobs
  type(soil_phase_binding56_result_t)::binding
  type(open_soil58_trial_t),allocatable::children(:)
  real(real64)::clock,guess(c%ncells),surface_guess,used,qtop,contact64
  real(real64),allocatable::t0(:),mass(:),tnew(:),newmass(:),used61(:),cused(:),cfinal(:)
  real(real128)::dt,eo,mo,ex,wa,contact,atmos_used,atmos_actual,parts(4),value,child_er,child_mr,child_interface
  real(real128)::soil_exterior,top_adv,bottom_adv,precipitation,vapor,hv,ext,mext,energy,total
  integer(int64)::gen
  integer::j,i,k,code,status,iterations,calls,parent,bcalls,bcaloric
  integer,allocatable::cstatus(:)
  logical::ready,available,bare
  out=surface_profile61_trial_t();out%observation%status=SP61_STATE
  allocate(out%observation%soil_cell_status(c%ncells));out%observation%soil_cell_status=-1
  if(.not.valid_state(c,s))return
  out%observation%status=SP61_INPUT
  if(.not.valid_input(c,s,interval,water,f,n))return
  call inspect_profile_soil61(c%soil,s%soil,ready,gen,clock,t0,mass,eo,mo,ex,wa)
  dt=(real(interval%t1,real128)-real(interval%t0,real128))*real(c%p%soil%seconds_per_time_unit,real128)
  call atmosphere_forcing(c,f,dt,a)
  bare=s%surface%water%liquid==0.and.s%surface%water%ice==0.and.f%rain==0.and.f%snow==0
  guess=t0;surface_guess=0;if(s%surface%temperature_available)surface_guess=s%surface%water%temperature
  out%observation%bare=bare
  do j=1,n%max_iterations
   out%observation%iterations=j;out%observation%status=SP61_NUMERIC
   out%observation%phase_status=-1;out%observation%phase_stages=0;out%observation%soil_status=-1
   out%observation%soil_iterations=0;out%observation%soil_cell_status=-1;out%observation%parent_status=PE_INPUT
   obs=surface_profile61_observation_t();allocate(obs%soil_cell_status(c%ncells));obs%soil_cell_status=-1
   obs%bare=bare;phase=open_water33_result_t();phase_f=open_water33_forcing_t()
   if(bare)then
    call bare_temperature(c,a,f%evaporation,guess(1),dt,n,used,bcalls,bcaloric,k)
    out%observation%bare_evaluations=out%observation%bare_evaluations+bcalls
    out%observation%atmosphere_queries=out%observation%atmosphere_queries+bcalls
    out%observation%caloric_queries=out%observation%caloric_queries+bcaloric
    if(k/=SP61_OK)then
     out%observation%status=k;return
    endif
    qtop=-f%evaporation
    call query_atmosphere_heat39(a,used,.true.,atmos_used,parts,k)
    out%observation%atmosphere_queries=out%observation%atmosphere_queries+1
    if(k/=AP39_OK)then
     out%observation%status=SP61_ATMOSPHERE;return
    endif
    contact=real(c%p%surface_conductance,real128)*dt*(real(used,real128)-real(guess(1),real128))
    if(.not.ieee_is_finite(contact).or.abs(contact)>real(huge(1d0),real128))return
    contact64=real(contact,real64)
   else
    call query_atmosphere_heat39(a,surface_guess,.true.,atmos_used,parts,k)
    out%observation%atmosphere_queries=out%observation%atmosphere_queries+1
    if(k/=AP39_OK)then
     out%observation%status=SP61_ATMOSPHERE;return
    endif
    contact=real(c%p%surface_conductance,real128)*dt*(real(surface_guess,real128)-real(guess(1),real128))
    if(.not.ieee_is_finite(contact).or.abs(contact)>real(huge(1d0),real128))return
    contact64=real(contact,real64);value=atmos_used-real(contact64,real128)
    if(.not.ieee_is_finite(value).or.abs(value)>real(huge(1d0),real128))return
    phase_f%available=.true.;phase_f%owner=f%owner;phase_f%rain=f%rain;phase_f%snow=f%snow
    phase_f%rain_t=f%rain_temperature;phase_f%snow_t=f%snow_temperature
    phase_f%rain_t_known=f%rain_temperature_known;phase_f%snow_t_known=f%snow_temperature_known
    phase_f%sublimation=f%sublimation;phase_f%retention=c%p%retention;phase_f%heat=real(value,real64)
    call trial_open_water33(c%p%surface,s%surface,phase_f,phase)
    out%observation%phase_calls=out%observation%phase_calls+1
    out%observation%phase_status=phase%status;out%observation%phase_stages=phase%completed_stages
    if(.not.phase%candidate_available.or..not.phase%export_available.or.phase%status/=OW33_OK)then
     out%observation%status=SP61_PHASE;return
    endif
    used=phase%heated%temperature;qtop=phase%liquid_export
    if(qtop>0.and.phase%liquid_export_t/=used)return
    obs%heat_rounding=real(phase_f%heat,real128)+real(contact64,real128)-atmos_used
   endif
   h%ready=.true.;h%ports_known=.true.;h%context=c%soil_id;h%owner=water%owner
   h%water_convention=SP56_ALL_WATER_PHASES;h%generation=int(interval%generation);h%t0=interval%t0;h%t1=interval%t1
   h%water0=mass;h%face=[qtop,water%interior_face,water%bottom_face];h%source_in=water%source_in;h%source_out=water%source_out
   h%water1=real(real(mass,real128)+real(h%face(:c%ncells),real128)-real(h%face(2:),real128) &
    +real(water%source_in,real128)-real(water%source_out,real128),real64)
   sf%owner=f%owner;sf%liquid_only_known=.true.;sf%boundary_temperature=[used,f%bottom_temperature]
   sf%boundary_known=[.true.,f%bottom_temperature_known];sf%source_temperature=f%soil_source_temperature
   sf%source_known=f%soil_source_known;sf%heat=f%soil_heat;sf%heat_known=f%soil_heat_known
   sf%conduction_boundary=[contact64,f%bottom_conduction];sf%conduction_known=[.true.,f%bottom_conduction_known]
   call trial_profile_soil61(c%soil,s%soil,h,sf,n%soil,v%soil_trial)
   out%observation%soil_calls=out%observation%soil_calls+1
   call inspect_trial_profile_soil61(v%soil_trial,status,available,iterations,calls,cstatus,parent, &
    child_interface,child_er,child_mr,soil_exterior,used61,cused,cfinal,candidate_soil,observed,pobs,binding,children)
   out%observation%soil_cell_calls=out%observation%soil_cell_calls+calls
   out%observation%soil_status=status;out%observation%soil_iterations=iterations
   out%observation%soil_cell_status=cstatus;out%observation%parent_status=parent
   if(status/=PF61_OK.or..not.available.or..not.binding%admissible)then
    out%observation%status=SP61_SOIL;return
   endif
   call inspect_profile_soil61(c%soil,candidate_soil,ready,gen,clock,tnew,newmass,eo,mo,ex,wa)
   if(.not.ready)return
   call observe_outer_advective_phase_energy13(pobs%caloric,top_adv,bottom_adv,k)
   out%observation%caloric_queries=out%observation%caloric_queries+1
   if(k/=PE_OK)then
    out%observation%status=SP61_CALORIC;return
   endif
   call query_atmosphere_heat39(a,used,.true.,atmos_actual,parts,k)
   out%observation%atmosphere_queries=out%observation%atmosphere_queries+1
   if(k/=AP39_OK)then
    out%observation%status=SP61_ATMOSPHERE;return
   endif
   precipitation=0;vapor=0
   if(f%rain>0)then
    call enthalpy(1,f%rain_temperature,f%rain_temperature_known,hv,k);if(k/=SP61_OK)return
    precipitation=precipitation+real(f%rain,real128)*hv
   endif
   if(f%snow>0)then
    call enthalpy(3,f%snow_temperature,f%snow_temperature_known,hv,k);if(k/=SP61_OK)return
    precipitation=precipitation+real(f%snow,real128)*hv
   endif
   if(bare)then
    call enthalpy(2,used,.true.,hv,k);if(k/=SP61_OK)return
    vapor=real(f%evaporation,real128)*hv
    obs%skin_residual=atmos_actual-real(contact64,real128)-vapor-top_adv
   elseif(phase%vapor_export>0)then
    call enthalpy(2,phase%vapor_export_t,.true.,hv,k);if(k/=SP61_OK)return
    vapor=real(phase%vapor_export,real128)*hv
   endif
   obs%contact_residual=real(contact64,real128)-real(c%p%surface_conductance,real128)*dt*(real(used,real128)-real(tnew(1),real128))
   obs%atmosphere_residual=atmos_actual-atmos_used
   obs%interface_error=max(abs(obs%contact_residual),abs(obs%atmosphere_residual),abs(obs%skin_residual),abs(obs%heat_rounding))
   out%observation%interface_error=obs%interface_error
   ! Stronger internal target resolves the low-capacity skin/ice temperature;
   ! the original fixed physical acceptance budgets are never relaxed.
   if(obs%interface_error<=real(PE_ENERGY_LIMIT,real128)/1024)then
    ! All terms are actual exterior ports; no stock residual supplies heat.
    ext=soil_exterior-real(contact64,real128)-top_adv+atmos_actual+precipitation-vapor
    mext=-real(h%face(c%ncells+1),real128)+sum(real(h%source_in,real128))-sum(real(h%source_out,real128)) &
     +real(f%rain,real128)+real(f%snow,real128)-real(f%sublimation,real128)-real(f%evaporation,real128)
    v%before=s;v%candidate=s;v%candidate%soil=candidate_soil
    if(bare)then
     v%candidate%surface=open_water33_state_t()
    else
     v%candidate%surface=phase%candidate
    endif
    v%candidate%exterior=s%exterior+ext;v%candidate%water=s%water+mext
    call physical_stocks(c,v%candidate,energy,total,k)
    out%observation%status=SP61_GLOBAL;if(k/=SP61_OK)return
    obs%energy_residual=energy-c%energy_origin-v%candidate%exterior
    obs%mass_residual=total-c%mass_origin-v%candidate%water
    out%observation%energy_residual=obs%energy_residual;out%observation%mass_residual=obs%mass_residual
    if(.not.valid_state(c,v%candidate))return
    obs%status=SP61_OK;obs%available=.true.;obs%iterations=j
    obs%phase_calls=out%observation%phase_calls;obs%soil_calls=out%observation%soil_calls
    obs%soil_cell_calls=out%observation%soil_cell_calls;obs%phase_status=out%observation%phase_status
    obs%phase_stages=out%observation%phase_stages;obs%soil_status=status;obs%soil_iterations=iterations
    obs%soil_cell_status=cstatus;obs%parent_status=parent
    obs%bare_evaluations=out%observation%bare_evaluations;obs%atmosphere_queries=out%observation%atmosphere_queries
    obs%caloric_queries=out%observation%caloric_queries;obs%surface_temperature_used=used;obs%liquid_face=qtop
    obs%liquid_donor_known=qtop/=0
    if(qtop>0)obs%liquid_donor_temperature=used
    if(qtop<0)obs%liquid_donor_temperature=tnew(1)
    obs%contact=real(contact64,real128);obs%atmosphere=atmos_actual;obs%atmosphere_parts=parts
    obs%exterior_increment=ext;obs%water_increment=mext;obs%active_surface=phase_f;obs%phase=phase
    obs%hydraulic=observed;obs%soil_phase=pobs;obs%soil_binding=binding;v%observation=obs;out=v;return
   endif
   guess=guess+n%relaxation*(tnew-guess);surface_guess=surface_guess+n%relaxation*(used-surface_guess)
  enddo
  out%observation%status=SP61_COUPLING
 contains
  subroutine enthalpy(index,t,known,h,status)
   integer,intent(in)::index
   real(real64),intent(in)::t
   logical,intent(in)::known
   real(real128),intent(out)::h
   integer,intent(out)::status
   integer::q
   call observe_specific_enthalpy_phase_energy13(c%caloric_material,index,t,known,h,q)
   out%observation%caloric_queries=out%observation%caloric_queries+1
   status=SP61_CALORIC
   if(q/=PE_OK)then
    out%observation%status=SP61_CALORIC;return
   endif
   status=SP61_OK
  end subroutine
 end subroutine
 subroutine export_surface_profile61(c,s,words,status)
  type(surface_profile61_context_t),intent(in)::c
  type(surface_profile61_state_t),intent(in)::s
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  integer(int64),allocatable::child(:)
  integer::k
  status=SP61_STATE;if(.not.valid_state(c,s))return
  call export_profile_soil61(c%soil,s%soil,child,k);if(k/=PF61_OK)return
  if(.not.allocated(child))return
  if(size(child)/=profile_soil61_words(c%soil))return
  allocate(words(surface_profile61_words(c)));words(1)=MAGIC;words(2)=1;words(3)=c%ncells
  words(4:11)=transfer(s%context,words(4:11));words(12:13)=transfer(c%energy_origin,words(12:13))
  words(14:15)=transfer(c%mass_origin,words(14:15));words(16:17)=transfer(s%exterior,words(16:17))
  words(18:19)=transfer(s%water,words(18:19));words(20)=merge(1_int64,0_int64,s%surface%temperature_available)
  words(21)=transfer(s%surface%water%liquid,words(21));words(22)=transfer(s%surface%water%ice,words(22))
  words(23)=transfer(s%surface%water%temperature,words(23));words(24:)=child;status=SP61_OK
 end subroutine
 subroutine import_surface_profile61(c,words,s,status)
  type(surface_profile61_context_t),intent(in)::c
  integer(int64),intent(in)::words(:)
  type(surface_profile61_state_t),intent(inout)::s
  integer,intent(out)::status
  type(surface_profile61_state_t)::v
  integer(int64)::origin(2)
  integer::k
  status=SP61_NATIVE;if(.not.c%ready.or.size(words)/=surface_profile61_words(c))return
  if(words(1)/=MAGIC.or.words(2)/=1.or.words(3)/=c%ncells)return
  v%context=transfer(words(4:11),v%context);if(v%context/=c%identity)return
  origin=transfer(c%energy_origin,origin);if(any(words(12:13)/=origin))return
  origin=transfer(c%mass_origin,origin);if(any(words(14:15)/=origin))return
  if(words(20)/=0.and.words(20)/=1)return
  v%exterior=transfer(words(16:17),v%exterior);v%water=transfer(words(18:19),v%water)
  v%surface%temperature_available=words(20)==1
  v%surface%water%liquid=transfer(words(21),v%surface%water%liquid)
  v%surface%water%ice=transfer(words(22),v%surface%water%ice)
  v%surface%water%temperature=transfer(words(23),v%surface%water%temperature)
  call import_profile_soil61(c%soil,words(24:),v%soil,k);if(k/=PF61_OK)return
  v%ready=.true.;if(.not.valid_state(c,v))return
  s=v;status=SP61_OK
 end subroutine
 subroutine commit_surface_profile61(c,s,trial,status)
  type(surface_profile61_context_t),intent(in)::c
  type(surface_profile61_state_t),intent(inout)::s
  type(surface_profile61_trial_t),intent(in)::trial
  integer,intent(out)::status
  type(surface_profile61_state_t)::v
  integer(int64),allocatable::before(:),actual(:),expected(:)
  integer::k
  status=SP61_STATE;if(.not.trial%observation%available.or.trial%observation%status/=SP61_OK)return
  call export_surface_profile61(c,s,actual,k);if(k/=SP61_OK)return
  call export_surface_profile61(c,trial%before,before,k);if(k/=SP61_OK)return
  if(size(actual)/=size(before))return
  if(any(actual/=before))return
  v=s;call commit_profile_soil61(c%soil,v%soil,trial%soil_trial,k);if(k/=PF61_OK)return
  v%surface=trial%candidate%surface;v%exterior=trial%candidate%exterior;v%water=trial%candidate%water
  call export_surface_profile61(c,v,actual,k);if(k/=SP61_OK)return
  call export_surface_profile61(c,trial%candidate,expected,k);if(k/=SP61_OK)return
  if(size(actual)/=size(expected))return
  if(any(actual/=expected))return
  s=v;status=SP61_OK
 end subroutine
 subroutine inspect_surface_profile61(c,s,ready,generation,time,surface,t,mass,eorigin,morigin,exterior,water)
  type(surface_profile61_context_t),intent(in)::c
  type(surface_profile61_state_t),intent(in)::s
  logical,intent(out)::ready
  integer(int64),intent(out)::generation
  real(real64),intent(out)::time
  real(real64),allocatable,intent(out)::t(:),mass(:)
  type(open_water33_state_t),intent(out)::surface
  real(real128),intent(out)::eorigin,morigin,exterior,water
  real(real128)::eo,mo,ex,wa
  ready=valid_state(c,s);generation=0;time=0;allocate(t(0),mass(0));eorigin=0;morigin=0;exterior=0;water=0
  surface=open_water33_state_t();if(.not.ready)return
  call inspect_profile_soil61(c%soil,s%soil,ready,generation,time,t,mass,eo,mo,ex,wa)
  surface=s%surface;eorigin=c%energy_origin;morigin=c%mass_origin;exterior=s%exterior;water=s%water
 end subroutine
 subroutine inspect_trial_surface_profile61(trial,observation,candidate)
  type(surface_profile61_trial_t),intent(in)::trial
  type(surface_profile61_observation_t),intent(out)::observation
  type(surface_profile61_state_t),intent(out)::candidate
  observation=trial%observation;candidate=trial%candidate
 end subroutine
end module
