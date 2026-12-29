! Opt-in complete staged surface/atmosphere and prescribed-water/dry-gas rigid-soil thermal parent.
! Separate surface/atmosphere + actual62 dry-gas profile. No default B1 activation.
module mod_surface_gas_energy63
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_phase_energy13
 use mod_bottom_thermal_contact72,only:bottom_thermal_contact72_t,valid_bottom_thermal_contact72
 use mod_pure_water_phase31
 use mod_open_water_phase33
 use mod_surface_water_observation71
 use mod_surface_port_energy71
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t,query_atmosphere_heat39,AP39_OK
 use mod_soil_phase_inventory_binding56
 use mod_profile_gas_soil_energy62
 implicit none
 private
 integer,parameter,public::SG63_OK=0,SG63_INPUT=6301,SG63_CONTEXT=6302,SG63_STATE=6303, &
  SG63_PHASE=6304,SG63_SOIL=6305,SG63_ATMOSPHERE=6306,SG63_COUPLING=6307,SG63_CALORIC=6308, &
  SG63_GLOBAL=6309,SG63_NATIVE=6310,SG63_NUMERIC=6311
 integer(int64),parameter::MAGIC=int(z'5335534745303633',int64)
 type,public::surface_gas63_parameters_t
  logical::known=.false.
  character(128)::owner=''
  type(profile_gas62_parameters_t)::soil
  type(pure_water31_properties_t)::surface
  real(real64),allocatable::interior_conductance(:)
  real(real64)::seconds_per_time_unit=1
  real(real64)::surface_conductance=0,retention=0,albedo=0,emissivity=0,sigma=0,air_contact_W_m2_K=0
 end type
 type,public::surface_gas63_initial_t
  logical::known=.false.
  character(128)::owner=''
  type(profile_gas62_initial_t)::soil
  type(open_water33_state_t)::surface
 end type
 type,public::surface_gas63_interval_t
  logical::ready=.false.
  character(64)::context=''
  integer(int64)::generation=0
  real(real64)::t0=0,t1=0
 end type
 type,public::surface_gas63_water_t
  logical::known=.false.,liquid_only_known=.false.
  character(128)::owner=''
  real(real64)::bottom_face=0
  real(real64),allocatable::interior_face(:),source_in(:),source_out(:)
 end type
 type,public::surface_gas63_forcing_t
  logical::known=.false.
  character(128)::owner=''
  real(real64)::shortwave=0,longwave_down=0,air_temperature=0
  logical::atmosphere_known(3)=.false.
  real(real64)::rain=0,snow=0,rain_temperature=0,snow_temperature=0,sublimation=0,evaporation=0
  logical::rain_temperature_known=.false.,snow_temperature_known=.false.
  real(real64)::bottom_temperature=0,bottom_conduction=0
  real(real64),allocatable::soil_heat(:),soil_source_temperature(:),gas_source_temperature(:)
  logical::bottom_temperature_known=.false.
  logical,allocatable::soil_heat_known(:),soil_source_known(:),gas_source_known(:)
  logical::bottom_conduction_known=.false.
 end type
 type,public::surface_gas63_numerics_t
  integer::max_iterations=64,max_bare_iterations=128
  integer::max_surface_iterations=128
  real(real64)::relaxation=1
  type(profile_gas62_numerics_t)::soil
 end type
 type,public::surface_gas63_context_t
  private
  logical::ready=.false.
  integer::ncells=0
  character(64)::identity='',soil_id=''
  type(surface_gas63_parameters_t)::p
  type(surface_gas63_initial_t)::initial
  type(profile_gas62_context_t)::soil
  type(phase_energy13_request_t)::caloric_material
  real(real128)::energy_origin=0,mass_origin=0,gas_origin=0
 end type
 type,public::surface_gas63_state_t
  private
  logical::ready=.false.
  character(64)::context=''
  type(profile_gas62_state_t)::soil
  type(open_water33_state_t)::surface
  real(real128)::exterior=0,water=0,gas=0
 end type
 type,public::surface_gas63_observation_t
  integer::status=SG63_INPUT,iterations=0,phase_calls=0,soil_calls=0,soil_cell_calls=0,soil_root_evaluations=0
  integer::phase_status=-1,phase_stages=0,soil_status=-1,soil_iterations=0
  integer,allocatable::soil_cell_status(:)
  integer::parent_status=PE_INPUT,bare_evaluations=0,atmosphere_queries=0,caloric_queries=0
  logical::available=.false.,bare=.false.,liquid_donor_known=.false.
  real(real64)::surface_temperature_used=0,liquid_face=0,liquid_donor_temperature=0
  real(real128)::contact=0,atmosphere=0,atmosphere_parts(4)=0,interface_error=0
  real(real128)::contact_residual=0,atmosphere_residual=0,skin_residual=0,heat_rounding=0
  real(real128)::energy_residual=0,mass_residual=0,gas_residual=0,exterior_increment=0,water_increment=0,gas_increment=0
  type(open_water33_forcing_t)::active_surface
  type(open_water33_result_t)::phase
  type(profile_gas62_forcing_t)::active_soil
  type(phase_energy13_request_t)::soil_request
  type(soil_phase_binding56_result_t)::soil_binding
  logical::actual_surface_water_used=.false.
  integer::surface_scalar_evaluations=0
  type(surface_water71_t)::actual_surface_water
  type(surface_port_energy71_result_t)::surface_port
 end type
 type,public::surface_gas63_trial_t
  private
  type(surface_gas63_observation_t)::observation
  type(surface_gas63_state_t)::before,candidate
  type(profile_gas62_trial_t)::soil_trial
 end type
 public::create_surface_gas63,seed_surface_gas63,trial_surface_gas63,commit_surface_gas63
 public::inspect_surface_gas63,inspect_trial_surface_gas63,export_surface_gas63,import_surface_gas63
 public::surface_gas63_words,surface_gas63_cells
 public::observe_surface_gas63_child
 public::trial_surface_gas63_with_guess,trial_surface_gas71,trial_surface_gas81_liquid_skin
 public::trial_surface_gas73_with_transport
 public::trial_surface_gas72_with_bottom_contact
