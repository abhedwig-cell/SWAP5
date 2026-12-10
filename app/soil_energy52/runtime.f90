! Explicit persistent positive-ice application adapter; original B1/default literal.
! Calendar/files stay here; the thermal owner/physical components have no I/O.
module mod_transition_energy52
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_linear_mixture_sensible_storage,only:initialize_linear_mixture_sensible_storage_parameters,LMSS_OK
 use mod_soil_energy08
 use mod_soil_energy08_packet
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_transition52_owner
 use mod_transition52_codec
 use mod_partial_phase_soil51
 use mod_terminal_explicit_soil52
 use mod_bare_surface_energy15
 use mod_bare_atmosphere_soil45
 use mod_actual_water_thermal47,only:thermal47_exterior
 use mod_open_water_phase33
 use mod_pure_water_phase31
 use mod_open_phase43_observer,only:save_phase52=>save
 implicit none
 private
 public::attempt52,seed52,snow52,route52,finish52,native52,precheck_native52,pending_native_probe52,step52,contact52,top_donor52,solve52,skin52
 type(transition52_context_t),save::context
 type(transition52_state_t),save::accepted,working
 type(transition52_trial_t),save::prospective ! Per-worker prospective scratch, never published on refusal.
 type(atmosphere39_forcing_t),save::daily_atmosphere,observed_atmosphere
 type(bare_surface15_forcing_t),save::current_water
 type(bare_atmosphere45_result_t),save::bare_prediction
 integer,save::attempt_kind=0,bare_trace=0,bare_serial=0
 real(real64),save::attempt_export_t=0
 real(real128),save::accepted_full_energy=0,accepted_full_mass=0,working_full_energy=0,working_full_mass=0
 real(real128),save::pending_full_energy=0,pending_full_mass=0,import_full_energy=0,import_full_mass=0
 real(real128),save::pending_qe=0,pending_qm=0,pending_interval=0,pending_origin=0,pending_mass=0
 logical,save::full_ready=.false.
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
 subroutine configure52()
  character(2048)::path
  character(128)::header,owner,value
  real(real64)::donors(6),reservoirs(2)
  integer::u,ios,mode,j
  if(configured)return
  call get_environment_variable('SWAP5_ENERGY52_BINDING',binding,status=ios)
  if(ios/=0.or.len_trim(binding)/=64)error stop 'E52 actual source forcing binding required'
  do j=1,64
   if(index('0123456789abcdef',binding(j:j))==0)error stop 'E52 invalid binding'
  enddo
  call get_environment_variable('SWAP5_ENERGY52_CONFIG',path,status=ios)
  if(ios/=0.or.len_trim(path)==0)error stop 'E52 explicit atmosphere and donors required'
  open(newunit=u,file=trim(path),status='old',action='read',iostat=ios)
  if(ios/=0)error stop 'E52 forcing unavailable'
  read(u,'(a)',iostat=ios)header
  if(ios/=0.or.trim(header)/='ENERGY52_ACTUAL_WATER_PARTIAL_TERMINAL_BARE_V1')error stop 'E52 wrong model'
  read(u,*,iostat=ios)mode
  if(ios/=0.or.mode/=0)error stop 'E52 explicit boundary mode0 required'
  read(u,*,iostat=ios)donors
  if(ios/=0.or.any(donors/=[0d0,15d0,15d0,15d0,15d0,15d0]))error stop 'E52 declared actual carrier donors'
  read(u,*,iostat=ios)reservoirs
  if(ios/=0.or.any(reservoirs/=15d0))error stop 'E52 inactive original boundary records'
  read(u,*,iostat=ios)forcing_days
  if(ios/=0.or.forcing_days<1.or.forcing_days>366)error stop 'E52 forcing calendar'
  read(u,*,iostat=ios)daily_atmosphere%shortwave_j_m2,daily_atmosphere%longwave_down_j_m2, &
   daily_atmosphere%albedo,daily_atmosphere%emissivity,daily_atmosphere%sigma_j_m2_s_K4, &
   daily_atmosphere%air_contact_j_m2_K,contact_rate,required_air
  if(ios/=0.or..not.ieee_is_finite(contact_rate).or.contact_rate<=0d0.or..not.ieee_is_finite(required_air))error stop 'E52 independent forcing values'
  read(u,'(a)',iostat=ios)owner
  if(ios/=0.or.len_trim(owner)==0)error stop 'E52 forcing provenance'
  daily_atmosphere%owner=owner;daily_atmosphere%forcing_available=.true.;daily_atmosphere%properties_available=.true.
  read(u,*,iostat=ios)initial_mass,initial_liquid,initial_phase_t,phase_properties%ice_cp,first_dt
  if(ios/=0.or.any(.not.ieee_is_finite([initial_mass,initial_liquid,initial_phase_t,phase_properties%ice_cp,first_dt])))error stop 'E52 explicit phase data'
  if(initial_mass/=2d0.or.initial_liquid/=1d0.or.initial_phase_t/=0d0.or.phase_properties%ice_cp/=2100d0.or.first_dt/=.015625d0)error stop 'E52 prospective control only'
  phase_properties%available=.true.;phase_properties%owner=owner
  phase_properties%tmin=-50d0;phase_properties%tmax=50d0
  read(u,'(a)',iostat=ios)header
  if(.not.is_iostat_end(ios))error stop 'E52 trailing forcing'
  close(u);configured=.true.
  call get_environment_variable('SWAP5_ENERGY52_PROBE_STEP',value,status=ios)
  if(ios==0.and.len_trim(value)>0)then
   read(value,*,iostat=ios)probe_step
   if(ios/=0.or.probe_step<2)error stop 'E52 probe requires earlier accepted interval'
  endif
  call get_environment_variable('SWAP5_ENERGY52_PROBE_PENDING_DAY',value,status=ios)
  if(ios==0.and.len_trim(value)>0)then
   read(value,*,iostat=ios)probe_pending_day
   if(ios/=0.or.probe_pending_day<1.or.probe_pending_day>forcing_days)error stop 'E52 pending probe day'
  endif
 end subroutine
 subroutine context_request52(r)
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
   if(status/=LMSS_OK)error stop 'E52 original material context'
  enddo
 end subroutine
 subroutine seed52()
  use variables,only:t1900
  use mod_snow,only:ssnow,slw
  type(soil_energy08_request_t)::r
  type(transition52_state_t)::candidate
  type(open_water33_state_t)::phase
  integer::status
  call configure52();if(pending)error stop 'E52 seed during pending day'
  call context_request52(r);call create_transition52(r,phase_properties,binding,context,status)
  if(status/=T52_OK)error stop 'E52 original context unavailable'
  if(import_pending)then
   if(import_clock/=t1900)error stop 'E52 native original clock join'
   call decode_transition52(context,import_words,candidate,status)
   if(status/=C52_OK)error stop 'E52 native full physical state refused'
   if(candidate%clock/=t1900.or.any(candidate%water/=r%water0).or.any(candidate%temperature/=r%temperature0))error stop 'E52 native physical join'
   if(import_origin+import_days/=t1900)error stop 'E52 native calendar join'
   if(abs(10*real(ssnow,real128)-physical_mass52(candidate))>1.e-12_real128.or. &
    abs(10*real(slw,real128)-real(candidate%liquid,real128))>1.e-12_real128)error stop 'E52 native actual phase join'
   if(abs(transition52_energy(context,candidate)-candidate%energy_origin-import_full_energy)>1.e-9_real128.or. &
    abs(transition52_mass(context,candidate)-candidate%mass_origin-import_full_mass)>1.e-12_real128)error stop 'E52 native full exterior origin'
   accepted_full_energy=import_full_energy;accepted_full_mass=import_full_mass
   accepted=candidate;origin_clock=import_origin;days=import_days;import_pending=.false.;deallocate(import_words)
  elseif(.not.accepted%ready)then
   if(abs(10d0*ssnow-initial_mass)>1d-12.or.slw/=0d0)error stop 'E52 declared original total phase input join'
   phase=open_water33_state_t(pure_water31_state_t(initial_liquid,initial_mass-initial_liquid,initial_phase_t),.true.)
   call seed_transition52(context,r,phase,t1900,accepted,status)
   if(status/=T52_OK)error stop 'E52 explicit manufactured partition unavailable'
   slw=initial_liquid/10d0;origin_clock=t1900;days=0;accepted_full_energy=0;accepted_full_mass=0
  else
   if(accepted%clock/=t1900.or.any(accepted%water/=r%water0).or.any(accepted%temperature/=r%temperature0))error stop 'E52 duplicate seed mismatch'
  endif
  working=accepted;working_full_energy=accepted_full_energy;working_full_mass=accepted_full_mass;full_ready=.false.
 end subroutine
 subroutine snow52(tsoil1,tav,epond,peva,empreva)
  use mod_snow,only:ssnow,slw,gsnow,snrai,melt,subl
  use variables,only:t1900,pond,runon
  use mod_meteo,only:nraidt
  use mod_irrigation,only:nird
  real(real64),intent(in)::tsoil1,tav
  real(real64),intent(inout)::epond,peva,empreva
  call configure52()
  if(.not.accepted%ready.or.pending.or.import_pending.or.days>=forcing_days)error stop 'E52 unseeded or duplicate day'
  if(t1900/=accepted%clock.or.any([gsnow,snrai,nraidt,pond,runon,nird]/=0d0))error stop 'E52 declared dry receiver only'
  if(any(.not.ieee_is_finite([tsoil1,tav,epond,peva,empreva])).or.min(epond,peva,empreva)<0d0)error stop 'E52 original demand domain'
  if(tav/=required_air)error stop 'E52 raw calendar air association'
  working=accepted;working_full_energy=accepted_full_energy;working_full_mass=accepted_full_mass;full_ready=.false.;pending=.true.;day_start_steps=working%steps;day_elapsed=0
  day_start_energy=transition52_energy(context,working);day_start_exterior=working_full_energy
  day_start_water=transition52_mass(context,working)
  saved_peva=peva;saved_epond=epond;saved_empreva=empreva
  restored_bare_demands=working%phase_empty;melt=0d0;subl=0d0
 end subroutine
 subroutine route52()
  use mod_snow,only:gsnow,snrai,swsublim,ssnow,slw
  use mod_meteo,only:nraidt,peva,empreva,epond
  use variables,only:dt
  if(.not.pending)error stop 'E52 no pending route'
  if(any([gsnow,snrai,nraidt]/=0d0).or.swsublim/=0)error stop 'E52 unsupported precipitation route'
  if(any(.not.ieee_is_finite([peva,empreva,epond])).or.min(peva,empreva,epond)<0d0)error stop 'E52 original demand domain'
  dt=min(dt,first_dt)
  if(.not.working%phase_empty)then
   peva=0d0;empreva=0d0;epond=0d0
  elseif(any([ssnow,slw]/=0d0))then
   error stop 'E52 empty original phase join'
  endif
 end subroutine
 subroutine attempt52()
  use variables,only:dt,pond,runon,t1900
  use mod_snow,only:melt,subl
  use mod_meteo,only:nraidt
  use mod_irrigation,only:nird
  type(open_water33_forcing_t)::of,active
  type(open_water33_result_t)::phase
  type(open_water33_state_t)::caloric
  type(atmosphere39_forcing_t)::a
  real(real128)::contact,qa
  integer::status,attempt
  if(.not.pending.or..not.ieee_is_finite(dt).or.dt<=0d0.or.dt>first_dt)error stop 'E52 actual hydraulic interval'
  if(any([pond,runon,nraidt,nird]/=0d0))error stop 'E52 unowned hydraulic route'
  full_ready=.false.;attempt_export_t=0d0
  if(working%phase_empty)then
   attempt_kind=T52_BARE;attempt_dt=dt;attempt_vapor=0d0;attempt_liquid=0d0;melt=0d0;subl=0d0;return
  endif
  do attempt=0,64
   if(dt<=0d0.or.t1900+dt<=t1900)error stop 'E52 unavailable positive attempted interval'
   attempt_dt=dt;attempt_vapor=10d0*saved_peva*dt
   if(.not.ieee_is_finite(attempt_vapor).or.attempt_vapor<0d0)error stop 'E52 sublimation domain'
   call forcing52(dt,of,a);observed_atmosphere=a;observed_clock=t1900;observed_dt=dt;stage=-1
   call preview_transition52(context,working,of,a,contact52(dt),T52_PARTIAL,phase,active,contact,qa,status)
   caloric=open_water33_state_t(pure_water31_state_t(working%liquid,real(working%phase_mass_balance-real(working%liquid,real128),real64),0d0),.true.)
   call observe_phase52(phase_properties,caloric,active,phase,1)
   attempt_kind=T52_PARTIAL
   if(status==PS51_OK)exit
   if(phase%candidate_available.and.phase%candidate%water%liquid==0d0.and.phase%candidate%water%ice==0d0.and.phase%liquid_export>0d0)then
    call preview_transition52(context,working,of,a,contact52(dt),T52_TERMINAL,phase,active,contact,qa,status)
    stage=-2;call observe_phase52(phase_properties,caloric,active,phase,1)
    if(status==TE52_OK)then
     attempt_kind=T52_TERMINAL;exit
    endif
   endif
   if(attempt==64)error stop 'E52 phase preview retry bound'
   dt=dt/2d0
  enddo
  attempt_liquid=phase%liquid_export;attempt_export_t=phase%liquid_export_t
  melt=attempt_liquid/(10d0*dt);subl=attempt_vapor/(10d0*dt)
 end subroutine
 subroutine forcing52(dt,of,a)
  use atmosphere_interface,only:tav
  real(real64),intent(in)::dt
  type(open_water33_forcing_t),intent(out)::of
  type(atmosphere39_forcing_t),intent(out)::a
  a=daily_atmosphere;a%shortwave_j_m2=a%shortwave_j_m2*dt;a%longwave_down_j_m2=a%longwave_down_j_m2*dt
  a%duration_seconds=86400d0*dt;a%air_contact_j_m2_K=a%air_contact_j_m2_K*dt;a%air_temperature_c=tav
  of=open_water33_forcing_t(0d0,0d0,0d0,15d0,0d0,attempt_vapor,1d0,.true.,.true.,.true.,'ACTUAL_ORIGINAL_PEVA_AND_DT52')
 end subroutine
 real(real64) function contact52(dt)result(g)
  real(real64),intent(in)::dt
  if(.not.pending.or..not.ieee_is_finite(dt).or.dt<=0d0)error stop 'E52 contact outside valid interval'
  g=contact_rate*dt
 end function
 real(real64) function top_donor52()result(t)
  if(.not.pending)error stop 'E52 top donor outside actual bare day'
  t=0d0 ! Actual positive-liquid/ice coexistence donor, owned by E51.
 end function
 real(real64) function skin52()result(t)
  if(.not.pending.or.working%steps<=day_start_steps)error stop 'E52 no accepted interval'
  t=0d0 ! Applied initial coexistence contact reference, not empty phase temperature.
  if(attempt_kind==T52_BARE)then
   if(.not.prospective%produced.or.prospective%candidate%clock/=working%clock)error stop 'E52 bare diagnostic not current'
   t=bare_prediction%bare%surface_temperature
  endif
 end function
 subroutine solve52(r,result,dt)
  use variables,only:t1900,reva,runots,qtop,pond,runon
  use atmosphere_interface,only:tav
  type(soil_energy08_request_t),intent(inout)::r
  type(soil_energy08_result_t),intent(out)::result
  real(real64),intent(in)::dt
  type(open_water33_forcing_t)::of
  type(atmosphere39_forcing_t)::a,bad_atmos
  type(transition52_trial_t)::direct,bad
  integer(int64),allocatable::direct_words(:),retry_words(:),discard(:)
  integer::status,u
  real(real128)::direct_e,direct_m
  result=soil_energy08_result_t();result%status=T52_PREFIX;prospective=transition52_trial_t();full_ready=.false.
  if(.not.pending.or..not.working%ready)return
  if(any(.not.ieee_is_finite([t1900,dt,reva,runots,qtop,tav])).or.dt<=0d0.or.dt/=attempt_dt)return
  if(tav/=required_air.or.any([pond,runon]/=0d0).or.min(reva,runots)<0d0)return
  if(attempt_kind/=T52_BARE)then
   if(any([reva,runots]/=0d0).or.qtop>=0d0)return
  endif
  if(r%heat_into(1)/=0d0.or.r%gas_face(1)/=0d0)return
  r%water_face(1)=-qtop*dt;r%contact(1)=0d0;r%contact_t(1)=0d0;r%water_boundary_t(1)=0d0
  r%contact_available(1)=.false.;r%water_boundary_available(1)=.false.
  call forcing52(dt,of,a);observed_atmosphere=a;observed_clock=t1900;observed_dt=dt;stage=0
  if(attempt_kind==T52_BARE)then
   current_water=bare_surface15_forcing_t()
   current_water%rain_temperature=15d0;current_water%evaporation=reva*dt;current_water%runoff=runots;current_water%soil_contact=contact52(dt)
   current_water%forcing_available=.true.;current_water%rain_temperature_available=.true.
   current_water%actual_water_fluxes=.true.;current_water%bare_massless_domain_declared=.true.
   call trial_bare_atmosphere45(r,current_water,a,bare_prediction,observe_bare52,optical_target_j_m2=1.e-10_real128)
   if(.not.bare_prediction%produced)then
    result%status=bare_prediction%status;return
   endif
   r%contact(1)=contact52(dt);r%contact_t(1)=bare_prediction%bare%surface_temperature
   r%contact_available(1)=.true.;r%water_boundary_t(1)=r%contact_t(1);r%water_boundary_available(1)=.true.
   of=open_water33_forcing_t();bad_atmos=atmosphere39_forcing_t()
   call trial_transition52(context,working,r,of,bad_atmos,0d0,t1900,dt,T52_BARE,prospective,observe_soil52)
   if(.not.prospective%produced)return
   if(maxval(abs(prospective%bare%temperature-bare_prediction%bare%soil%temperature))>1.e-10_real64)return
   result=prospective%bare
   call full_budget52(r,a,prospective,pending_qe,pending_qm,pending_full_energy,pending_full_mass,full_ready)
   if(.not.full_ready)result%produced=.false.
   return
  endif
  if(working%steps+1==probe_step)then
   if(working%steps<=day_start_steps)error stop 'E52 probe requires earlier acceptance'
   stage=1
   call trial_transition52(context,working,r,of,a,contact52(dt),t1900,dt,attempt_kind,direct,observe_soil52,observe_phase52)
   if(.not.direct%produced)error stop 'E52 direct valid phase probe unavailable'
   call full_budget52(r,a,direct,pending_qe,pending_qm,direct_e,direct_m,full_ready)
   if(.not.full_ready)error stop 'E52 direct full energy unavailable'
   full_ready=.false.
   call snapshot52('energy52-probe-before.bin')
   bad_atmos=a;bad_atmos%shortwave_j_m2=2000000000d0;observed_atmosphere=bad_atmos;stage=2
   call trial_transition52(context,working,r,of,bad_atmos,contact52(dt),t1900,dt,attempt_kind,bad,observe_soil52,observe_phase52)
   if(bad%produced.or.bad%status/=T52_PARENT.or.bad%parent_status/=PS51_PHASE.or.bad%phase_status/=OW33_THERMAL.or.bad%phase_calls/=1) &
    error stop 'E52 genuine excessive-enthalpy refusal required'
   call encode_transition52(context,bad%candidate,discard,status)
   if(status==C52_OK.or.size(discard)/=0)error stop 'E52 refused probe partial candidate'
   call snapshot52('energy52-probe-after.bin')
   if(file_bytes52('energy52-probe-before.bin')/=file_bytes52('energy52-probe-after.bin'))error stop 'E52 accepted or pending bytes mutated'
   stage=3;observed_atmosphere=a
  endif
  call trial_transition52(context,working,r,of,a,contact52(dt),t1900,dt,attempt_kind,prospective,observe_soil52,observe_phase52)
  if(working%steps+1==probe_step.and.prospective%produced)then
   call encode_transition52(context,direct%candidate,direct_words,status)
   if(status/=C52_OK)error stop 'E52 direct encoding'
   call encode_transition52(context,prospective%candidate,retry_words,status)
   if(status/=C52_OK.or.size(direct_words)/=size(retry_words))error stop 'E52 retry shape'
   if(any(direct_words/=retry_words))error stop 'E52 direct retry differs without restore'
   call full_budget52(r,a,prospective,pending_qe,pending_qm,pending_full_energy,pending_full_mass,full_ready)
   if(.not.full_ready.or.direct_e/=pending_full_energy.or.direct_m/=pending_full_mass)error stop 'E52 full ledger direct retry'
   open(newunit=u,file='energy52-probe-full.bin',status='new',access='stream',form='unformatted')
   write(u)direct_e,direct_m,pending_full_energy,pending_full_mass;close(u)
   open(newunit=u,file='energy52-probe-result.txt',status='new',action='write')
   write(u,'(a,4(1x,i0))')'REAL_REFUSAL_AND_NO_RESTORE_RETRY_EXACT',working%steps+1,bad%status,bad%parent_status,bad%phase_status;close(u)
  endif
  if(.not.prospective%produced)then
   write(*,'(a,4(1x,i0),2(1x,es26.17e3))')'E51_ACTUAL_INTERVAL_REFUSAL',prospective%status,prospective%parent_status,prospective%phase_status,prospective%phase_calls,t1900,dt
   result%status=prospective%status;return
  endif
  call full_budget52(r,a,prospective,pending_qe,pending_qm,pending_full_energy,pending_full_mass,full_ready)
  if(.not.full_ready)return
  if(attempt_kind==T52_PARTIAL)then
   result=prospective%physical%soil;r=prospective%physical%request
  else
   result=prospective%terminal%soil;r=prospective%terminal%request
  endif
 end subroutine
 subroutine step52(r,result,clock,dt,status)
  use mod_snow,only:ssnow,slw,melt,subl
  use mod_meteo,only:peva,empreva,epond
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(in)::result
  real(real64),intent(in)::clock,dt
  integer,intent(out)::status
  integer(int64),allocatable::words(:)
  integer::u
  character(100)::path
  status=T52_PREFIX
  if(.not.pending.or..not.prospective%produced.or..not.result%produced.or..not.full_ready)return
  if(clock/=working%clock.or.prospective%candidate%clock/=clock+dt)return
  if(any(r%water0/=working%water).or.any(r%temperature0/=working%temperature))return
  if(any(r%water1/=prospective%candidate%water).or.any(result%temperature/=prospective%candidate%temperature))return
  if(.not.r%water_boundary_available(1))return
  if(attempt_kind==T52_PARTIAL)then
   if(r%contact(1)/=0d0.or.r%water_boundary_t(1)/=0d0)return
   if(r%heat_into(1)/=real(-prospective%physical%contact/10000,real64))return
  elseif(attempt_kind==T52_TERMINAL)then
   if(r%contact(1)/=0d0.or.r%water_boundary_t(1)/=attempt_export_t)return
   if(r%heat_into(1)/=real(-prospective%terminal%contact/10000,real64))return
  elseif(attempt_kind==T52_BARE)then
   if(r%contact(1)/=contact52(dt).or.r%water_boundary_t(1)/=r%contact_t(1))return
  else
   return
  endif
  if(trace==0)open(newunit=trace,file='energy52-steps.txt',status='new',action='write')
  write(trace,'(a,4(1x,i0),2(1x,es26.17e3))')'STEP52',working%steps+1,attempt_kind,prospective%phase_calls,days+1,clock,dt
  write(trace,'(a,8(1x,es26.17e3))')'ATMOS52',observed_atmosphere%shortwave_j_m2,observed_atmosphere%longwave_down_j_m2,observed_atmosphere%duration_seconds, &
   observed_atmosphere%albedo,observed_atmosphere%emissivity,observed_atmosphere%sigma_j_m2_s_K4,observed_atmosphere%air_contact_j_m2_K,observed_atmosphere%air_temperature_c
  write(trace,'(a,8(1x,es26.17e3))')'PORTS52',melt,subl,saved_peva,current_water%evaporation,current_water%runoff,r%water_boundary_t(1),attempt_liquid,attempt_vapor
  write(trace,'(a,9(1x,es46.35e4))')'ORIGIN52',transition52_energy(context,working),transition52_energy(context,prospective%candidate), &
   prospective%exterior_energy,prospective%interval_energy,prospective%candidate%energy_origin,prospective%candidate%energy_exterior, &
   prospective%origin_energy,prospective%origin_mass,prospective%exterior_mass
  write(trace,'(a,4(1x,es46.35e4))')'PRIMARY52',working%phase_mass_balance,prospective%candidate%phase_mass_balance, &
   real(working%liquid,real128),real(prospective%candidate%liquid,real128)
  write(trace,'(a,9(1x,es46.35e4))')'FULL52',working_full_energy,working_full_mass,pending_qe,pending_qm,pending_full_energy,pending_full_mass,pending_interval,pending_origin,pending_mass
  call write_energy08_request(trace,r);call write_energy08_result(trace,result);flush(trace)
  call encode_transition52(context,prospective%candidate,words,u)
  if(u/=C52_OK)error stop 'E52 accepted interval physical state refused'
  write(path,'(a,i0,a)')'energy52-step-',working%steps+1,'.bin'
  open(newunit=u,file=path,status='new',access='stream',form='unformatted');write(u)words;close(u)
  if(attempt_kind==T52_PARTIAL)then
   if(abs(prospective%physical%phase%liquid_export-attempt_liquid)>1d-12.or. &
    abs(prospective%physical%phase%vapor_export-attempt_vapor)>1d-12)error stop 'E52 partial hydraulic caloric join'
  elseif(attempt_kind==T52_TERMINAL)then
   if(abs(prospective%terminal%phase%liquid_export-attempt_liquid)>1d-12.or. &
    abs(prospective%terminal%phase%vapor_export-attempt_vapor)>1d-12)error stop 'E52 terminal hydraulic caloric join'
  endif
  day_elapsed=day_elapsed+real(dt,real128);working=prospective%candidate
  working_full_energy=pending_full_energy;working_full_mass=pending_full_mass;full_ready=.false.
  ssnow=real(physical_mass52(working)/10,real64);slw=working%liquid/10d0
  if(working%phase_empty)then
   peva=saved_peva;empreva=saved_empreva;epond=saved_epond;restored_bare_demands=.true.
  else
   peva=0d0;empreva=0d0;epond=0d0;restored_bare_demands=.false.
  endif
  status=T52_OK
 end subroutine
 subroutine finish52(clock)
  use variables,only:theta
  use mod_soiltemperature,only:tsoil
  use mod_grid,only:numnod
  use mod_snow,only:ssnow,slw
  real(real64),intent(in)::clock
  integer(int64),allocatable::words(:)
  integer::status,u
  real(real128)::stock,day_residual,day_water_residual
  type(transition52_state_t)::closed
  if(.not.pending.or.origin_clock+days+1/=clock)error stop 'E52 daily clock join'
  if(abs(day_elapsed-1)>128*epsilon(1d0))error stop 'E52 actual closed-day duration'
  if(abs(working%clock-clock)>real(working%steps-day_start_steps+1,real64)*spacing(clock))error stop 'E52 accumulated clock bound'
  if(any(working%water/=theta(1:numnod)).or.any(working%temperature/=tsoil(1:numnod)))error stop 'E52 actual daily physical join'
  if(abs(10*real(ssnow,real128)-physical_mass52(working))>1.e-12_real128.or. &
   abs(10*real(slw,real128)-real(working%liquid,real128))>1.e-12_real128)error stop 'E52 original primary phase day join'
  stock=transition52_energy(context,working)
  day_residual=stock-day_start_energy-(working_full_energy-day_start_exterior)
  if(abs(day_residual)>1.e-9_real128)error stop 'E52 fresh daily exterior budget'
  day_water_residual=transition52_mass(context,working)-day_start_water-(working_full_mass-accepted_full_mass)
  if(abs(day_water_residual)>1.e-12_real128)error stop 'E52 fresh daily mass budget'
  closed=working;closed%clock=clock
  call encode_transition52(context,closed,words,status)
  if(status/=C52_OK)error stop 'E52 full daily origin or cache budget'
  open(newunit=u,file=day_path52(days+1),status='new',action='write')
  write(u,'(a,2(1x,i0),1x,es26.17e3,5(1x,es46.35e4))')'DAY52',days+1,working%steps-day_start_steps,clock, &
   stock,working%energy_origin,working%energy_exterior,day_residual,day_water_residual;close(u)
  accepted=closed;working=closed;accepted_full_energy=working_full_energy;accepted_full_mass=working_full_mass;days=days+1;pending=.false.
 end subroutine
 function day_path52(day)result(path)
  integer,intent(in)::day
  character(64)::path
  write(path,'(a,i0,a)')'energy52-day-',day,'.txt'
 end function
 subroutine precheck_native52(clock)
  use variables,only:theta
  use mod_snow,only:ssnow,slw
  use mod_soiltemperature,only:tsoil
  use mod_grid,only:numnod
  real(real64),intent(in)::clock
  integer(int64),allocatable::words(:)
  integer::status
  call configure52()
  if(pending.or.import_pending.or..not.accepted%ready)error stop 'E52 native requires closed accepted day before opening writer'
  if(accepted%clock/=clock.or.origin_clock+days/=clock)error stop 'E52 native closed clock'
  if(any(accepted%water/=theta(1:numnod)).or.any(accepted%temperature/=tsoil(1:numnod)))error stop 'E52 native actual physical join'
  if(abs(10*real(ssnow,real128)-physical_mass52(accepted))>1.e-12_real128.or. &
   abs(10*real(slw,real128)-real(accepted%liquid,real128))>1.e-12_real128)error stop 'E52 native primary stock join'
  if(abs(transition52_energy(context,accepted)-accepted%energy_origin-accepted_full_energy)>1.e-9_real128.or. &
   abs(transition52_mass(context,accepted)-accepted%mass_origin-accepted_full_mass)>1.e-12_real128)error stop 'E52 native full budget'
  call encode_transition52(context,accepted,words,status)
  if(status/=C52_OK)error stop 'E52 native full origin and cache unavailable'
 end subroutine
 subroutine native52(unit,restoring,clock)
  integer,intent(in)::unit
  logical,intent(in)::restoring
  real(real64),intent(in)::clock
  integer(int64),allocatable::words(:)
  integer::status,count,ios,stored_days
  real(real64)::stored_origin
  call configure52()
  if(restoring)then
   if(pending.or.import_pending)error stop 'E52 duplicate or pending native import'
   stored_days=0;stored_origin=0;count=0
   read(unit,iostat=ios)stored_days,stored_origin,import_full_energy,import_full_mass,count
   if(ios/=0.or.stored_days<0.or.stored_days>forcing_days.or.count<1.or.count>100000)error stop 'E52 native owner header'
   if(any(.not.ieee_is_finite([import_full_energy,import_full_mass])))error stop 'E52 native exterior finite'
   allocate(words(count));read(unit,iostat=ios)words
   if(ios/=0)error stop 'E52 incomplete native words'
   if(.not.ieee_is_finite(stored_origin).or.stored_origin+stored_days/=clock)error stop 'E52 native outer calendar join'
   import_days=stored_days;import_origin=stored_origin;import_words=words;import_clock=clock;import_pending=.true.
  else
   call precheck_native52(clock);call encode_transition52(context,accepted,words,status)
   if(status/=C52_OK)error stop 'E52 native encoding failed'
   write(unit)days,origin_clock,accepted_full_energy,accepted_full_mass,size(words),words
  endif
 end subroutine
 logical function pending_native_probe52()result(selected)
  selected=pending.and.probe_pending_day==days+1
 end function
 subroutine snapshot52(path)
  use mod_soiltemperature,only:tsoil,heacon,heacap,tetop,tebot,ipos_qtop,ipos_tetop,ipos_tebot
  use mod_snow,only:ssnow,slw,melt,subl
  use mod_meteo,only:peva,empreva,epond
  character(*),intent(in)::path
  integer(int64),allocatable::a(:),w(:)
  integer::u,status
  call encode_transition52(context,accepted,a,status);if(status/=C52_OK)error stop 'E52 snapshot accepted'
  call encode_transition52(context,working,w,status);if(status/=C52_OK)error stop 'E52 snapshot pending'
  open(newunit=u,file=path,status='new',access='stream',form='unformatted')
  write(u)binding,days,origin_clock,pending,import_pending,day_start_steps,day_start_energy,day_start_exterior,day_start_water,day_elapsed
  write(u)saved_peva,saved_empreva,saved_epond,restored_bare_demands,attempt_dt,attempt_liquid,attempt_vapor,ssnow,slw,melt,subl,peva,empreva,epond
  write(u)attempt_kind,attempt_export_t,current_water%rain,current_water%rain_temperature,current_water%evaporation,current_water%runoff,current_water%soil_contact
  write(u)accepted_full_energy,accepted_full_mass,working_full_energy,working_full_mass,pending_full_energy,pending_full_mass,pending_qe,pending_qm,full_ready,import_full_energy,import_full_mass
  write(u)size(a),a,size(w),w,allocated(import_words)
  if(allocated(import_words))write(u)size(import_words),import_words
  write(u)tsoil,heacon,heacap,tetop,tebot,ipos_qtop,ipos_tetop,ipos_tebot;close(u)
 end subroutine
 function file_bytes52(path)result(body)
  character(*),intent(in)::path
  character(:),allocatable::body
  integer::u,bytes
  inquire(file=path,size=bytes);allocate(character(bytes)::body)
  open(newunit=u,file=path,status='old',access='stream',form='unformatted');read(u)body;close(u)
 end function

 subroutine observe_phase52(p,prior,f,phase,calls)
  type(pure_water31_properties_t),intent(in)::p
  type(open_water33_state_t),intent(in)::prior
  type(open_water33_forcing_t),intent(in)::f
  type(open_water33_result_t),intent(in)::phase
  integer,intent(in)::calls
  character(100)::path
  if(phase_trace==0)open(newunit=phase_trace,file='energy52-phase-parents.txt',status='new',action='write')
  phase_parent_serial=phase_parent_serial+1
  write(phase_trace,'(a,5(1x,i0))')'PHASE_PARENT52',phase_parent_serial,working%steps+1,stage,calls,phase%status
  write(phase_trace,'(a,11(1x,es26.17e3))')'PHASE_CONTEXT52',observed_clock,observed_dt,contact52(observed_dt), &
   observed_atmosphere%shortwave_j_m2,observed_atmosphere%longwave_down_j_m2,observed_atmosphere%duration_seconds, &
   observed_atmosphere%albedo,observed_atmosphere%emissivity,observed_atmosphere%sigma_j_m2_s_K4, &
   observed_atmosphere%air_contact_j_m2_K,observed_atmosphere%air_temperature_c
  write(phase_trace,'(a,13(1x,es26.17e3))')'PHASE_FORCING52',p%ice_cp,p%tmin,p%tmax,prior%water%liquid,prior%water%ice,prior%water%temperature, &
   f%snow,f%rain,f%snow_t,f%rain_t,f%heat,f%sublimation,f%retention
  write(phase_trace,'(5(l1,1x))')p%available,prior%temperature_available,f%available,f%snow_t_known,f%rain_t_known
  write(path,'(a,i0,a)')'energy52-phase-parent-',phase_parent_serial,'.bin';call save_phase52(path,phase);flush(phase_trace)
 end subroutine
 subroutine observe_soil52(r,soil)
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(in)::soil
  if(parent_unit==0)open(newunit=parent_unit,file='energy52-soil-parents.txt',status='new',action='write')
  parent_serial=parent_serial+1
  write(parent_unit,'(a,4(1x,i0))')'SOIL_PARENT52',parent_serial,working%steps+1,stage,soil%status
  call write_energy08_request(parent_unit,r);call write_energy08_result(parent_unit,soil);flush(parent_unit)
 end subroutine
 function physical_mass52(s)result(m)
  type(transition52_state_t),intent(in)::s
  real(real128)::m
  m=0;if(.not.s%phase_empty)m=s%phase_mass_balance
 end function
 subroutine full_budget52(r,a,trial,qe,qm,next_e,next_m,ok)
  type(soil_energy08_request_t),intent(in)::r
  type(atmosphere39_forcing_t),intent(in)::a
  type(transition52_trial_t),intent(in)::trial
  real(real128),intent(out)::qe,qm,next_e,next_m
  logical,intent(out)::ok
  integer::n
  ok=.false.;qe=0;qm=0;next_e=working_full_energy;next_m=working_full_mass
  if(.not.trial%produced)return
  n=size(r%dz)
  if(attempt_kind==T52_BARE)then
   qe=thermal47_exterior(r,current_water,a,trial%candidate%temperature,bare_prediction%bare%surface_temperature)
   qm=10*(sum(real(r%water_in,real128)-real(r%water_out,real128))-real(r%water_face(n+1),real128) &
    +real(current_water%rain,real128)-real(current_water%evaporation,real128)-real(current_water%runoff,real128))
  else
   qe=trial%exterior_energy;qm=trial%exterior_mass
  endif
  next_e=working_full_energy+qe;next_m=working_full_mass+qm
  if(any(.not.ieee_is_finite([qe,qm,next_e,next_m])))return
  pending_interval=transition52_energy(context,trial%candidate)-transition52_energy(context,working)-qe
  pending_origin=transition52_energy(context,trial%candidate)-working%energy_origin-next_e
  pending_mass=transition52_mass(context,trial%candidate)-working%mass_origin-next_m
  if(abs(pending_interval)>1.e-9_real128.or.abs(pending_origin)>1.e-9_real128.or.abs(pending_mass)>1.e-12_real128)return
  if(abs(transition52_mass(context,trial%candidate)-transition52_mass(context,working)-qm)>1.e-12_real128)return
  ok=.true.
 end subroutine
 subroutine observe_bare52(x,r,f,p)
  real(real64),intent(in)::x
  type(soil_energy08_request_t),intent(in)::r
  type(bare_surface15_forcing_t),intent(in)::f
  type(bare_surface15_result_t),intent(in)::p
  type(soil_energy08_request_t)::actual
  if(bare_trace==0)open(newunit=bare_trace,file='energy52-bare-parents.txt',status='new',action='write')
  bare_serial=bare_serial+1
  write(bare_trace,'(a,4(1x,i0),1x,l1,3(1x,es26.17e3))')'BARE_PARENT52',working%steps+1,stage,bare_serial,p%status,p%produced,x,observed_clock,observed_dt
  write(bare_trace,'(a,8(1x,es26.17e3))')'ATMOS46',observed_atmosphere%shortwave_j_m2,observed_atmosphere%longwave_down_j_m2, &
   observed_atmosphere%duration_seconds,observed_atmosphere%albedo,observed_atmosphere%emissivity,observed_atmosphere%sigma_j_m2_s_K4,observed_atmosphere%air_contact_j_m2_K,observed_atmosphere%air_temperature_c
  write(bare_trace,'(a,8(1x,es26.17e3),4(1x,l1))')'FORCING',f%radiation,f%air_contact,f%air_temperature,f%soil_contact, &
   f%rain,f%rain_temperature,f%evaporation,f%runoff,f%forcing_available,f%rain_temperature_available,f%actual_water_fluxes,f%bare_massless_domain_declared
  call write_energy08_request(bare_trace,r)
  if(p%produced)then
   write(bare_trace,'(a,8(1x,es26.17e3))')'BARE',p%surface_temperature,p%air_energy,p%rain_energy,p%vapor_energy,p%runoff_energy,p%surface_mass_residual,p%surface_energy_residual,p%combined_energy_residual
   actual=r;actual%contact(1)=f%soil_contact;actual%contact_t(1)=p%surface_temperature;actual%contact_available(1)=.true.
   actual%water_boundary_t(1)=p%surface_temperature;actual%water_boundary_available(1)=.true.
   call write_energy08_request(bare_trace,actual);call write_energy08_result(bare_trace,p%soil)
  endif
  flush(bare_trace)
 end subroutine
end module
