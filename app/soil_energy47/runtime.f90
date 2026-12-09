! Explicit warm bare application adapter. Original water/B1/default bodies literal.
! Calendar/files stay here; the thermal owner/physical components have no I/O.
module mod_warm_bare_energy47
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_linear_mixture_sensible_storage,only:initialize_linear_mixture_sensible_storage_parameters,LMSS_OK
 use mod_soil_energy08
 use mod_soil_energy08_packet
 use mod_bare_surface_energy15
 use mod_bare_atmosphere_soil45
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_actual_water_thermal47
 use mod_actual_water_thermal47_codec
 implicit none
 private
 public::seed47,snow47,route47,finish47,native47,precheck_native47,pending_native_probe47,step47,contact47,top_donor47,solve47,skin47
 type(thermal47_context_t),save::context
 type(thermal47_state_t),save::accepted,working
 type(thermal47_trial_t),save::prospective ! Per-worker prospective scratch, never published on refusal.
 type(atmosphere39_forcing_t),save::daily_atmosphere,observed_atmosphere
 type(bare_surface15_forcing_t),save::current_water
 logical,save::configured=.false.,pending=.false.,import_pending=.false.
 integer,save::days=0,forcing_days=0,import_days=0,day_start_steps=0,parent_unit=0,parent_serial=0,stage=0,trace=0
 integer,save::probe_step=0,probe_pending_day=0
 character(64),save::binding=''
 real(real64),save::contact_rate=0,required_air=0,origin_clock=0,import_clock=0,import_origin=0,observed_clock=0,observed_dt=0
 real(real128),save::day_start_energy=0,day_start_exterior=0,day_start_water=0,day_elapsed=0
 integer(int64),allocatable,save::import_words(:)
