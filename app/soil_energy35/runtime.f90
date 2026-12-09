! New explicit open-phase / original-water / warm E08 soil application owner.
! Original empirical Snow and B1/default release are not patched or relabelled.
module mod_open_snow_energy35
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_open_water_phase33
 use mod_pure_water_phase31
 use mod_soil_energy08
 use mod_open_phase35_observer,only:save
 implicit none
 private
 public::seed35,snow35,route35,step35,finish35,native35,precheck_native35,pending_native_probe35,contact35,top_donor35
 type accepted35_t
  logical::ready=.false.
  integer::days=0
  real(real64)::origin=0,clock=0,snow=0,liquid=0
  real(real128)::soil_origin=0,snow_origin=0,soil_external=0,snow_external=0
  real(real64),allocatable::water(:),temperature(:)
  type(open_water33_state_t)::phase
 end type
 type(accepted35_t),save::accepted
 logical,save::configured=.false.,pending=.false.,first_route_cleared=.false.
 character(64),save::binding=''
 real(real64),save::initial_phase_t=0,retention=0
 real(real64),allocatable,save::heats(:),snow_donor(:),rain_donor(:)
 logical,allocatable,save::heat_known(:),snow_known(:),rain_known(:)
 type(pure_water31_properties_t),save::properties
 type(open_water33_forcing_t),save::forcing
 type(open_water33_result_t),save::phase_trial
 real(real128),save::elapsed=0,soil_in=0,top_water=0,soil_start=0,top_energy=0
 real(real64),save::expected_clock=0,pending_snow=0,pending_liquid=0
 real(real64),allocatable,save::step_water(:),step_temperature(:)
 integer,save::steps=0,trace=0,diagnostic_late_day=0,diagnostic_pending_day=0
 contains
 subroutine configure35()
  character(2048)::path
  character(128)::header
  integer::u,ios,mode,n,j,day,hk,sk,rk
  real(real64)::donors(6),reservoirs(2),reserved,contact
  if(configured)return
  call get_environment_variable('SWAP5_ENERGY35_BINDING',binding,status=ios)
  if(ios/=0.or.len_trim(binding)/=64)error stop 'E35 immutable runtime binding required'
  do j=1,64
   if(index('0123456789abcdef',binding(j:j))==0)error stop 'E35 invalid binding'
  enddo
  call get_environment_variable('SWAP5_ENERGY35_CONFIG',path,status=ios)
  if(ios/=0.or.len_trim(path)==0)error stop 'E35 independent forcing required'
  open(newunit=u,file=trim(path),status='old',action='read',iostat=ios)
  if(ios/=0)error stop 'E35 forcing unavailable'
  read(u,'(a)',iostat=ios)header
  if(ios/=0.or.trim(header)/='ENERGY35_OPEN_PHASE_WARM_SOIL_V1')error stop 'E35 forcing model'
  read(u,*,iostat=ios)mode
  if(ios/=0.or.mode/=0)error stop 'E35 explicit boundary mode0 required'
  read(u,*,iostat=ios)donors
  if(ios/=0.or.any(.not.ieee_is_finite(donors)).or.donors(1)/=0d0)error stop 'E35 liquid donors'
  read(u,*,iostat=ios)reservoirs
  if(ios/=0.or.any(.not.ieee_is_finite(reservoirs)))error stop 'E35 reservoirs'
  read(u,*,iostat=ios)reserved
  if(ios/=0.or.reserved/=0d0)error stop 'E35 reserved contact must be zero'
  read(u,*,iostat=ios)properties%ice_cp,properties%tmin,properties%tmax
  if(ios/=0)error stop 'E35 caloric properties'
  read(u,'(a)',iostat=ios)properties%owner
  if(ios/=0.or.len_trim(properties%owner)==0)error stop 'E35 property provenance'
  properties%available=.true.
  read(u,*,iostat=ios)initial_phase_t,retention
  if(ios/=0.or.any(.not.ieee_is_finite([initial_phase_t,retention])))error stop 'E35 initial phase/retention'
  if(retention<0d0.or.retention>1d0)error stop 'E35 retention domain'
  read(u,*,iostat=ios)n
  if(ios/=0.or.n<1.or.n>366)error stop 'E35 forcing days'
  allocate(heats(n),snow_donor(n),rain_donor(n),heat_known(n),snow_known(n),rain_known(n))
  do j=1,n
   read(u,*,iostat=ios)day,heats(j),snow_donor(j),rain_donor(j),hk,sk,rk,contact
   if(ios/=0.or.day/=j)error stop 'E35 incomplete forcing calendar'
   if(.not.ieee_is_finite(heats(j)).or.contact/=0d0)error stop 'E35 independent heat/zero contact'
   if(min(hk,sk,rk)<0.or.max(hk,sk,rk)>1)error stop 'E35 availability flags'
   heat_known(j)=hk==1;snow_known(j)=sk==1;rain_known(j)=rk==1
  enddo
  read(u,'(a)',iostat=ios)header
  if(.not.is_iostat_end(ios))error stop 'E35 trailing forcing'
  close(u);configured=.true.
  call diagnostic_env35('SWAP5_ENERGY35_PROBE_LATE_DAY',diagnostic_late_day,n)
  call diagnostic_env35('SWAP5_ENERGY35_PROBE_PENDING_DAY',diagnostic_pending_day,n)
 end subroutine
 subroutine diagnostic_env35(name,day,n)
  character(*),intent(in)::name
  integer,intent(out)::day
  integer,intent(in)::n
  character(128)::body
  integer::ios
  day=0;call get_environment_variable(name,body,status=ios)
  if(ios/=0.or.len_trim(body)==0)return
  read(body,*,iostat=ios)day
  if(ios/=0.or.day<1.or.day>n)error stop 'E35 invalid diagnostic day'
 end subroutine
 real(real128) function phase_stock35(s)result(u)
  type(open_water33_state_t),intent(in)::s
  u=real(s%water%liquid,real128)*4180*real(s%water%temperature,real128) &
   +real(s%water%ice,real128)*(-333580+real(properties%ice_cp,real128)*real(s%water%temperature,real128))
  u=u/10000
 end function
 subroutine validate_phase35(s,snow,liquid)
  type(open_water33_state_t),intent(in)::s
  real(real64),intent(in)::snow,liquid
  type(pure_water31_result_t)::r
  if(any(.not.ieee_is_finite([s%water%liquid,s%water%ice,s%water%temperature,snow,liquid])))error stop 'E35 phase finite'
  if(min(s%water%liquid,s%water%ice,snow,liquid)<0d0.or.liquid>snow)error stop 'E35 phase mass domain'
  if(abs(real(10d0,real128)*real(snow,real128)-real(s%water%liquid,real128)-real(s%water%ice,real128))>1e-12_real128) &
   error stop 'E35 original total/phase mass join'
  if(abs(real(10d0,real128)*real(liquid,real128)-real(s%water%liquid,real128))>1e-12_real128)error stop 'E35 liquid/phase mass join'
  if(s%water%liquid==0d0.and.s%water%ice==0d0)then
   if(s%temperature_available.or.s%water%temperature/=0d0)error stop 'E35 empty phase temperature'
  else
   if(.not.s%temperature_available)error stop 'E35 missing active phase temperature'
   call trial_pure_water31(properties,s%water,0d0,.true.,r)
   if(.not.r%candidate_available)error stop 'E35 non-equilibrium native phase'
  endif
 end subroutine
 subroutine seed35()
  use mod_grid,only:numnod
  use mod_snow,only:ssnow,slw
  use mod_soiltemperature,only:tsoil
  use variables,only:theta,t1900
  real(real128)::u,balance
  call configure35();call physical_stock35(theta(1:numnod),tsoil(1:numnod),u)
  if(accepted%ready)then
   if(pending.or.accepted%clock/=t1900.or.accepted%snow/=ssnow.or.accepted%liquid/=slw)error stop 'E35 imported physical clock/Snow'
   if(size(accepted%water)/=numnod)error stop 'E35 imported shape'
   if(any(accepted%water/=theta(1:numnod)).or.any(accepted%temperature/=tsoil(1:numnod)))error stop 'E35 imported actual soil'
   call validate_phase35(accepted%phase,ssnow,slw)
   balance=u+phase_stock35(accepted%phase)-accepted%soil_origin-accepted%snow_origin-accepted%soil_external-accepted%snow_external
   if(.not.ieee_is_finite(balance).or.abs(balance)>real(E08_ENERGY_LIMIT,real128))error stop 'E35 imported full origin ledger'
  else
   accepted%phase%water=pure_water31_state_t(10d0*slw,10d0*(ssnow-slw),initial_phase_t)
   accepted%phase%temperature_available=ssnow>0d0
   if(.not.accepted%phase%temperature_available)accepted%phase%water%temperature=0d0
   call validate_phase35(accepted%phase,ssnow,slw)
   accepted%ready=.true.;accepted%origin=t1900;accepted%clock=t1900
   accepted%snow=ssnow;accepted%liquid=slw;accepted%soil_origin=u;accepted%snow_origin=phase_stock35(accepted%phase)
   accepted%water=theta(1:numnod);accepted%temperature=tsoil(1:numnod)
  endif
 end subroutine
 subroutine physical_stock35(w,t,u)
  use mod_grid,only:numnod,dz,layer
  use variables,only:thetas
  use mod_soiltemperature,only:fquartz,fclay,forg
  real(real64),intent(in)::w(:),t(:)
  real(real128),intent(out)::u
  real(real64)::solid
  integer::j
  if(size(w)/=numnod.or.size(t)/=numnod)error stop 'E35 physical stock shape'
  if(any(.not.ieee_is_finite(w)).or.any(.not.ieee_is_finite(t)).or.any(t<0d0))error stop 'E35 warm soil domain'
  if(any(w<0d0).or.any(w>thetas(1:numnod)))error stop 'E35 soil water domain'
  u=0
  do j=1,numnod
   solid=fquartz(layer(j))*2.128d0+fclay(layer(j))*2.385d0+forg(layer(j))*2.496d0
   u=u+real(dz(j),real128)*(real(solid,real128)+real(4.18d0,real128)*real(w(j),real128)+ &
    real(.001212d0,real128)*(real(thetas(j),real128)-real(w(j),real128)))*real(t(j),real128)
  enddo
 end subroutine

 subroutine snow35(tsoil1,tav,epond,peva,empreva)
  use mod_snow,only:ssnow,slw,swsublim,gsnow,snrai,melt,subl
  use variables,only:t1900,pond,runon
  use mod_meteo,only:nraidt
  use mod_irrigation,only:nird
  real(real64),intent(in)::tsoil1,tav
  real(real64),intent(inout)::epond,peva,empreva
  integer::day,u
  character(128)::filename
  call configure35()
  if(.not.accepted%ready.or.pending)error stop 'E35 unseeded/duplicate phase day'
  if(t1900/=accepted%clock.or.ssnow/=accepted%snow.or.slw/=accepted%liquid)error stop 'E35 prior original phase/clock'
  day=accepted%days+1;if(day>size(heats))error stop 'E35 missing forcing day'
  if(day==diagnostic_late_day)call diagnostic_snapshot35('energy35-accepted-before.bin')
  if(any([pond,runon,nird]/=0d0))error stop 'E35 unsupported pond/irrigation/runon'
  if(any(.not.ieee_is_finite([gsnow,snrai,nraidt,peva,empreva,epond,tsoil1,tav])))error stop 'E35 nonfinite original forcing'
  if(min(gsnow,snrai,nraidt,peva,empreva,epond)<0d0)error stop 'E35 negative original forcing'
  ! Both original atmospheric rain routes are taken once by this explicit model.
  forcing=open_water33_forcing_t()
  forcing%snow=10d0*gsnow;forcing%rain=10d0*(snrai+nraidt)
  forcing%snow_t=snow_donor(day);forcing%rain_t=rain_donor(day)
  forcing%snow_t_known=snow_known(day);forcing%rain_t_known=rain_known(day)
  forcing%available=heat_known(day);forcing%owner='E35-immutable-forcing/'//binding
  forcing%heat=heats(day);forcing%retention=retention
  ! Only the declared original bare evaporation demand is served, without clips.
  if(accepted%phase%water%ice>0d0.and.swsublim==0)forcing%sublimation=10d0*peva
  ! Original bare Snow owns PEVA once; EPOND and EMPREVA are alternative
  ! receiver potentials, not additional exported water. Preserve observations.
  if(accepted%phase%water%ice<=0d0.or.swsublim/=0)error stop 'E35 requires cold positive Snow with original potential sublimation'
  write(filename,'(a,i0,a)')'energy35-original-demand-',day,'.txt'
  open(newunit=u,file=trim(filename),status='new',action='write')
  write(u,'(*(es26.17e3,1x))')peva,empreva,epond,gsnow,snrai,nraidt
  close(u)
  call trial_open_water33(properties,accepted%phase,forcing,phase_trial)
  write(filename,'(a,i0,a)')'energy35-phase-',day,'.bin';call save(trim(filename),phase_trial)
  if(.not.phase_trial%candidate_available)error stop 'E35 actual open phase refused'
  write(filename,'(a,i0,a)')'energy35-phase-input-',day,'.txt'
  open(newunit=u,file=trim(filename),status='new',action='write')
  write(u,'(*(es26.17e3,1x))')properties%ice_cp,properties%tmin,properties%tmax, &
   accepted%phase%water%liquid,accepted%phase%water%ice,accepted%phase%water%temperature, &
   forcing%snow,forcing%rain,forcing%snow_t,forcing%rain_t,forcing%heat,forcing%sublimation,forcing%retention
  close(u)
  pending_snow=(phase_trial%candidate%water%liquid+phase_trial%candidate%water%ice)/10d0
  pending_liquid=phase_trial%candidate%water%liquid/10d0
  call validate_phase35(phase_trial%candidate,pending_snow,pending_liquid)
  ssnow=pending_snow;slw=pending_liquid;melt=phase_trial%liquid_export/10d0;subl=phase_trial%vapor_export/10d0
  if(accepted%phase%water%ice>0d0)then
   peva=0d0;empreva=0d0;epond=0d0
  else
   if(peva/=0d0)error stop 'E35 empty original surface evaporation not owned'
  endif
  pending=.true.;first_route_cleared=.true.;elapsed=0;soil_in=0;top_water=0;steps=0;top_energy=0;expected_clock=accepted%clock
  step_water=accepted%water;step_temperature=accepted%temperature
  call physical_stock35(step_water,step_temperature,soil_start)
 end subroutine
 subroutine route35()
  use mod_meteo,only:nraidt,epond,peva,empreva
  use mod_snow,only:gsnow,snrai,swsublim
  if(.not.pending)error stop 'E35 precipitation outside owned pending phase day'
  if(any(.not.ieee_is_finite([gsnow,snrai,nraidt,epond,peva,empreva])))error stop 'E35 interval forcing finite'
  if(min(gsnow,snrai,nraidt)<0d0)error stop 'E35 interval precipitation sign'
  ! Original Meteo(3) recreates NRaiDT at every interval. Check its actual
  ! gross forcing before removing this already-owned phase input each time.
  if(abs(10.0_real128*real(gsnow,real128)-real(forcing%snow,real128))>1e-12_real128) &
   error stop 'E35 interval snowfall forcing changed within declared day'
  if(abs(10.0_real128*(real(snrai,real128)+real(nraidt,real128))-real(forcing%rain,real128))>1e-12_real128) &
   error stop 'E35 interval rain forcing changed within declared day'
  if(.not.(accepted%phase%water%ice>0d0.and.swsublim==0))error stop 'E35 interval sublimation receiver unavailable'
  if(min(peva,empreva,epond)<0d0)error stop 'E35 interval demand sign'
  if(first_route_cleared)then
   ! First route immediately follows snow35, which has already consumed and
   ! cleared these same actual Meteo3 demands. Later intervals recreate them.
   if(any([peva,empreva,epond]/=0d0))error stop 'E35 first owned demand not cleared'
   first_route_cleared=.false.
  else
   if(abs(10.0_real128*real(peva,real128)-real(forcing%sublimation,real128))>1e-12_real128) &
    error stop 'E35 interval original sublimation demand changed'
  endif
  ! Same ownership as original Snow: remove all alternative receiver demands.
  peva=0d0;empreva=0d0;epond=0d0;nraidt=0d0
 end subroutine
 real(real64) function contact35(dt)result(g)
  real(real64),intent(in)::dt
  if(.not.pending.or..not.ieee_is_finite(dt).or.dt<=0d0)error stop 'E35 contact outside pending trial'
  g=0d0
 end function
 real(real64) function top_donor35()result(t)
  if(.not.pending.or..not.phase_trial%export_available)error stop 'E35 top donor outside owned phase trial'
  t=phase_trial%liquid_export_t
 end function
 subroutine step35(r,result,clock,dt,status)
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(in)::result
  real(real64),intent(in)::clock,dt
  integer,intent(out)::status
  real(real128)::u0,u1,q,internal,cw,cg,t,water
  integer::j,n
  status=3401;if(.not.pending.or..not.result%produced)return
  if(.not.ieee_is_finite(dt).or.dt<=0d0.or..not.ieee_is_finite(clock))return
  n=size(step_water);if(size(r%water0)/=n.or.size(result%temperature)/=n)return
  status=3402;if(any(r%water0/=step_water).or.any(r%temperature0/=step_temperature))return
  status=3403;if(clock/=expected_clock)return
  status=3404;if(elapsed+real(dt,real128)>1+128*epsilon(dt))return
  status=3405
  if(any(r%heat_into/=0d0).or.r%contact(1)/=0d0.or.r%water_boundary_t(1)/=top_donor35())return
  if(.not.ieee_is_finite(r%contact(2)).or.r%contact(2)<=0d0.or..not.ieee_is_finite(r%contact_t(2)))return
  if(any(r%gas_face/=0d0).or.r%water_face(1)<0d0)return
  if(any(.not.ieee_is_finite(result%temperature)))return
  call physical_stock35(r%water0,r%temperature0,u0);call physical_stock35(r%water1,result%temperature,u1)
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
  if(abs(u1-u0-q-internal)>real(E08_ENERGY_LIMIT,real128))return
  elapsed=elapsed+real(dt,real128);soil_in=soil_in+q;top_water=top_water+water;top_energy=top_energy+internal;steps=steps+1
  expected_clock=clock+dt;step_water=r%water1;step_temperature=result%temperature;status=0
 end subroutine
 subroutine finish35(clock)
  use mod_snow,only:ssnow,slw
  use mod_grid,only:numnod
  use mod_soiltemperature,only:tsoil
  use variables,only:theta,pond,runots
  real(real64),intent(in)::clock
  type(accepted35_t)::candidate
  real(real128)::soil_final,phase_final,phase_external,incoming,vapor,day_residual,period_residual,qjoin,qcheck
  if(.not.pending.or.steps<1)error stop 'E35 missing actual daily work'
  if(clock/=accepted%clock+1d0.or.abs(elapsed-1)>128*epsilon(1d0))error stop 'E35 actual day clock/duration'
  if(ssnow/=pending_snow.or.slw/=pending_liquid)error stop 'E35 final original phase join'
  if(any(theta(1:numnod)/=step_water).or.any(tsoil(1:numnod)/=step_temperature))error stop 'E35 final actual soil join'
  if(pond/=0d0.or.runots/=0d0)error stop 'E35 pond/runoff not admitted'
  if(abs(top_water-real(phase_trial%liquid_export,real128)/10)>1e-12_real128)error stop 'E35 liquid delivered once'
  qjoin=real(phase_trial%liquid_export,real128)*4180*real(phase_trial%liquid_export_t,real128)/10000
  if(abs(top_energy-qjoin)>real(E08_ENERGY_LIMIT,real128))error stop 'E35 actual outgoing/incoming enthalpy join'
  call physical_stock35(step_water,step_temperature,soil_final);phase_final=phase_stock35(phase_trial%candidate)
  incoming=0
  if(forcing%snow>0d0)incoming=incoming+real(forcing%snow,real128)* &
   (-333580+real(properties%ice_cp,real128)*real(forcing%snow_t,real128))
  if(forcing%rain>0d0)incoming=incoming+real(forcing%rain,real128)*4180*real(forcing%rain_t,real128)
  vapor=real(phase_trial%vapor_export,real128)*(2501000+1819*real(phase_trial%vapor_export_t,real128))
  phase_external=(incoming+real(forcing%heat,real128)-vapor)/10000
  qcheck=phase_external
  ! Explicit test-only disturbance at the actual post-soil compound gate.
  ! Immutable forcing and all accepted/native state remain untouched.
  if(accepted%days+1==diagnostic_late_day)qcheck=qcheck+1.0_real128/10000
  day_residual=(soil_final-soil_start)+(phase_final-phase_stock35(accepted%phase))-soil_in-qcheck
  period_residual=soil_final+phase_final-accepted%soil_origin-accepted%snow_origin &
   -accepted%soil_external-soil_in-accepted%snow_external-qcheck
  if(trace==0)open(newunit=trace,file='energy35-days.txt',status='new',action='write')
  write(trace,'(a,2(1x,i0),*(1x,es46.35e4))')'E35_OBSERVED_DAY',accepted%days+1,steps,clock, &
   accepted%snow,accepted%liquid,ssnow,slw,real(top_water,real64),real(elapsed,real64), &
   phase_trial%liquid_export,phase_trial%liquid_export_t,phase_trial%vapor_export,phase_trial%vapor_export_t
  write(trace,'(a,*(1x,es46.35e4))')'E35_INVENTORY',soil_start,soil_final,phase_stock35(accepted%phase),phase_final, &
   soil_in,phase_external,top_energy,qjoin,day_residual,period_residual,accepted%soil_origin,accepted%snow_origin
  flush(trace)
  if(.not.ieee_is_finite(day_residual).or..not.ieee_is_finite(period_residual))error stop 'E35 nonfinite full balance'
  if(max(abs(day_residual),abs(period_residual))>real(E08_ENERGY_LIMIT,real128))then
   if(accepted%days+1==diagnostic_late_day)call diagnostic_snapshot35('energy35-accepted-after.bin')
   error stop 'E35 late full daily/period energy refusal after actual thermal work'
  endif
  candidate=accepted;candidate%days=candidate%days+1;candidate%clock=clock
  candidate%snow=ssnow;candidate%liquid=slw;candidate%water=step_water;candidate%temperature=step_temperature
  candidate%phase=phase_trial%candidate
  candidate%soil_external=candidate%soil_external+soil_in;candidate%snow_external=candidate%snow_external+phase_external
  accepted=candidate;pending=.false.
 end subroutine
 logical function pending_native_probe35()result(selected)
  selected=pending.and.accepted%days+1==diagnostic_pending_day
 end function
 subroutine precheck_native35(clock)
  real(real64),intent(in)::clock
  if(.not.accepted%ready.or.pending.or.accepted%clock/=clock)error stop 'E35 native requires closed accepted day before opening writer'
 end subroutine
 subroutine write_owner35(unit,a)
  integer,intent(in)::unit
  type(accepted35_t),intent(in)::a
  integer::available
  available=merge(1,0,a%phase%temperature_available)
  write(unit)'S5SE3501',binding,size(a%water),a%days,a%origin,a%clock,a%snow,a%liquid, &
   a%soil_origin,a%snow_origin,a%soil_external,a%snow_external, &
   a%phase%water%liquid,a%phase%water%ice,a%phase%water%temperature,available
  write(unit)a%water,a%temperature
 end subroutine
 subroutine diagnostic_snapshot35(filename)
  character(*),intent(in)::filename
  integer::unit
  open(newunit=unit,file=filename,status='new',access='stream',form='unformatted',action='write')
  call write_owner35(unit,accepted);close(unit)
 end subroutine
 subroutine native35(unit,restoring,clock)
  integer,intent(in)::unit
  logical,intent(in)::restoring
  real(real64),intent(in)::clock
  type(accepted35_t)::candidate
  integer::ios,n,available
  character(64)::stored_binding
  character(8)::magic
  call configure35()
  if(restoring)then
   ! Parse and validate an isolated candidate; no accepted state changes until
   ! every shape, identity, finite, caloric and exact original/phase join passes.
   read(unit,iostat=ios)magic,stored_binding,n,candidate%days,candidate%origin,candidate%clock, &
    candidate%snow,candidate%liquid,candidate%soil_origin,candidate%snow_origin,candidate%soil_external,candidate%snow_external, &
    candidate%phase%water%liquid,candidate%phase%water%ice,candidate%phase%water%temperature,available
   if(ios/=0)error stop 'E35 incomplete native owner'
   if(magic/='S5SE3501'.or.stored_binding/=binding.or.n<1.or.n>1000)error stop 'E35 foreign native owner'
   if(available<0.or.available>1)error stop 'E35 invalid native temperature availability'
   candidate%phase%temperature_available=available==1
   if(any(.not.ieee_is_finite([candidate%origin,candidate%clock,candidate%snow,candidate%liquid])))error stop 'E35 native finite'
   if(candidate%clock/=clock.or.candidate%days<0.or.candidate%days>size(heats))error stop 'E35 native clock/day'
   if(candidate%origin+candidate%days/=clock)error stop 'E35 native origin'
   if(any(.not.ieee_is_finite([candidate%soil_origin,candidate%snow_origin,candidate%soil_external,candidate%snow_external]))) &
    error stop 'E35 native finite origin ledger'
   call validate_phase35(candidate%phase,candidate%snow,candidate%liquid)
   allocate(candidate%water(n),candidate%temperature(n))
   read(unit,iostat=ios)candidate%water,candidate%temperature
   if(ios/=0)error stop 'E35 incomplete native actual physical snapshot'
   if(any(.not.ieee_is_finite(candidate%water)).or.any(.not.ieee_is_finite(candidate%temperature)))error stop 'E35 native physical finite'
   if(any(candidate%water<0d0).or.any(candidate%temperature<0d0))error stop 'E35 native physical domain'
   candidate%ready=.true.;accepted=candidate;pending=.false.
  else
   call precheck_native35(clock);call write_owner35(unit,accepted)
  endif
 end subroutine
end module
