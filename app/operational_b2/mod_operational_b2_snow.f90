! Mass-only adapter to original SWAP snow globals. PW31 owns phase and energy.
! Native ssnow is a projection, never a second phase solver. No melt law here.
module mod_operational_b2_snow
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use MOD_snow,only:ssnow,slw,gsnow,snrai,melt,subl
 use mod_b2_surface_phase_pool,only:b2_phase_pool_state_t,b2_phase_pool_result_t
 use mod_phase_energy13,only:PE_MASS_LIMIT
 implicit none
 private
 integer,parameter,public::OP_SNOW_OK=0,OP_SNOW_INPUT=1,OP_SNOW_ORIGIN=2,OP_SNOW_STALE=3,OP_SNOW_BALANCE=4
 type,public::operational_snow_snapshot_t
  type(b2_phase_pool_state_t)::pool
  real(real64)::native_total_cm=0,native_liquid_cm=0
  integer(int64)::revision=-1
 end type
 type,public::operational_snow_flux_t
  ! Interval amounts in mm water equivalent; vapor is signed (+out, -deposition).
  real(real64)::snow_in=0,rain_in=0,material_in=0,material_out=0
  real(real64)::drain_to_soil=0,vapor_out=0
 end type
 logical,save::initialized=.false.
 integer(int64),save::revision=0
 type(b2_phase_pool_state_t),save::committed
 real(real64),save::projected_total=0,projected_liquid=0
 public::initialize_operational_snow,observe_operational_snow,commit_operational_snow
 public::commit_operational_snow_material
