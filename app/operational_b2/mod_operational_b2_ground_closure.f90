! Local surface-only closure. No Richards/soil-temperature trial is called.
module mod_operational_b2_ground_closure
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_b2_phase_coordinate
 use mod_b2_zero_end_phase_throughflow
 use mod_operational_b2_canopy_closure,only:trial_operational_canopy_closure
 use mod_phase_energy13,only:PE_ENERGY_LIMIT
 use mod_restricted_surface_evaporation,only:boesten_evaporation_forcing_t,boesten_evaporation_result_t, &
  evaluate_boesten_evaporation_reduction,BOESTEN_EVAP_AVAILABLE
 implicit none
 private
 type,public::operational_ground_closure_info_t
  integer::evaluations=0,status=1
  logical::bare_soil=.false.,observable_certificate=.false.
  real(real64)::energy_residual_j_m2=huge(1d0),soil_vapor_mm=0,pool_vapor_mm=0
  real(real64)::surface_liquid_vapor_mm=0
  type(b2_phase_pool_forcing_t)::accepted_forcing
 end type
 public::trial_operational_ground_closure
contains
 subroutine trial_operational_ground_closure(p,ground_base,canopy_base,r,y,ground,canopy, &
  drain_to_soil_mm,available,input_forcing,information)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_phase_pool_state_t),intent(in)::ground_base,canopy_base
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(out)::y
  type(b2_phase_pool_result_t),intent(out)::ground
  type(b2_phase_canopy_result_t),intent(out)::canopy
  real(real64),intent(out)::drain_to_soil_mm
  logical,intent(out)::available
  ! Whole incoming precipitation, BEFORE interception. Other material sources
  ! may already represent explicit capacity release; never add them twice.
  type(b2_phase_pool_forcing_t),optional,intent(in)::input_forcing
  type(operational_ground_closure_info_t),optional,intent(out)::information
  type(b2_phase_pool_forcing_t)::incoming,accepted
  type(operational_ground_closure_info_t)::info
  type(boesten_evaporation_forcing_t)::soil_wetting
  type(boesten_evaporation_result_t)::soil_carry
  real(real64)::xs(128),fs(128),x,f,lo,hi,flo,fhi,wl,wh,scale,frac,seed,samples(11),dx,df,hint
  integer::n,i,j,k,last
  logical::ok,found,bare
  info=operational_ground_closure_info_t();available=.false.;drain_to_soil_mm=0
  y=b2_surface_result_t();ground=b2_phase_pool_result_t();canopy=b2_phase_canopy_result_t()
  incoming=b2_phase_pool_forcing_t()
  if(present(input_forcing))then
   incoming=input_forcing
  else
   incoming%rain=r%rain_mm;incoming%rain_c=r%rain_temperature_c
  endif
  if(.not.allocated(r%root_donor_c))goto 900
  if(size(r%root_donor_c)<1)goto 900
  ! The native top soil donor is an explicit current-state input, never a
  ! default zero-degree rain/air temperature used as a soil heat source.
  incoming%soil_donor_c=r%root_donor_c(1)
  if(.not.all(ieee_is_finite([r%seconds,p%phase%tmin,p%phase%tmax, &
   incoming%rain,incoming%snow,incoming%rain_c,incoming%snow_c])))goto 900
  if(r%seconds<=0.or.p%phase%tmin>=0.or.p%phase%tmax<=0)goto 900
  if(incoming%infiltration/=0.or.incoming%exfiltration/=0.or.incoming%vapor_export/=0.or.incoming%heat_j_m2/=0)goto 900
  if(incoming%rain/=r%rain_mm)goto 900
  if(ground_base%water%liquid+ground_base%water%ice>0)then
   seed=ground_base%water%temperature
   if(seed==0)seed=ground_base%water%liquid/(ground_base%water%liquid+ground_base%water%ice)
   if(seed>0.and.ground_base%water%temperature>0)seed=seed+1
  else
   seed=r%heat_intercept_c
   if(seed>0)seed=seed+1
  endif
  seed=max(p%phase%tmin,min(p%phase%tmax+1,seed))
  samples=[seed,0d0,1d0,max(p%phase%tmin,seed-1),min(p%phase%tmax+1,seed+1), &
   max(p%phase%tmin,seed-5),min(p%phase%tmax+1,seed+5),-5d0,6d0,p%phase%tmin,p%phase%tmax+1]
  n=0;found=.false.
  do i=1,size(samples)+6
   if(i<=6)then
    x=seed+merge(0d0,1d0,i==1)
    if(n>=2)then
     dx=xs(n)-xs(n-1);df=fs(n)-fs(n-1)
     if(dx*df<0)then
      hint=xs(n)-fs(n)*dx/df
      if(ieee_is_finite(hint))x=max(xs(n)-10,min(xs(n)+10,hint))
     endif
    endif
    x=max(p%phase%tmin,min(p%phase%tmax+1,x))
   else
    x=samples(i-6)
   endif
   if(x<p%phase%tmin.or.x>p%phase%tmax+1)cycle
   if(n>0)then
    if(any(xs(:n)==x))cycle
   endif
   call evaluate(x,f,ok)
   if(.not.ok)cycle
   if(abs(f)<=PE_ENERGY_LIMIT)goto 800
   n=n+1;xs(n)=x;fs(n)=f
   do j=1,n-1
    if((fs(j)<0.and.f>0).or.(fs(j)>0.and.f<0))then
     lo=min(xs(j),x);hi=max(xs(j),x)
     flo=merge(fs(j),f,xs(j)<x);fhi=merge(f,fs(j),xs(j)<x)
     found=.true.;exit
    endif
   enddo
   if(found)exit
  enddo
  if(.not.found)then
   info%status=2;goto 900
  endif
  wl=flo;wh=fhi;last=0
  do k=1,80
   x=(lo+hi)/2;scale=max(abs(wl),abs(wh))
   if(scale>0)then
    if(wh/scale/=wl/scale)then
     frac=-(wl/scale)/(wh/scale-wl/scale)
     if(frac>0.and.frac<1)x=lo+(hi-lo)*frac
    endif
   endif
   if(x<=lo.or.x>=hi)exit
   call evaluate(x,f,ok)
   if(.not.ok)then
    x=(lo+hi)/2;call evaluate(x,f,ok)
    if(.not.ok)exit
   endif
   if(abs(f)<=PE_ENERGY_LIMIT)goto 800
   if((flo<0.and.f<0).or.(flo>0.and.f>0))then
    lo=x;flo=f;wl=f
    if(last==1)then
     wh=wh/2
    else
     wh=fhi
    endif
    last=1
   else
    hi=x;fhi=f;wh=f
    if(last==2)then
     wl=wl/2
    else
     wl=flo
    endif
    last=2
   endif
  enddo
  info%status=3;goto 900
