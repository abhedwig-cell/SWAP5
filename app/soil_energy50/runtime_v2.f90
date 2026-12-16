! Explicit persistent positive-ice application adapter; original B1/default literal.
! Calendar/files stay here; the thermal owner/physical components have no I/O.
module mod_primary_phase_energy50_v2
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_linear_mixture_sensible_storage,only:initialize_linear_mixture_sensible_storage_parameters,LMSS_OK
 use mod_soil_energy08
 use mod_soil_energy08_packet
 use mod_bare_surface_energy15
 use mod_bare_atmosphere_soil45
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_phase_storage50_v2_owner
 use mod_phase_storage50_v2_codec
 use mod_persistent_phase_soil50
 use mod_open_water_phase33
 use mod_pure_water_phase31
 use mod_open_phase43_observer,only:save_phase50_v2=>save,save_initial50_v2=>initial_packet
 implicit none
 private
 public::attempt50_v2,seed50_v2,snow50_v2,route50_v2,finish50_v2,native50_v2,precheck_native50_v2,pending_native_probe50_v2,step50_v2,contact50_v2,top_donor50_v2,solve50_v2,skin50_v2
 type(phase_storage50_v2_context_t),save::context
 type(phase_storage50_v2_state_t),save::accepted,working
 type(phase_storage50_v2_trial_t),save::prospective ! Per-worker prospective scratch, never published on refusal.
 type(atmosphere39_forcing_t),save::daily_atmosphere,observed_atmosphere
 type(bare_surface15_forcing_t),save::current_water
 logical,save::configured=.false.,pending=.false.,import_pending=.false.
 integer,save::days=0,forcing_days=0,import_days=0,day_start_steps=0,parent_unit=0,parent_serial=0,stage=0,trace=0
 integer,save::probe_step=0,probe_pending_day=0
 character(64),save::binding=''
 real(real64),save::contact_rate=0,required_air=0,origin_clock=0,import_clock=0,import_origin=0,observed_clock=0,observed_dt=0
 real(real128),save::day_start_energy=0,day_start_exterior=0,day_start_water=0,day_elapsed=0
 integer(int64),allocatable,save::import_words(:)
 type(pure_water31_properties_t),save::phase_properties
 real(real64),save::initial_ice=0,initial_phase_t=0,first_dt=0,saved_peva=0,saved_empreva=0,saved_epond=0
 real(real64),save::attempt_dt=0,attempt_liquid=0,attempt_vapor=0
 integer,save::phase_parent_serial=0,phase_soil_serial=0,phase_initial_serial=0,phase_trace=0
 logical,save::restored_bare_demands=.false.
