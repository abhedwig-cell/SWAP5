! New explicit open-phase / original-water / warm E08 soil application owner.
! Original empirical Snow and B1/default release are not patched or relabelled.
module mod_open_snow_energy40
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_open_water_phase33
 use mod_pure_water_phase31
 use mod_soil_energy08
 use mod_atmosphere_phase_soil39
 use mod_open_phase40_observer,only:save,save_phase=>phase
 implicit none
 private
 public::seed40,snow40,route40,step40,finish40,native40,precheck_native40,pending_native_probe40,contact40,top_donor40,solve40
 type accepted40_t
  logical::ready=.false.
  integer::days=0
  real(real64)::origin=0,clock=0,snow=0,liquid=0
  real(real128)::soil_origin=0,snow_origin=0,soil_external=0,snow_external=0
  real(real64),allocatable::water(:),temperature(:)
  type(open_water33_state_t)::phase
 end type
 type(accepted40_t),save::accepted
 logical,save::configured=.false.,pending=.false.
 character(64),save::binding=''
 real(real64),save::initial_phase_t=0,retention=0
 real(real64),allocatable,save::heats(:),snow_donor(:),rain_donor(:)
 logical,allocatable,save::heat_known(:),snow_known(:),rain_known(:)
 type(pure_water31_properties_t),save::properties
 type(open_water33_forcing_t),save::forcing
 type(open_water33_result_t),save::phase_trial
 type(open_water33_state_t),save::working_phase
 type(atmosphere_phase_soil39_result_t),save::contact_trial
 type(atmosphere39_forcing_t),save::daily_atmosphere
 real(real128),save::atmosphere_in=0
 integer,save::phase_trace=0
 real(real64),save::contact_rate=0d0
 integer,save::contact_trace=0,diagnostic_empty_heat_day=0
 logical,save::phase_step_active=.false.
 real(real128),save::elapsed=0,soil_in=0,top_water=0,soil_start=0,top_energy=0
 real(real64),save::expected_clock=0,pending_snow=0,pending_liquid=0
 real(real64),allocatable,save::step_water(:),step_temperature(:)
 integer,save::steps=0,trace=0,diagnostic_late_day=0,diagnostic_pending_day=0
 contains
 subroutine configure40()
  character(2048)::path
  character(128)::header
  integer::u,ios,mode,n,j,day,hk,sk,rk
  real(real64)::donors(6),reservoirs(2),reserved,contact
  if(configured)return
  call get_environment_variable('SWAP5_ENERGY40_BINDING',binding,status=ios)
  if(ios/=0.or.len_trim(binding)/=64)error stop 'E40 immutable runtime binding required'
  do j=1,64
   if(index('0123456789abcdef',binding(j:j))==0)error stop 'E40 invalid binding'
  enddo
  call get_environment_variable('SWAP5_ENERGY40_CONFIG',path,status=ios)
  if(ios/=0.or.len_trim(path)==0)error stop 'E40 independent forcing required'
  open(newunit=u,file=trim(path),status='old',action='read',iostat=ios)
  if(ios/=0)error stop 'E40 forcing unavailable'
  read(u,'(a)',iostat=ios)header
  if(ios/=0.or.trim(header)/='ENERGY40_RADIATIVE_OPEN_PHASE_SOIL_V1')error stop 'E40 forcing model'
  read(u,*,iostat=ios)mode
  if(ios/=0.or.mode/=0)error stop 'E40 explicit boundary mode0 required'
  read(u,*,iostat=ios)donors
  if(ios/=0.or.any(.not.ieee_is_finite(donors)).or.donors(1)/=0d0)error stop 'E40 liquid donors'
  read(u,*,iostat=ios)reservoirs
  if(ios/=0.or.any(.not.ieee_is_finite(reservoirs)))error stop 'E40 reservoirs'
  read(u,*,iostat=ios)reserved
  if(ios/=0.or..not.ieee_is_finite(reserved).or.reserved<=0d0)error stop 'E40 explicit positive contact rate required'
  contact_rate=reserved
  read(u,*,iostat=ios)properties%ice_cp,properties%tmin,properties%tmax
  if(ios/=0)error stop 'E40 caloric properties'
  read(u,'(a)',iostat=ios)properties%owner
  if(ios/=0.or.len_trim(properties%owner)==0)error stop 'E40 property provenance'
  properties%available=.true.
  read(u,*,iostat=ios)initial_phase_t,retention
  if(ios/=0.or.any(.not.ieee_is_finite([initial_phase_t,retention])))error stop 'E40 initial phase/retention'
  if(retention<0d0.or.retention>1d0)error stop 'E40 retention domain'
  read(u,*,iostat=ios)n
  if(ios/=0.or.n<1.or.n>366)error stop 'E40 forcing days'
  allocate(heats(n),snow_donor(n),rain_donor(n),heat_known(n),snow_known(n),rain_known(n))
  do j=1,n
   read(u,*,iostat=ios)day,heats(j),snow_donor(j),rain_donor(j),hk,sk,rk,contact
   if(ios/=0.or.day/=j)error stop 'E40 incomplete forcing calendar'
   if(.not.ieee_is_finite(heats(j)).or.contact/=0d0)error stop 'E40 independent atmospheric heat/zero extra phase heat'
   if(min(hk,sk,rk)<0.or.max(hk,sk,rk)>1)error stop 'E40 availability flags'
   heat_known(j)=hk==1;snow_known(j)=sk==1;rain_known(j)=rk==1
  enddo
  read(u,*,iostat=ios)daily_atmosphere%shortwave_j_m2,daily_atmosphere%longwave_down_j_m2, &
   daily_atmosphere%albedo,daily_atmosphere%emissivity,daily_atmosphere%sigma_j_m2_s_K4,daily_atmosphere%air_contact_j_m2_K
  if(ios/=0)error stop 'E40 explicit radiative forcing unavailable'
  read(u,'(a)',iostat=ios)daily_atmosphere%owner
  if(ios/=0.or.len_trim(daily_atmosphere%owner)==0)error stop 'E40 atmosphere provenance unavailable'
  daily_atmosphere%forcing_available=.true.;daily_atmosphere%properties_available=.true.
  if(any(heats/=0d0))error stop 'E40 atmospheric heat owned at actual intervals, no extra daily heat'
  read(u,'(a)',iostat=ios)header
  if(.not.is_iostat_end(ios))error stop 'E40 trailing forcing'
  close(u);configured=.true.
  call diagnostic_env40('SWAP5_ENERGY40_PROBE_LATE_DAY',diagnostic_late_day,n)
  call diagnostic_env40('SWAP5_ENERGY40_PROBE_PENDING_DAY',diagnostic_pending_day,n)
  call diagnostic_env40('SWAP5_ENERGY40_PROBE_EMPTY_HEAT_DAY',diagnostic_empty_heat_day,n)
 end subroutine
 subroutine diagnostic_env40(name,day,n)
  character(*),intent(in)::name
  integer,intent(out)::day
  integer,intent(in)::n
  character(128)::body
  integer::ios
  day=0;call get_environment_variable(name,body,status=ios)
  if(ios/=0.or.len_trim(body)==0)return
  read(body,*,iostat=ios)day
  if(ios/=0.or.day<1.or.day>n)error stop 'E40 invalid diagnostic day'
 end subroutine
 real(real128) function phase_stock40(s)result(u)
  type(open_water33_state_t),intent(in)::s
  u=real(s%water%liquid,real128)*4180*real(s%water%temperature,real128) &
   +real(s%water%ice,real128)*(-333580+real(properties%ice_cp,real128)*real(s%water%temperature,real128))
  u=u/10000
 end function
 subroutine validate_phase40(s,snow,liquid)
  type(open_water33_state_t),intent(in)::s
  real(real64),intent(in)::snow,liquid
  type(pure_water31_result_t)::r
  if(any(.not.ieee_is_finite([s%water%liquid,s%water%ice,s%water%temperature,snow,liquid])))error stop 'E40 phase finite'
  if(min(s%water%liquid,s%water%ice,snow,liquid)<0d0.or.liquid>snow)error stop 'E40 phase mass domain'
  if(abs(real(10d0,real128)*real(snow,real128)-real(s%water%liquid,real128)-real(s%water%ice,real128))>1e-12_real128) &
   error stop 'E40 original total/phase mass join'
  if(abs(real(10d0,real128)*real(liquid,real128)-real(s%water%liquid,real128))>1e-12_real128)error stop 'E40 liquid/phase mass join'
  if(s%water%liquid==0d0.and.s%water%ice==0d0)then
   if(s%temperature_available.or.s%water%temperature/=0d0)error stop 'E40 empty phase temperature'
  else
   if(.not.s%temperature_available)error stop 'E40 missing active phase temperature'
   call trial_pure_water31(properties,s%water,0d0,.true.,r)
   if(.not.r%candidate_available)error stop 'E40 non-equilibrium native phase'
  endif
 end subroutine
 subroutine seed40()
  use mod_grid,only:numnod
  use mod_snow,only:ssnow,slw
  use mod_soiltemperature,only:tsoil
  use variables,only:theta,t1900
  real(real128)::u,balance
  call configure40();call physical_stock40(theta(1:numnod),tsoil(1:numnod),u)
  if(accepted%ready)then
   if(pending.or.accepted%clock/=t1900.or.accepted%snow/=ssnow.or.accepted%liquid/=slw)error stop 'E40 imported physical clock/Snow'
   if(size(accepted%water)/=numnod)error stop 'E40 imported shape'
   if(any(accepted%water/=theta(1:numnod)).or.any(accepted%temperature/=tsoil(1:numnod)))error stop 'E40 imported actual soil'
   call validate_phase40(accepted%phase,ssnow,slw)
   balance=u+phase_stock40(accepted%phase)-accepted%soil_origin-accepted%snow_origin-accepted%soil_external-accepted%snow_external
   if(.not.ieee_is_finite(balance).or.abs(balance)>real(E08_ENERGY_LIMIT,real128))error stop 'E40 imported full origin ledger'
  else
   accepted%phase%water=pure_water31_state_t(10d0*slw,10d0*(ssnow-slw),initial_phase_t)
   accepted%phase%temperature_available=ssnow>0d0
   if(.not.accepted%phase%temperature_available)accepted%phase%water%temperature=0d0
   call validate_phase40(accepted%phase,ssnow,slw)
   accepted%ready=.true.;accepted%origin=t1900;accepted%clock=t1900
   accepted%snow=ssnow;accepted%liquid=slw;accepted%soil_origin=u;accepted%snow_origin=phase_stock40(accepted%phase)
   accepted%water=theta(1:numnod);accepted%temperature=tsoil(1:numnod)
  endif
 end subroutine
 subroutine physical_stock40(w,t,u)
  use mod_grid,only:numnod,dz,layer
  use variables,only:thetas
  use mod_soiltemperature,only:fquartz,fclay,forg
  real(real64),intent(in)::w(:),t(:)
  real(real128),intent(out)::u
  real(real64)::solid
  integer::j
  if(size(w)/=numnod.or.size(t)/=numnod)error stop 'E40 physical stock shape'
  if(any(.not.ieee_is_finite(w)).or.any(.not.ieee_is_finite(t)).or.any(t<0d0))error stop 'E40 warm soil domain'
  if(any(w<0d0).or.any(w>thetas(1:numnod)))error stop 'E40 soil water domain'
  u=0
  do j=1,numnod
   solid=fquartz(layer(j))*2.128d0+fclay(layer(j))*2.385d0+forg(layer(j))*2.496d0
   u=u+real(dz(j),real128)*(real(solid,real128)+real(4.18d0,real128)*real(w(j),real128)+ &
    real(.001212d0,real128)*(real(thetas(j),real128)-real(w(j),real128)))*real(t(j),real128)
  enddo
 end subroutine

 subroutine snow40(tsoil1,tav,epond,peva,empreva)
  use mod_snow,only:ssnow,slw,swsublim,gsnow,snrai,melt,subl
  use variables,only:t1900,pond,runon
  use mod_meteo,only:nraidt
  use mod_irrigation,only:nird
  real(real64),intent(in)::tsoil1,tav
  real(real64),intent(inout)::epond,peva,empreva
  integer::day,u
  character(128)::filename
  call configure40()
  if(.not.accepted%ready.or.pending)error stop 'E40 unseeded/duplicate phase day'
  if(t1900/=accepted%clock.or.ssnow/=accepted%snow.or.slw/=accepted%liquid)error stop 'E40 prior original phase/clock'
  day=accepted%days+1;if(day>size(heats))error stop 'E40 missing forcing day'
  if(day==diagnostic_late_day)call diagnostic_snapshot40('energy40-accepted-before.bin')
  if(any([pond,runon,nird]/=0d0))error stop 'E40 unsupported pond/irrigation/runon'
  if(any(.not.ieee_is_finite([gsnow,snrai,nraidt,peva,empreva,epond,tsoil1,tav])))error stop 'E40 nonfinite original forcing'
  if(min(gsnow,snrai,nraidt,peva,empreva,epond)<0d0)error stop 'E40 negative original forcing'
  ! Both original atmospheric rain routes are taken once by this explicit model.
  forcing=open_water33_forcing_t()
  forcing%snow=10d0*gsnow;forcing%rain=10d0*(snrai+nraidt)
  forcing%snow_t=snow_donor(day);forcing%rain_t=rain_donor(day)
  forcing%snow_t_known=snow_known(day);forcing%rain_t_known=rain_known(day)
  forcing%available=heat_known(day);forcing%owner='E40-immutable-forcing/'//binding
  forcing%heat=heats(day);forcing%retention=retention
  ! Only the declared original bare evaporation demand is served, without clips.
  if(accepted%phase%water%ice>0d0.and.swsublim==0)forcing%sublimation=10d0*peva
  ! Original bare Snow owns PEVA once; EPOND and EMPREVA are alternative
  ! receiver potentials, not additional exported water. Preserve observations.
  if(swsublim/=0)error stop 'E40 requires original potential sublimation selector0'
  if(accepted%phase%water%ice<=0d0.and.any([peva,empreva,epond]/=0d0)) &
   error stop 'E40 nonzero bare or liquid-only atmospheric demand has no owned receiver'
  write(filename,'(a,i0,a)')'energy40-original-demand-',day,'.txt'
  open(newunit=u,file=trim(filename),status='new',action='write')
  write(u,'(*(es26.17e3,1x))')peva,empreva,epond,gsnow,snrai,nraidt
  close(u)
  if(day==diagnostic_empty_heat_day)then
   if(accepted%phase%water%liquid/=0d0.or.accepted%phase%water%ice/=0d0.or. &
    forcing%snow/=0d0.or.forcing%rain/=0d0.or.forcing%heat/=0d0) &
    error stop 'E40 empty heat diagnostic requires actual empty dry zero-heat day'
   call diagnostic_snapshot40('energy40-empty-accepted-before.bin')
   ! Explicit TEST candidate; immutable declared heat array/binding is unchanged.
   forcing%heat=1d0;forcing%owner='E40-TEST-EMPTY-RECEIVER/'//binding
  endif
  call trial_open_water33(properties,accepted%phase,forcing,phase_trial)
  write(filename,'(a,i0,a)')'energy40-phase-',day,'.bin';call save(trim(filename),phase_trial)
  write(filename,'(a,i0,a)')'energy40-phase-input-',day,'.txt'
  open(newunit=u,file=trim(filename),status='new',action='write')
  write(u,'(*(es26.17e3,1x))')properties%ice_cp,properties%tmin,properties%tmax, &
   accepted%phase%water%liquid,accepted%phase%water%ice,accepted%phase%water%temperature, &
   forcing%snow,forcing%rain,forcing%snow_t,forcing%rain_t,forcing%heat,forcing%sublimation,forcing%retention
  close(u)
  if(.not.phase_trial%candidate_available)then
   if(day==diagnostic_empty_heat_day)call diagnostic_snapshot40('energy40-empty-accepted-after.bin')
   error stop 'E40 actual open phase refused'
  endif
  if(day==diagnostic_empty_heat_day)error stop 'E40 unexpected empty heat candidate'
  working_phase=phase_trial%candidate
  pending_snow=(phase_trial%candidate%water%liquid+phase_trial%candidate%water%ice)/10d0
  pending_liquid=phase_trial%candidate%water%liquid/10d0
  call validate_phase40(phase_trial%candidate,pending_snow,pending_liquid)
  ssnow=pending_snow;slw=pending_liquid;melt=phase_trial%liquid_export/10d0;subl=phase_trial%vapor_export/10d0
  if(accepted%phase%water%ice>0d0)then
   peva=0d0;empreva=0d0;epond=0d0
  else
   if(peva/=0d0)error stop 'E40 empty original surface evaporation not owned'
  endif
  pending=.true.;atmosphere_in=0;elapsed=0;soil_in=0;top_water=0;steps=0;top_energy=0;expected_clock=accepted%clock
  step_water=accepted%water;step_temperature=accepted%temperature
  call physical_stock40(step_water,step_temperature,soil_start)
 end subroutine
 subroutine route40()
  use mod_meteo,only:nraidt,epond,peva,empreva
  use mod_snow,only:gsnow,snrai,swsublim
  if(.not.pending)error stop 'E40 precipitation outside owned pending phase day'
  if(any(.not.ieee_is_finite([gsnow,snrai,nraidt,epond,peva,empreva])))error stop 'E40 interval forcing finite'
  if(min(gsnow,snrai,nraidt)<0d0)error stop 'E40 interval precipitation sign'
  ! Original Meteo(3) recreates NRaiDT at every interval. Check its actual
  ! gross forcing before removing this already-owned phase input each time.
  if(abs(10.0_real128*real(gsnow,real128)-real(forcing%snow,real128))>1e-12_real128) &
   error stop 'E40 interval snowfall forcing changed within declared day'
  if(abs(10.0_real128*(real(snrai,real128)+real(nraidt,real128))-real(forcing%rain,real128))>1e-12_real128) &
   error stop 'E40 interval rain forcing changed within declared day'
  if(swsublim/=0)error stop 'E40 interval potential sublimation selector changed'
  if(min(peva,empreva,epond)<0d0)error stop 'E40 interval demand sign'
  ! Original daily ETpot runs only when fl_update_meteo. Under selected
  ! SWMETDETAIL0 it stays cleared after snow40; only rain is recreated each
  ! interval. Any new demand means the declared daily ownership has changed.
  if(any([peva,empreva,epond]/=0d0))error stop 'E40 unexpected new interval demand after daily ownership'
  ! Same ownership as original Snow: remove all alternative receiver demands.
  peva=0d0;empreva=0d0;epond=0d0;nraidt=0d0
 end subroutine
 real(real64) function contact40(dt)result(g)
  real(real64),intent(in)::dt
  if(.not.pending.or..not.ieee_is_finite(dt).or.dt<=0d0)error stop 'E40 contact outside pending trial'
  g=dt*contact_rate
 end function
 real(real64) function top_donor40()result(t)
  if(.not.pending.or..not.phase_trial%export_available)error stop 'E40 top donor outside owned phase trial'
  t=phase_trial%liquid_export_t
 end function
 subroutine solve40(r,result,dt)
  use atmosphere_interface,only:tav
  type(soil_energy08_request_t),intent(inout)::r
  type(soil_energy08_result_t),intent(out)::result
  real(real64),intent(in)::dt
  type(atmosphere_phase_soil39_result_t)::trial
  type(atmosphere39_forcing_t)::f
  result=soil_energy08_result_t()
  if(.not.pending)then
   result%status=4001;return
  endif
  if(.not.ieee_is_finite(dt).or.dt<=0d0.or..not.ieee_is_finite(tav))then
   result%status=4002;return
  endif
  ! This model has no empty/bare receiver; never silently erase radiation.
  if(working_phase%water%liquid==0d0.and.working_phase%water%ice==0d0)then
   result%status=4008;return
  endif
  f=daily_atmosphere
  f%shortwave_j_m2=f%shortwave_j_m2*dt;f%longwave_down_j_m2=f%longwave_down_j_m2*dt
  f%duration_seconds=86400d0*dt;f%air_contact_j_m2_K=f%air_contact_j_m2_K*dt;f%air_temperature_c=tav
  ! Refused prospective work cannot erase the last published pending cache.
  call trial_atmosphere_phase_soil39(r,properties,working_phase%water,f,contact40(dt),trial)
  if(.not.trial%produced)then
   result%status=trial%status;return
  endif
  contact_trial=trial;phase_step_active=.true.;result=trial%soil
  r%contact(1)=contact40(dt);r%contact_t(1)=trial%contact_temperature_used
 end subroutine
 subroutine step40(r,result,clock,dt,status)
  use mod_snow,only:slw
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(in)::result
  real(real64),intent(in)::clock,dt
  integer,intent(out)::status
  real(real128)::u0,u1,q,internal,cw,cg,t,water,contact_soil,phase_change,qa
  type(open_water33_state_t)::phase_candidate
  real(real64)::expected_contact
  integer::j,n
  status=3401;if(.not.pending.or..not.result%produced)return
  if(.not.ieee_is_finite(dt).or.dt<=0d0.or..not.ieee_is_finite(clock))return
  n=size(step_water);if(size(r%water0)/=n.or.size(result%temperature)/=n)return
  status=3402;if(any(r%water0/=step_water).or.any(r%temperature0/=step_temperature))return
  status=3403;if(clock/=expected_clock)return
  status=3404;if(elapsed+real(dt,real128)>1+128*epsilon(dt))return
  status=3405
  expected_contact=0d0
  if(phase_step_active)expected_contact=contact40(dt)
  if(any(r%heat_into/=0d0).or.r%contact(1)/=expected_contact.or.r%water_boundary_t(1)/=top_donor40())return
  if(phase_step_active)then
   if(.not.contact_trial%produced.or.r%contact_t(1)/=contact_trial%contact_temperature_used)return
   if(any(result%temperature/=contact_trial%soil%temperature))return
  else
   if(working_phase%water%liquid/=0d0.or.working_phase%water%ice/=0d0.or.working_phase%temperature_available)return
  endif
  if(.not.ieee_is_finite(r%contact(2)).or.r%contact(2)<=0d0.or..not.ieee_is_finite(r%contact_t(2)))return
  if(any(r%gas_face/=0d0).or.r%water_face(1)<0d0)return
  if(any(.not.ieee_is_finite(result%temperature)))return
  call physical_stock40(r%water0,r%temperature0,u0);call physical_stock40(r%water1,result%temperature,u1)
  cw=real(4.18d0,real128);cg=real(.001212d0,real128)
  t=real(result%temperature(n),real128)
  if(r%water_face(n+1)<0d0)t=real(r%water_boundary_t(2),real128)
  q=-cw*real(r%water_face(n+1),real128)*t
  ! Signed actual prescribed lower-temperature heat is true exterior energy.
  q=q+real(r%contact(2),real128)*(real(r%contact_t(2),real128)-real(result%temperature(n),real128))
  do j=1,n
   t=real(result%temperature(j),real128)
   q=q-(cw*real(r%water_out(j),real128)+cg*real(r%gas_out(j),real128))*t
   if(r%water_in(j)>0d0)q=q+cw*real(r%water_in(j),real128)*real(r%water_source_t(j),real128)
   if(r%gas_in(j)>0d0)q=q+cg*real(r%gas_in(j),real128)*real(r%gas_source_t(j),real128)
  enddo
  water=real(r%water_face(1),real128);internal=cw*water*real(r%water_boundary_t(1),real128)
  status=3406
  if(.not.ieee_is_finite(q).or..not.ieee_is_finite(internal))return
  contact_soil=real(r%contact(1),real128)*(real(r%contact_t(1),real128)-real(result%temperature(1),real128))
  phase_candidate=working_phase
  if(phase_step_active)phase_candidate%water=contact_trial%phase%candidate
  phase_change=phase_stock40(phase_candidate)-phase_stock40(working_phase)
  qa=real(contact_trial%external_phase_heat_j_m2,real128)/10000
  if(abs(u1-u0-q-internal-contact_soil)>real(E08_ENERGY_LIMIT,real128))return
  if(abs(phase_change+contact_soil-qa)>real(E08_ENERGY_LIMIT,real128))return
  if(abs(u1-u0+phase_change-q-internal-qa)>real(E08_ENERGY_LIMIT,real128))return
  if(contact_trace==0)open(newunit=contact_trace,file='energy40-contact-steps.txt',status='new',action='write')
  write(contact_trace,'(a,2(1x,i0),*(1x,es26.17e3))')'E40_CONTACT_STEP',steps+1,merge(1,0,phase_step_active),clock,dt, &
   working_phase%water%liquid,working_phase%water%ice,working_phase%water%temperature, &
   phase_candidate%water%liquid,phase_candidate%water%ice,phase_candidate%water%temperature, &
   r%contact(1),r%contact_t(1),contact_trial%contact_into_phase_j_m2, &
   contact_trial%heat_rounding_residual_j_m2,contact_trial%contact_law_residual_j_m2, &
   contact_trial%external_phase_heat_j_m2,contact_trial%absorbed_shortwave_j_m2,contact_trial%absorbed_longwave_j_m2, &
   contact_trial%outgoing_longwave_j_m2,contact_trial%sensible_air_j_m2,contact_trial%atmosphere_law_residual_j_m2
  flush(contact_trace)
  if(phase_trace==0)open(newunit=phase_trace,file='energy40-phase-intervals.bin',access='stream',form='unformatted',status='new',action='write')
  call save_phase(phase_trace,contact_trial%phase);flush(phase_trace)
  working_phase=phase_candidate;atmosphere_in=atmosphere_in+qa
  ! Closed within-day phase conversion is retained until next DAILY drainage.
  slw=working_phase%water%liquid/10d0;pending_liquid=slw
  elapsed=elapsed+real(dt,real128);soil_in=soil_in+q;top_water=top_water+water;top_energy=top_energy+internal;steps=steps+1
  expected_clock=clock+dt;step_water=r%water1;step_temperature=result%temperature;status=0
 end subroutine
 subroutine finish40(clock)
  use mod_snow,only:ssnow,slw
  use mod_grid,only:numnod
  use mod_soiltemperature,only:tsoil
  use variables,only:theta,pond,runots
  real(real64),intent(in)::clock
  type(accepted40_t)::candidate
  real(real128)::soil_final,phase_final,phase_external,incoming,vapor,day_residual,period_residual,qjoin,qcheck
  if(.not.pending.or.steps<1)error stop 'E40 missing actual daily work'
  if(clock/=accepted%clock+1d0.or.abs(elapsed-1)>128*epsilon(1d0))error stop 'E40 actual day clock/duration'
  if(ssnow/=pending_snow.or.slw/=pending_liquid)error stop 'E40 final original phase join'
  if(any(theta(1:numnod)/=step_water).or.any(tsoil(1:numnod)/=step_temperature))error stop 'E40 final actual soil join'
  if(pond/=0d0.or.runots/=0d0)error stop 'E40 pond/runoff not admitted'
  if(abs(top_water-real(phase_trial%liquid_export,real128)/10)>1e-12_real128)error stop 'E40 liquid delivered once'
  qjoin=real(phase_trial%liquid_export,real128)*4180*real(phase_trial%liquid_export_t,real128)/10000
  if(abs(top_energy-qjoin)>real(E08_ENERGY_LIMIT,real128))error stop 'E40 actual outgoing/incoming enthalpy join'
  call physical_stock40(step_water,step_temperature,soil_final);phase_final=phase_stock40(working_phase)
  incoming=0
  if(forcing%snow>0d0)incoming=incoming+real(forcing%snow,real128)* &
   (-333580+real(properties%ice_cp,real128)*real(forcing%snow_t,real128))
  if(forcing%rain>0d0)incoming=incoming+real(forcing%rain,real128)*4180*real(forcing%rain_t,real128)
  vapor=real(phase_trial%vapor_export,real128)*(2501000+1819*real(phase_trial%vapor_export_t,real128))
  phase_external=(incoming+real(forcing%heat,real128)-vapor)/10000+atmosphere_in
  qcheck=phase_external
  ! Explicit test-only disturbance at the actual post-soil compound gate.
  ! Immutable forcing and all accepted/native state remain untouched.
  if(accepted%days+1==diagnostic_late_day)qcheck=qcheck+1.0_real128/10000
  day_residual=(soil_final-soil_start)+(phase_final-phase_stock40(accepted%phase))-soil_in-qcheck
  period_residual=soil_final+phase_final-accepted%soil_origin-accepted%snow_origin &
   -accepted%soil_external-soil_in-accepted%snow_external-qcheck
  if(trace==0)open(newunit=trace,file='energy40-days.txt',status='new',action='write')
  write(trace,'(a,2(1x,i0),*(1x,es46.35e4))')'E40_OBSERVED_DAY',accepted%days+1,steps,clock, &
   accepted%snow,accepted%liquid,ssnow,slw,real(top_water,real64),real(elapsed,real64), &
   phase_trial%liquid_export,phase_trial%liquid_export_t,phase_trial%vapor_export,phase_trial%vapor_export_t
  write(trace,'(a,*(1x,es46.35e4))')'E40_INVENTORY',soil_start,soil_final,phase_stock40(accepted%phase),phase_final, &
   soil_in,phase_external,top_energy,qjoin,day_residual,period_residual,accepted%soil_origin,accepted%snow_origin
  flush(trace)
  if(.not.ieee_is_finite(day_residual).or..not.ieee_is_finite(period_residual))error stop 'E40 nonfinite full balance'
  if(max(abs(day_residual),abs(period_residual))>real(E08_ENERGY_LIMIT,real128))then
   if(accepted%days+1==diagnostic_late_day)call diagnostic_snapshot40('energy40-accepted-after.bin')
   error stop 'E40 late full daily/period energy refusal after actual thermal work'
  endif
  candidate=accepted;candidate%days=candidate%days+1;candidate%clock=clock
  candidate%snow=ssnow;candidate%liquid=slw;candidate%water=step_water;candidate%temperature=step_temperature
  candidate%phase=working_phase
  candidate%soil_external=candidate%soil_external+soil_in;candidate%snow_external=candidate%snow_external+phase_external
  accepted=candidate;pending=.false.
 end subroutine
 logical function pending_native_probe40()result(selected)
  selected=pending.and.accepted%days+1==diagnostic_pending_day
 end function
 subroutine precheck_native40(clock)
  real(real64),intent(in)::clock
  if(.not.accepted%ready.or.pending.or.accepted%clock/=clock)error stop 'E40 native requires closed accepted day before opening writer'
 end subroutine
 subroutine write_owner40(unit,a)
  integer,intent(in)::unit
  type(accepted40_t),intent(in)::a
  integer::available
  available=merge(1,0,a%phase%temperature_available)
  write(unit)'S5SE4001',binding,size(a%water),a%days,a%origin,a%clock,a%snow,a%liquid, &
   a%soil_origin,a%snow_origin,a%soil_external,a%snow_external, &
   a%phase%water%liquid,a%phase%water%ice,a%phase%water%temperature,available
  write(unit)a%water,a%temperature
 end subroutine
 subroutine diagnostic_snapshot40(filename)
  character(*),intent(in)::filename
  integer::unit
  open(newunit=unit,file=filename,status='new',access='stream',form='unformatted',action='write')
  call write_owner40(unit,accepted);close(unit)
 end subroutine
 subroutine native40(unit,restoring,clock)
  integer,intent(in)::unit
  logical,intent(in)::restoring
  real(real64),intent(in)::clock
  type(accepted40_t)::candidate
  integer::ios,n,available
  character(64)::stored_binding
  character(8)::magic
  call configure40()
  if(restoring)then
   ! Parse and validate an isolated candidate; no accepted state changes until
   ! every shape, identity, finite, caloric and exact original/phase join passes.
   read(unit,iostat=ios)magic,stored_binding,n,candidate%days,candidate%origin,candidate%clock, &
    candidate%snow,candidate%liquid,candidate%soil_origin,candidate%snow_origin,candidate%soil_external,candidate%snow_external, &
    candidate%phase%water%liquid,candidate%phase%water%ice,candidate%phase%water%temperature,available
   if(ios/=0)error stop 'E40 incomplete native owner'
   if(magic/='S5SE4001'.or.stored_binding/=binding.or.n<1.or.n>1000)error stop 'E40 foreign native owner'
   if(available<0.or.available>1)error stop 'E40 invalid native temperature availability'
   candidate%phase%temperature_available=available==1
   if(any(.not.ieee_is_finite([candidate%origin,candidate%clock,candidate%snow,candidate%liquid])))error stop 'E40 native finite'
   if(candidate%clock/=clock.or.candidate%days<0.or.candidate%days>size(heats))error stop 'E40 native clock/day'
   if(candidate%origin+candidate%days/=clock)error stop 'E40 native origin'
   if(any(.not.ieee_is_finite([candidate%soil_origin,candidate%snow_origin,candidate%soil_external,candidate%snow_external]))) &
    error stop 'E40 native finite origin ledger'
   call validate_phase40(candidate%phase,candidate%snow,candidate%liquid)
   allocate(candidate%water(n),candidate%temperature(n))
   read(unit,iostat=ios)candidate%water,candidate%temperature
   if(ios/=0)error stop 'E40 incomplete native actual physical snapshot'
   if(any(.not.ieee_is_finite(candidate%water)).or.any(.not.ieee_is_finite(candidate%temperature)))error stop 'E40 native physical finite'
   if(any(candidate%water<0d0).or.any(candidate%temperature<0d0))error stop 'E40 native physical domain'
   candidate%ready=.true.;accepted=candidate;pending=.false.
  else
   call precheck_native40(clock);call write_owner40(unit,accepted)
  endif
 end subroutine
end module