800 continue
  available=.true.;info%status=0;info%observable_certificate=.true.
  info%energy_residual_j_m2=f;info%bare_soil=bare;info%accepted_forcing=accepted
  if(bare)then
   info%soil_vapor_mm=y%soil_mm
  else
   info%pool_vapor_mm=y%soil_mm
  endif
  ! Native pool runoff here is INTERNAL drainage into the native top system.
  ! Original HeadCalc remains owner of native pond and exterior runoff.
  drain_to_soil_mm=ground%infiltration+ground%runoff
  if(.not.bare)then
   ! A pack suppresses SOIL vapor, not rewetting of the soil it drains into.
   ! Recompute the empirical candidate from the immutable old carry once;
   ! the caller alone publishes it after native water/energy acceptance.
   soil_wetting%wetting_rate=drain_to_soil_mm*8640d0/r%seconds
   call evaluate_boesten_evaporation_reduction(r%boesten_parameters,r%boesten_state, &
    soil_wetting,r%seconds/86400d0,soil_carry)
   if(soil_carry%status/=BOESTEN_EVAP_AVAILABLE)then
    available=.false.;info%observable_certificate=.false.;info%status=4;goto 900
   endif
   y%boesten_candidate=soil_carry%candidate_state
  endif
900 continue
  if(.not.available)then
   ! A last successful atmospheric subtrial is not an overall closure result.
   if(y%produced)y%status=B2_ENERGY_SOLVE
   y%produced=.false.
  endif
  if(present(information))information=info
 contains
  subroutine evaluate(coordinate,residual,valid)
   real(real64),intent(in)::coordinate
   real(real64),intent(out)::residual
   logical,intent(out)::valid
   type(b2_surface_request_t)::request
   type(b2_phase_pool_parameters_t)::poolp
   type(b2_phase_pool_forcing_t)::caught,gf,flowin
   type(b2_phase_coordinate_t)::phasecoordinate
   type(b2_zero_end_throughflow_t)::flow
   real(real64)::temperature,icefraction,capacity,currentcapacity,total,heat,soil_source
   integer::attempt
   logical::atmos,coordinateok,desired_bare
   residual=huge(1d0);valid=.false.;info%evaluations=info%evaluations+1
   request=r;poolp=p;poolp%pond_capacity=0
   temperature=0;icefraction=0
   if(coordinate<0)then
    temperature=coordinate;icefraction=1
   elseif(coordinate<=1)then
    icefraction=1-coordinate
   else
    temperature=coordinate-1
   endif
   caught=b2_phase_pool_forcing_t()
   caught%rain=r%cover*incoming%rain;caught%snow=r%cover*incoming%snow
   caught%rain_c=incoming%rain_c;caught%snow_c=incoming%snow_c
   request%canopy_phase_precip_mm=caught%rain+caught%snow
   request%ground_phase_active=.true.;request%ground_temperature_c=temperature
   request%ground_ice=icefraction>0
   capacity=ground_base%water%liquid+ground_base%water%ice+incoming%rain+incoming%snow+ &
    canopy_base%water%liquid+canopy_base%water%ice+incoming%material_liquid_in+incoming%material_ice_in
   bare=ground_base%water%liquid+ground_base%water%ice==0.and.incoming%snow==0.and.canopy_base%water%ice==0
   do attempt=1,12
    request%ground_bare_soil=bare
    request%ground_vapor_capacity_mm=capacity
    if(bare)request%ground_vapor_capacity_mm=r%hydraulic_capacity_mm
    call trial_operational_canopy_closure(p,canopy_base,request,y,canopy,atmos,captured_forcing=caught)
    if(.not.atmos)return
    gf=incoming;gf%rain=(1-r%cover)*incoming%rain;gf%snow=(1-r%cover)*incoming%snow
    gf%material_liquid_in=incoming%material_liquid_in+canopy%liquid_throughfall
    gf%material_ice_in=incoming%material_ice_in+canopy%ice_throughfall-canopy%snow_ice_throughfall
    if(gf%material_liquid_in>0)gf%material_liquid_c=(incoming%material_liquid_in*incoming%material_liquid_c+ &
     canopy%liquid_throughfall*canopy%phase%candidate%water%temperature)/gf%material_liquid_in
    if(gf%material_ice_in>0)gf%material_ice_c=(incoming%material_ice_in*incoming%material_ice_c+ &
     (canopy%ice_throughfall-canopy%snow_ice_throughfall)*canopy%phase%candidate%water%temperature)/gf%material_ice_in
    if(gf%snow+canopy%snow_ice_throughfall>0)then
     gf%snow_c=(gf%snow*incoming%snow_c+canopy%snow_ice_throughfall*canopy%phase%candidate%water%temperature)/ &
      (gf%snow+canopy%snow_ice_throughfall)
    endif
    gf%snow=gf%snow+canopy%snow_ice_throughfall
    desired_bare=ground_base%water%liquid+ground_base%water%ice==0.and.gf%snow+gf%material_ice_in==0
    if(temperature<0.and.gf%rain+gf%material_liquid_in>0)desired_bare=.false.
    if(temperature<0.and.y%soil_mm<0)desired_bare=.false.
    currentcapacity=ground_base%water%liquid+ground_base%water%ice+gf%rain+gf%snow+ &
     gf%material_liquid_in+gf%material_ice_in
    if(desired_bare.eqv.bare)then
     if(bare.or.abs(currentcapacity-capacity)<=1d-12)exit
    endif
    capacity=currentcapacity;bare=desired_bare
   enddo
   if(attempt>12)return
   gf%vapor_donor_c=y%temperature(4);gf%heat_j_m2=0
   if(bare)then
    ! Soil vapor belongs to native water, outside the finite surface pool.
    ! Its liquid sensible source is reported explicitly; the original soil
    ! thermal scheme does not thereby acquire an advective heat equation.
    gf%vapor_export=0;flowin=gf
    total=gf%rain+gf%snow+gf%material_liquid_in+gf%material_ice_in
    heat=0
    if(total>0)then
     if(temperature<=0)return
     call trial_b2_zero_end_phase_throughflow(poolp,ground_base,flowin,temperature,0d0,0d0,flow)
     if(.not.flow%available)return
     ground=flow%native;heat=flow%required_heat_j_m2
     gf%infiltration=flow%liquid_out_mm;gf%heat_j_m2=heat
    else
     ! Empty native PW31 volume at this boundary, with a genuine empty ledger.
     call trial_b2_surface_phase_pool(poolp,ground_base,gf,ground)
     if(.not.ground%produced)return
    endif
    soil_source=y%soil_mm*B2_LIQUID_CP*temperature
    if(y%soil_mm>0)soil_source=y%soil_mm*B2_LIQUID_CP*incoming%soil_donor_c
    residual=(y%ground_nonadvective_w_m2-y%g-y%vapor_surface_w_m2(3))*r%seconds+soil_source-heat
   else
    gf%vapor_export=y%soil_mm
    phasecoordinate=b2_phase_coordinate_t()
    phasecoordinate%temperature=temperature;phasecoordinate%temperature_mode=temperature/=0
    phasecoordinate%ice_fraction=icefraction
    call materialize_b2_phase_coordinate(poolp,ground_base,gf,phasecoordinate,heat,coordinateok)
    if(.not.coordinateok)return
    gf%heat_j_m2=heat
    call trial_b2_surface_phase_pool(poolp,ground_base,gf,ground)
    if(.not.ground%produced)return
    if(abs(ground%candidate%water%temperature-temperature)>1d-8)return
    residual=(y%ground_nonadvective_w_m2-y%g)*r%seconds-heat
   endif
   if(.not.ieee_is_finite(residual))return
   accepted=gf;valid=.true.
  end subroutine
 end subroutine
end module
