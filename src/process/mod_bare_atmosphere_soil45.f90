! Prospective opt-in warm bare skin: explicit optics around the unchanged E15 parent.
module mod_bare_atmosphere_soil45
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_energy08
 use mod_bare_surface_energy15
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 implicit none
 private
 integer,parameter,public::B45_OK=0,B45_INPUT=4501,B45_DOMAIN=4502,B45_PARENT=4503,B45_RANGE=4504,B45_NUMERIC=4505,B45_ENERGY=4506
 real(real128),parameter::SCALE=10000.0_real128,ATM_LIMIT=1.e-5_real128,SOIL_LIMIT=1.e-9_real128
 type,public::bare_atmosphere45_result_t
  integer::status=B45_INPUT,parent_calls=0,last_parent_status=-1,iterations=0
  logical::produced=.false.,whole_swap_energy_qualified=.false.
  type(bare_surface15_result_t)::bare
  real(real64)::trial_skin_c=0,optical_used_j_m2=0,optical_actual_j_m2=0,optical_law_residual_j_m2=0
  real(real64)::absorbed_shortwave_j_m2=0,absorbed_longwave_j_m2=0,outgoing_longwave_j_m2=0,sensible_air_j_m2=0
  real(real64)::soil_stock_change_j_cm2=0,external_soil_j_cm2=0,skin_residual_j_cm2=0,combined_residual_j_cm2=0
 end type
 abstract interface
  subroutine bare_atmosphere45_observer_t(x,r,f,parent)
   import real64,soil_energy08_request_t,bare_surface15_forcing_t,bare_surface15_result_t
   real(real64),intent(in)::x
   type(soil_energy08_request_t),intent(in)::r
   type(bare_surface15_forcing_t),intent(in)::f
   type(bare_surface15_result_t),intent(in)::parent
  end subroutine
 end interface
 public::trial_bare_atmosphere45,bare_atmosphere45_observer_t
