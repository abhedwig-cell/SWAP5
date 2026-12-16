! One canonical PW31 ground+pond inventory. Native Pond/SSNOW/SLW are views.
! Component transaction only: the original HeadCalc still owns hydraulics.
module mod_operational_b2_ground_pond
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_surface_phase_pool
 use mod_phase_energy13,only:PE_MASS_LIMIT,observe_specific_enthalpy_phase_energy13,PE_OK
 implicit none
 private
 integer,parameter,public::GP_OK=0,GP_INPUT=1,GP_INITIAL=2,GP_STALE=3,GP_PHASE=4,GP_PORTS=5,GP_NATIVE=6
 type,public::ground_pond_projection_t
  real(real64)::native_pond_cm=0,ssnow_cm=0,slw_cm=0
  real(real64)::free_liquid_mm=0,retained_liquid_mm=0,total_ice_mm=0,snow_origin_ice_mm=0
  real(real64)::temperature_c=0,energy_j_m2=0,native_alias_error_mm=0
 end type
 type,public::ground_pond_native_ports_t
  ! ACTUAL integrated native trial amounts, not potentials. qtop is +up.
  logical::observed=.false.,native_water_admitted=.false.
  real(real64)::seconds=0,qtop_mm=0,runoff_mm=0,reva_mm=0,epd_mm=0,pack_vapor_mm=0
  real(real64)::native_liquid_input_mm=0,phase_source_applied_mm=0
  real(real64)::pond_begin_cm=0,pond_end_cm=0,soil_donor_c=0
 end type
 type,public::ground_pond_owner_t
  private
  logical::ready=.false.
  integer(int64)::revision=0
  character(64)::case_identity=''
  type(b2_phase_pool_parameters_t)::parameters
  type(b2_phase_pool_state_t)::canonical
  type(ground_pond_projection_t)::projection
 end type
 type,public::ground_pond_snapshot_t
  private
  type(ground_pond_owner_t)::frozen
 end type
 type,public::ground_pond_trial_t
  private
  logical::produced=.false.,native_match=.false.
  type(ground_pond_owner_t)::origin
  type(b2_phase_pool_result_t)::phase
  type(ground_pond_projection_t)::projection
  type(ground_pond_native_ports_t)::ports
  real(real64)::phase_source_mm=0,source_error_mm=0,projection_error_mm=0
  real(real64)::port_identity_mm=0,liquid_out_j_m2=0,soil_in_j_m2=0
 end type
 public::initialize_empty_ground_pond,observe_ground_pond,trial_ground_pond,observe_ground_pond_trial,commit_ground_pond
