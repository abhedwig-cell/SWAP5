! Explicit persistent positive-ice application adapter; original B1/default literal.
! Calendar/files stay here; the thermal owner/physical components have no I/O.
module mod_partial_drain_energy51
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_linear_mixture_sensible_storage,only:initialize_linear_mixture_sensible_storage_parameters,LMSS_OK
 use mod_soil_energy08
 use mod_soil_energy08_packet
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_partial_phase51_owner
 use mod_partial_phase51_codec
 use mod_partial_phase_soil51
 use mod_open_water_phase33
 use mod_pure_water_phase31
 use mod_open_phase43_observer,only:save_phase51=>save
 implicit none
 private
 public::attempt51,seed51,snow51,route51,finish51,native51,precheck_native51,pending_native_probe51,step51,contact51,top_donor51,solve51,skin51
 type(partial51_context_t),save::context
 type(partial51_state_t),save::accepted,working
 type(partial51_trial_t),save::prospective ! Per-worker prospective scratch, never published on refusal.
 type(atmosphere39_forcing_t),save::daily_atmosphere,observed_atmosphere
 logical,save::configured=.false.,pending=.false.,import_pending=.false.
 integer,save::days=0,forcing_days=0,import_days=0,day_start_steps=0,parent_unit=0,parent_serial=0,stage=0,trace=0
 integer,save::probe_step=0,probe_pending_day=0
 character(64),save::binding=''
 real(real64),save::contact_rate=0,required_air=0,origin_clock=0,import_clock=0,import_origin=0,observed_clock=0,observed_dt=0
 real(real128),save::day_start_energy=0,day_start_exterior=0,day_start_water=0,day_elapsed=0
 integer(int64),allocatable,save::import_words(:)
 type(pure_water31_properties_t),save::phase_properties
 real(real64),save::initial_mass=0,initial_liquid=0,initial_phase_t=0,first_dt=0,saved_peva=0,saved_empreva=0,saved_epond=0
 real(real64),save::attempt_dt=0,attempt_liquid=0,attempt_vapor=0
 integer,save::phase_parent_serial=0,phase_soil_serial=0,phase_initial_serial=0,phase_trace=0
 logical,save::restored_bare_demands=.false.