contains
 subroutine configure47()
  character(2048)::path
  character(128)::header,owner,value
  real(real64)::donors(6),reservoirs(2)
  integer::u,ios,mode,j
  if(configured)return
  call get_environment_variable('SWAP5_ENERGY47_BINDING',binding,status=ios)
  if(ios/=0.or.len_trim(binding)/=64)error stop 'E47 actual source forcing binding required'
  do j=1,64
   if(index('0123456789abcdef',binding(j:j))==0)error stop 'E47 invalid binding'
  enddo
  call get_environment_variable('SWAP5_ENERGY47_CONFIG',path,status=ios)
  if(ios/=0.or.len_trim(path)==0)error stop 'E47 explicit atmosphere and donors required'
  open(newunit=u,file=trim(path),status='old',action='read',iostat=ios)
  if(ios/=0)error stop 'E47 forcing unavailable'
  read(u,'(a)',iostat=ios)header
  if(ios/=0.or.trim(header)/='ENERGY47_ACTUAL_WATER_WARM_BARE_ATMOSPHERE_V1')error stop 'E47 wrong model'
  read(u,*,iostat=ios)mode
  if(ios/=0.or.mode/=0)error stop 'E47 explicit boundary mode0 required'
  read(u,*,iostat=ios)donors
  if(ios/=0.or.any(donors/=[0d0,15d0,15d0,15d0,15d0,15d0]))error stop 'E47 declared actual carrier donors'
  read(u,*,iostat=ios)reservoirs
  if(ios/=0.or.any(reservoirs/=15d0))error stop 'E47 inactive original boundary records'
  read(u,*,iostat=ios)forcing_days
  if(ios/=0.or.forcing_days<1.or.forcing_days>366)error stop 'E47 forcing calendar'
  read(u,*,iostat=ios)daily_atmosphere%shortwave_j_m2,daily_atmosphere%longwave_down_j_m2, &
   daily_atmosphere%albedo,daily_atmosphere%emissivity,daily_atmosphere%sigma_j_m2_s_K4, &
   daily_atmosphere%air_contact_j_m2_K,contact_rate,required_air
  if(ios/=0.or..not.ieee_is_finite(contact_rate).or.contact_rate<=0d0.or..not.ieee_is_finite(required_air))error stop 'E47 independent forcing values'
  read(u,'(a)',iostat=ios)owner
  if(ios/=0.or.len_trim(owner)==0)error stop 'E47 forcing provenance'
  daily_atmosphere%owner=owner;daily_atmosphere%forcing_available=.true.;daily_atmosphere%properties_available=.true.
  read(u,'(a)',iostat=ios)header
  if(.not.is_iostat_end(ios))error stop 'E47 trailing forcing'
  close(u);configured=.true.
  call get_environment_variable('SWAP5_ENERGY47_PROBE_STEP',value,status=ios)
  if(ios==0.and.len_trim(value)>0)then
   read(value,*,iostat=ios)probe_step
   if(ios/=0.or.probe_step<2)error stop 'E47 probe requires earlier accepted interval'
  endif
  call get_environment_variable('SWAP5_ENERGY47_PROBE_PENDING_DAY',value,status=ios)
  if(ios==0.and.len_trim(value)>0)then
   read(value,*,iostat=ios)probe_pending_day
   if(ios/=0.or.probe_pending_day<1.or.probe_pending_day>forcing_days)error stop 'E47 pending probe day'
  endif
 end subroutine
 subroutine context_request47(r)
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
   if(status/=LMSS_OK)error stop 'E47 original material context'
  enddo
 end subroutine
 subroutine seed47()
  use variables,only:t1900
  use mod_snow,only:ssnow,slw
  type(soil_energy08_request_t)::r
  type(thermal47_state_t)::candidate
  integer::status
  call configure47();if(pending)error stop 'E47 seed during pending day'
  if(ssnow/=0d0.or.slw/=0d0)error stop 'E47 declared bare empty inventory only'
  call context_request47(r);call create_thermal47_context(r,binding,context,status)
  if(status/=T47_OK)error stop 'E47 original context unavailable'
  if(import_pending)then
   if(import_clock/=t1900)error stop 'E47 native original clock join'
   call decode_thermal47(context,import_words,t1900,candidate,status)
   if(status/=C47_OK)error stop 'E47 native full owner refused'
   if(any(candidate%water/=r%water0).or.any(candidate%temperature/=r%temperature0))error stop 'E47 actual original native water temperature join'
   if(import_origin+import_days/=t1900)error stop 'E47 native original calendar join'
   accepted=candidate;origin_clock=import_origin;days=import_days;import_pending=.false.;deallocate(import_words)
  elseif(.not.accepted%ready)then
   call seed_thermal47(context,r,t1900,accepted,status)
   if(status/=T47_OK)error stop 'E47 original warm seed unavailable'
   origin_clock=t1900;days=0
  else
   if(accepted%clock/=t1900.or.any(accepted%water/=r%water0).or.any(accepted%temperature/=r%temperature0))error stop 'E47 duplicate seed mismatch'
  endif
  working=accepted
 end subroutine
 subroutine snow47(tsoil1,tav,epond,peva,empreva)
  use mod_snow,only:ssnow,slw,gsnow,snrai,melt,subl
  use variables,only:t1900,pond,runon
  use mod_meteo,only:nraidt
  use mod_irrigation,only:nird
  real(real64),intent(in)::tsoil1,tav
  real(real64),intent(inout)::epond,peva,empreva
  type(soil_energy08_request_t)::r
  call configure47()
  if(.not.accepted%ready.or.pending.or.import_pending.or.days>=forcing_days)error stop 'E47 unseeded or duplicate bare day'
  if(t1900/=accepted%clock.or.any([ssnow,slw,gsnow,snrai,nraidt,pond,runon,nird]/=0d0))error stop 'E47 declared dry bare day only'
  if(any(.not.ieee_is_finite([tsoil1,tav,epond,peva,empreva])).or.min(epond,peva,empreva)<0d0)error stop 'E47 original demand domain'
  if(tav/=required_air)error stop 'E47 raw calendar air association'
  ! No Snow bulk temperature is invented. Original PEVA/EPOND/EMPREVA remain
  ! potentials; original water alone determines actual REVA and surface flows.
  melt=0d0;subl=0d0;working=accepted;pending=.true.;day_start_steps=working%steps
  call context_request47(r)
  day_start_energy=thermal47_stock(r,working%water,working%temperature);day_start_exterior=working%energy_exterior;day_elapsed=0
  day_start_water=sum(real(context%dz,real128)*real(working%water,real128))
 end subroutine
 subroutine route47()
  use mod_snow,only:ssnow,slw,gsnow,snrai,swsublim
  use mod_meteo,only:nraidt,peva,empreva,epond
  if(.not.pending)error stop 'E47 interval outside pending day'
  if(any([ssnow,slw,gsnow,snrai,nraidt]/=0d0).or.swsublim/=0)error stop 'E47 unsupported phase or rain route'
  if(any(.not.ieee_is_finite([peva,empreva,epond])).or.min(peva,empreva,epond)<0d0)error stop 'E47 original interval demands'
  ! Do not clear original atmospheric demand or replace actual water fluxes.
 end subroutine
 real(real64) function contact47(dt)result(g)
  real(real64),intent(in)::dt
  if(.not.pending.or..not.ieee_is_finite(dt).or.dt<=0d0)error stop 'E47 contact outside valid interval'
  g=contact_rate*dt
 end function
 real(real64) function top_donor47()result(t)
  if(.not.pending)error stop 'E47 top donor outside actual bare day'
  t=0d0 ! Inactive before E45 owns the actual skin. No incoming gross water here.
 end function
 real(real64) function skin47()result(t)
  if(.not.pending.or..not.working%last%produced)error stop 'E47 no committed interval skin'
  t=working%last%bare%surface_temperature
 end function
 subroutine solve47(r,result,dt)
  use variables,only:t1900,reva,runots,qtop
  use atmosphere_interface,only:tav
  type(soil_energy08_request_t),intent(inout)::r
  type(soil_energy08_result_t),intent(out)::result
  real(real64),intent(in)::dt
  type(bare_surface15_forcing_t)::f
  type(atmosphere39_forcing_t)::a,bad_atmos
  type(thermal47_trial_t)::direct,bad
  integer(int64),allocatable::direct_words(:),retry_words(:),discard(:)
  integer::status,u
  result=soil_energy08_result_t();result%status=T47_PREFIX;prospective=thermal47_trial_t()
  if(.not.pending.or..not.working%ready)return
  if(any(.not.ieee_is_finite([t1900,dt,reva,runots,qtop,tav])).or.dt<=0d0.or.min(reva,runots)<0d0)return
  if(tav/=required_air)return
  if(r%heat_into(1)/=0d0.or.r%gas_face(1)/=0d0)return
  r%water_face(1)=-qtop*dt;r%contact(1)=0d0;r%contact_t(1)=0d0;r%water_boundary_t(1)=0d0
  r%contact_available(1)=.false.;r%water_boundary_available(1)=.false.
  f=bare_surface15_forcing_t();f%rain=0d0;f%rain_temperature=15d0;f%evaporation=reva*dt;f%runoff=runots;f%soil_contact=contact47(dt)
  f%forcing_available=.true.;f%rain_temperature_available=.true.;f%actual_water_fluxes=.true.;f%bare_massless_domain_declared=.true.
  a=daily_atmosphere;a%shortwave_j_m2=a%shortwave_j_m2*dt;a%longwave_down_j_m2=a%longwave_down_j_m2*dt
  a%duration_seconds=86400d0*dt;a%air_contact_j_m2_K=a%air_contact_j_m2_K*dt;a%air_temperature_c=tav
  current_water=f;observed_atmosphere=a;observed_clock=t1900;observed_dt=dt;stage=0
  if(working%steps+1==probe_step)then
   if(working%steps<=day_start_steps)error stop 'E47 probe lacks earlier accepted work in this worker'
   call trial_thermal47(context,working,r,f,a,t1900,dt,direct,optical_target_j_m2=1.e-10_real128)
   if(.not.direct%produced)error stop 'E47 clean direct probe unavailable'
   call snapshot47('energy47-probe-before.bin')
   bad_atmos=a;bad_atmos%shortwave_j_m2=10000000d0;observed_atmosphere=bad_atmos;stage=1
   call trial_thermal47(context,working,r,f,bad_atmos,t1900,dt,bad,observe47,optical_target_j_m2=1.e-10_real128)
   if(bad%produced.or.bad%status/=T47_PARENT.or.bad%parent_status/=4504.or.bad%parent_calls/=2)error stop 'E47 real hot probe role'
   call encode_thermal47(context,bad%candidate,discard,status)
   if(status==C47_OK.or.size(discard)/=0)error stop 'E47 rejected probe partial candidate'
   call snapshot47('energy47-probe-after.bin')
   if(file_bytes47('energy47-probe-before.bin')/=file_bytes47('energy47-probe-after.bin'))error stop 'E47 full published pending state mutated'
   stage=0;observed_atmosphere=a
  endif
  ! No working/accepted state restore occurs after the real refused probe.
  call trial_thermal47(context,working,r,f,a,t1900,dt,prospective,observe47,optical_target_j_m2=1.e-10_real128)
  if(.not.prospective%produced)then
   write(*,'(a,3(1x,i0),2(1x,es26.17e3))')'E47_ACTUAL_INTERVAL_REFUSAL',prospective%status,prospective%parent_status,prospective%parent_calls,t1900,dt
   result%status=prospective%status;return
  endif
  if(working%steps+1==probe_step)then
   call encode_thermal47(context,direct%candidate,direct_words,status)
   if(status/=C47_OK)error stop 'E47 direct candidate encoding'
   call encode_thermal47(context,prospective%candidate,retry_words,status)
   if(status/=C47_OK.or.size(direct_words)/=size(retry_words))error stop 'E47 retry candidate shape'
   if(any(direct_words/=retry_words))error stop 'E47 valid retry differs without owned restore'
   open(newunit=u,file='energy47-probe-result.txt',status='new',action='write')
   write(u,'(a,4(1x,i0))')'REAL_REFUSAL_AND_NO_RESTORE_RETRY_EXACT',working%steps+1,bad%status,bad%parent_status,bad%parent_calls;close(u)
  endif
  result=prospective%candidate%last%bare%soil
  r%contact(1)=f%soil_contact;r%contact_t(1)=prospective%candidate%last%bare%surface_temperature
  r%water_boundary_t(1)=r%contact_t(1);r%contact_available(1)=.true.;r%water_boundary_available(1)=.true.
 end subroutine
 subroutine step47(r,result,clock,dt,status)
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(in)::result
  real(real64),intent(in)::clock,dt
  integer,intent(out)::status
  integer::u
  status=T47_PREFIX
  if(.not.pending.or..not.prospective%produced.or..not.result%produced)return
  if(clock/=working%clock.or.prospective%candidate%clock/=clock+dt)return
  if(any(r%water0/=working%water).or.any(r%temperature0/=working%temperature))return
  if(any(r%water1/=prospective%candidate%water).or.any(result%temperature/=prospective%candidate%temperature))return
  if(r%contact(1)/=contact47(dt).or.r%contact_t(1)/=prospective%candidate%last%bare%surface_temperature)return
  if(r%water_boundary_t(1)/=r%contact_t(1))return
  if(trace==0)open(newunit=trace,file='energy47-steps.txt',status='new',action='write')
  write(trace,'(a,4(1x,i0),2(1x,es26.17e3))')'STEP47',working%steps+1,prospective%parent_calls,prospective%candidate%last%iterations,days+1,clock,dt
  write(trace,'(a,8(1x,es26.17e3))')'ATMOS46',observed_atmosphere%shortwave_j_m2,observed_atmosphere%longwave_down_j_m2, &
   observed_atmosphere%duration_seconds,observed_atmosphere%albedo,observed_atmosphere%emissivity,observed_atmosphere%sigma_j_m2_s_K4,observed_atmosphere%air_contact_j_m2_K,observed_atmosphere%air_temperature_c
  write(trace,'(a,5(1x,es26.17e3))')'WATER47',current_water%rain,current_water%rain_temperature,current_water%evaporation,current_water%runoff,current_water%soil_contact
  write(trace,'(a,9(1x,es46.35e4))')'ORIGIN47',prospective%stock0,prospective%stock1,prospective%exterior, &
   prospective%interval_residual,prospective%candidate%energy_origin,prospective%candidate%energy_exterior, &
   prospective%origin_residual,prospective%water_residual,prospective%candidate%vapor_export
  flush(trace);day_elapsed=day_elapsed+real(dt,real128);working=prospective%candidate;status=T47_OK
 end subroutine
 subroutine finish47(clock)
  use variables,only:theta
  use mod_soiltemperature,only:tsoil
  use mod_grid,only:numnod
  real(real64),intent(in)::clock
  type(soil_energy08_request_t)::r
  integer(int64),allocatable::words(:)
  integer::status,u
  real(real128)::stock,day_residual,day_water_residual
  type(thermal47_state_t)::closed
  if(.not.pending.or.origin_clock+days+1/=clock)error stop 'E47 daily clock join'
  if(abs(day_elapsed-1)>128*epsilon(1d0))error stop 'E47 actual closed-day duration'
  if(abs(working%clock-clock)>real(working%steps-day_start_steps+1,real64)*spacing(clock))error stop 'E47 accumulated absolute clock roundoff bound'
  if(any(working%water/=theta(1:numnod)).or.any(working%temperature/=tsoil(1:numnod)))error stop 'E47 actual daily physical join'
  call context_request47(r);stock=thermal47_stock(r,working%water,working%temperature)
  day_residual=stock-day_start_energy-(working%energy_exterior-day_start_exterior)
  if(abs(day_residual)>1.e-9_real128)error stop 'E47 fresh daily exterior budget'
  day_water_residual=sum(real(context%dz,real128)*real(working%water,real128))-day_start_water &
   -(working%water_exterior-accepted%water_exterior)
  if(abs(10*day_water_residual)>1.e-12_real128)error stop 'E47 fresh daily water budget'
  closed=working;closed%clock=clock
  call encode_thermal47(context,closed,words,status)
  if(status/=C47_OK)error stop 'E47 full daily origin or cache budget'
  open(newunit=u,file=day_path47(days+1),status='new',action='write')
  write(u,'(a,2(1x,i0),1x,es26.17e3,4(1x,es46.35e4))')'DAY47',days+1,working%steps-day_start_steps,clock, &
   stock,working%energy_origin,working%energy_exterior,day_residual;close(u)
  accepted=closed;working=closed;days=days+1;pending=.false.
 end subroutine
 function day_path47(day)result(path)
  integer,intent(in)::day
  character(64)::path
  write(path,'(a,i0,a)')'energy47-day-',day,'.txt'
 end function
 subroutine precheck_native47(clock)
  use variables,only:theta
  use mod_soiltemperature,only:tsoil
  use mod_grid,only:numnod
  real(real64),intent(in)::clock
  integer(int64),allocatable::words(:)
  integer::status
  call configure47()
  if(pending.or.import_pending.or..not.accepted%ready)error stop 'E47 native requires closed accepted day before opening writer'
  if(accepted%clock/=clock.or.origin_clock+days/=clock)error stop 'E47 native closed clock'
  if(any(accepted%water/=theta(1:numnod)).or.any(accepted%temperature/=tsoil(1:numnod)))error stop 'E47 native actual physical join'
  call encode_thermal47(context,accepted,words,status)
  if(status/=C47_OK)error stop 'E47 native full origin and cache unavailable'
 end subroutine
 subroutine native47(unit,restoring,clock)
  integer,intent(in)::unit
  logical,intent(in)::restoring
  real(real64),intent(in)::clock
  integer(int64),allocatable::words(:)
  integer::status,count,ios,stored_days
  real(real64)::stored_origin
  call configure47()
  if(restoring)then
   if(pending.or.import_pending)error stop 'E47 duplicate or pending native import'
   stored_days=0;stored_origin=0;count=0
   read(unit,iostat=ios)stored_days,stored_origin,count
   if(ios/=0.or.stored_days<0.or.stored_days>forcing_days.or.count<1.or.count>10000)error stop 'E47 native owner header'
   allocate(words(count));read(unit,iostat=ios)words
   if(ios/=0)error stop 'E47 incomplete native words'
   if(.not.ieee_is_finite(stored_origin).or.stored_origin+stored_days/=clock)error stop 'E47 native outer calendar join'
   import_days=stored_days;import_origin=stored_origin;import_words=words;import_clock=clock;import_pending=.true.
  else
   call precheck_native47(clock);call encode_thermal47(context,accepted,words,status)
   if(status/=C47_OK)error stop 'E47 native encoding failed'
   write(unit)days,origin_clock,size(words),words
  endif
 end subroutine
 logical function pending_native_probe47()result(selected)
  selected=pending.and.probe_pending_day==days+1
 end function
 subroutine snapshot47(path)
  use mod_soiltemperature,only:tsoil,heacon,heacap,tetop,tebot,ipos_qtop,ipos_tetop,ipos_tebot
  character(*),intent(in)::path
  integer(int64),allocatable::a(:),w(:)
  integer::u,status
  call encode_thermal47(context,accepted,a,status);if(status/=C47_OK)error stop 'E47 snapshot accepted state'
  call encode_thermal47(context,working,w,status);if(status/=C47_OK)error stop 'E47 snapshot pending state'
  open(newunit=u,file=path,status='new',access='stream',form='unformatted')
  write(u)binding,days,origin_clock,pending,import_pending,day_start_steps,day_start_energy,day_start_exterior,day_start_water,day_elapsed
  write(u)size(a),a,size(w),w,allocated(import_words)
  if(allocated(import_words))write(u)size(import_words),import_words
  write(u)tsoil,heacon,heacap,tetop,tebot,ipos_qtop,ipos_tetop,ipos_tebot;close(u)
 end subroutine
 function file_bytes47(path)result(body)
  character(*),intent(in)::path
  character(:),allocatable::body
  integer::u,bytes
  inquire(file=path,size=bytes);allocate(character(bytes)::body)
  open(newunit=u,file=path,status='old',access='stream',form='unformatted');read(u)body;close(u)
 end function
 subroutine observe47(x,r,f,p)
  real(real64),intent(in)::x
  type(soil_energy08_request_t),intent(in)::r
  type(bare_surface15_forcing_t),intent(in)::f
  type(bare_surface15_result_t),intent(in)::p
  type(soil_energy08_request_t)::actual
  if(parent_unit==0)open(newunit=parent_unit,file='energy47-parents.txt',status='new',action='write')
  parent_serial=parent_serial+1
  write(parent_unit,'(a,4(1x,i0),1x,l1,3(1x,es26.17e3))')'PARENT47',working%steps+1,stage,parent_serial,p%status,p%produced,x,observed_clock,observed_dt
  write(parent_unit,'(a,8(1x,es26.17e3))')'ATMOS46',observed_atmosphere%shortwave_j_m2,observed_atmosphere%longwave_down_j_m2, &
   observed_atmosphere%duration_seconds,observed_atmosphere%albedo,observed_atmosphere%emissivity,observed_atmosphere%sigma_j_m2_s_K4,observed_atmosphere%air_contact_j_m2_K,observed_atmosphere%air_temperature_c
  write(parent_unit,'(a,8(1x,es26.17e3),4(1x,l1))')'FORCING',f%radiation,f%air_contact,f%air_temperature,f%soil_contact, &
   f%rain,f%rain_temperature,f%evaporation,f%runoff,f%forcing_available,f%rain_temperature_available,f%actual_water_fluxes,f%bare_massless_domain_declared
  call write_energy08_request(parent_unit,r)
  if(p%produced)then
   write(parent_unit,'(a,8(1x,es26.17e3))')'BARE',p%surface_temperature,p%air_energy,p%rain_energy,p%vapor_energy,p%runoff_energy,p%surface_mass_residual,p%surface_energy_residual,p%combined_energy_residual
   actual=r;actual%contact(1)=f%soil_contact;actual%contact_t(1)=p%surface_temperature;actual%contact_available(1)=.true.
   actual%water_boundary_t(1)=p%surface_temperature;actual%water_boundary_available(1)=.true.
   call write_energy08_request(parent_unit,actual);call write_energy08_result(parent_unit,p%soil)
  endif
  flush(parent_unit)
 end subroutine
end module