contains
 subroutine trial_bare_atmosphere45(r,water,atmos,out,observer,optical_target_j_m2)
  type(soil_energy08_request_t),intent(in)::r
  type(bare_surface15_forcing_t),intent(in)::water
  type(atmosphere39_forcing_t),intent(in)::atmos
  type(bare_atmosphere45_result_t),intent(out)::out
  procedure(bare_atmosphere45_observer_t),optional::observer
  real(real128),intent(in),optional::optical_target_j_m2
  real(real128)::target
  procedure(bare_atmosphere45_observer_t),pointer::callback
  type(bare_surface15_forcing_t)::f
  type(bare_surface15_result_t)::parent,best
  real(real64)::lo,hi,mid,best_x
  real(real128)::value,vlo,vhi,score,best_score,used,actual,sw,lw,emit,air,stock,external,skin,whole,cw,cg,c0,c1,t,rain,vapor,runoff
  integer::code,j,n
  logical::available,cold_upper
  nullify(callback)
  if(present(observer))callback=>observer
  out=bare_atmosphere45_result_t();available=.false.;best_score=huge(1.0_real128)
  target=ATM_LIMIT/16
  if(present(optical_target_j_m2))then
   if(.not.ieee_is_finite(optical_target_j_m2))return
   if(optical_target_j_m2<=0.or.optical_target_j_m2>target)return
   target=optical_target_j_m2
  endif
  if(.not.atmos%forcing_available.or..not.atmos%properties_available.or.len_trim(atmos%owner)==0)return
  if(any(.not.ieee_is_finite([atmos%shortwave_j_m2,atmos%longwave_down_j_m2,atmos%duration_seconds,atmos%albedo, &
   atmos%emissivity,atmos%sigma_j_m2_s_K4,atmos%air_contact_j_m2_K,atmos%air_temperature_c])))return
  if(min(atmos%shortwave_j_m2,atmos%longwave_down_j_m2,atmos%air_contact_j_m2_K)<0d0)return
  if(atmos%duration_seconds<=0d0.or.atmos%sigma_j_m2_s_K4<=0d0)return
  if(min(atmos%albedo,atmos%emissivity)<0d0.or.max(atmos%albedo,atmos%emissivity)>1d0)return
  out%status=B45_DOMAIN
  if(water%radiation/=0d0.or.water%air_contact/=0d0)return
  f=water;f%air_contact=atmos%air_contact_j_m2_K/10000d0;f%air_temperature=atmos%air_temperature_c
  if(atmos%emissivity==0d0)then
   ! Exact old linear entry, one actual parent. No fictitious nonlinear solve.
   call evaluate(0d0,value,code)
   if(code/=B45_OK)then
    out%status=code;return
   endif
  else
   lo=0d0;hi=50d0
   call evaluate(lo,vlo,code)
   if(code/=B45_OK)then
    out%status=code;return
   endif
   call evaluate(hi,vhi,code)
   cold_upper=code==B45_PARENT.and.out%last_parent_status==E08_DOMAIN
   ! A genuine cold parent refusal is unavailable, never a produced candidate.
   ! The already produced lower parent fixes all unchanged input/domain roles.
   if(code/=B45_OK.and..not.cold_upper)then
    out%status=code;return
   endif
   if(vlo<0.or.(.not.cold_upper.and.vhi>0))then
    out%status=B45_RANGE;return
   endif
   do j=1,96
    if(best_score<=target)exit
    mid=lo/2d0+hi/2d0
    if(mid==lo.or.mid==hi)exit
    out%iterations=j
    call evaluate(mid,value,code)
    if(code==B45_PARENT.and.out%last_parent_status==E08_DOMAIN)then
     hi=mid;cycle ! Actual unavailable cold bracket, with no candidate published.
    endif
    if(code/=B45_OK)then
     out%status=code;return
    endif
    if(value>0)then
     lo=mid
    else
     hi=mid
    endif
   enddo
  endif
  out%status=B45_NUMERIC
  if(.not.available.or.best_score>ATM_LIMIT)return
  if(present(optical_target_j_m2))then
   if(best_score>target)return
  endif
  t=real(best%surface_temperature,real128)
  if(t<0.or.t>50)then
   out%status=B45_RANGE;return
  endif
  sw=(1-real(atmos%albedo,real128))*real(atmos%shortwave_j_m2,real128)
  lw=real(atmos%emissivity,real128)*real(atmos%longwave_down_j_m2,real128)
  emit=real(atmos%emissivity,real128)*real(atmos%sigma_j_m2_s_K4,real128)*real(atmos%duration_seconds,real128)*(t+273.15_real128)**4
  actual=sw+lw-emit
  used=optical(best_x)
  air=real(atmos%air_contact_j_m2_K,real128)*(real(atmos%air_temperature_c,real128)-t)
  ! Rebuild full stocks/exterior; parent closing residuals are never summed.
  stock=0;external=0;n=size(r%material)
  cw=real(r%material(1)%liquid_heat_capacity_j_cm3_k,real128);cg=real(r%material(1)%gas_heat_capacity_j_cm3_k,real128)
  do j=1,n
   c0=real(r%material(j)%solid_heat_capacity_j_cm3_k,real128)+cw*real(r%water0(j),real128)+cg*(real(r%material(j)%theta_sat,real128)-real(r%water0(j),real128))
   c1=real(r%material(j)%solid_heat_capacity_j_cm3_k,real128)+cw*real(r%water1(j),real128)+cg*(real(r%material(j)%theta_sat,real128)-real(r%water1(j),real128))
   stock=stock+real(r%dz(j),real128)*(c1*real(best%soil%temperature(j),real128)-c0*real(r%temperature0(j),real128))
   if(r%water_in(j)>0)external=external+cw*real(r%water_in(j),real128)*real(r%water_source_t(j),real128)
   if(r%gas_in(j)>0)external=external+cg*real(r%gas_in(j),real128)*real(r%gas_source_t(j),real128)
   external=external-(cw*real(r%water_out(j),real128)+cg*real(r%gas_out(j),real128))*real(best%soil%temperature(j),real128)
  enddo
  external=external+real(r%heat_into(2),real128)
  if(r%contact(2)>0)external=external+real(r%contact(2),real128)*(real(r%contact_t(2),real128)-real(best%soil%temperature(n),real128))
  if(r%water_face(n+1)<0)then
   external=external-cw*real(r%water_face(n+1),real128)*real(r%water_boundary_t(2),real128)
  else
   external=external-cw*real(r%water_face(n+1),real128)*real(best%soil%temperature(n),real128)
  endif
  if(r%gas_face(n+1)<0)then
   external=external-cg*real(r%gas_face(n+1),real128)*real(r%gas_boundary_t(2),real128)
  else
   external=external-cg*real(r%gas_face(n+1),real128)*real(best%soil%temperature(n),real128)
  endif
  rain=cw*real(water%rain,real128)*real(water%rain_temperature,real128)
  vapor=real(water%evaporation,real128)*(2501.0_real128+real(1.819d0,real128)*t)
  runoff=cw*real(water%runoff,real128)*t
  skin=(actual+air)/SCALE+rain-vapor-runoff-real(best%soil%conductive_energy(1),real128)-real(best%soil%water_energy(1),real128)
  whole=stock-external-(actual+air)/SCALE-rain+vapor+runoff
  out%status=B45_ENERGY
  if(any(.not.ieee_is_finite([stock,external,skin,whole,actual,used,air])))return
  if(abs(skin)>SOIL_LIMIT.or.abs(whole)>SOIL_LIMIT.or.abs(actual-used)>ATM_LIMIT)return
  out%bare=best;out%trial_skin_c=best_x;out%optical_used_j_m2=real(used,real64);out%optical_actual_j_m2=real(actual,real64)
  out%optical_law_residual_j_m2=real(actual-used,real64)
  out%absorbed_shortwave_j_m2=real(sw,real64);out%absorbed_longwave_j_m2=real(lw,real64);out%outgoing_longwave_j_m2=real(emit,real64);out%sensible_air_j_m2=real(air,real64)
  out%soil_stock_change_j_cm2=real(stock,real64);out%external_soil_j_cm2=real(external,real64)
  out%skin_residual_j_cm2=real(skin,real64);out%combined_residual_j_cm2=real(whole,real64)
  out%status=B45_OK;out%produced=.true.
 contains
  function optical(x)result(q)
   real(real64),intent(in)::x
   real(real128)::q
   q=(1-real(atmos%albedo,real128))*real(atmos%shortwave_j_m2,real128)+real(atmos%emissivity,real128)* &
    (real(atmos%longwave_down_j_m2,real128)-real(atmos%sigma_j_m2_s_K4,real128)*real(atmos%duration_seconds,real128)*(real(x,real128)+273.15_real128)**4)
  end function
  subroutine evaluate(x,y,code)
   real(real64),intent(in)::x
   real(real128),intent(out)::y
   integer,intent(out)::code
   real(real128)::q,gap
   y=0;code=B45_NUMERIC;q=optical(x)
   if(.not.ieee_is_finite(q).or.abs(q)>real(huge(1d0),real128)/4)return
   f%radiation=real(q/SCALE,real64)
   call trial_bare_surface15(r,f,parent);out%parent_calls=out%parent_calls+1;out%last_parent_status=parent%status
   if(associated(callback))call callback(x,r,f,parent)
   code=B45_PARENT
   if(.not.parent%produced)return
   code=B45_NUMERIC
   if(.not.ieee_is_finite(parent%surface_temperature).or.abs(parent%surface_temperature)>1d6)return
   y=real(parent%surface_temperature,real128)-real(x,real128)
   gap=optical(parent%surface_temperature)-q;score=abs(gap)
   if(.not.ieee_is_finite(score))return
   if(.not.available.or.score<best_score)then
    best=parent;best_x=x;best_score=score;available=.true.
   endif
   code=B45_OK
  end subroutine
 end subroutine
end module