contains
 subroutine configure51()
  character(2048)::path
  character(128)::header,owner,value
  real(real64)::donors(6),reservoirs(2)
  integer::u,ios,mode,j
  if(configured)return
  call get_environment_variable('SWAP5_ENERGY51_BINDING',binding,status=ios)
  if(ios/=0.or.len_trim(binding)/=64)error stop 'E51 actual source forcing binding required'
  do j=1,64
   if(index('0123456789abcdef',binding(j:j))==0)error stop 'E51 invalid binding'
  enddo
  call get_environment_variable('SWAP5_ENERGY51_CONFIG',path,status=ios)
  if(ios/=0.or.len_trim(path)==0)error stop 'E51 explicit atmosphere and donors required'
  open(newunit=u,file=trim(path),status='old',action='read',iostat=ios)
  if(ios/=0)error stop 'E51 forcing unavailable'
  read(u,'(a)',iostat=ios)header
  if(ios/=0.or.trim(header)/='ENERGY51_ACTUAL_WATER_PARTIAL_LIQUID_DRAIN_V1')error stop 'E51 wrong model'
  read(u,*,iostat=ios)mode
  if(ios/=0.or.mode/=0)error stop 'E51 explicit boundary mode0 required'
  read(u,*,iostat=ios)donors
  if(ios/=0.or.any(donors/=[0d0,15d0,15d0,15d0,15d0,15d0]))error stop 'E51 declared actual carrier donors'
  read(u,*,iostat=ios)reservoirs
  if(ios/=0.or.any(reservoirs/=15d0))error stop 'E51 inactive original boundary records'
  read(u,*,iostat=ios)forcing_days
  if(ios/=0.or.forcing_days<1.or.forcing_days>366)error stop 'E51 forcing calendar'
  read(u,*,iostat=ios)daily_atmosphere%shortwave_j_m2,daily_atmosphere%longwave_down_j_m2, &
   daily_atmosphere%albedo,daily_atmosphere%emissivity,daily_atmosphere%sigma_j_m2_s_K4, &
   daily_atmosphere%air_contact_j_m2_K,contact_rate,required_air
  if(ios/=0.or..not.ieee_is_finite(contact_rate).or.contact_rate<=0d0.or..not.ieee_is_finite(required_air))error stop 'E51 independent forcing values'
  read(u,'(a)',iostat=ios)owner
  if(ios/=0.or.len_trim(owner)==0)error stop 'E51 forcing provenance'
  daily_atmosphere%owner=owner;daily_atmosphere%forcing_available=.true.;daily_atmosphere%properties_available=.true.
  read(u,*,iostat=ios)initial_mass,initial_liquid,initial_phase_t,phase_properties%ice_cp,first_dt
  if(ios/=0.or.any(.not.ieee_is_finite([initial_mass,initial_liquid,initial_phase_t,phase_properties%ice_cp,first_dt])))error stop 'E51 explicit phase data'
  if(initial_mass/=2000d0.or.initial_liquid/=140d0.or.initial_phase_t/=0d0.or.phase_properties%ice_cp/=2100d0.or.first_dt/=.015625d0)error stop 'E51 prospective control only'
  phase_properties%available=.true.;phase_properties%owner=owner
  phase_properties%tmin=-50d0;phase_properties%tmax=50d0
  read(u,'(a)',iostat=ios)header
  if(.not.is_iostat_end(ios))error stop 'E51 trailing forcing'
  close(u);configured=.true.
  call get_environment_variable('SWAP5_ENERGY51_PROBE_STEP',value,status=ios)
  if(ios==0.and.len_trim(value)>0)then
   read(value,*,iostat=ios)probe_step
   if(ios/=0.or.probe_step<2)error stop 'E51 probe requires earlier accepted interval'
  endif
  call get_environment_variable('SWAP5_ENERGY51_PROBE_PENDING_DAY',value,status=ios)
  if(ios==0.and.len_trim(value)>0)then
   read(value,*,iostat=ios)probe_pending_day
   if(ios/=0.or.probe_pending_day<1.or.probe_pending_day>forcing_days)error stop 'E51 pending probe day'
  endif
 end subroutine
 subroutine context_request51(r)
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
   if(status/=LMSS_OK)error stop 'E51 original material context'
  enddo
 end subroutine
 subroutine seed51()
  use variables,only:t1900
  use mod_snow,only:ssnow,slw
  type(soil_energy08_request_t)::r
  type(partial51_state_t)::candidate
  type(open_water33_state_t)::phase
  integer::status
  call configure51();if(pending)error stop 'E51 seed during pending day'
  call context_request51(r);call create_partial51(r,phase_properties,binding,context,status)
  if(status/=O51_OK)error stop 'E51 original context unavailable'
  if(import_pending)then
   if(import_clock/=t1900)error stop 'E51 native original clock join'
   call decode_partial51(context,import_words,candidate,status)
   if(status/=C51_OK)error stop 'E51 native full physical state refused'
   if(candidate%clock/=t1900.or.any(candidate%water/=r%water0).or.any(candidate%temperature/=r%temperature0))error stop 'E51 native physical join'
   if(import_origin+import_days/=t1900)error stop 'E51 native calendar join'
   if(abs(10*real(ssnow,real128)-candidate%phase_mass)>1.e-12_real128.or. &
    abs(10*real(slw,real128)-real(candidate%liquid,real128))>1.e-12_real128)error stop 'E51 native actual phase join'
   accepted=candidate;origin_clock=import_origin;days=import_days;import_pending=.false.;deallocate(import_words)
  elseif(.not.accepted%ready)then
   if(abs(10d0*ssnow-initial_mass)>1d-12.or.slw/=0d0)error stop 'E51 declared original total phase input join'
   phase=open_water33_state_t(pure_water31_state_t(initial_liquid,initial_mass-initial_liquid,initial_phase_t),.true.)
   call seed_partial51(context,r,phase,t1900,accepted,status)
   if(status/=O51_OK)error stop 'E51 explicit manufactured partition unavailable'
   slw=initial_liquid/10d0;origin_clock=t1900;days=0
  else
   if(accepted%clock/=t1900.or.any(accepted%water/=r%water0).or.any(accepted%temperature/=r%temperature0))error stop 'E51 duplicate seed mismatch'
  endif
  working=accepted
 end subroutine
 subroutine snow51(tsoil1,tav,epond,peva,empreva)
  use mod_snow,only:ssnow,slw,gsnow,snrai,melt,subl
  use variables,only:t1900,pond,runon
  use mod_meteo,only:nraidt
  use mod_irrigation,only:nird
  real(real64),intent(in)::tsoil1,tav
  real(real64),intent(inout)::epond,peva,empreva
  call configure51()
  if(.not.accepted%ready.or.pending.or.import_pending.or.days>=forcing_days)error stop 'E51 unseeded or duplicate day'
  if(t1900/=accepted%clock.or.any([gsnow,snrai,nraidt,pond,runon,nird]/=0d0))error stop 'E51 declared dry receiver only'
  if(any(.not.ieee_is_finite([tsoil1,tav,epond,peva,empreva])).or.min(epond,peva,empreva)<0d0)error stop 'E51 original demand domain'
  if(tav/=required_air)error stop 'E51 raw calendar air association'
  working=accepted;pending=.true.;day_start_steps=working%steps;day_elapsed=0
  day_start_energy=partial51_energy(context,working);day_start_exterior=working%energy_exterior
  day_start_water=partial51_mass(context,working)
  saved_peva=peva;saved_epond=epond;saved_empreva=empreva
  restored_bare_demands=.false.;melt=0d0;subl=0d0
 end subroutine
 subroutine route51()
  use mod_snow,only:gsnow,snrai,swsublim
  use mod_meteo,only:nraidt,peva,empreva,epond
  use variables,only:dt
  if(.not.pending.or.working%phase_mass<=real(working%liquid,real128))error stop 'E51 persistent ice required'
  if(any([gsnow,snrai,nraidt]/=0d0).or.swsublim/=0)error stop 'E51 unsupported precipitation route'
  if(any(.not.ieee_is_finite([peva,empreva,epond])).or.min(peva,empreva,epond)<0d0)error stop 'E51 original demand domain'
  dt=min(dt,first_dt);peva=0d0;empreva=0d0;epond=0d0
 end subroutine
 subroutine attempt51()
  use variables,only:dt,pond,runon,t1900
  use mod_snow,only:melt,subl
  use mod_meteo,only:nraidt
  use mod_irrigation,only:nird
  type(partial_phase51_proposal_t)::proposal
  type(open_water33_forcing_t)::of,active
  type(open_water33_result_t)::phase
  type(open_water33_state_t)::caloric
  type(atmosphere39_forcing_t)::a
  real(real128)::contact,qa
  integer::status,calls
  if(.not.pending.or..not.ieee_is_finite(dt).or.dt<=0d0.or.dt>first_dt)error stop 'E51 actual hydraulic interval'
  if(any([pond,runon,nraidt,nird]/=0d0))error stop 'E51 unowned hydraulic route'
  attempt_dt=dt;attempt_vapor=10d0*saved_peva*dt
  if(.not.ieee_is_finite(attempt_vapor).or.attempt_vapor<0d0.or. &
   real(attempt_vapor,real128)>=working%phase_mass-real(working%liquid,real128))error stop 'E51 unavailable ice for actual sublimation'
  call forcing51(dt,of,a);observed_atmosphere=a;observed_clock=t1900;observed_dt=dt;stage=-1
  call preview_partial51(context,working,of,a,contact51(dt),proposal,status)
  call inspect_partial_phase51(proposal,status,phase,active,contact,qa,calls)
  caloric=open_water33_state_t(pure_water31_state_t(working%liquid,real(working%phase_mass-real(working%liquid,real128),real64),0d0),.true.)
  call observe_phase51(phase_properties,caloric,active,phase,calls)
  if(status/=PS51_OK)error stop 'E51 actual attempted phase delivery unavailable'
  attempt_liquid=phase%liquid_export
  melt=attempt_liquid/(10d0*dt);subl=attempt_vapor/(10d0*dt)
 end subroutine
 subroutine forcing51(dt,of,a)
  use atmosphere_interface,only:tav
  real(real64),intent(in)::dt
  type(open_water33_forcing_t),intent(out)::of
  type(atmosphere39_forcing_t),intent(out)::a
  a=daily_atmosphere;a%shortwave_j_m2=a%shortwave_j_m2*dt;a%longwave_down_j_m2=a%longwave_down_j_m2*dt
  a%duration_seconds=86400d0*dt;a%air_contact_j_m2_K=a%air_contact_j_m2_K*dt;a%air_temperature_c=tav
  of=open_water33_forcing_t(0d0,0d0,0d0,15d0,0d0,attempt_vapor,7d0/93d0,.true.,.true.,.true.,'ACTUAL_ORIGINAL_PEVA_AND_DT51')
 end subroutine
 real(real64) function contact51(dt)result(g)
  real(real64),intent(in)::dt
  if(.not.pending.or..not.ieee_is_finite(dt).or.dt<=0d0)error stop 'E51 contact outside valid interval'
  g=contact_rate*dt
 end function
 real(real64) function top_donor51()result(t)
  if(.not.pending)error stop 'E51 top donor outside actual bare day'
  t=0d0 ! Actual positive-liquid/ice coexistence donor, owned by E51.
 end function
 real(real64) function skin51()result(t)
  if(.not.pending.or.working%steps<=day_start_steps)error stop 'E51 no accepted interval'
  t=0d0 ! Explicit positive-liquid/ice coexistence domain, not an unknown donor.
 end function
 subroutine solve51(r,result,dt)
  use variables,only:t1900,reva,runots,qtop,pond,runon
  use atmosphere_interface,only:tav
  type(soil_energy08_request_t),intent(inout)::r
  type(soil_energy08_result_t),intent(out)::result
  real(real64),intent(in)::dt
  type(open_water33_forcing_t)::of
  type(atmosphere39_forcing_t)::a,bad_atmos
  type(partial51_trial_t)::direct,bad
  integer(int64),allocatable::direct_words(:),retry_words(:),discard(:)
  integer::status,u
  result=soil_energy08_result_t();result%status=O51_PREFIX;prospective=partial51_trial_t()
  if(.not.pending.or..not.working%ready)return
  if(any(.not.ieee_is_finite([t1900,dt,reva,runots,qtop,tav])).or.dt<=0d0.or.dt/=attempt_dt)return
  if(tav/=required_air.or.any([reva,runots,pond,runon]/=0d0).or.qtop>=0d0)return
  if(r%heat_into(1)/=0d0.or.r%gas_face(1)/=0d0)return
  r%water_face(1)=-qtop*dt;r%contact(1)=0d0;r%contact_t(1)=0d0;r%water_boundary_t(1)=0d0
  r%contact_available(1)=.false.;r%water_boundary_available(1)=.false.
  call forcing51(dt,of,a);observed_atmosphere=a;observed_clock=t1900;observed_dt=dt;stage=0
  if(working%steps+1==probe_step)then
   if(working%steps<=day_start_steps)error stop 'E51 probe requires earlier acceptance'
   stage=1
   call trial_partial51(context,working,r,of,a,contact51(dt),t1900,dt,direct,observe_soil51,observe_phase51)
   if(.not.direct%produced)error stop 'E51 direct valid phase probe unavailable'
   call snapshot51('energy51-probe-before.bin')
   bad_atmos=a;bad_atmos%shortwave_j_m2=2000000000d0;observed_atmosphere=bad_atmos;stage=2
   call trial_partial51(context,working,r,of,bad_atmos,contact51(dt),t1900,dt,bad,observe_soil51,observe_phase51)
   if(bad%produced.or.bad%status/=O51_PARENT.or.bad%parent_status/=PS51_PHASE.or.bad%phase_status/=OW33_THERMAL.or.bad%phase_calls/=1) &
    error stop 'E51 genuine excessive-enthalpy refusal required'
   call encode_partial51(context,bad%candidate,discard,status)
   if(status==C51_OK.or.size(discard)/=0)error stop 'E51 refused probe partial candidate'
   call snapshot51('energy51-probe-after.bin')
   if(file_bytes51('energy51-probe-before.bin')/=file_bytes51('energy51-probe-after.bin'))error stop 'E51 accepted or pending bytes mutated'
   stage=3;observed_atmosphere=a
  endif
  call trial_partial51(context,working,r,of,a,contact51(dt),t1900,dt,prospective,observe_soil51,observe_phase51)
  if(working%steps+1==probe_step.and.prospective%produced)then
   call encode_partial51(context,direct%candidate,direct_words,status)
   if(status/=C51_OK)error stop 'E51 direct encoding'
   call encode_partial51(context,prospective%candidate,retry_words,status)
   if(status/=C51_OK.or.size(direct_words)/=size(retry_words))error stop 'E51 retry shape'
   if(any(direct_words/=retry_words))error stop 'E51 direct retry differs without restore'
   open(newunit=u,file='energy51-probe-result.txt',status='new',action='write')
   write(u,'(a,4(1x,i0))')'REAL_REFUSAL_AND_NO_RESTORE_RETRY_EXACT',working%steps+1,bad%status,bad%parent_status,bad%phase_status;close(u)
  endif
  if(.not.prospective%produced)then
   write(*,'(a,4(1x,i0),2(1x,es26.17e3))')'E51_ACTUAL_INTERVAL_REFUSAL',prospective%status,prospective%parent_status,prospective%phase_status,prospective%phase_calls,t1900,dt
   result%status=prospective%status;return
  endif
  result=prospective%physical%soil;r=prospective%physical%request
 end subroutine
 subroutine step51(r,result,clock,dt,status)
  use mod_snow,only:ssnow,slw,melt,subl
  use mod_meteo,only:peva,empreva,epond
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(in)::result
  real(real64),intent(in)::clock,dt
  integer,intent(out)::status
  integer(int64),allocatable::words(:)
  integer::u
  character(100)::path
  status=O51_PREFIX
  if(.not.pending.or..not.prospective%produced.or..not.result%produced)return
  if(clock/=working%clock.or.prospective%candidate%clock/=clock+dt)return
  if(any(r%water0/=working%water).or.any(r%temperature0/=working%temperature))return
  if(any(r%water1/=prospective%candidate%water).or.any(result%temperature/=prospective%candidate%temperature))return
  if(r%contact(1)/=0d0.or.r%water_boundary_t(1)/=0d0.or..not.r%water_boundary_available(1))return
  if(r%heat_into(1)/=real(-prospective%physical%contact/10000,real64))return
  if(trace==0)open(newunit=trace,file='energy51-steps.txt',status='new',action='write')
  write(trace,'(a,4(1x,i0),2(1x,es26.17e3))')'STEP51',working%steps+1,1,prospective%phase_calls,days+1,clock,dt
  write(trace,'(a,8(1x,es26.17e3))')'ATMOS51',observed_atmosphere%shortwave_j_m2,observed_atmosphere%longwave_down_j_m2,observed_atmosphere%duration_seconds, &
   observed_atmosphere%albedo,observed_atmosphere%emissivity,observed_atmosphere%sigma_j_m2_s_K4,observed_atmosphere%air_contact_j_m2_K,observed_atmosphere%air_temperature_c
  write(trace,'(a,8(1x,es26.17e3))')'PORTS51',melt,subl,saved_peva,0d0,0d0,0d0,attempt_liquid,attempt_vapor
  write(trace,'(a,9(1x,es46.35e4))')'ORIGIN51',partial51_energy(context,working),partial51_energy(context,prospective%candidate), &
   prospective%exterior_energy,prospective%interval_energy,prospective%candidate%energy_origin,prospective%candidate%energy_exterior, &
   prospective%origin_energy,prospective%origin_mass,prospective%exterior_mass
  write(trace,'(a,4(1x,es46.35e4))')'PRIMARY51',working%phase_mass,prospective%candidate%phase_mass, &
   real(working%liquid,real128),real(prospective%candidate%liquid,real128)
  call write_energy08_request(trace,r);call write_energy08_result(trace,result);flush(trace)
  call encode_partial51(context,prospective%candidate,words,u)
  if(u/=C51_OK)error stop 'E51 accepted interval physical state refused'
  write(path,'(a,i0,a)')'energy51-step-',working%steps+1,'.bin'
  open(newunit=u,file=path,status='new',access='stream',form='unformatted');write(u)words;close(u)
  if(abs(prospective%physical%phase%liquid_export-attempt_liquid)>1d-12.or. &
   abs(prospective%physical%phase%vapor_export-attempt_vapor)>1d-12)error stop 'E51 actual hydraulic caloric transfer join'
  day_elapsed=day_elapsed+real(dt,real128);working=prospective%candidate
  ssnow=real(working%phase_mass/10,real64);slw=working%liquid/10d0
  if(working%phase_mass<=real(working%liquid,real128))error stop 'E51 persistent ice lost'
  peva=0d0;empreva=0d0;epond=0d0;restored_bare_demands=.false.;status=O51_OK
 end subroutine
 subroutine finish51(clock)
  use variables,only:theta
  use mod_soiltemperature,only:tsoil
  use mod_grid,only:numnod
  use mod_snow,only:ssnow,slw
  real(real64),intent(in)::clock
  integer(int64),allocatable::words(:)
  integer::status,u
  real(real128)::stock,day_residual,day_water_residual
  type(partial51_state_t)::closed
  if(.not.pending.or.origin_clock+days+1/=clock)error stop 'E51 daily clock join'
  if(abs(day_elapsed-1)>128*epsilon(1d0))error stop 'E51 actual closed-day duration'
  if(abs(working%clock-clock)>real(working%steps-day_start_steps+1,real64)*spacing(clock))error stop 'E51 accumulated clock bound'
  if(any(working%water/=theta(1:numnod)).or.any(working%temperature/=tsoil(1:numnod)))error stop 'E51 actual daily physical join'
  if(abs(10*real(ssnow,real128)-working%phase_mass)>1.e-12_real128.or. &
   abs(10*real(slw,real128)-real(working%liquid,real128))>1.e-12_real128)error stop 'E51 original primary phase day join'
  stock=partial51_energy(context,working)
  day_residual=stock-day_start_energy-(working%energy_exterior-day_start_exterior)
  if(abs(day_residual)>1.e-9_real128)error stop 'E51 fresh daily exterior budget'
  day_water_residual=partial51_mass(context,working)-day_start_water-(working%mass_exterior-accepted%mass_exterior)
  if(abs(day_water_residual)>1.e-12_real128)error stop 'E51 fresh daily mass budget'
  closed=working;closed%clock=clock
  call encode_partial51(context,closed,words,status)
  if(status/=C51_OK)error stop 'E51 full daily origin or cache budget'
  open(newunit=u,file=day_path51(days+1),status='new',action='write')
  write(u,'(a,2(1x,i0),1x,es26.17e3,5(1x,es46.35e4))')'DAY51',days+1,working%steps-day_start_steps,clock, &
   stock,working%energy_origin,working%energy_exterior,day_residual,day_water_residual;close(u)
  accepted=closed;working=closed;days=days+1;pending=.false.
 end subroutine
 function day_path51(day)result(path)
  integer,intent(in)::day
  character(64)::path
  write(path,'(a,i0,a)')'energy51-day-',day,'.txt'
 end function
 subroutine precheck_native51(clock)
  use variables,only:theta
  use mod_snow,only:ssnow,slw
  use mod_soiltemperature,only:tsoil
  use mod_grid,only:numnod
  real(real64),intent(in)::clock
  integer(int64),allocatable::words(:)
  integer::status
  call configure51()
  if(pending.or.import_pending.or..not.accepted%ready)error stop 'E51 native requires closed accepted day before opening writer'
  if(accepted%clock/=clock.or.origin_clock+days/=clock)error stop 'E51 native closed clock'
  if(any(accepted%water/=theta(1:numnod)).or.any(accepted%temperature/=tsoil(1:numnod)))error stop 'E51 native actual physical join'
  if(abs(10*real(ssnow,real128)-accepted%phase_mass)>1.e-12_real128.or. &
   abs(10*real(slw,real128)-real(accepted%liquid,real128))>1.e-12_real128)error stop 'E51 native primary stock join'
  call encode_partial51(context,accepted,words,status)
  if(status/=C51_OK)error stop 'E51 native full origin and cache unavailable'
 end subroutine
 subroutine native51(unit,restoring,clock)
  integer,intent(in)::unit
  logical,intent(in)::restoring
  real(real64),intent(in)::clock
  integer(int64),allocatable::words(:)
  integer::status,count,ios,stored_days
  real(real64)::stored_origin
  call configure51()
  if(restoring)then
   if(pending.or.import_pending)error stop 'E51 duplicate or pending native import'
   stored_days=0;stored_origin=0;count=0
   read(unit,iostat=ios)stored_days,stored_origin,count
   if(ios/=0.or.stored_days<0.or.stored_days>forcing_days.or.count<1.or.count>100000)error stop 'E51 native owner header'
   allocate(words(count));read(unit,iostat=ios)words
   if(ios/=0)error stop 'E51 incomplete native words'
   if(.not.ieee_is_finite(stored_origin).or.stored_origin+stored_days/=clock)error stop 'E51 native outer calendar join'
   import_days=stored_days;import_origin=stored_origin;import_words=words;import_clock=clock;import_pending=.true.
  else
   call precheck_native51(clock);call encode_partial51(context,accepted,words,status)
   if(status/=C51_OK)error stop 'E51 native encoding failed'
   write(unit)days,origin_clock,size(words),words
  endif
 end subroutine
 logical function pending_native_probe51()result(selected)
  selected=pending.and.probe_pending_day==days+1
 end function
 subroutine snapshot51(path)
  use mod_soiltemperature,only:tsoil,heacon,heacap,tetop,tebot,ipos_qtop,ipos_tetop,ipos_tebot
  use mod_snow,only:ssnow,slw,melt,subl
  use mod_meteo,only:peva,empreva,epond
  character(*),intent(in)::path
  integer(int64),allocatable::a(:),w(:)
  integer::u,status
  call encode_partial51(context,accepted,a,status);if(status/=C51_OK)error stop 'E51 snapshot accepted'
  call encode_partial51(context,working,w,status);if(status/=C51_OK)error stop 'E51 snapshot pending'
  open(newunit=u,file=path,status='new',access='stream',form='unformatted')
  write(u)binding,days,origin_clock,pending,import_pending,day_start_steps,day_start_energy,day_start_exterior,day_start_water,day_elapsed
  write(u)saved_peva,saved_empreva,saved_epond,restored_bare_demands,attempt_dt,attempt_liquid,attempt_vapor,ssnow,slw,melt,subl,peva,empreva,epond
  write(u)size(a),a,size(w),w,allocated(import_words)
  if(allocated(import_words))write(u)size(import_words),import_words
  write(u)tsoil,heacon,heacap,tetop,tebot,ipos_qtop,ipos_tetop,ipos_tebot;close(u)
 end subroutine
 function file_bytes51(path)result(body)
  character(*),intent(in)::path
  character(:),allocatable::body
  integer::u,bytes
  inquire(file=path,size=bytes);allocate(character(bytes)::body)
  open(newunit=u,file=path,status='old',access='stream',form='unformatted');read(u)body;close(u)
 end function

 subroutine observe_phase51(p,prior,f,phase,calls)
  type(pure_water31_properties_t),intent(in)::p
  type(open_water33_state_t),intent(in)::prior
  type(open_water33_forcing_t),intent(in)::f
  type(open_water33_result_t),intent(in)::phase
  integer,intent(in)::calls
  character(100)::path
  if(phase_trace==0)open(newunit=phase_trace,file='energy51-phase-parents.txt',status='new',action='write')
  phase_parent_serial=phase_parent_serial+1
  write(phase_trace,'(a,5(1x,i0))')'PHASE_PARENT51',phase_parent_serial,working%steps+1,stage,calls,phase%status
  write(phase_trace,'(a,11(1x,es26.17e3))')'PHASE_CONTEXT51',observed_clock,observed_dt,contact51(observed_dt), &
   observed_atmosphere%shortwave_j_m2,observed_atmosphere%longwave_down_j_m2,observed_atmosphere%duration_seconds, &
   observed_atmosphere%albedo,observed_atmosphere%emissivity,observed_atmosphere%sigma_j_m2_s_K4, &
   observed_atmosphere%air_contact_j_m2_K,observed_atmosphere%air_temperature_c
  write(phase_trace,'(a,13(1x,es26.17e3))')'PHASE_FORCING51',p%ice_cp,p%tmin,p%tmax,prior%water%liquid,prior%water%ice,prior%water%temperature, &
   f%snow,f%rain,f%snow_t,f%rain_t,f%heat,f%sublimation,f%retention
  write(phase_trace,'(5(l1,1x))')p%available,prior%temperature_available,f%available,f%snow_t_known,f%rain_t_known
  write(path,'(a,i0,a)')'energy51-phase-parent-',phase_parent_serial,'.bin';call save_phase51(path,phase);flush(phase_trace)
 end subroutine
 subroutine observe_soil51(r,soil)
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(in)::soil
  if(parent_unit==0)open(newunit=parent_unit,file='energy51-soil-parents.txt',status='new',action='write')
  parent_serial=parent_serial+1
  write(parent_unit,'(a,4(1x,i0))')'SOIL_PARENT51',parent_serial,working%steps+1,stage,soil%status
  call write_energy08_request(parent_unit,r);call write_energy08_result(parent_unit,soil);flush(parent_unit)
 end subroutine
end module