contains
 subroutine observe_surface_gas63_child(trial,child,status)
  type(surface_gas63_trial_t),intent(in)::trial
  type(profile_gas62_trial_t),intent(out)::child
  integer,intent(out)::status
  child=profile_gas62_trial_t();status=SG63_STATE
  if(.not.trial%observation%available.or.trial%observation%status/=SG63_OK)return
  child=trial%soil_trial;status=SG63_OK
 end subroutine
 integer function surface_gas63_cells(c)result(n)
  type(surface_gas63_context_t),intent(in)::c
  n=0;if(c%ready)n=c%ncells
 end function
 integer function surface_gas63_words(c)result(n)
  type(surface_gas63_context_t),intent(in)::c
  n=0;if(c%ready)n=27+profile_gas62_words(c%soil)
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
  energy=0;mass=0;status=SG63_STATE
  if(any(.not.ieee_is_finite([s%water%liquid,s%water%ice,s%water%temperature])))return
  if(min(s%water%liquid,s%water%ice)<0)return
  if(s%water%liquid==0.and.s%water%ice==0)then
   if(s%temperature_available.or.s%water%temperature/=0)return
   status=SG63_OK;return
  endif
  if(.not.s%temperature_available)return
  ! Public unchanged31 and its real E13 ledger own physical state/stock validation.
  call trial_pure_water31(properties,s%water,0d0,.true.,q)
  if(.not.q%candidate_available.or..not.q%ledger%admissible)return
  energy=real(q%ledger%u0(1),real128)
  mass=real(s%water%liquid,real128)+real(s%water%ice,real128);status=SG63_OK
 end subroutine
 subroutine atmosphere_forcing(c,f,dt,a)
  type(surface_gas63_context_t),intent(in)::c
  type(surface_gas63_forcing_t),intent(in)::f
  real(real128),intent(in)::dt
  type(atmosphere39_forcing_t),intent(out)::a
  a%owner=f%owner;a%forcing_available=f%known.and.all(f%atmosphere_known);a%properties_available=c%p%known
  a%shortwave_j_m2=f%shortwave;a%longwave_down_j_m2=f%longwave_down;a%air_temperature_c=f%air_temperature
  a%duration_seconds=real(dt,real64);a%albedo=c%p%albedo;a%emissivity=c%p%emissivity;a%sigma_j_m2_s_K4=c%p%sigma
  a%air_contact_j_m2_K=real(real(c%p%air_contact_W_m2_K,real128)*dt,real64)
 end subroutine
 subroutine create_surface_gas63(p,initial,identity,soil_id,c,status)
  type(surface_gas63_parameters_t),intent(in)::p
  type(surface_gas63_initial_t),intent(in)::initial
  character(*),intent(in)::identity,soil_id
  type(surface_gas63_context_t),intent(out)::c
  integer,intent(out)::status
  type(surface_gas63_context_t)::v
  type(profile_gas62_state_t)::seed
  type(open_water33_state_t)::empty
  type(open_water33_forcing_t)::zero
  type(open_water33_result_t)::material
  type(atmosphere39_forcing_t)::a
  type(surface_gas63_forcing_t)::f
  real(real128)::se,sm,value,parts(4)
  real(real128),allocatable::u(:),w(:),g(:)
  integer::k,nc
  c=surface_gas63_context_t();status=SG63_INPUT
  if(.not.p%known.or.len_trim(p%owner)==0.or..not.initial%known.or.len_trim(initial%owner)==0)return
  if(.not.hex_id(identity).or..not.hex_id(soil_id).or.identity==soil_id)return
  if(.not.allocated(p%soil%material))return
  nc=size(p%soil%material);if(nc<1.or.nc>PG62_MAX_CELLS)return
  if(.not.allocated(p%interior_conductance))return
  if(size(p%interior_conductance)/=nc-1)return
  if(any(.not.ieee_is_finite(p%interior_conductance)).or.any(p%interior_conductance<0))return
  if(any(.not.ieee_is_finite([p%surface_conductance,p%retention,p%albedo,p%emissivity,p%sigma, &
   p%air_contact_W_m2_K,p%seconds_per_time_unit])))return
  if(p%surface_conductance<=0.or.p%retention<0.or.p%retention>1.or.p%air_contact_W_m2_K<0)return
  if(p%seconds_per_time_unit<=0)return
  if(p%soil%material(1)%soil%water_cp/=PW31_LIQUID_CP.or.p%soil%material(1)%soil%latent/=PW31_FUSION)return
  if(p%surface%ice_cp/=p%soil%material(1)%soil%ice_cp.or.p%soil%material(1)%soil%tm/=273.15d0)return
  if(p%surface%tmin/=p%soil%material(1)%soil%tmin.or.p%surface%tmax/=p%soil%material(1)%soil%tmax)return
  if(p%surface%tmin<=-273.15d0)return
  call surface_stock(p%surface,initial%surface,se,sm,k);if(k/=SG63_OK)return
  v%p=p;v%initial=initial;v%identity=identity;v%soil_id=soil_id;v%ncells=nc
  call create_profile_gas62(p%soil,initial%soil,soil_id,v%soil,k);if(k/=PG62_OK)return
  call seed_profile_gas62(v%soil,seed,k);if(k/=PG62_OK)return
  call observe_profile_gas62_stocks(v%soil,seed,u,w,g,k);if(k/=PG62_OK)return
  zero%available=.true.;zero%owner=p%owner;zero%retention=p%retention
  call trial_open_water33(p%surface,empty,zero,material)
  if(.not.material%candidate_available.or..not.material%mix_ledger%admissible)return
  v%caloric_material=material%mix_request
  f%known=.true.;f%owner=p%owner;f%atmosphere_known=.true.
  call atmosphere_forcing(v,f,1._real128,a);call query_atmosphere_heat39(a,0d0,.true.,value,parts,k)
  if(k/=AP39_OK)return
  v%energy_origin=sum(u)+se;v%mass_origin=sum(w)+sm;v%gas_origin=sum(g);v%ready=.true.;c=v;status=SG63_OK
 end subroutine
 subroutine physical_stocks(c,s,energy,mass,gas,status)
  type(surface_gas63_context_t),intent(in)::c
  type(surface_gas63_state_t),intent(in)::s
  real(real128),intent(out)::energy,mass,gas
  integer,intent(out)::status
  real(real128),allocatable::u(:),w(:),g(:)
  real(real128)::se,sm
  integer::k
  energy=0;mass=0;gas=0;status=SG63_STATE
  if(.not.c%ready.or..not.s%ready.or.s%context/=c%identity)return
  call observe_profile_gas62_stocks(c%soil,s%soil,u,w,g,k);if(k/=PG62_OK)return
  call surface_stock(c%p%surface,s%surface,se,sm,k);if(k/=SG63_OK)return
  energy=sum(u)+se;mass=sum(w)+sm;gas=sum(g);status=SG63_OK
 end subroutine
 logical function valid_state(c,s)result(ok)
  type(surface_gas63_context_t),intent(in)::c
  type(surface_gas63_state_t),intent(in)::s
  real(real128)::energy,mass,gas,ext(3)
  real(real128),allocatable::cell_ext(:,:),origins(:,:)
  real(real64),allocatable::t(:),w(:),theta(:)
  real(real64)::clock
  integer(int64)::gen
  integer::k
  logical::ready
  ok=.false.
  if(any(.not.ieee_is_finite([s%exterior,s%water,s%gas])))return
  call physical_stocks(c,s,energy,mass,gas,k);if(k/=SG63_OK)return
  if(abs(energy-c%energy_origin-s%exterior)>real(PE_ENERGY_LIMIT,real128))return
  if(abs(mass-c%mass_origin-s%water)>real(PE_MASS_LIMIT,real128))return
  if(abs(gas-c%gas_origin-s%gas)>real(PE_MASS_LIMIT,real128))return
  call inspect_profile_gas62(c%soil,s%soil,ready,gen,clock,t,w,theta,cell_ext,ext,origins);if(.not.ready)return
  if(gen==0)then
   if(s%surface%temperature_available.neqv.c%initial%surface%temperature_available)return
   if(any([s%surface%water%liquid,s%surface%water%ice,s%surface%water%temperature]/= &
    [c%initial%surface%water%liquid,c%initial%surface%water%ice,c%initial%surface%water%temperature]))return
   if(any([s%exterior,s%water,s%gas]/=0))return
  endif
  ok=.true.
 end function
 subroutine seed_surface_gas63(c,s,status)
  type(surface_gas63_context_t),intent(in)::c
  type(surface_gas63_state_t),intent(inout)::s
  integer,intent(out)::status
  type(surface_gas63_state_t)::v
  integer::k
  status=SG63_STATE;if(.not.c%ready.or.s%ready)return
  call seed_profile_gas62(c%soil,v%soil,k);if(k/=PG62_OK)return
  v%surface=c%initial%surface;v%context=c%identity;v%ready=.true.
  if(.not.valid_state(c,v))return
  s=v;status=SG63_OK
 end subroutine
 logical function valid_input(c,s,interval,water,f,n)result(ok)
  type(surface_gas63_context_t),intent(in)::c
  type(surface_gas63_state_t),intent(in)::s
  type(surface_gas63_interval_t),intent(in)::interval
  type(surface_gas63_water_t),intent(in)::water
  type(surface_gas63_forcing_t),intent(in)::f
  type(surface_gas63_numerics_t),intent(in)::n
  logical::ready,bare
  integer(int64)::gen
  real(real64)::clock
  real(real64),allocatable::t(:),mass(:),theta(:)
  real(real128)::ext(3),dt
  real(real128),allocatable::cell_ext(:,:),origins(:,:)
  ok=.false.
  if(.not.interval%ready.or.interval%context/=c%identity.or..not.water%known.or..not.water%liquid_only_known)return
  if(.not.f%known.or.len_trim(f%owner)==0.or.len_trim(water%owner)==0)return
  if(.not.allocated(water%interior_face).or..not.allocated(water%source_in).or..not.allocated(water%source_out))return
  if(size(water%interior_face)/=c%ncells-1.or.size(water%source_in)/=c%ncells.or.size(water%source_out)/=c%ncells)return
  if(.not.allocated(f%soil_heat).or..not.allocated(f%soil_source_temperature))return
  if(.not.allocated(f%soil_heat_known).or..not.allocated(f%soil_source_known))return
  if(size(f%soil_heat)/=c%ncells.or.size(f%soil_source_temperature)/=c%ncells)return
  if(size(f%soil_heat_known)/=c%ncells.or.size(f%soil_source_known)/=c%ncells)return
  if(.not.allocated(f%gas_source_temperature).or..not.allocated(f%gas_source_known))return
  if(size(f%gas_source_temperature)/=c%ncells.or.size(f%gas_source_known)/=c%ncells)return
  if(any(.not.f%atmosphere_known).or.any(.not.f%soil_heat_known).or..not.f%bottom_conduction_known)return
  if(any(.not.ieee_is_finite([interval%t0,interval%t1,water%interior_face,water%bottom_face,water%source_in,water%source_out, &
   f%shortwave,f%longwave_down,f%air_temperature,f%rain,f%snow,f%rain_temperature,f%snow_temperature,f%sublimation,f%evaporation, &
   f%soil_heat,f%soil_source_temperature,f%gas_source_temperature,f%bottom_temperature,f%bottom_conduction,n%relaxation])))return
  if(minval([water%source_in,water%source_out,f%rain,f%snow,f%sublimation,f%evaporation])<0)return
  if(any(water%source_in>0.and..not.f%soil_source_known))return
  if(water%bottom_face<0.and..not.f%bottom_temperature_known)return
  if(f%rain>0.and..not.f%rain_temperature_known)return
  if(f%snow>0.and..not.f%snow_temperature_known)return
  if(n%max_iterations<1.or.n%max_iterations>256.or.n%max_bare_iterations<1.or.n%max_bare_iterations>256)return
  if(n%relaxation<=0.or.n%relaxation>1)return
  call inspect_profile_gas62(c%soil,s%soil,ready,gen,clock,t,mass,theta,cell_ext,ext,origins);if(.not.ready)return
  if(gen==huge(gen))return
  if(interval%generation/=gen+1.or.interval%generation>int(huge(1),int64))return
  if(interval%t0/=clock.or.interval%t1<=clock)return
  dt=(real(interval%t1,real128)-real(interval%t0,real128))*real(c%p%seconds_per_time_unit,real128)
  if(.not.ieee_is_finite(dt).or.dt<=0.or.dt>real(huge(1d0),real128))return
  bare=s%surface%water%liquid==0.and.s%surface%water%ice==0.and.f%rain==0.and.f%snow==0
  if(bare.and.f%sublimation/=0)return
  if(.not.bare.and.f%evaporation/=0)return
  ok=.true.
 end function
 subroutine bare_temperature(c,a,evap,soil_t,dt,n,t,calls,caloric_calls,status)
  type(surface_gas63_context_t),intent(in)::c
  type(atmosphere39_forcing_t),intent(in)::a
  real(real64),intent(in)::evap,soil_t
  real(real128),intent(in)::dt
  type(surface_gas63_numerics_t),intent(in)::n
  real(real64),intent(out)::t
  integer,intent(out)::calls,caloric_calls,status
  real(real64)::lo,hi,mid,previous
  real(real128)::hl,left,right,res
  integer::j,k
  t=0;calls=0;caloric_calls=0;status=SG63_CALORIC
  call observe_specific_enthalpy_phase_energy13(c%caloric_material,1,soil_t,.true.,hl,k);caloric_calls=caloric_calls+1
  if(k/=PE_OK)return
  lo=c%p%surface%tmin;hi=c%p%surface%tmax
  call residual(lo,left,k)
  if(k/=SG63_OK)then
   status=k;return
  endif
  call residual(hi,right,k)
  if(k/=SG63_OK)then
   status=k;return
  endif
  status=SG63_ATMOSPHERE;if(left<0.or.right>0)return
  previous=huge(previous);status=SG63_NUMERIC
  do j=1,n%max_bare_iterations
   mid=real((real(lo,real128)+real(hi,real128))/2,real64)
   call residual(mid,res,k)
   if(k/=SG63_OK)then
    status=k;return
   endif
   if(abs(res)<=real(PE_ENERGY_LIMIT,real128)/16384)then
    t=mid;status=SG63_OK;return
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
   value=0;code=SG63_ATMOSPHERE
   call query_atmosphere_heat39(a,x,.true.,heat,parts,q);calls=calls+1;if(q/=AP39_OK)return
   code=SG63_CALORIC
   call observe_specific_enthalpy_phase_energy13(c%caloric_material,2,x,.true.,hv,q);caloric_calls=caloric_calls+1
   if(q/=PE_OK)return
   value=heat-real(c%p%surface_conductance,real128)*dt*(real(x,real128)-real(soil_t,real128))-real(evap,real128)*(hv-hl)
   code=SG63_NUMERIC;if(.not.ieee_is_finite(value))return
   code=SG63_OK
  end subroutine
 end subroutine
 subroutine trial_surface_gas63(c,s,interval,water,f,n,out)
  type(surface_gas63_context_t),intent(in)::c
  type(surface_gas63_state_t),intent(in)::s
  type(surface_gas63_interval_t),intent(in)::interval
  type(surface_gas63_water_t),intent(in)::water
  type(surface_gas63_forcing_t),intent(in)::f
  type(surface_gas63_numerics_t),intent(in)::n
  type(surface_gas63_trial_t),intent(out)::out
  call trial_surface_gas63_impl(c,s,interval,water,f,n,out,.false.,0d0)
 end subroutine
 subroutine trial_surface_gas63_with_guess(c,s,interval,water,f,n,guess_C,out)
  type(surface_gas63_context_t),intent(in)::c
  type(surface_gas63_state_t),intent(in)::s
  type(surface_gas63_interval_t),intent(in)::interval
  type(surface_gas63_water_t),intent(in)::water
  type(surface_gas63_forcing_t),intent(in)::f
  type(surface_gas63_numerics_t),intent(in)::n
  type(surface_gas63_trial_t),intent(out)::out
  real(real64),intent(in)::guess_C
  call trial_surface_gas63_impl(c,s,interval,water,f,n,out,.true.,guess_C)
 end subroutine
 subroutine trial_surface_gas71(c,s,interval,water,surface,f,n,out)
  type(surface_gas63_context_t),intent(in)::c
  type(surface_gas63_state_t),intent(in)::s
  type(surface_gas63_interval_t),intent(in)::interval
  type(surface_gas63_water_t),intent(in)::water
  type(surface_water71_t),intent(in)::surface
  type(surface_gas63_forcing_t),intent(in)::f
  type(surface_gas63_numerics_t),intent(in)::n
  type(surface_gas63_trial_t),intent(out)::out
  call trial_surface_gas71_core(c,s,interval,water,surface,f,n,out)
 end subroutine
 subroutine trial_surface_gas72_with_bottom_contact(c,s,interval,water,surface,f,n,bottom72,out)
  type(surface_gas63_context_t),intent(in)::c
  type(surface_gas63_state_t),intent(in)::s
  type(surface_gas63_interval_t),intent(in)::interval
  type(surface_gas63_water_t),intent(in)::water
  type(surface_water71_t),intent(in)::surface
  type(surface_gas63_forcing_t),intent(in)::f
  type(surface_gas63_numerics_t),intent(in)::n
  type(surface_gas63_trial_t),intent(out)::out
  type(bottom_thermal_contact72_t),intent(in)::bottom72
  call trial_surface_gas71_core(c,s,interval,water,surface,f,n,out,bottom72)
 end subroutine
 subroutine trial_surface_gas73_with_transport(c,s,interval,water,surface,f,n,bottom72,interior_W_m2_K,out)
  type(surface_gas63_context_t),intent(in)::c
  type(surface_gas63_state_t),intent(in)::s
  type(surface_gas63_interval_t),intent(in)::interval
  type(surface_gas63_water_t),intent(in)::water
  type(surface_water71_t),intent(in)::surface
  type(surface_gas63_forcing_t),intent(in)::f
  type(surface_gas63_numerics_t),intent(in)::n
  type(bottom_thermal_contact72_t),intent(in)::bottom72
  real(real64),intent(in)::interior_W_m2_K(:)
  type(surface_gas63_trial_t),intent(out)::out
  call trial_surface_gas71_core(c,s,interval,water,surface,f,n,out,bottom72,interior_W_m2_K)
 end subroutine
 subroutine trial_surface_gas81_liquid_skin(c,s,interval,water,surface,f,n,out)
  type(surface_gas63_context_t),intent(in)::c
  type(surface_gas63_state_t),intent(in)::s
  type(surface_gas63_interval_t),intent(in)::interval
  type(surface_gas63_water_t),intent(in)::water
  type(surface_water71_t),intent(in)::surface
  type(surface_gas63_forcing_t),intent(in)::f
  type(surface_gas63_numerics_t),intent(in)::n
  type(surface_gas63_trial_t),intent(out)::out
  call trial_surface_gas71_core(c,s,interval,water,surface,f,n,out,cold_soil81=.true.)
 end subroutine
 subroutine trial_surface_gas71_core(c,s,interval,water,surface,f,n,out,bottom72,interior73,cold_soil81)
  type(surface_gas63_context_t),intent(in)::c
  type(surface_gas63_state_t),intent(in)::s
  type(surface_gas63_interval_t),intent(in)::interval
  type(surface_gas63_water_t),intent(in)::water
  type(surface_water71_t),intent(in)::surface
  type(surface_gas63_forcing_t),intent(in)::f
  type(surface_gas63_numerics_t),intent(in)::n
  type(surface_gas63_trial_t),intent(out)::out
  type(bottom_thermal_contact72_t),optional,intent(in)::bottom72
  real(real64),optional,intent(in)::interior73(:)
  logical,optional,intent(in)::cold_soil81
  type(surface_gas63_forcing_t)::active
  real(real128)::limit,residual,scaled(7),actual(7),dt
  logical::bare,cold81
  cold81=.false.;if(present(cold_soil81))cold81=cold_soil81
  out=surface_gas63_trial_t();out%observation%status=SG63_INPUT
  if(present(bottom72))then
   if(.not.valid_bottom_thermal_contact72(bottom72))return
  endif
  if(.not.c%ready.or..not.valid_state(c,s))return
  if(c%ncells<2.or.c%p%retention/=0.or.c%p%seconds_per_time_unit/=86400)return
  if(.not.surface%ready.or.surface%nodes/=c%ncells)return
  if(n%max_surface_iterations<1.or.n%max_surface_iterations>256)return
  if(any(.not.ieee_is_finite([interval%t0,interval%t1,surface%dt_day,surface%pond0_cm,surface%pond1_cm, &
   surface%qtop_cm_day,surface%rain_cm_day,surface%bare_evaporation_cm_day,surface%pond_evaporation_cm_day, &
   surface%runoff_cm,surface%pond0_kg_m2,surface%pond1_kg_m2,surface%rain_kg_m2,surface%infiltration_kg_m2, &
   surface%bare_evaporation_kg_m2,surface%pond_evaporation_kg_m2,surface%runoff_kg_m2, &
   f%rain,f%snow,f%sublimation,f%evaporation])))return
  if(.not.ieee_is_finite(surface%surface_mass_residual_kg_m2))return
  if(surface%dt_day<=0.or.surface%dt_day/=interval%t1-interval%t0)return
  if(min(surface%pond0_cm,surface%pond1_cm,surface%rain_cm_day,surface%bare_evaporation_cm_day, &
   surface%pond_evaporation_cm_day,surface%runoff_cm)<0)return
  if(f%snow/=0.or.f%sublimation/=0.or.f%evaporation/=0)return
  if(s%surface%water%ice/=0)return
  if(s%surface%water%liquid>0.and.s%surface%water%temperature<=0)return
  limit=real(PE_MASS_LIMIT,real128);dt=real(surface%dt_day,real128)
  actual=real([surface%pond0_kg_m2,surface%pond1_kg_m2,surface%rain_kg_m2,surface%infiltration_kg_m2, &
   surface%bare_evaporation_kg_m2,surface%pond_evaporation_kg_m2,surface%runoff_kg_m2],real128)
  if(any(actual<0))return
  scaled=10*[real(surface%pond0_cm,real128),real(surface%pond1_cm,real128),dt*real(surface%rain_cm_day,real128), &
   dt*(real(surface%bare_evaporation_cm_day,real128)-real(surface%qtop_cm_day,real128)), &
   dt*real(surface%bare_evaporation_cm_day,real128),dt*real(surface%pond_evaporation_cm_day,real128),real(surface%runoff_cm,real128)]
  if(any(abs(actual-scaled)>limit))return
  if(abs(actual(1)-real(s%surface%water%liquid,real128))>limit.or.abs(actual(3)-real(f%rain,real128))>limit)return
  residual=10*(real(surface%pond1_cm,real128)-real(surface%pond0_cm,real128)) &
   -10*dt*(real(surface%rain_cm_day,real128)-real(surface%bare_evaporation_cm_day,real128) &
   -real(surface%pond_evaporation_cm_day,real128)+real(surface%qtop_cm_day,real128))+10*real(surface%runoff_cm,real128)
  if(abs(residual)>limit.or.abs(residual-surface%surface_mass_residual_kg_m2)>limit)return
  if(abs(actual(2)-actual(1)-actual(3)+actual(4)+actual(6)+actual(7))>limit)return
  bare=surface%pond0_kg_m2==0.and.surface%rain_kg_m2==0
  ! Explicit81 scope: positive liquid skin/export, no bare or new bottom law.
  if(cold81.and.(bare.or.present(bottom72).or.present(interior73)))return
  active=f;active%rain=surface%rain_kg_m2
  if(active%rain==0)active%rain_temperature=0
  active%snow_temperature=0
  if(bare)then
   if(any([surface%pond1_kg_m2,surface%infiltration_kg_m2,surface%pond_evaporation_kg_m2,surface%runoff_kg_m2]/=0))return
   active%evaporation=surface%bare_evaporation_kg_m2
  else
   if(surface%bare_evaporation_kg_m2/=0)return
  endif
  call trial_surface_gas63_impl(c,s,interval,water,active,n,out,.false.,0d0,surface,bottom72,interior73,cold81)
 end subroutine
 subroutine trial_surface_gas63_impl(c,s,interval,water,f,n,out,use_guess,guess_C,surface71,bottom72,interior73,cold_soil81)
  type(surface_gas63_context_t),intent(in)::c
  type(surface_gas63_state_t),intent(in)::s
  type(surface_gas63_interval_t),intent(in)::interval
  type(surface_gas63_water_t),intent(in)::water
  type(surface_gas63_forcing_t),intent(in)::f
  type(surface_gas63_numerics_t),intent(in)::n
  type(surface_gas63_trial_t),intent(out)::out
  logical,intent(in)::use_guess
  real(real64),intent(in)::guess_C
  type(surface_water71_t),optional,intent(in)::surface71
  type(bottom_thermal_contact72_t),optional,intent(in)::bottom72
  real(real64),optional,intent(in)::interior73(:)
  logical,optional,intent(in)::cold_soil81
  type(surface_port_energy71_result_t)::port71
  type(surface_gas63_trial_t)::v
  type(surface_gas63_observation_t)::obs
  type(atmosphere39_forcing_t)::a
  type(open_water33_forcing_t)::phase_f
  type(open_water33_result_t)::phase
  type(profile_gas62_forcing_t)::sf
  type(profile_gas62_state_t)::candidate_soil
  type(phase_energy13_request_t)::request
  type(soil_phase_binding56_result_t)::binding
  type(phase_energy13_request_t),allocatable::leaves(:)
  type(phase_energy13_result_t),allocatable::ledgers(:)
  real(real64)::clock,guess(c%ncells),surface_guess,used,qtop,contact64
  real(real64),allocatable::t0(:),mass(:),theta0(:),tnew(:),newmass(:),newtheta(:),used62(:),cused(:),cfinal(:)
  real(real128),allocatable::cell_ext(:,:),origins(:,:)
  real(real128)::child_ext(3),residuals(3),dt,contact,atmos_used,atmos_actual,parts(4),value,child_interface
  real(real128)::soil_exterior,top_adv,bottom_adv,precipitation,vapor,hv,ext,mext,gext,energy,total,gas,delta_g
  integer(int64)::gen
  integer::j,i,k,status,iterations,attempts,evaluations,parent,bcalls,bcaloric
  integer,allocatable::cstatus(:),root_calls(:)
  logical::ready,available,bare,allow_cold81
  allow_cold81=.false.;if(present(cold_soil81))allow_cold81=cold_soil81
  out=surface_gas63_trial_t();out%observation%status=SG63_STATE
  if(allow_cold81.and..not.present(surface71))return
  allocate(out%observation%soil_cell_status(c%ncells));out%observation%soil_cell_status=-1
  if(.not.valid_state(c,s))return
  out%observation%status=SG63_INPUT
  if(.not.valid_input(c,s,interval,water,f,n))return
  if(present(interior73))then
   if(.not.present(surface71).or..not.present(bottom72))return
   if(size(interior73)/=c%ncells-1)return
   if(any(.not.ieee_is_finite(interior73)))return
   if(any(interior73<=0))return
   if(any(real(interior73,real128)* &
    (real(interval%t1,real128)-real(interval%t0,real128))*real(c%p%seconds_per_time_unit,real128)> &
    real(huge(1d0),real128)))return
  endif
  if(present(bottom72))then
   if(.not.present(surface71))return
   if(.not.valid_bottom_thermal_contact72(bottom72))return
   ! Bound representability using this actual material's temperature domain.
   ! The Robin law itself remains entirely inside the unchanged profile62.
   if(abs(real(f%bottom_conduction,real128))+real(bottom72%conductance_J_m2_K,real128)* &
    max(abs(real(bottom72%reservoir_temperature_C,real128)-real(c%p%soil%material(c%ncells)%soil%tmin,real128)), &
        abs(real(bottom72%reservoir_temperature_C,real128)-real(c%p%soil%material(c%ncells)%soil%tmax,real128)))> &
        real(huge(1d0),real128))return
  endif
  call inspect_profile_gas62(c%soil,s%soil,ready,gen,clock,t0,mass,theta0,cell_ext,child_ext,origins)
  if(.not.ready)return
  if(present(surface71))then
   if(any(t0<=0).and..not.allow_cold81)return
  endif
  dt=(real(interval%t1,real128)-real(interval%t0,real128))*real(c%p%seconds_per_time_unit,real128)
  call atmosphere_forcing(c,f,dt,a)
  bare=s%surface%water%liquid==0.and.s%surface%water%ice==0.and.f%rain==0.and.f%snow==0
  guess=t0;surface_guess=0;if(s%surface%temperature_available)surface_guess=s%surface%water%temperature
  ! Execution policy only: an empty surface still has no physical temperature.
  if(use_guess)then
   if(.not.ieee_is_finite(guess_C))return
   if(s%surface%temperature_available.or.s%surface%water%liquid/=0.or.s%surface%water%ice/=0.or.f%rain<=0)return
   if(guess_C<c%p%surface%tmin.or.guess_C>c%p%surface%tmax)return
   surface_guess=guess_C
  endif
  out%observation%bare=bare
  do j=1,n%max_iterations
   out%observation%iterations=j;out%observation%status=SG63_NUMERIC
   out%observation%phase_status=-1;out%observation%phase_stages=0;out%observation%soil_status=-1
   out%observation%soil_iterations=0;out%observation%soil_cell_status=-1;out%observation%parent_status=PE_INPUT
   obs=surface_gas63_observation_t();allocate(obs%soil_cell_status(c%ncells));obs%soil_cell_status=-1
   obs%bare=bare;phase=open_water33_result_t();phase_f=open_water33_forcing_t()
   if(bare)then
    call bare_temperature(c,a,f%evaporation,guess(1),dt,n,used,bcalls,bcaloric,k)
    out%observation%bare_evaluations=out%observation%bare_evaluations+bcalls
    out%observation%atmosphere_queries=out%observation%atmosphere_queries+bcalls
    out%observation%caloric_queries=out%observation%caloric_queries+bcaloric
    if(k/=SG63_OK)then
     out%observation%status=k;return
    endif
    qtop=-f%evaporation
    call query_atmosphere_heat39(a,used,.true.,atmos_used,parts,k)
    out%observation%atmosphere_queries=out%observation%atmosphere_queries+1
    if(k/=AP39_OK)then
     out%observation%status=SG63_ATMOSPHERE;return
    endif
    contact=real(c%p%surface_conductance,real128)*dt*(real(used,real128)-real(guess(1),real128))
    if(.not.ieee_is_finite(contact).or.abs(contact)>real(huge(1d0),real128))return
    contact64=real(contact,real64)
   elseif(present(surface71))then
    if(allow_cold81)then
     call trial_surface_port_energy81(c%p%surface,c%caloric_material,s%surface,surface71,a, &
      c%p%surface_conductance,dt,guess(1),f%rain_temperature,f%rain_temperature_known,n%max_surface_iterations,port71)
    else
     call trial_surface_port_energy71(c%p%surface,c%caloric_material,s%surface,surface71,a, &
      c%p%surface_conductance,dt,guess(1),f%rain_temperature,f%rain_temperature_known,n%max_surface_iterations,port71)
    endif
    out%observation%surface_port=port71
    out%observation%actual_surface_water_used=.true.;out%observation%actual_surface_water=surface71
    out%observation%surface_scalar_evaluations=out%observation%surface_scalar_evaluations+port71%evaluations
    out%observation%phase_calls=out%observation%phase_calls+port71%phase_calls
    out%observation%atmosphere_queries=out%observation%atmosphere_queries+port71%atmosphere_queries
    out%observation%caloric_queries=out%observation%caloric_queries+port71%caloric_queries
    if(port71%status/=SP71_OK.or..not.port71%available)then
     out%observation%status=SG63_PHASE;return
    endif
    used=port71%temperature;qtop=surface71%infiltration_kg_m2
    contact64=port71%contact_into_soil;atmos_used=port71%atmosphere;parts=port71%atmosphere_parts
    obs%heat_rounding=port71%heat_rounding;obs%surface_port=port71
   else
    call query_atmosphere_heat39(a,surface_guess,.true.,atmos_used,parts,k)
    out%observation%atmosphere_queries=out%observation%atmosphere_queries+1
    if(k/=AP39_OK)then
     out%observation%status=SG63_ATMOSPHERE;return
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
     out%observation%status=SG63_PHASE;return
    endif
    used=phase%heated%temperature;qtop=phase%liquid_export
    if(qtop>0.and.phase%liquid_export_t/=used)return
    obs%heat_rounding=real(phase_f%heat,real128)+real(contact64,real128)-atmos_used
   endif
   if(present(surface71))then
    if(used<=0.or.used>c%p%surface%tmax)return
    obs%actual_surface_water_used=.true.;obs%actual_surface_water=surface71
   endif
   sf=profile_gas62_forcing_t();sf%known=.true.;sf%conductance_known=.true.
   sf%owner=f%owner;sf%context=c%soil_id;sf%generation=interval%generation;sf%t0=interval%t0;sf%t1=interval%t1
   sf%water0=mass;sf%theta0=theta0
   allocate(sf%face(2,c%ncells+1),sf%source_in(2,c%ncells),sf%source_out(2,c%ncells), &
    sf%source_t(2,c%ncells),sf%source_known(2,c%ncells))
   sf%face=0;sf%source_in=0;sf%source_out=0;sf%source_t=0;sf%source_known=.false.
   sf%face(1,:)=[qtop,water%interior_face,water%bottom_face]
   sf%source_in(1,:)=water%source_in;sf%source_out(1,:)=water%source_out
   sf%water1=real(real(mass,real128)+real(sf%face(1,:c%ncells),real128)-real(sf%face(1,2:),real128) &
    +real(water%source_in,real128)-real(water%source_out,real128),real64)
   allocate(sf%theta1(c%ncells))
   do i=1,c%ncells
    sf%theta1(i)=sf%water1(i)/(c%p%soil%material(i)%soil%rho*c%p%soil%material(i)%soil%dz)
    delta_g=real(c%p%soil%material(i)%gas_density,real128)*real(c%p%soil%material(i)%soil%dz,real128) &
     *(real(sf%theta0(i),real128)-real(sf%theta1(i),real128))
    sf%source_in(2,i)=real(max(delta_g,0._real128),real64)
    sf%source_out(2,i)=real(max(-delta_g,0._real128),real64)
   enddo
   sf%source_t(1,:)=f%soil_source_temperature;sf%source_known(1,:)=f%soil_source_known
   sf%source_t(2,:)=f%gas_source_temperature;sf%source_known(2,:)=f%gas_source_known
   sf%boundary_t=0;sf%boundary_known=.false.
   sf%boundary_t(1,:)=[used,f%bottom_temperature];sf%boundary_known(1,:)=[.true.,f%bottom_temperature_known]
   sf%boundary_heat=[contact64,f%bottom_conduction];sf%boundary_heat_known=[.true.,f%bottom_conduction_known]
   sf%boundary_contact=0;sf%boundary_contact_known=.false.;sf%boundary_contact_t=0
   if(present(bottom72))then
    if(bottom72%conductance_J_m2_K>0)then
     sf%boundary_contact(2)=bottom72%conductance_J_m2_K
     sf%boundary_contact_t(2)=bottom72%reservoir_temperature_C
     sf%boundary_contact_known(2)=.true.
    endif
   endif
   sf%conductance=real(real(c%p%interior_conductance,real128)*dt,real64)
   if(present(interior73))sf%conductance=real(real(interior73,real128)*dt,real64)
   sf%heat=f%soil_heat;sf%heat_known=f%soil_heat_known
   call trial_profile_gas62(c%soil,s%soil,sf,n%soil,v%soil_trial)
   out%observation%soil_calls=out%observation%soil_calls+1
   call inspect_trial_profile_gas62(v%soil_trial,status,available,iterations,attempts,evaluations,cstatus,root_calls, &
    child_interface,residuals,soil_exterior,used62,cused,cfinal,candidate_soil,request,binding,leaves,ledgers)
   out%observation%soil_cell_calls=out%observation%soil_cell_calls+attempts
   out%observation%soil_root_evaluations=out%observation%soil_root_evaluations+evaluations
   out%observation%soil_status=status;out%observation%soil_iterations=iterations
   out%observation%soil_cell_status=cstatus;out%observation%parent_status=PE_INPUT
   if(status/=PG62_OK.or..not.available.or..not.binding%admissible)then
    out%observation%status=SG63_SOIL;return
   endif
   call inspect_profile_gas62(c%soil,candidate_soil,ready,gen,clock,tnew,newmass,newtheta,cell_ext,child_ext,origins)
   if(.not.ready)return
   if(present(surface71))then
    if(any(tnew<=0).and..not.allow_cold81)return
   endif
   call observe_outer_advective_phase_energy13(request,top_adv,bottom_adv,k)
   out%observation%caloric_queries=out%observation%caloric_queries+1
   if(k/=PE_OK)then
    out%observation%status=SG63_CALORIC;return
   endif
   call query_atmosphere_heat39(a,used,.true.,atmos_actual,parts,k)
   out%observation%atmosphere_queries=out%observation%atmosphere_queries+1
   if(k/=AP39_OK)then
    out%observation%status=SG63_ATMOSPHERE;return
   endif
   precipitation=0;vapor=0
   if(f%rain>0)then
    call enthalpy(1,f%rain_temperature,f%rain_temperature_known,hv,k);if(k/=SG63_OK)return
    precipitation=precipitation+real(f%rain,real128)*hv
   endif
   if(f%snow>0)then
    call enthalpy(3,f%snow_temperature,f%snow_temperature_known,hv,k);if(k/=SG63_OK)return
    precipitation=precipitation+real(f%snow,real128)*hv
   endif
   if(bare)then
    call enthalpy(2,used,.true.,hv,k);if(k/=SG63_OK)return
    vapor=real(f%evaporation,real128)*hv
    obs%skin_residual=atmos_actual-real(contact64,real128)-vapor-top_adv
   elseif(present(surface71))then
    if(surface71%pond_evaporation_kg_m2>0)then
     call enthalpy(2,used,.true.,hv,k);if(k/=SG63_OK)return
     vapor=real(surface71%pond_evaporation_kg_m2,real128)*hv
    endif
   elseif(phase%vapor_export>0)then
    call enthalpy(2,phase%vapor_export_t,.true.,hv,k);if(k/=SG63_OK)return
    vapor=real(phase%vapor_export,real128)*hv
   endif
   obs%contact_residual=real(contact64,real128)-real(c%p%surface_conductance,real128)*dt*(real(used,real128)-real(tnew(1),real128))
   obs%atmosphere_residual=atmos_actual-atmos_used
   obs%interface_error=max(abs(obs%contact_residual),abs(obs%atmosphere_residual),abs(obs%skin_residual), &
    abs(obs%heat_rounding),child_interface)
   out%observation%interface_error=obs%interface_error
   if(obs%interface_error<=real(PE_ENERGY_LIMIT,real128)/1024)then
    ext=soil_exterior-real(contact64,real128)-top_adv+atmos_actual+precipitation-vapor
    mext=-real(water%bottom_face,real128)+sum(real(water%source_in,real128))-sum(real(water%source_out,real128)) &
     +real(f%rain,real128)+real(f%snow,real128)-real(f%sublimation,real128)-real(f%evaporation,real128)
    if(present(surface71))then
     call enthalpy(1,used,.true.,hv,k);if(k/=SG63_OK)return
     ext=ext-real(surface71%runoff_kg_m2,real128)*hv
     mext=mext-real(surface71%pond_evaporation_kg_m2,real128)-real(surface71%runoff_kg_m2,real128)
    endif
    gext=sum(real(sf%source_in(2,:),real128))-sum(real(sf%source_out(2,:),real128))
    v%before=s;v%candidate=s;v%candidate%soil=candidate_soil
    if(bare)then
     v%candidate%surface=open_water33_state_t()
    elseif(present(surface71))then
     v%candidate%surface=port71%phase%candidate
    else
     v%candidate%surface=phase%candidate
    endif
    v%candidate%exterior=s%exterior+ext;v%candidate%water=s%water+mext;v%candidate%gas=s%gas+gext
    call physical_stocks(c,v%candidate,energy,total,gas,k)
    out%observation%status=SG63_GLOBAL;if(k/=SG63_OK)return
    obs%energy_residual=energy-c%energy_origin-v%candidate%exterior
    obs%mass_residual=total-c%mass_origin-v%candidate%water;obs%gas_residual=gas-c%gas_origin-v%candidate%gas
    out%observation%energy_residual=obs%energy_residual;out%observation%mass_residual=obs%mass_residual
    out%observation%gas_residual=obs%gas_residual
    if(.not.valid_state(c,v%candidate))return
    obs%status=SG63_OK;obs%available=.true.;obs%iterations=j
    obs%phase_calls=out%observation%phase_calls;obs%soil_calls=out%observation%soil_calls
    obs%soil_cell_calls=out%observation%soil_cell_calls;obs%soil_root_evaluations=out%observation%soil_root_evaluations
    obs%phase_status=out%observation%phase_status;obs%phase_stages=out%observation%phase_stages
    obs%soil_status=status;obs%soil_iterations=iterations;obs%soil_cell_status=cstatus;obs%parent_status=PE_OK
    obs%bare_evaluations=out%observation%bare_evaluations;obs%atmosphere_queries=out%observation%atmosphere_queries
    obs%surface_scalar_evaluations=out%observation%surface_scalar_evaluations
    obs%caloric_queries=out%observation%caloric_queries;obs%surface_temperature_used=used;obs%liquid_face=qtop
    obs%liquid_donor_known=qtop/=0
    if(qtop>0)obs%liquid_donor_temperature=used
    if(qtop<0)obs%liquid_donor_temperature=tnew(1)
    obs%contact=real(contact64,real128);obs%atmosphere=atmos_actual;obs%atmosphere_parts=parts
    obs%exterior_increment=ext;obs%water_increment=mext;obs%gas_increment=gext
    obs%active_surface=phase_f;obs%phase=phase;obs%active_soil=sf;obs%soil_request=request;obs%soil_binding=binding
    v%observation=obs;out=v;return
   endif
   guess=guess+n%relaxation*(tnew-guess);surface_guess=surface_guess+n%relaxation*(used-surface_guess)
   ! The explicit seed route damps only the low-inventory surface fixed point.
   if(use_guess)guess=tnew
  enddo
  out%observation%status=SG63_COUPLING
 contains
  subroutine enthalpy(index,t,known,h,status)
   integer,intent(in)::index
   real(real64),intent(in)::t
   logical,intent(in)::known
   real(real128),intent(out)::h
   integer,intent(out)::status
   integer::k
   call observe_specific_enthalpy_phase_energy13(c%caloric_material,index,t,known,h,k)
   out%observation%caloric_queries=out%observation%caloric_queries+1
   status=SG63_CALORIC;if(k==PE_OK)status=SG63_OK
  end subroutine
 end subroutine
 subroutine export_surface_gas63(c,s,words,status)
  type(surface_gas63_context_t),intent(in)::c
  type(surface_gas63_state_t),intent(in)::s
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  integer(int64),allocatable::child(:)
  integer::k
  status=SG63_STATE;if(.not.valid_state(c,s))return
  call export_profile_gas62(c%soil,s%soil,child,k);if(k/=PG62_OK)return
  if(.not.allocated(child))return
  if(size(child)/=profile_gas62_words(c%soil))return
  allocate(words(surface_gas63_words(c)));words(1)=MAGIC;words(2)=1;words(3)=c%ncells
  words(4:11)=transfer(s%context,words(4:11));words(12:13)=transfer(c%energy_origin,words(12:13))
  words(14:15)=transfer(c%mass_origin,words(14:15));words(16:17)=transfer(c%gas_origin,words(16:17))
  words(18:19)=transfer(s%exterior,words(18:19));words(20:21)=transfer(s%water,words(20:21))
  words(22:23)=transfer(s%gas,words(22:23));words(24)=merge(1_int64,0_int64,s%surface%temperature_available)
  words(25)=transfer(s%surface%water%liquid,words(25));words(26)=transfer(s%surface%water%ice,words(26))
  words(27)=transfer(s%surface%water%temperature,words(27));words(28:)=child;status=SG63_OK
 end subroutine
 subroutine import_surface_gas63(c,words,s,status)
  type(surface_gas63_context_t),intent(in)::c
  integer(int64),intent(in)::words(:)
  type(surface_gas63_state_t),intent(inout)::s
  integer,intent(out)::status
  type(surface_gas63_state_t)::v
  integer(int64)::origin(2)
  integer::k
  status=SG63_NATIVE;if(.not.c%ready.or.size(words)/=surface_gas63_words(c))return
  if(words(1)/=MAGIC.or.words(2)/=1.or.words(3)/=c%ncells)return
  v%context=transfer(words(4:11),v%context);if(v%context/=c%identity)return
  origin=transfer(c%energy_origin,origin);if(any(words(12:13)/=origin))return
  origin=transfer(c%mass_origin,origin);if(any(words(14:15)/=origin))return
  origin=transfer(c%gas_origin,origin);if(any(words(16:17)/=origin))return
  if(words(24)/=0.and.words(24)/=1)return
  v%exterior=transfer(words(18:19),v%exterior);v%water=transfer(words(20:21),v%water)
  v%gas=transfer(words(22:23),v%gas);v%surface%temperature_available=words(24)==1
  v%surface%water%liquid=transfer(words(25),v%surface%water%liquid)
  v%surface%water%ice=transfer(words(26),v%surface%water%ice)
  v%surface%water%temperature=transfer(words(27),v%surface%water%temperature)
  call import_profile_gas62(c%soil,words(28:),v%soil,k);if(k/=PG62_OK)return
  v%ready=.true.;if(.not.valid_state(c,v))return
  s=v;status=SG63_OK
 end subroutine
 subroutine commit_surface_gas63(c,s,trial,status)
  type(surface_gas63_context_t),intent(in)::c
  type(surface_gas63_state_t),intent(inout)::s
  type(surface_gas63_trial_t),intent(in)::trial
  integer,intent(out)::status
  type(surface_gas63_state_t)::v
  integer(int64),allocatable::before(:),actual(:),expected(:)
  integer::k
  status=SG63_STATE;if(.not.trial%observation%available.or.trial%observation%status/=SG63_OK)return
  call export_surface_gas63(c,s,actual,k);if(k/=SG63_OK)return
  call export_surface_gas63(c,trial%before,before,k);if(k/=SG63_OK)return
  if(size(actual)/=size(before))return
  if(any(actual/=before))return
  v=s;call commit_profile_gas62(c%soil,v%soil,trial%soil_trial,k);if(k/=PG62_OK)return
  v%surface=trial%candidate%surface;v%exterior=trial%candidate%exterior
  v%water=trial%candidate%water;v%gas=trial%candidate%gas
  call export_surface_gas63(c,v,actual,k);if(k/=SG63_OK)return
  call export_surface_gas63(c,trial%candidate,expected,k);if(k/=SG63_OK)return
  if(size(actual)/=size(expected))return
  if(any(actual/=expected))return
  s=v;status=SG63_OK
 end subroutine
 subroutine inspect_surface_gas63(c,s,ready,generation,time,surface,t,mass,theta,origins,exterior)
  type(surface_gas63_context_t),intent(in)::c
  type(surface_gas63_state_t),intent(in)::s
  logical,intent(out)::ready
  integer(int64),intent(out)::generation
  real(real64),intent(out)::time
  real(real64),allocatable,intent(out)::t(:),mass(:),theta(:)
  type(open_water33_state_t),intent(out)::surface
  real(real128),intent(out)::origins(3),exterior(3)
  real(real128),allocatable::cell_ext(:,:),child_origins(:,:)
  real(real128)::child_ext(3)
  ready=valid_state(c,s);generation=0;time=0;allocate(t(0),mass(0),theta(0));origins=0;exterior=0
  surface=open_water33_state_t();if(.not.ready)return
  call inspect_profile_gas62(c%soil,s%soil,ready,generation,time,t,mass,theta,cell_ext,child_ext,child_origins)
  surface=s%surface;origins=[c%energy_origin,c%mass_origin,c%gas_origin];exterior=[s%exterior,s%water,s%gas]
 end subroutine
 subroutine inspect_trial_surface_gas63(trial,observation,candidate)
  type(surface_gas63_trial_t),intent(in)::trial
  type(surface_gas63_observation_t),intent(out)::observation
  type(surface_gas63_state_t),intent(out)::candidate
  observation=trial%observation;candidate=trial%candidate
 end subroutine
end module