contains
 subroutine configure50_v2()
  character(2048)::path
  character(128)::header,owner,value
  real(real64)::donors(6),reservoirs(2)
  integer::u,ios,mode,j
  if(configured)return
  call get_environment_variable('SWAP5_ENERGY50_V2_BINDING',binding,status=ios)
  if(ios/=0.or.len_trim(binding)/=64)error stop 'E50 actual source forcing binding required'
  do j=1,64
   if(index('0123456789abcdef',binding(j:j))==0)error stop 'E50 invalid binding'
  enddo
  call get_environment_variable('SWAP5_ENERGY50_V2_CONFIG',path,status=ios)
  if(ios/=0.or.len_trim(path)==0)error stop 'E50 explicit atmosphere and donors required'
  open(newunit=u,file=trim(path),status='old',action='read',iostat=ios)
  if(ios/=0)error stop 'E50 forcing unavailable'
  read(u,'(a)',iostat=ios)header
  if(ios/=0.or.trim(header)/='ENERGY50_ACTUAL_WATER_PERSISTENT_PHASE_PRIMARY_MASS_V2')error stop 'E50 wrong model'
  read(u,*,iostat=ios)mode
  if(ios/=0.or.mode/=0)error stop 'E50 explicit boundary mode0 required'
  read(u,*,iostat=ios)donors
  if(ios/=0.or.any(donors/=[0d0,15d0,15d0,15d0,15d0,15d0]))error stop 'E50 declared actual carrier donors'
  read(u,*,iostat=ios)reservoirs
  if(ios/=0.or.any(reservoirs/=15d0))error stop 'E50 inactive original boundary records'
  read(u,*,iostat=ios)forcing_days
  if(ios/=0.or.forcing_days<1.or.forcing_days>366)error stop 'E50 forcing calendar'
  read(u,*,iostat=ios)daily_atmosphere%shortwave_j_m2,daily_atmosphere%longwave_down_j_m2, &
   daily_atmosphere%albedo,daily_atmosphere%emissivity,daily_atmosphere%sigma_j_m2_s_K4, &
   daily_atmosphere%air_contact_j_m2_K,contact_rate,required_air
  if(ios/=0.or..not.ieee_is_finite(contact_rate).or.contact_rate<=0d0.or..not.ieee_is_finite(required_air))error stop 'E50 independent forcing values'
  read(u,'(a)',iostat=ios)owner
  if(ios/=0.or.len_trim(owner)==0)error stop 'E50 forcing provenance'
  daily_atmosphere%owner=owner;daily_atmosphere%forcing_available=.true.;daily_atmosphere%properties_available=.true.
  read(u,*,iostat=ios)initial_ice,initial_phase_t,phase_properties%ice_cp,first_dt
  if(ios/=0.or.any(.not.ieee_is_finite([initial_ice,initial_phase_t,phase_properties%ice_cp,first_dt])))error stop 'E50 explicit phase data'
  if(initial_ice/=2000d0.or.initial_phase_t/=-5d0.or.phase_properties%ice_cp/=2100d0.or.first_dt/=.015625d0)error stop 'E50 prospective control only'
  phase_properties%available=.true.;phase_properties%owner=owner
  phase_properties%tmin=-50d0;phase_properties%tmax=50d0
  read(u,'(a)',iostat=ios)header
  if(.not.is_iostat_end(ios))error stop 'E50 trailing forcing'
  close(u);configured=.true.
  call get_environment_variable('SWAP5_ENERGY50_V2_PROBE_STEP',value,status=ios)
  if(ios==0.and.len_trim(value)>0)then
   read(value,*,iostat=ios)probe_step
   if(ios/=0.or.probe_step<2)error stop 'E50 probe requires earlier accepted interval'
  endif
  call get_environment_variable('SWAP5_ENERGY50_V2_PROBE_PENDING_DAY',value,status=ios)
  if(ios==0.and.len_trim(value)>0)then
   read(value,*,iostat=ios)probe_pending_day
   if(ios/=0.or.probe_pending_day<1.or.probe_pending_day>forcing_days)error stop 'E50 pending probe day'
  endif
 end subroutine
 subroutine context_request50_v2(r)
  use mod_grid,only:numnod,dz,layer
  use variables,only:thetas,theta
  use mod_soiltemperature,only:fquartz,fclay,forg,tsoil
  type(soil_energy08_request_t),intent(out)::r
  integer::j,status
  real(real64)::solid
  r=soil_energy08_request_t();allocate(r%material(numnod));r%dz=dz(1:numnod)
  r%water0=theta(1:numnod);r%temperature0=tsoil(1:numnod)
  do j=1,numnod
   solid=fquartz(layer(j))*2.128d0+fclay(layer(j))*2.385d0+forg(layer(j))*2.496d0
   call initialize_linear_mixture_sensible_storage_parameters(thetas(j),solid,4.18d0,.001212d0,0d0,r%material(j),status)
   if(status/=LMSS_OK)error stop 'E50 original material context'
  enddo
 end subroutine
 subroutine seed50_v2()
  use variables,only:t1900
  use mod_snow,only:ssnow,slw
  type(soil_energy08_request_t)::r
  type(phase_storage50_v2_state_t)::candidate
  type(open_water33_state_t)::phase
  type(phase_storage50_v2_policy_t)::receiver
  integer::status
  call configure50_v2();if(pending)error stop 'E50 seed during pending day'
  call context_request50_v2(r)
  receiver=phase_storage50_v2_policy_t(.true.,PS50_NO_LIQUID_EXPORT,'ACTUAL_ZERO_TOP_WATER_PERSISTENT50')
  call create_phase_storage50_v2(r,phase_properties,receiver,binding,context,status)
  if(status/=O50V2_OK)error stop 'E50 original context unavailable'
  if(import_pending)then
   if(import_clock/=t1900)error stop 'E50 native original clock join'
   call decode_phase_storage50_v2(context,import_words,t1900,candidate,status)
   if(status/=C50V2_OK)error stop 'E50 native full owner refused'
   if(any(candidate%water/=r%water0).or.any(candidate%temperature/=r%temperature0))error stop 'E50 actual native physical join'
   if(import_origin+import_days/=t1900)error stop 'E50 native calendar join'
   if(abs(10*real(ssnow,real128)-candidate%phase_mass_kg_m2)>1.e-12_real128.or. &
    abs(10*real(slw,real128)-real(candidate%phase%water%liquid,real128))>1.e-12_real128)error stop 'E50V2 native original primary phase join'
   accepted=candidate;origin_clock=import_origin;days=import_days;import_pending=.false.;deallocate(import_words)
  elseif(.not.accepted%ready)then
   if(abs(10d0*ssnow-initial_ice)>1d-12.or.slw/=0d0)error stop 'E50 declared original ice input join'
   phase=open_water33_state_t(pure_water31_state_t(0d0,10d0*ssnow,initial_phase_t),.true.)
   call seed_phase_storage50_v2(context,r,phase,t1900,accepted,status)
   if(status/=O50V2_OK)error stop 'E50 original warm ice seed unavailable'
   origin_clock=t1900;days=0
  else
   if(accepted%clock/=t1900.or.any(accepted%water/=r%water0).or.any(accepted%temperature/=r%temperature0))error stop 'E50 duplicate seed mismatch'
  endif
  working=accepted
 end subroutine
 subroutine snow50_v2(tsoil1,tav,epond,peva,empreva)
  use mod_snow,only:ssnow,slw,gsnow,snrai,melt,subl
  use variables,only:t1900,pond,runon
  use mod_meteo,only:nraidt
  use mod_irrigation,only:nird
  real(real64),intent(in)::tsoil1,tav
  real(real64),intent(inout)::epond,peva,empreva
  call configure50_v2()
  if(.not.accepted%ready.or.pending.or.import_pending.or.days>=forcing_days)error stop 'E50 unseeded or duplicate day'
  if(t1900/=accepted%clock.or.any([gsnow,snrai,nraidt,pond,runon,nird]/=0d0))error stop 'E50 declared dry receiver only'
  if(any(.not.ieee_is_finite([tsoil1,tav,epond,peva,empreva])).or.min(epond,peva,empreva)<0d0)error stop 'E50 original demand domain'
  if(tav/=required_air)error stop 'E50 raw calendar air association'
  working=accepted;pending=.true.;day_start_steps=working%steps;day_elapsed=0
  day_start_energy=phase_storage50_v2_stock(context,working);day_start_exterior=working%energy_exterior
  day_start_water=phase_storage50_v2_mass(context,working)
  saved_peva=peva;saved_epond=epond;saved_empreva=empreva
  restored_bare_demands=working%bare_ready;melt=0d0;subl=0d0
 end subroutine
 subroutine route50_v2()
  use mod_snow,only:gsnow,snrai,swsublim
  use mod_meteo,only:nraidt,peva,empreva,epond
  use variables,only:dt
  if(.not.pending.or.working%bare_ready.or.working%phase%water%ice<=0d0)error stop 'E50 persistent interval required'
  if(any([gsnow,snrai,nraidt]/=0d0).or.swsublim/=0)error stop 'E50 unsupported precipitation route'
  if(any(.not.ieee_is_finite([peva,empreva,epond])).or.min(peva,empreva,epond)<0d0)error stop 'E50 original demand domain'
  ! Saved real original PEVA remains the phase demand, not a second soil export.
  dt=min(dt,first_dt);peva=0d0;empreva=0d0;epond=0d0
 end subroutine
 subroutine attempt50_v2()
  use variables,only:dt,pond,runon
  use mod_snow,only:melt,subl
  use mod_meteo,only:nraidt
  use mod_irrigation,only:nird
  if(.not.pending.or..not.ieee_is_finite(dt).or.dt<=0d0.or.dt>first_dt)error stop 'E50 actual hydraulic interval'
  if(working%bare_ready.or.any([pond,runon,nraidt,nird]/=0d0))error stop 'E50 unowned hydraulic route'
  attempt_dt=dt;attempt_vapor=10d0*saved_peva*dt;attempt_liquid=0d0
  if(.not.ieee_is_finite(attempt_vapor).or.attempt_vapor<0d0.or. &
   attempt_vapor>=working%phase%water%ice)error stop 'E50 unavailable actual ice for sublimation'
  melt=0d0;subl=attempt_vapor/(10d0*dt)
 end subroutine
 real(real64) function contact50_v2(dt)result(g)
  real(real64),intent(in)::dt
  if(.not.pending.or..not.ieee_is_finite(dt).or.dt<=0d0)error stop 'E50 contact outside valid interval'
  g=contact_rate*dt
 end function
 real(real64) function top_donor50_v2()result(t)
  if(.not.pending)error stop 'E50 top donor outside actual bare day'
  t=0d0 ! Inactive before E45 owns the actual skin. No incoming gross water here.
 end function
 real(real64) function skin50_v2()result(t)
  if(.not.pending.or.working%steps<=day_start_steps.or.working%last_kind/=1)error stop 'E50 no accepted persistent interval'
  t=working%last_phase%interface_temperature_c
 end function
 subroutine solve50_v2(r,result,dt)
  use variables,only:t1900,reva,runots,qtop,pond,runon
  use atmosphere_interface,only:tav
  type(soil_energy08_request_t),intent(inout)::r
  type(soil_energy08_result_t),intent(out)::result
  real(real64),intent(in)::dt
  type(open_water33_forcing_t)::of
  type(atmosphere39_forcing_t)::a,bad_atmos
  type(phase_storage50_v2_trial_t)::direct,bad
  integer(int64),allocatable::direct_words(:),retry_words(:),discard(:)
  integer::status,u
  result=soil_energy08_result_t();result%status=O50V2_PREFIX;prospective=phase_storage50_v2_trial_t()
  if(.not.pending.or..not.working%ready.or.working%bare_ready)return
  if(any(.not.ieee_is_finite([t1900,dt,reva,runots,qtop,tav])).or.dt<=0d0.or.dt/=attempt_dt)return
  if(tav/=required_air.or.any([reva,runots,qtop,pond,runon]/=0d0))return
  if(r%heat_into(1)/=0d0.or.r%gas_face(1)/=0d0)return
  r%water_face(1)=-qtop*dt;r%contact(1)=0d0;r%contact_t(1)=0d0;r%water_boundary_t(1)=0d0
  r%contact_available(1)=.false.;r%water_boundary_available(1)=.false.
  current_water=bare_surface15_forcing_t();current_water%soil_contact=contact50_v2(dt)
  a=daily_atmosphere;a%shortwave_j_m2=a%shortwave_j_m2*dt;a%longwave_down_j_m2=a%longwave_down_j_m2*dt
  a%duration_seconds=86400d0*dt;a%air_contact_j_m2_K=a%air_contact_j_m2_K*dt;a%air_temperature_c=tav
  observed_atmosphere=a;observed_clock=t1900;observed_dt=dt;stage=0
  of=open_water33_forcing_t(0d0,0d0,initial_phase_t,15d0,0d0,attempt_vapor,7d0/93d0,.true.,.true.,.true.,'ACTUAL_ORIGINAL_PEVA_AND_DT50')
  if(working%steps+1==probe_step)then
   if(working%steps<=day_start_steps)error stop 'E50 probe requires earlier acceptance'
   stage=1
   call trial_storage50_v2(context,working,r,of,a,contact50_v2(dt),t1900,dt,direct,observe_phase50_v2)
   if(.not.direct%produced)error stop 'E50 direct valid phase probe unavailable'
   call snapshot50_v2('energy50v2-probe-before.bin')
   bad_atmos=a;bad_atmos%shortwave_j_m2=1000000000d0;observed_atmosphere=bad_atmos;stage=2
   call trial_storage50_v2(context,working,r,of,bad_atmos,contact50_v2(dt),t1900,dt,bad,observe_phase50_v2)
   if(bad%produced.or.bad%status/=O50V2_PARENT.or.bad%parent_status/=PS50_NUMERIC.or.bad%parent_calls<1)error stop 'E50 genuine persistent heat refusal'
   call encode_phase_storage50_v2(context,bad%candidate,discard,status)
   if(status==C50V2_OK.or.size(discard)/=0)error stop 'E50 refused probe partial candidate'
   call snapshot50_v2('energy50v2-probe-after.bin')
   if(file_bytes50_v2('energy50v2-probe-before.bin')/=file_bytes50_v2('energy50v2-probe-after.bin'))error stop 'E50 accepted or pending bytes mutated'
   stage=3;observed_atmosphere=a
  endif
  call trial_storage50_v2(context,working,r,of,a,contact50_v2(dt),t1900,dt,prospective,observe_phase50_v2)
  if(working%steps+1==probe_step.and.prospective%produced)then
   call encode_phase_storage50_v2(context,direct%candidate,direct_words,status)
   if(status/=C50V2_OK)error stop 'E50 direct encoding'
   call encode_phase_storage50_v2(context,prospective%candidate,retry_words,status)
   if(status/=C50V2_OK.or.size(direct_words)/=size(retry_words))error stop 'E50 retry shape'
   if(any(direct_words/=retry_words))error stop 'E50 direct retry differs without restore'
   open(newunit=u,file='energy50v2-probe-result.txt',status='new',action='write')
   write(u,'(a,4(1x,i0))')'REAL_REFUSAL_AND_NO_RESTORE_RETRY_EXACT',working%steps+1,bad%status,bad%parent_status,bad%parent_calls;close(u)
  endif
  if(.not.prospective%produced)then
   write(*,'(a,4(1x,i0),2(1x,es26.17e3))')'E50_ACTUAL_INTERVAL_REFUSAL',prospective%status,prospective%parent_status,prospective%physical_parent_status,prospective%parent_calls,t1900,dt
   result%status=prospective%status;return
  endif
  result=prospective%candidate%last_phase%soil
  r%contact(1)=contact50_v2(dt);r%contact_t(1)=prospective%candidate%last_phase%interface_temperature_c
  r%water_boundary_t(1)=0d0;r%water_boundary_available(1)=.false.;r%contact_available(1)=.true.
 end subroutine
 subroutine step50_v2(r,result,clock,dt,status)
  use mod_snow,only:ssnow,slw,melt,subl
  use mod_meteo,only:peva,empreva,epond
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(in)::result
  real(real64),intent(in)::clock,dt
  integer,intent(out)::status
  integer(int64),allocatable::words(:)
  integer::u
  character(100)::path
  status=O50V2_PREFIX
  if(.not.pending.or..not.prospective%produced.or..not.result%produced)return
  if(clock/=working%clock.or.prospective%candidate%clock/=clock+dt)return
  if(any(r%water0/=working%water).or.any(r%temperature0/=working%temperature))return
  if(any(r%water1/=prospective%candidate%water).or.any(result%temperature/=prospective%candidate%temperature))return
  if(r%contact(1)/=contact50_v2(dt).or.r%water_boundary_t(1)/=0d0.or.r%water_boundary_available(1))return
  if(trace==0)open(newunit=trace,file='energy50v2-steps.txt',status='new',action='write')
  write(trace,'(a,4(1x,i0),2(1x,es26.17e3))')'STEP50V2',working%steps+1,prospective%candidate%last_kind,prospective%parent_calls,days+1,clock,dt
  write(trace,'(a,8(1x,es26.17e3))')'ATMOS50V2',observed_atmosphere%shortwave_j_m2,observed_atmosphere%longwave_down_j_m2,observed_atmosphere%duration_seconds, &
   observed_atmosphere%albedo,observed_atmosphere%emissivity,observed_atmosphere%sigma_j_m2_s_K4,observed_atmosphere%air_contact_j_m2_K,observed_atmosphere%air_temperature_c
  write(trace,'(a,8(1x,es26.17e3))')'PORTS50V2',melt,subl,saved_peva,current_water%evaporation,current_water%runoff, &
   r%contact_t(1),attempt_liquid,attempt_vapor
  write(trace,'(a,9(1x,es46.35e4))')'ORIGIN50V2',phase_storage50_v2_stock(context,working),phase_storage50_v2_stock(context,prospective%candidate), &
   prospective%exterior_energy,prospective%interval_energy,prospective%candidate%energy_origin,prospective%candidate%energy_exterior, &
   prospective%origin_energy,prospective%origin_water,prospective%exterior_water
  write(trace,'(a,4(1x,es46.35e4))')'PRIMARY50V2',working%phase_mass_kg_m2,prospective%candidate%phase_mass_kg_m2, &
   real(working%phase%water%liquid,real128),real(prospective%candidate%phase%water%liquid,real128)
  call write_energy08_request(trace,r);call write_energy08_result(trace,result);flush(trace)
  call encode_phase_storage50_v2(context,prospective%candidate,words,u)
  if(u/=C50V2_OK)error stop 'E50 accepted interval full cache refused'
  write(path,'(a,i0,a)')'energy50v2-step-',working%steps+1,'.bin'
  open(newunit=u,file=path,status='new',access='stream',form='unformatted');write(u)words;close(u)
  day_elapsed=day_elapsed+real(dt,real128);working=prospective%candidate
  if(working%last_kind==1)then
   if(abs(working%last_phase%phase%liquid_export-attempt_liquid)>1d-12.or. &
    abs(working%last_phase%phase%vapor_export-attempt_vapor)>1d-12)error stop 'E50 actual hydraulic caloric transfer join'
   ssnow=real(working%phase_mass_kg_m2/10,real64);slw=working%phase%water%liquid/10d0
   ! The persistent phase still owns PEVA. Alternative bare/pond demands stay
   ! inactive. Original Integral receives this same accepted SSNOW/SLW/SUBL.
   if(working%bare_ready.or.working%phase%water%ice<=0d0)error stop 'E50 persistent phase lost'
   peva=0d0;empreva=0d0;epond=0d0;restored_bare_demands=.false.
  endif
  status=O50V2_OK
 end subroutine
 subroutine finish50_v2(clock)
  use variables,only:theta
  use mod_soiltemperature,only:tsoil
  use mod_grid,only:numnod
  use mod_snow,only:ssnow,slw
  real(real64),intent(in)::clock
  integer(int64),allocatable::words(:)
  integer::status,u
  real(real128)::stock,day_residual,day_water_residual
  type(phase_storage50_v2_state_t)::closed
  if(.not.pending.or.origin_clock+days+1/=clock)error stop 'E50 daily clock join'
  if(abs(day_elapsed-1)>128*epsilon(1d0))error stop 'E50 actual closed-day duration'
  if(abs(working%clock-clock)>real(working%steps-day_start_steps+1,real64)*spacing(clock))error stop 'E50 accumulated clock bound'
  if(any(working%water/=theta(1:numnod)).or.any(working%temperature/=tsoil(1:numnod)))error stop 'E50 actual daily physical join'
  if(abs(10*real(ssnow,real128)-working%phase_mass_kg_m2)>1.e-12_real128.or. &
   abs(10*real(slw,real128)-real(working%phase%water%liquid,real128))>1.e-12_real128)error stop 'E50V2 original primary phase day join'
  stock=phase_storage50_v2_stock(context,working)
  day_residual=stock-day_start_energy-(working%energy_exterior-day_start_exterior)
  if(abs(day_residual)>1.e-9_real128)error stop 'E50 fresh daily exterior budget'
  day_water_residual=phase_storage50_v2_mass(context,working)-day_start_water-(working%water_exterior-accepted%water_exterior)
  if(abs(day_water_residual)>1.e-12_real128)error stop 'E50 fresh daily mass budget'
  closed=working;closed%clock=clock
  if(closed%bare_ready)error stop 'E50 unowned bare daily endpoint'
  call encode_phase_storage50_v2(context,closed,words,status)
  if(status/=C50V2_OK)error stop 'E50 full daily origin or cache budget'
  open(newunit=u,file=day_path50_v2(days+1),status='new',action='write')
  write(u,'(a,2(1x,i0),1x,es26.17e3,5(1x,es46.35e4))')'DAY50V2',days+1,working%steps-day_start_steps,clock, &
   stock,working%energy_origin,working%energy_exterior,day_residual,day_water_residual;close(u)
  accepted=closed;working=closed;days=days+1;pending=.false.
 end subroutine
 function day_path50_v2(day)result(path)
  integer,intent(in)::day
  character(64)::path
  write(path,'(a,i0,a)')'energy50v2-day-',day,'.txt'
 end function
 subroutine precheck_native50_v2(clock)
  use variables,only:theta
  use mod_snow,only:ssnow,slw
  use mod_soiltemperature,only:tsoil
  use mod_grid,only:numnod
  real(real64),intent(in)::clock
  integer(int64),allocatable::words(:)
  integer::status
  call configure50_v2()
  if(pending.or.import_pending.or..not.accepted%ready)error stop 'E50 native requires closed accepted day before opening writer'
  if(accepted%clock/=clock.or.origin_clock+days/=clock)error stop 'E50 native closed clock'
  if(any(accepted%water/=theta(1:numnod)).or.any(accepted%temperature/=tsoil(1:numnod)))error stop 'E50 native actual physical join'
  if(abs(10*real(ssnow,real128)-accepted%phase_mass_kg_m2)>1.e-12_real128.or. &
   abs(10*real(slw,real128)-real(accepted%phase%water%liquid,real128))>1.e-12_real128)error stop 'E50V2 native primary stock join'
  call encode_phase_storage50_v2(context,accepted,words,status)
  if(status/=C50V2_OK)error stop 'E50 native full origin and cache unavailable'
 end subroutine
 subroutine native50_v2(unit,restoring,clock)
  integer,intent(in)::unit
  logical,intent(in)::restoring
  real(real64),intent(in)::clock
  integer(int64),allocatable::words(:)
  integer::status,count,ios,stored_days
  real(real64)::stored_origin
  call configure50_v2()
  if(restoring)then
   if(pending.or.import_pending)error stop 'E50 duplicate or pending native import'
   stored_days=0;stored_origin=0;count=0
   read(unit,iostat=ios)stored_days,stored_origin,count
   if(ios/=0.or.stored_days<0.or.stored_days>forcing_days.or.count<1.or.count>100000)error stop 'E50 native owner header'
   allocate(words(count));read(unit,iostat=ios)words
   if(ios/=0)error stop 'E50 incomplete native words'
   if(.not.ieee_is_finite(stored_origin).or.stored_origin+stored_days/=clock)error stop 'E50 native outer calendar join'
   import_days=stored_days;import_origin=stored_origin;import_words=words;import_clock=clock;import_pending=.true.
  else
   call precheck_native50_v2(clock);call encode_phase_storage50_v2(context,accepted,words,status)
   if(status/=C50V2_OK)error stop 'E50 native encoding failed'
   write(unit)days,origin_clock,size(words),words
  endif
 end subroutine
 logical function pending_native_probe50_v2()result(selected)
  selected=pending.and.probe_pending_day==days+1
 end function
 subroutine snapshot50_v2(path)
  use mod_soiltemperature,only:tsoil,heacon,heacap,tetop,tebot,ipos_qtop,ipos_tetop,ipos_tebot
  use mod_snow,only:ssnow,slw,melt,subl
  use mod_meteo,only:peva,empreva,epond
  character(*),intent(in)::path
  integer(int64),allocatable::a(:),w(:)
  integer::u,status
  call encode_phase_storage50_v2(context,accepted,a,status);if(status/=C50V2_OK)error stop 'E50 snapshot accepted'
  call encode_phase_storage50_v2(context,working,w,status);if(status/=C50V2_OK)error stop 'E50 snapshot pending'
  open(newunit=u,file=path,status='new',access='stream',form='unformatted')
  write(u)binding,days,origin_clock,pending,import_pending,day_start_steps,day_start_energy,day_start_exterior,day_start_water,day_elapsed
  write(u)saved_peva,saved_empreva,saved_epond,restored_bare_demands,attempt_dt,attempt_liquid,attempt_vapor,ssnow,slw,melt,subl,peva,empreva,epond
  write(u)size(a),a,size(w),w,allocated(import_words)
  if(allocated(import_words))write(u)size(import_words),import_words
  write(u)tsoil,heacon,heacap,tetop,tebot,ipos_qtop,ipos_tetop,ipos_tebot;close(u)
 end subroutine
 function file_bytes50_v2(path)result(body)
  character(*),intent(in)::path
  character(:),allocatable::body
  integer::u,bytes
  inquire(file=path,size=bytes);allocate(character(bytes)::body)
  open(newunit=u,file=path,status='old',access='stream',form='unformatted');read(u)body;close(u)
 end function

 subroutine observe_phase50_v2(phase_stage,r,soil,p,prior,f,initial,phase)
  integer,intent(in)::phase_stage
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(in)::soil
  type(pure_water31_properties_t),intent(in)::p
  type(open_water33_state_t),intent(in)::prior
  type(open_water33_forcing_t),intent(in)::f
  type(pure_water31_result_t),intent(in)::initial
  type(open_water33_result_t),intent(in)::phase
  character(100)::path
  integer::unit
  if(phase_trace==0)open(newunit=phase_trace,file='energy50v2-phase-parents.txt',status='new',action='write')
  if(phase_stage==0)phase_initial_serial=phase_initial_serial+1
  if(phase_stage==1)phase_soil_serial=phase_soil_serial+1
  if(phase_stage>=2)phase_parent_serial=phase_parent_serial+1
  write(phase_trace,'(a,9(1x,i0),3(1x,l1))')'PHASE_PARENT50V2',phase_stage,phase_soil_serial,phase_parent_serial,phase_initial_serial, &
   initial%status,soil%status,phase%status,working%steps+1,stage,initial%candidate_available,soil%produced,phase%candidate_available
  write(phase_trace,'(a,11(1x,es26.17e3))')'PHASE_CONTEXT50V2',observed_clock,observed_dt,contact50_v2(observed_dt), &
   observed_atmosphere%shortwave_j_m2,observed_atmosphere%longwave_down_j_m2,observed_atmosphere%duration_seconds, &
   observed_atmosphere%albedo,observed_atmosphere%emissivity,observed_atmosphere%sigma_j_m2_s_K4, &
   observed_atmosphere%air_contact_j_m2_K,observed_atmosphere%air_temperature_c
  write(phase_trace,'(a,10(1x,es26.17e3))')'PHASE_FORCING50V2',f%snow,f%rain,f%snow_t,f%rain_t,f%heat,f%sublimation,f%retention,prior%water%liquid,prior%water%ice,prior%water%temperature
  if(phase_stage==0)then
   write(path,'(a,i0,a)')'energy50v2-initial-phase-',phase_initial_serial,'.bin'
   open(newunit=unit,file=path,status='new',access='stream',form='unformatted');call save_initial50_v2(unit,initial);close(unit)
  endif
  if(phase_stage>=2)then
   write(path,'(a,i0,a)')'energy50v2-phase-parent-',phase_parent_serial,'.bin';call save_phase50_v2(path,phase)
  endif
  if(phase_stage==1)then
   call write_energy08_request(phase_trace,r);call write_energy08_result(phase_trace,soil)
  endif
  flush(phase_trace)
 end subroutine
end module