contains
 subroutine initialize_empty_ground_pond(owner,p,case_identity,original_swinco,pond_cm,ssnow_cm,slw_cm,status)
  type(ground_pond_owner_t),intent(inout)::owner
  type(b2_phase_pool_parameters_t),intent(in)::p
  character(*),intent(in)::case_identity
  integer,intent(in)::original_swinco
  real(real64),intent(in)::pond_cm,ssnow_cm,slw_cm
  integer,intent(out)::status
  type(ground_pond_owner_t)::next
  type(b2_phase_pool_forcing_t)::zero
  type(b2_phase_pool_result_t)::actual
  status=GP_INITIAL
  if(owner%ready.or.original_swinco/=1.or.len_trim(case_identity)/=64)return
  if(.not.all(ieee_is_finite([pond_cm,ssnow_cm,slw_cm])))return
  ! Nonempty old Pond has no temperature authority. Never infer one here.
  if(any([pond_cm,ssnow_cm,slw_cm]/=0))return
  call trial_b2_surface_phase_pool(p,next%canonical,zero,actual)
  if(.not.actual%produced.or..not.actual%ledger%admissible)return
  next%ready=.true.;next%case_identity=case_identity;next%parameters=p
  owner=next;status=GP_OK
 end subroutine

 subroutine observe_ground_pond(owner,pond_cm,ssnow_cm,slw_cm,snapshot,projection,status)
  type(ground_pond_owner_t),intent(in)::owner
  real(real64),intent(in)::pond_cm,ssnow_cm,slw_cm
  type(ground_pond_snapshot_t),intent(out)::snapshot
  type(ground_pond_projection_t),intent(out)::projection
  integer,intent(out)::status
  snapshot=ground_pond_snapshot_t();projection=ground_pond_projection_t();status=GP_INITIAL
  if(.not.owner%ready)return
  status=GP_STALE
  if(.not.aliases_equal(owner%projection,pond_cm,ssnow_cm,slw_cm))return
  snapshot%frozen=owner;projection=owner%projection;status=GP_OK
 end subroutine

 subroutine trial_ground_pond(snapshot,p,incoming,ports,trial,status)
  type(ground_pond_snapshot_t),intent(in)::snapshot
  type(b2_phase_pool_parameters_t),intent(in)::p
  ! Ground exterior/raw material only. Native qtop/runoff/vapor added below.
  type(b2_phase_pool_forcing_t),intent(in)::incoming
  type(ground_pond_native_ports_t),intent(in)::ports
  type(ground_pond_trial_t),intent(out)::trial
  integer,intent(out)::status
  type(b2_phase_pool_parameters_t)::no_overflow
  type(b2_phase_pool_forcing_t)::f
  type(b2_phase_pool_result_t)::v
  real(real128)::bound,phase_source,identity,liquid_in,liquid_net_vapor,retained0,retained1,h,e
  real(real64)::upper,exfil,liquid_out,vapor
  integer::st
  trial=ground_pond_trial_t();status=GP_INITIAL
  if(.not.snapshot%frozen%ready)return
  status=GP_STALE
  if(.not.same_parameters(p,snapshot%frozen%parameters))return
  status=GP_INPUT
  if(.not.ports%observed)return
  if(.not.all(ieee_is_finite([ports%seconds,ports%qtop_mm,ports%runoff_mm,ports%reva_mm,ports%epd_mm, &
   ports%pack_vapor_mm,ports%native_liquid_input_mm,ports%phase_source_applied_mm,ports%pond_begin_cm, &
   ports%pond_end_cm,ports%soil_donor_c])))return
  if(ports%seconds<=0.or.min(ports%runoff_mm,ports%native_liquid_input_mm,ports%pond_begin_cm,ports%pond_end_cm)<0)return
  if(ports%pond_begin_cm/=snapshot%frozen%projection%native_pond_cm)return
  ! Avoid ever counting a native port a second time through the raw forcing.
  if(any([incoming%infiltration,incoming%exfiltration,incoming%vapor_export]/=0))return
  if(.not.all(ieee_is_finite([incoming%rain,incoming%snow,incoming%material_liquid_in, &
   incoming%material_ice_in,incoming%heat_j_m2,incoming%rain_c,incoming%snow_c, &
   incoming%material_liquid_c,incoming%material_ice_c,incoming%vapor_donor_c])))return
  if(min(incoming%rain,incoming%snow,incoming%material_liquid_in,incoming%material_ice_in)<0)return
  exfil=max(0d0,ports%qtop_mm);liquid_out=max(0d0,-ports%qtop_mm)+ports%runoff_mm
  vapor=ports%reva_mm+ports%epd_mm+ports%pack_vapor_mm
  if(.not.all(ieee_is_finite([exfil,liquid_out,vapor])))return
  f=incoming;f%exfiltration=exfil;f%soil_donor_c=ports%soil_donor_c
  f%infiltration=liquid_out;f%vapor_export=vapor
  ! A provable actual-water upper bound, not an overflow law or huge/floor.
  ! Original HeadCalc PONDMX/RSRO runoff is the explicit actual runoff port.
  bound=real(snapshot%frozen%canonical%water%liquid,real128)+snapshot%frozen%canonical%water%ice+ &
   real(f%rain,real128)+f%snow+f%material_liquid_in+f%material_ice_in+exfil+max(0d0,-vapor)
  if(.not.ieee_is_finite(bound).or.bound>real(huge(0d0),real128))return
  upper=real(bound,real64)
  if(real(upper,real128)<bound)upper=nearest(upper,1d0)
  if(.not.ieee_is_finite(upper))return
  no_overflow=p;no_overflow%pond_capacity=upper
  call trial_b2_surface_phase_pool(no_overflow,snapshot%frozen%canonical,f,v)
  status=GP_PHASE
  if(.not.v%produced.or..not.v%ledger%admissible)return
  if(v%runoff/=0)return
  if(v%infiltration/=liquid_out)return
  trial%origin=snapshot%frozen;trial%ports=ports;trial%phase=v
  call project_phase(v,trial%projection,st)
  if(st/=GP_OK)return
  retained0=real(snapshot%frozen%projection%retained_liquid_mm,real128)
  retained1=real(trial%projection%retained_liquid_mm,real128)
  liquid_in=real(v%caloric%source_in(1,1),real128)-exfil
  ! Binding contract: HeadCalc receives the SAME raw external liquid inputs;
  ! PW31 freezing/melting/retention uses the separate INTERNAL phase port.
  ! An unrelated/missing source must not be hidden by that internal port.
  status=GP_PORTS
  if(abs(liquid_in-real(ports%native_liquid_input_mm,real128))>real(PE_MASS_LIMIT,real128))return
  liquid_net_vapor=real(v%caloric%transfer(1,2,1),real128)-v%caloric%transfer(2,1,1)
  ! Independent native-ledger assembly of the INTERNAL hydraulic phase port.
  ! It is NOT the pond stock residual relabeled as an exterior source.
  phase_source=liquid_in-real(ports%native_liquid_input_mm,real128)+ &
   real(ports%reva_mm,real128)+ports%epd_mm-liquid_net_vapor+ &
   real(v%caloric%transfer(3,1,1),real128)-v%caloric%transfer(1,3,1)+retained0-retained1
  identity=real(trial%projection%free_liquid_mm,real128)-snapshot%frozen%projection%free_liquid_mm+ &
   real(ports%reva_mm,real128)+ports%epd_mm-ports%native_liquid_input_mm+ports%runoff_mm-ports%qtop_mm-phase_source
  if(.not.all(ieee_is_finite([phase_source,identity])))return
  status=GP_PORTS
  if(abs(identity)>real(PE_MASS_LIMIT,real128))return
  if(abs(phase_source)>real(huge(0d0),real128))return
  trial%phase_source_mm=real(phase_source,real64);trial%port_identity_mm=real(identity,real64)
  e=real(ports%phase_source_applied_mm,real128)-trial%phase_source_mm
  if(abs(e)>real(huge(0d0),real128))return
  trial%source_error_mm=real(e,real64)
  e=real(ports%pond_end_cm,real128)*10-trial%projection%free_liquid_mm
  if(abs(e)>real(huge(0d0),real128))return
  trial%projection_error_mm=real(e,real64)
  call observe_specific_enthalpy_phase_energy13(v%caloric,1,v%caloric%t1(1),.true.,h,st)
  if(st/=PE_OK)return
  e=real(liquid_out,real128)*h
  if(.not.ieee_is_finite(e).or.abs(e)>real(huge(0d0),real128))return
  trial%liquid_out_j_m2=real(e,real64)
  if(exfil>0)then
   call observe_specific_enthalpy_phase_energy13(v%caloric,1,ports%soil_donor_c,.true.,h,st)
   if(st/=PE_OK)return
   e=real(exfil,real128)*h
   if(.not.ieee_is_finite(e).or.abs(e)>real(huge(0d0),real128))return
   trial%soil_in_j_m2=real(e,real64)
  endif
  trial%native_match=ports%native_water_admitted.and.abs(trial%source_error_mm)<=PE_MASS_LIMIT.and. &
   abs(trial%projection_error_mm)<=PE_MASS_LIMIT
  trial%produced=.true.;status=GP_OK
 end subroutine

 subroutine observe_ground_pond_trial(trial,phase,projection,phase_source_mm,native_match,status, &
  source_error_mm,projection_error_mm,port_identity_mm,liquid_out_j_m2,soil_in_j_m2)
  type(ground_pond_trial_t),intent(in)::trial
  type(b2_phase_pool_result_t),intent(out)::phase
  type(ground_pond_projection_t),intent(out)::projection
  real(real64),intent(out)::phase_source_mm
  logical,intent(out)::native_match
  integer,intent(out)::status
  real(real64),optional,intent(out)::source_error_mm,projection_error_mm,port_identity_mm,liquid_out_j_m2,soil_in_j_m2
  phase=b2_phase_pool_result_t();projection=ground_pond_projection_t();phase_source_mm=0;native_match=.false.;status=GP_PHASE
  if(.not.trial%produced)return
  phase=trial%phase;projection=trial%projection;phase_source_mm=trial%phase_source_mm;native_match=trial%native_match
  if(present(source_error_mm))source_error_mm=trial%source_error_mm
  if(present(projection_error_mm))projection_error_mm=trial%projection_error_mm
  if(present(port_identity_mm))port_identity_mm=trial%port_identity_mm
  if(present(liquid_out_j_m2))liquid_out_j_m2=trial%liquid_out_j_m2
  if(present(soil_in_j_m2))soil_in_j_m2=trial%soil_in_j_m2
  status=GP_OK
 end subroutine

 subroutine commit_ground_pond(owner,snapshot,trial,native_pond_end_cm,ssnow_cm,slw_cm,projection,status)
  type(ground_pond_owner_t),intent(inout)::owner
  type(ground_pond_snapshot_t),intent(in)::snapshot
  type(ground_pond_trial_t),intent(in)::trial
  real(real64),intent(in)::native_pond_end_cm,ssnow_cm,slw_cm
  type(ground_pond_projection_t),intent(out)::projection
  integer,intent(out)::status
  type(ground_pond_owner_t)::next
  projection=ground_pond_projection_t();status=GP_STALE
  if(.not.same_origin(owner,snapshot%frozen).or..not.same_origin(owner,trial%origin))return
  if(ssnow_cm/=owner%projection%ssnow_cm.or.slw_cm/=owner%projection%slw_cm)return
  status=GP_NATIVE
  if(.not.trial%produced.or..not.trial%native_match)return
  if(native_pond_end_cm/=trial%ports%pond_end_cm)return
  ! Preserve actual admitted native Pond bytes; record the <=E13 mass view
  ! discrepancy explicitly. The canonical stock is only PW31, never this view.
  next=owner;next%canonical=trial%phase%candidate;next%projection=trial%projection
  next%projection%native_pond_cm=native_pond_end_cm
  next%projection%native_alias_error_mm=trial%projection_error_mm
  next%revision=owner%revision+1
  owner=next;projection=next%projection;status=GP_OK
 end subroutine

 subroutine project_phase(v,p,status)
  type(b2_phase_pool_result_t),intent(in)::v
  type(ground_pond_projection_t),intent(out)::p
  integer,intent(out)::status
  real(real128)::difference
  p=ground_pond_projection_t();status=GP_PHASE
  if(.not.v%produced.or..not.v%ledger%admissible)return
  p%free_liquid_mm=v%pond_liquid;p%retained_liquid_mm=v%candidate%water%liquid-v%pond_liquid
  p%total_ice_mm=v%candidate%water%ice;p%snow_origin_ice_mm=v%candidate%snow_ice
  if(min(p%free_liquid_mm,p%retained_liquid_mm,p%total_ice_mm,p%snow_origin_ice_mm)<0)return
  p%native_pond_cm=p%free_liquid_mm/10;p%slw_cm=p%retained_liquid_mm/10
  p%ssnow_cm=(p%total_ice_mm+p%retained_liquid_mm)/10
  p%temperature_c=v%candidate%water%temperature;p%energy_j_m2=sum(v%ledger%u1)
  difference=real(p%native_pond_cm,real128)*10+real(p%ssnow_cm,real128)*10- &
   real(v%candidate%water%liquid,real128)-v%candidate%water%ice
  if(abs(difference)>real(PE_MASS_LIMIT,real128))return
  status=GP_OK
 end subroutine

 logical function aliases_equal(p,pond,snow,liquid)result(same)
  type(ground_pond_projection_t),intent(in)::p
  real(real64),intent(in)::pond,snow,liquid
  same=.false.
  if(.not.all(ieee_is_finite([pond,snow,liquid])))return
  same=pond==p%native_pond_cm.and.snow==p%ssnow_cm.and.liquid==p%slw_cm
 end function
 logical function same_origin(a,b)result(same)
  type(ground_pond_owner_t),intent(in)::a,b
  same=a%ready.and.b%ready.and.a%revision==b%revision.and.a%case_identity==b%case_identity
  same=same.and.same_parameters(a%parameters,b%parameters)
  same=same.and.a%canonical%water%liquid==b%canonical%water%liquid.and.a%canonical%water%ice==b%canonical%water%ice
  same=same.and.a%canonical%water%temperature==b%canonical%water%temperature.and.a%canonical%snow_ice==b%canonical%snow_ice
  same=same.and.aliases_equal(a%projection,b%projection%native_pond_cm,b%projection%ssnow_cm,b%projection%slw_cm)
 end function
 logical function same_parameters(a,b)result(same)
  type(b2_phase_pool_parameters_t),intent(in)::a,b
  same=.false.
  if(.not.all(ieee_is_finite([a%phase%ice_cp,a%phase%tmin,a%phase%tmax,a%retention,a%pond_capacity, &
   a%snow_density,a%ice_density,a%water_density,a%snow_k,a%ice_k,a%water_k, &
   b%phase%ice_cp,b%phase%tmin,b%phase%tmax,b%retention,b%pond_capacity, &
   b%snow_density,b%ice_density,b%water_density,b%snow_k,b%ice_k,b%water_k])))return
  same=a%phase%available.eqv.b%phase%available
  same=same.and.a%phase%owner==b%phase%owner
  same=same.and.all([a%phase%ice_cp,a%phase%tmin,a%phase%tmax,a%retention,a%pond_capacity, &
   a%snow_density,a%ice_density,a%water_density,a%snow_k,a%ice_k,a%water_k]== &
   [b%phase%ice_cp,b%phase%tmin,b%phase%tmax,b%retention,b%pond_capacity, &
   b%snow_density,b%ice_density,b%water_density,b%snow_k,b%ice_k,b%water_k])
 end function
end module