contains
 subroutine initialize_operational_snow(initial_c,policy,status)
  real(real64),intent(in)::initial_c
  character(*),intent(in)::policy
  integer,intent(out)::status
  type(b2_phase_pool_state_t)::p
  status=OP_SNOW_INPUT
  if(initialized)return
  if(.not.all(ieee_is_finite([ssnow,slw,initial_c])))return
  if(min(ssnow,slw)<0.or.slw>ssnow)return
  ! Original model stores no snow enthalpy: nonempty initialization is a
  ! declared new assumption, never a temperature inferred from its CSV/soil.
  if(ssnow>0)then
   if(policy/='EXPLICIT_LEGACY_ALL_ICE_SNOW_ORIGIN')return
  elseif(policy/='EMPTY_INITIAL_STOCK')then
   return
  endif
  p%water%liquid=slw*10;p%water%ice=(ssnow-slw)*10
  p%water%temperature=initial_c;p%snow_ice=p%water%ice
  if(.not.valid_pool(p))return
  committed=p;projected_total=ssnow;projected_liquid=slw
  initialized=.true.;status=OP_SNOW_OK
 end subroutine

 subroutine observe_operational_snow(base,status)
  type(operational_snow_snapshot_t),intent(out)::base
  integer,intent(out)::status
  base=operational_snow_snapshot_t();status=OP_SNOW_ORIGIN
  if(.not.initialized)return
  status=OP_SNOW_STALE
  if(ssnow/=projected_total.or.slw/=projected_liquid)return
  base%pool=committed;base%revision=revision
  base%native_total_cm=ssnow;base%native_liquid_cm=slw
  status=OP_SNOW_OK
 end subroutine

 subroutine commit_operational_snow(base,trial,flux,seconds,status,gross_snow_mm)
  type(operational_snow_snapshot_t),intent(in)::base
  type(b2_phase_pool_result_t),intent(in)::trial
  type(operational_snow_flux_t),intent(in)::flux
  real(real64),intent(in)::seconds
  integer,intent(out)::status
  ! Whole exterior snowfall, distinct from net PACK input after interception.
  real(real64),intent(in)::gross_snow_mm
  real(real64)::days,new_total,new_liquid
  call validate_operational_snow_trial(base,trial,flux,status)
  if(status/=OP_SNOW_OK)return
  status=OP_SNOW_INPUT
  if(.not.all(ieee_is_finite([seconds,gross_snow_mm])))return
  if(seconds<=0.or.gross_snow_mm<0)return
  days=seconds/86400d0
  if(days<=0)return
  new_total=(trial%candidate%water%liquid+trial%candidate%water%ice)/10
  new_liquid=trial%candidate%water%liquid/10
  if(.not.all(ieee_is_finite([new_total,new_liquid,gross_snow_mm/(10*days), &
   flux%vapor_out/(10*days)])))return
  ! All rejection paths above leave every native/canonical byte unchanged.
  ! Original integral(3) accumulates accepted rates once; it is NOT called here.
  ssnow=new_total;slw=new_liquid
  gsnow=gross_snow_mm/(10*days);subl=flux%vapor_out/(10*days)
  ! B2 publishes whole liquid rain in graidt and total drainage in nraidt.
  ! CSV adds snrai to graidt; HeadCalc adds melt to nraidt. Avoid duplication.
  ! Actual pack rain/fusion/drainage remain in the native phase receipt.
  snrai=0;melt=0
  committed=trial%candidate;projected_total=ssnow;projected_liquid=slw
  revision=revision+1;status=OP_SNOW_OK
 end subroutine

 subroutine validate_operational_snow_trial(base,trial,flux,status)
  type(operational_snow_snapshot_t),intent(in)::base
  type(b2_phase_pool_result_t),intent(in)::trial
  type(operational_snow_flux_t),intent(in)::flux
  integer,intent(out)::status
  real(real128)::stock0,stock1,residual
  status=OP_SNOW_ORIGIN
  if(.not.initialized)return
  status=OP_SNOW_STALE
  if(base%revision/=revision)return
  if(ssnow/=base%native_total_cm.or.slw/=base%native_liquid_cm)return
  if(ssnow/=projected_total.or.slw/=projected_liquid)return
  if(.not.same_pool(base%pool,committed))return
  status=OP_SNOW_INPUT
  if(.not.trial%produced.or..not.trial%ledger%admissible)return
  if(.not.valid_pool(trial%candidate))return
  ! Bind the native phase receipt to THIS old state and this candidate.
  ! An admissible result from a different interval is not a commit permit.
  status=OP_SNOW_ORIGIN
  if(.not.allocated(trial%caloric%m0).or..not.allocated(trial%caloric%m1))return
  if(.not.allocated(trial%caloric%phase).or..not.allocated(trial%caloric%t0))return
  if(.not.allocated(trial%caloric%t1))return
  if(size(trial%caloric%phase)/=3)return
  if(any(trial%caloric%phase/=[1,2,3]))return
  if(any(shape(trial%caloric%m0)/=[3,1]).or.any(shape(trial%caloric%m1)/=[3,1]))return
  if(size(trial%caloric%t0)/=1.or.size(trial%caloric%t1)/=1)return
  if(any(trial%caloric%m0(:,1)/=[committed%water%liquid,0d0,committed%water%ice]))return
  if(any(trial%caloric%m1(:,1)/=[trial%candidate%water%liquid,0d0,trial%candidate%water%ice]))return
  if(committed%water%liquid+committed%water%ice>0)then
   if(trial%caloric%t0(1)/=committed%water%temperature)return
  endif
  if(trial%caloric%t1(1)/=trial%candidate%water%temperature)return
  status=OP_SNOW_INPUT
  if(.not.all(ieee_is_finite([flux%snow_in,flux%rain_in,flux%material_in, &
   flux%material_out,flux%drain_to_soil,flux%vapor_out])))return
  if(min(flux%snow_in,flux%rain_in,flux%material_in,flux%material_out,flux%drain_to_soil)<0)return
  ! This adapter excludes pond: drain/export must already have been removed
  ! from the canonical candidate by the owning phase transaction.
  stock0=real(committed%water%liquid,real128)+committed%water%ice
  stock1=real(trial%candidate%water%liquid,real128)+trial%candidate%water%ice
  residual=stock1-stock0-real(flux%snow_in,real128)-flux%rain_in-flux%material_in+ &
   flux%material_out+flux%drain_to_soil+flux%vapor_out
  status=OP_SNOW_BALANCE
  if(abs(residual)>real(PE_MASS_LIMIT,real128))return
  status=OP_SNOW_OK
 end subroutine

 subroutine commit_operational_snow_material(base,trial,flux,status)
  type(operational_snow_snapshot_t),intent(in)::base
  type(b2_phase_pool_result_t),intent(in)::trial
  type(operational_snow_flux_t),intent(in)::flux
  integer,intent(out)::status
  real(real64)::new_total,new_liquid
  call validate_operational_snow_trial(base,trial,flux,status)
  if(status/=OP_SNOW_OK)return
  status=OP_SNOW_INPUT
  ! Structural transfer only: no elapsed time, atmosphere, precipitation,
  ! arbitrary heat or exterior material export is manufactured by this seam.
  if(any([flux%snow_in,flux%rain_in,flux%material_out,flux%vapor_out]/=0))return
  if(.not.allocated(trial%caloric%heat))return
  if(.not.all(ieee_is_finite(trial%caloric%heat)))return
  if(any(trial%caloric%heat/=0))return
  new_total=(trial%candidate%water%liquid+trial%candidate%water%ice)/10
  new_liquid=trial%candidate%water%liquid/10
  if(.not.all(ieee_is_finite([new_total,new_liquid])))return
  ssnow=new_total;slw=new_liquid
  committed=trial%candidate;projected_total=ssnow;projected_liquid=slw
  revision=revision+1;status=OP_SNOW_OK
  ! Native rates/integrals/time are deliberately untouched. The caller commits
  ! the matching canopy loss and liquid Pond increment in the SAME transaction.
 end subroutine

 pure logical function valid_pool(p)result(valid)
  type(b2_phase_pool_state_t),intent(in)::p
  valid=.false.
  if(.not.all(ieee_is_finite([p%water%liquid,p%water%ice,p%water%temperature,p%snow_ice])))return
  if(min(p%water%liquid,p%water%ice,p%snow_ice)<0.or.p%snow_ice>p%water%ice)return
  if(p%water%temperature<0.and.p%water%liquid/=0)return
  if(p%water%temperature>0.and.p%water%ice/=0)return
  valid=.true.
 end function
 pure logical function same_pool(a,b)result(same)
  type(b2_phase_pool_state_t),intent(in)::a,b
  same=a%water%liquid==b%water%liquid.and.a%water%ice==b%water%ice.and. &
   a%water%temperature==b%water%temperature.and.a%snow_ice==b%snow_ice
 end function
end module
