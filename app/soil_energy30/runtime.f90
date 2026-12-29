! Explicit atmospheric phase enthalpy and signed-contact daily Snow / warm E08 soil application.
! No legacy equation is patched and no heat is inferred from a residual.
module mod_original_snow_energy30
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_snow_process
 use mod_snow_phase_energy18
 use mod_phase_energy13,only:PE_PURE_CONDUCTION
 use mod_soil_energy08
 implicit none
 private
 public::seed30,snow30,step30,finish30,native30,precheck_native30,pending_native_probe30,contact30
 type accepted30_t
  logical::ready=.false.
  integer::days=0
  real(real64)::origin=0,clock=0,snow=0,liquid=0
  real(real128)::soil_origin=0,snow_origin=0,soil_external=0,snow_external=0
  real(real64),allocatable::water(:),temperature(:)
 end type
 type(accepted30_t),save::accepted
 logical,save::configured=.false.,pending=.false.
 character(64),save::binding=''
 real(real64),save::donors(6),reservoirs(2),icecp,tmin,tmax
 character(128),save::property_owner=''
 real(real64),allocatable,save::heats(:),snow_donor(:),rain_donor(:),contact_rate(:)
 logical,allocatable,save::heat_known(:),snow_known(:),rain_known(:)
 type(snow_parameters_t),save::parameters
 type(snow_state_t),save::prior,observed
 type(snow_forcing_t),save::forcing
 type(snow_flux_result_t),save::predicted_flux
 type(snow_phase_observation18_t),save::phase
 type(snow_caloric18_inputs_t),save::caloric
 real(real128),save::elapsed=0,soil_in=0,top_water=0,soil_start=0,contact_sum=0
 real(real64),save::expected_clock=0d0
 real(real64),allocatable,save::step_water(:),step_temperature(:)
 integer,save::steps=0,trace=0,diagnostic_late_day=0,diagnostic_pending_day=0
 contains
 subroutine configure30()
  character(2048)::path
  character(128)::header
  integer::u,ios,mode,n,j,day,hk,sk,rk
  real(real64)::g
  if(configured)return
  call get_environment_variable('SWAP5_ENERGY30_BINDING',binding,status=ios)
  if(ios/=0.or.len_trim(binding)/=64)error stop 'E30 immutable runtime binding required'
  do j=1,64
   if(index('0123456789abcdef',binding(j:j))==0)error stop 'E30 invalid binding'
  enddo
  call get_environment_variable('SWAP5_ENERGY30_CONFIG',path,status=ios)
  if(ios/=0.or.len_trim(path)==0)error stop 'E30 independent forcing required'
  open(newunit=u,file=trim(path),status='old',action='read',iostat=ios)
  if(ios/=0)error stop 'E30 forcing unavailable'
  read(u,'(a)',iostat=ios)header
  if(ios/=0.or.trim(header)/='ENERGY30_ORIGINAL_DAY_SNOW_SOIL_V1')error stop 'E30 forcing model'
  read(u,*,iostat=ios)mode
  if(ios/=0.or.mode/=0)error stop 'E30 requires explicit boundary mode0'
  read(u,*,iostat=ios)donors
  if(ios/=0.or.any(.not.ieee_is_finite(donors)).or.donors(1)/=0d0)error stop 'E30 liquid donors'
  read(u,*,iostat=ios)reservoirs
  if(ios/=0.or.any(.not.ieee_is_finite(reservoirs)))error stop 'E30 reservoirs'
  read(u,*,iostat=ios)g
  if(ios/=0.or.g/=0d0)error stop 'E30 reserved header must be zero; contact is explicit per day'
  read(u,*,iostat=ios)icecp,tmin,tmax
  if(ios/=0.or.any(.not.ieee_is_finite([icecp,tmin,tmax])))error stop 'E30 caloric properties'
  if(icecp<=0d0.or.tmin>=0d0.or.tmax<=0d0)error stop 'E30 caloric domain'
  read(u,'(a)',iostat=ios)property_owner
  if(ios/=0.or.len_trim(property_owner)==0)error stop 'E30 property provenance'
  read(u,*,iostat=ios)n
  if(ios/=0.or.n<1.or.n>366)error stop 'E30 forcing days'
  allocate(heats(n),snow_donor(n),rain_donor(n),heat_known(n),snow_known(n),rain_known(n),contact_rate(n))
  do j=1,n
   read(u,*,iostat=ios)day,heats(j),snow_donor(j),rain_donor(j),hk,sk,rk,contact_rate(j)
   if(ios/=0.or.day/=j)error stop 'E30 incomplete forcing calendar'
   if(any(.not.ieee_is_finite([heats(j),snow_donor(j),rain_donor(j)])))error stop 'E30 nonfinite forcing'
   if(min(hk,sk,rk)<0.or.max(hk,sk,rk)>1)error stop 'E30 availability flags'
  if(.not.ieee_is_finite(contact_rate(j)).or.contact_rate(j)<0d0)error stop 'E30 contact rate'
   heat_known(j)=hk==1;snow_known(j)=sk==1;rain_known(j)=rk==1
  enddo
  read(u,'(a)',iostat=ios)header
  if(.not.is_iostat_end(ios))error stop 'E30 trailing forcing'
  close(u);configured=.true.
  ! Test-only disturbance of an uncommitted caloric candidate, not forcing.
  ! It cannot produce an accepted day and does not change the immutable model
  ! binding. A clean worker with the same binary/forcing restores native state.
  call get_environment_variable('SWAP5_ENERGY30_PROBE_LATE_DAY',header,status=ios)
  if(ios==0.and.len_trim(header)>0)then
   read(header,*,iostat=ios)diagnostic_late_day
   if(ios/=0.or.diagnostic_late_day<1.or.diagnostic_late_day>n)error stop 'E30 invalid diagnostic day'
  endif
  call get_environment_variable('SWAP5_ENERGY30_PROBE_PENDING_DAY',header,status=ios)
  if(ios==0.and.len_trim(header)>0)then
   read(header,*,iostat=ios)diagnostic_pending_day
   if(ios/=0.or.diagnostic_pending_day<1.or.diagnostic_pending_day>n)error stop 'E30 invalid pending diagnostic day'
  endif
 end subroutine

 subroutine seed30()
  use mod_grid,only:numnod
  use mod_snow,only:ssnow,slw
  use mod_soiltemperature,only:tsoil
  use variables,only:theta,t1900
  real(real128)::u,balance
  call configure30()
  call physical_stock30(theta(1:numnod),tsoil(1:numnod),u)
  if(accepted%ready)then
   if(pending.or.accepted%clock/=t1900.or.accepted%snow/=ssnow.or.accepted%liquid/=slw) &
    error stop 'E30 imported physical clock/Snow mismatch'
   if(size(accepted%water)/=numnod)error stop 'E30 imported shape mismatch'
   if(any(accepted%water/=theta(1:numnod)).or.any(accepted%temperature/=tsoil(1:numnod))) &
    error stop 'E30 imported physical soil mismatch'
   balance=u-accepted%soil_origin-accepted%soil_external-accepted%snow_external-accepted%snow_origin &
    -333580.0_real128*real(10d0*(ssnow-slw),real128)/10000
   if(.not.ieee_is_finite(balance).or.abs(balance)>real(E08_ENERGY_LIMIT,real128))error stop 'E30 imported whole period ledger'
  else
   if(ssnow<=slw.or.slw<0d0)error stop 'E30 positive initial ice required'
   accepted%ready=.true.;accepted%origin=t1900;accepted%clock=t1900
   accepted%snow=ssnow;accepted%liquid=slw
   accepted%soil_origin=u;accepted%snow_origin=-333580.0_real128*real(10d0*(ssnow-slw),real128)/10000
   accepted%water=theta(1:numnod);accepted%temperature=tsoil(1:numnod)
  endif
 end subroutine

 subroutine physical_stock30(w,t,u)
  use mod_grid,only:numnod,dz,layer
  use variables,only:thetas
  use mod_soiltemperature,only:fquartz,fclay,forg
  real(real64),intent(in)::w(:),t(:)
  real(real128),intent(out)::u
  real(real64)::solid
  integer::j
  if(size(w)/=numnod.or.size(t)/=numnod)error stop 'E30 physical stock shape'
  if(any(.not.ieee_is_finite(w)).or.any(.not.ieee_is_finite(t)).or.any(t<0d0))error stop 'E30 warm soil domain'
  if(any(w<0d0).or.any(w>thetas(1:numnod)))error stop 'E30 soil water domain'
  u=0
  do j=1,numnod
   solid=fquartz(layer(j))*2.128d0+fclay(layer(j))*2.385d0+forg(layer(j))*2.496d0
   u=u+real(dz(j),real128)*(real(solid,real128)+real(4.18d0,real128)*real(w(j),real128)+ &
    real(.001212d0,real128)*(real(thetas(j),real128)-real(w(j),real128)))*real(t(j),real128)
  enddo
 end subroutine

 subroutine snow30(tsoil1,tav,epond,peva,empreva)
  use mod_snow,only:snow,ssnow,slw,snowcoef,swsublim,gsnow,snrai,melt,subl
  use variables,only:t1900,pond,runon
  use mod_meteo,only:nraidt
  use mod_irrigation,only:nird
  real(real64),intent(in)::tsoil1,tav
  real(real64),intent(inout)::epond,peva,empreva
  type(snow_diagnostics_t)::diagnostic
  integer::day
  call configure30()
  if(.not.accepted%ready.or.pending)error stop 'E30 unseeded or duplicate Snow day'
  if(t1900/=accepted%clock.or.ssnow/=accepted%snow.or.slw/=accepted%liquid)error stop 'E30 prior Snow/clock join'
  day=accepted%days+1
  if(day>size(heats))error stop 'E30 missing daily forcing'
  if(day==diagnostic_late_day)call diagnostic_snapshot30('energy30-accepted-before.bin')
  ! Actual original Snow owns snowfall, rain and sublimation; no direct soil rain, irrigation or pond.
  if(any([pond,runon,nraidt,nird]/=0d0))error stop 'E30 unsupported direct surface store/input'
  if(any(.not.ieee_is_finite([gsnow,snrai,peva,empreva,epond])))error stop 'E30 nonfinite atmospheric phase input'
  if(any([gsnow,snrai,peva,empreva,epond]<0d0))error stop 'E30 negative atmospheric phase input'
  parameters%suppress_sublimation=swsublim;parameters%melt_coefficient=snowcoef
  prior%snow_water_storage=ssnow;prior%liquid_water_storage=slw
  forcing=snow_forcing_t(gsnow,snrai,tsoil1,tav,peva,empreva,epond)
  call evaluate_snow_phase_reference_call(parameters,prior,forcing,t1900,t1900+1d0, &
   observed,predicted_flux,diagnostic,phase)
  if(.not.phase%available.or.phase%warm_soil_bypass.or.phase%ice0_cm<=0d0.or.phase%ice1_cm<=0d0) &
   error stop 'E30 unsupported Snow phase'
  ! The only actual legacy Snow execution for this day.
  call snow(2,tsoil1,tav,epond,peva,empreva)
  if(any([ssnow,slw,melt,subl,peva,empreva,epond]/= &
   [observed%snow_water_storage,observed%liquid_water_storage,predicted_flux%melt,predicted_flux%sublimation, &
    predicted_flux%potential_soil_evaporation,predicted_flux%reduced_soil_evaporation,predicted_flux%ponding_evaporation])) &
   error stop 'E30 actual original Snow observation mismatch'
  caloric=snow_caloric18_inputs_t()
  caloric%kg_m2_per_cm=10d0;caloric%cp=[4180d0,1819d0,icecp];caloric%href=[0d0,2501000d0,-333580d0]
  caloric%tref=0d0;caloric%tmin=tmin;caloric%tmax=tmax
  caloric%properties_available=.true.;caloric%depth_mass_conversion_available=.true.;caloric%properties_owner=property_owner
  caloric%conduction_j_m2=0d0;caloric%conduction_known=.true.;caloric%conduction_role=PE_PURE_CONDUCTION
  caloric%conduction_owner='E30-owned-signed-contact-into-soil-opposite-to-Snow'
  caloric%external_heat_j_m2=heats(day);caloric%external_heat_known=heat_known(day)
  caloric%snow_donor_temperature_c=snow_donor(day);caloric%snow_donor_known=snow_known(day)
  caloric%rain_donor_temperature_c=rain_donor(day);caloric%rain_donor_known=rain_known(day)
  pending=.true.;elapsed=0;soil_in=0;top_water=0;steps=0;contact_sum=0;expected_clock=accepted%clock
  step_water=accepted%water;step_temperature=accepted%temperature
  call physical_stock30(step_water,step_temperature,soil_start)
 end subroutine

 real(real64) function contact30(dt) result(g)
  real(real64),intent(in)::dt
  if(.not.pending.or..not.ieee_is_finite(dt).or.dt<=0d0)error stop 'E30 contact outside valid pending trial'
  g=contact_rate(accepted%days+1)*dt
 end function

 subroutine step30(r,result,clock,dt,status)
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(in)::result
  real(real64),intent(in)::clock,dt
  integer,intent(out)::status
  real(real128)::u0,u1,q,cw,cg,t,water,contact
  integer::j,n
  status=2901
  if(.not.pending.or..not.result%produced)return
  if(.not.ieee_is_finite(dt).or.dt<=0d0.or..not.ieee_is_finite(clock))return
  n=size(step_water)
  if(size(r%water0)/=n.or.size(result%temperature)/=n)return
  status=2902
  if(any(r%water0/=step_water).or.any(r%temperature0/=step_temperature))return
  ! Literal B1 TimeControl3 performs t1900=t1900+dt in real64. Check each
  ! causal join exactly, independently of physical real128 duration summation.
  ! Adding hundreds of dt to a large absolute date has cumulative rounding;
  ! that is not a physical mass/energy/duration error or a tolerance to enlarge.
  status=2903
  if(clock/=expected_clock)return
  status=2904
  if(elapsed+real(dt,real128)>1+128*epsilon(dt))return
  status=2905
  if(any(r%heat_into/=0d0).or.r%contact(1)/=contact30(dt).or.r%contact(2)/=0d0.or. &
   r%contact_t(1)/=0d0.or.r%water_boundary_t(1)/=0d0)return
  if(any(r%gas_face/=0d0).or.r%water_face(1)<0d0)return
  if(any(.not.ieee_is_finite(result%temperature)))return
  call physical_stock30(r%water0,r%temperature0,u0)
  call physical_stock30(r%water1,result%temperature,u1)
  cw=real(4.18d0,real128);cg=real(.001212d0,real128)
  ! Reconstruct true external enthalpy independently from request/endpoints.
  t=real(result%temperature(n),real128)
  if(r%water_face(n+1)<0d0)t=real(r%water_boundary_t(2),real128)
  q=-cw*real(r%water_face(n+1),real128)*t
  do j=1,n
   t=real(result%temperature(j),real128)
   q=q-(cw*real(r%water_out(j),real128)+cg*real(r%gas_out(j),real128))*t
   if(r%water_in(j)>0d0)q=q+cw*real(r%water_in(j),real128)*real(r%water_source_t(j),real128)
   if(r%gas_in(j)>0d0)q=q+cg*real(r%gas_in(j),real128)*real(r%gas_source_t(j),real128)
  enddo
  status=2906
  contact=-real(r%contact(1),real128)*real(result%temperature(1),real128)
  if(.not.ieee_is_finite(q).or..not.ieee_is_finite(contact))return
  if(abs((u1-u0)-q-contact)>real(E08_ENERGY_LIMIT,real128))return
  water=real(r%water_face(1),real128)
  ! Only pending work changes here. Accepted state remains byte/semantic intact.
  elapsed=elapsed+real(dt,real128);soil_in=soil_in+q;top_water=top_water+water;steps=steps+1
  contact_sum=contact_sum+contact
  expected_clock=clock+dt
  step_water=r%water1;step_temperature=result%temperature
  status=0
 end subroutine

 subroutine finish30(clock)
  use mod_snow,only:ssnow,slw
  use mod_grid,only:numnod
  use mod_soiltemperature,only:tsoil
  use variables,only:theta,pond,runots
  real(real64),intent(in)::clock
  type(snow_phase_energy18_result_t)::s
  type(snow_caloric18_inputs_t)::caloric_candidate
  type(accepted30_t)::candidate
  real(real128)::soil_final,snow_final,snow_heat,day_residual,period_residual
  if(.not.pending.or.steps<1)error stop 'E30 missing actual daily work'
  if(clock/=accepted%clock+1d0.or.abs(elapsed-1)>128*epsilon(1d0))error stop 'E30 actual day clock/duration join'
  if(ssnow/=observed%snow_water_storage.or.slw/=observed%liquid_water_storage)error stop 'E30 final actual Snow join'
  if(any(theta(1:numnod)/=step_water).or.any(tsoil(1:numnod)/=step_temperature))error stop 'E30 final actual soil join'
  if(pond/=0d0.or.runots/=0d0)error stop 'E30 pond/runoff not admitted'
  if(abs(top_water-real(phase%liquid_export_cm,real128))>1e-12_real128)error stop 'E30 melt delivered once to soil'
  caloric_candidate=caloric
  caloric_candidate%conduction_j_m2=[0d0,real(10000*contact_sum,real64)]
  if(accepted%days+1==diagnostic_late_day)caloric_candidate%external_heat_j_m2=caloric_candidate%external_heat_j_m2+1d0
  call evaluate_snow_phase_energy18(parameters,prior,forcing,accepted%clock,clock,caloric_candidate,s)
  if(trace==0)open(newunit=trace,file='energy30-days.txt',status='new',action='write')
  write(trace,'(a,2(1x,i0),*(1x,es46.35e4))')'E30_OBSERVED_DAY',accepted%days+1,steps, &
   clock,prior%snow_water_storage,prior%liquid_water_storage,ssnow,slw,phase%ice_melt_cm,phase%liquid_export_cm, &
   real(top_water,real64),real(elapsed,real64),caloric_candidate%external_heat_j_m2, &
   phase%snowfall_cm,phase%rain_cm,phase%sublimation_cm
  flush(trace)
  if(.not.s%admissible)then
   if(accepted%days+1==diagnostic_late_day)call diagnostic_snapshot30('energy30-accepted-after.bin')
   error stop 'E30 late Snow caloric refusal after actual thermal work'
  endif
  if(s%observed_state%snow_water_storage/=ssnow.or.s%observed_state%liquid_water_storage/=slw)error stop 'E30 caloric observation join'
  call physical_stock30(step_water,step_temperature,soil_final)
  snow_final=-333580.0_real128*real(10d0*(ssnow-slw),real128)/10000
  ! Complete external snow energy. Actual phase operations and independently supplied
  ! donor properties are inputs, never a stock or energy residual closure.
  ! Internal liquid export is at zero C; contact remains internal to combined volume.
  snow_heat=real(caloric%external_heat_j_m2,real128)/10000 &
   +real(10d0*phase%snowfall_cm,real128)*(-333580.0_real128+ &
     real(icecp,real128)*real(caloric%snow_donor_temperature_c,real128))/10000 &
   +real(10d0*phase%rain_cm,real128)*4180.0_real128*real(caloric%rain_donor_temperature_c,real128)/10000 &
   -real(10d0*phase%sublimation_cm,real128)*2501000.0_real128/10000
  day_residual=(soil_final-soil_start)+(snow_final+333580.0_real128*real(10d0*phase%ice0_cm,real128)/10000)-soil_in-snow_heat
  period_residual=(soil_final-accepted%soil_origin)+(snow_final-accepted%snow_origin)- &
   (accepted%soil_external+soil_in)-(accepted%snow_external+snow_heat)
  write(trace,'(a,*(1x,es46.35e4))')'E30_INVENTORY',soil_start,soil_final, &
   -333580.0_real128*real(10d0*phase%ice0_cm,real128)/10000,snow_final,soil_in,snow_heat, &
   day_residual,period_residual,accepted%soil_origin,accepted%snow_origin
  flush(trace)
  if(.not.ieee_is_finite(day_residual).or..not.ieee_is_finite(period_residual))error stop 'E30 nonfinite full balance'
  if(max(abs(day_residual),abs(period_residual))>real(E08_ENERGY_LIMIT,real128))error stop 'E30 full daily/period energy refusal'
  candidate=accepted;candidate%days=candidate%days+1;candidate%clock=clock
  candidate%snow=ssnow;candidate%liquid=slw;candidate%water=step_water;candidate%temperature=step_temperature
  candidate%soil_external=candidate%soil_external+soil_in;candidate%snow_external=candidate%snow_external+snow_heat
  accepted=candidate;pending=.false.
 end subroutine

 subroutine diagnostic_snapshot30(filename)
  character(*),intent(in)::filename
  character(:),allocatable::body
  integer::u,n
  ! Defined semantic owner bytes only, in the same order as the native suffix;
  ! excludes allocation descriptors, addresses, pending work and legacy scratch.
  n=size(accepted%water)
  body='S5SE3001'//binding//transfer(n,repeat(' ',4))//transfer(accepted%days,repeat(' ',4))// &
   transfer([accepted%origin,accepted%clock,accepted%snow,accepted%liquid],repeat(' ',32))// &
   transfer([accepted%soil_origin,accepted%snow_origin,accepted%soil_external,accepted%snow_external],repeat(' ',64))// &
   transfer(accepted%water,repeat(' ',8*n))//transfer(accepted%temperature,repeat(' ',8*n))
  open(newunit=u,file=filename,status='new',access='stream',form='unformatted',action='write')
  write(u)body;close(u)
 end subroutine

 logical function pending_native_probe30()result(selected)
  selected=pending.and.accepted%days+1==diagnostic_pending_day
 end function

 subroutine precheck_native30(clock)
  real(real64),intent(in)::clock
  if(.not.accepted%ready.or.pending.or.accepted%clock/=clock)error stop 'E30 native requires accepted closed day before opening writer'
 end subroutine

 subroutine native30(unit,restoring,clock)
  integer,intent(in)::unit
  logical,intent(in)::restoring
  real(real64),intent(in)::clock
  type(accepted30_t)::candidate
  integer::ios,n
  character(64)::stored_binding
  character(8)::magic
  call configure30()
  if(restoring)then
   read(unit,iostat=ios)magic,stored_binding,n,candidate%days,candidate%origin,candidate%clock, &
    candidate%snow,candidate%liquid,candidate%soil_origin,candidate%snow_origin,candidate%soil_external,candidate%snow_external
   if(ios/=0)error stop 'E30 incomplete native owner'
   if(magic/='S5SE3001'.or.stored_binding/=binding.or.n<1.or.n>1000)error stop 'E30 foreign native owner'
   if(candidate%clock/=clock.or.candidate%days<0.or.candidate%days>size(heats))error stop 'E30 native clock/day'
   if(candidate%origin+candidate%days/=clock)error stop 'E30 native period origin'
   if(any(.not.ieee_is_finite([candidate%origin,candidate%clock,candidate%snow,candidate%liquid])))error stop 'E30 native finite state'
   if(any(.not.ieee_is_finite([candidate%soil_origin,candidate%snow_origin,candidate%soil_external,candidate%snow_external]))) &
    error stop 'E30 native finite ledger'
   if(candidate%snow<=candidate%liquid.or.candidate%liquid<0d0)error stop 'E30 native ice domain'
   allocate(candidate%water(n),candidate%temperature(n))
   read(unit,iostat=ios)candidate%water,candidate%temperature
   if(ios/=0)error stop 'E30 incomplete native physical snapshot'
   if(any(.not.ieee_is_finite(candidate%water)).or.any(.not.ieee_is_finite(candidate%temperature)))error stop 'E30 native physical finite'
   candidate%ready=.true.;accepted=candidate;pending=.false.
  else
   call precheck_native30(clock)
   write(unit)'S5SE3001',binding,size(accepted%water),accepted%days,accepted%origin,accepted%clock, &
    accepted%snow,accepted%liquid,accepted%soil_origin,accepted%snow_origin,accepted%soil_external,accepted%snow_external
   write(unit)accepted%water,accepted%temperature
  endif
 end subroutine
end module
