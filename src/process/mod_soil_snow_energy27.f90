! Read-only assembly of literal E08 soil and E18 original isothermal snow.
! Independent supplied atmospheric heat is tested, never inferred from melting.
module mod_soil_snow_energy27
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_energy08
 use mod_snow_process
 use mod_snow_phase_energy18
 use mod_phase_energy13,only:PE_PURE_CONDUCTION
 implicit none
 private
 integer,parameter,public::E27_OK=0,E27_DOMAIN=2701,E27_JOIN=2702,E27_SOIL=2703, &
  E27_SNOW=2704,E27_ENERGY=2705
 type,public::soil_snow27_request_t
  type(soil_energy08_request_t)::soil
  type(snow_parameters_t)::snow_parameters
  type(snow_state_t)::snow_prior
  type(snow_forcing_t)::snow_forcing
  type(snow_caloric18_inputs_t)::caloric
  real(real64)::t0=0d0,t1=0d0,contact_j_cm2_k=0d0
  logical::contact_known=.false.
  character(len=128)::contact_owner=''
  character(len=128)::atmospheric_heat_owner=''
 end type
 type,public::soil_snow27_result_t
  integer::status=E27_DOMAIN
  logical::candidate_available=.false.,evaluated=.false.
  logical::whole_swap_energy_qualified=.false.,phase_equilibrium_qualified=.false.
  type(soil_energy08_result_t)::observed_soil
  type(snow_phase_energy18_result_t)::observed_snow
  type(snow_state_t)::candidate_snow
  real(real64),allocatable::candidate_temperature(:)
  real(real64)::soil_u0=0d0,soil_u1=0d0,snow_u0=0d0,snow_u1=0d0
  real(real64)::soil_external=0d0,snow_external=0d0,residual=0d0
  real(real64)::contact_into_soil=0d0,contact_conversion_roundoff=0d0
 end type
 public::trial_soil_snow27
contains
 subroutine trial_soil_snow27(r,out)
  type(soil_snow27_request_t),intent(in)::r
  type(soil_snow27_result_t),intent(out)::out
  type(soil_energy08_request_t)::s
  type(snow_caloric18_inputs_t)::c
  type(snow_state_t)::ss
  type(snow_flux_result_t)::sf
  type(snow_diagnostics_t)::sd
  type(snow_phase_observation18_t)::phase
  integer::n,i
  real(real128)::u0,u1,su0,su1,soil_external,snow_external,residual,t,q,cw,cg
  out=soil_snow27_result_t()
  if(.not.r%contact_known.or.len_trim(r%contact_owner)==0)return
  if(len_trim(r%atmospheric_heat_owner)==0)return
  if(.not.ieee_is_finite(r%contact_j_cm2_k).or.r%contact_j_cm2_k<0d0)return
  if(.not.ieee_is_finite(r%t0).or..not.ieee_is_finite(r%t1))return
  ! Reject pre-existing unsupported soil phases; never clear their flags.
  if(r%soil%phase_change_active.or.r%soil%vapor_active.or.r%soil%snow_active.or. &
     r%soil%macro_active.or.r%soil%mechanical_active)return
  if(.not.allocated(r%soil%material))return
  n=size(r%soil%material);if(n<1)return
  if(.not.allocated(r%soil%water_face).or..not.allocated(r%soil%gas_face))return
  if(size(r%soil%water_face)/=n+1.or.size(r%soil%gas_face)/=n+1)return
  do i=1,n
   if(.not.r%soil%material(i)%ready())return
   if(r%soil%material(i)%reference_temperature_c/=0d0.or. &
      r%soil%material(i)%liquid_heat_capacity_j_cm3_k/=4.18d0)return
  enddo
  out%status=E27_JOIN
  ! This interface owns the sole top contact. No hidden top forcing discarded.
  if(r%soil%heat_into(1)/=0d0.or.r%soil%contact(1)/=0d0)return
  if(.not.r%soil%heat_available(1))return
  if(r%soil%gas_face(1)/=0d0)return
  if(.not.r%soil%water_boundary_available(1).or.r%soil%water_boundary_t(1)/=0d0)return
  if(any(r%caloric%conduction_j_m2/=0d0).or.any(r%caloric%conduction_known))return
  if(r%caloric%conduction_role/=0.or.len_trim(r%caloric%conduction_owner)/=0)return
  if(r%caloric%kg_m2_per_cm/=10d0)return
  call evaluate_snow_phase_reference_call(r%snow_parameters,r%snow_prior,r%snow_forcing, &
   r%t0,r%t1,ss,sf,sd,phase)
  out%status=E27_SNOW
  if(.not.phase%available.or.phase%warm_soil_bypass)return
  if(phase%ice0_cm<=0d0.or.phase%ice1_cm<=0d0)return
  out%status=E27_JOIN
  if(r%soil%water_face(1)/=phase%liquid_export_cm)return
  s=r%soil;s%contact(1)=r%contact_j_cm2_k;s%contact_t(1)=0d0;s%contact_available(1)=.true.
  call trial_soil_energy08(s,out%observed_soil)
  out%status=E27_SOIL
  if(.not.out%observed_soil%produced)return
  out%contact_into_soil=out%observed_soil%conductive_energy(1)
  c=r%caloric;c%conduction_j_m2=[0d0,1d4*out%contact_into_soil]
  c%conduction_known=.true.;c%conduction_role=PE_PURE_CONDUCTION
  c%conduction_owner='soil-snow27/'//trim(r%contact_owner)
  call evaluate_snow_phase_energy18(r%snow_parameters,r%snow_prior,r%snow_forcing, &
   r%t0,r%t1,c,out%observed_snow)
  out%status=E27_SNOW
  if(.not.same_phase(phase,out%observed_snow%phase))return
  if(.not.out%observed_snow%admissible)return
  ! Endpoint inventory and external transfers: no internal contact/melt double count.
  cw=real(s%material(1)%liquid_heat_capacity_j_cm3_k,real128)
  cg=real(s%material(1)%gas_heat_capacity_j_cm3_k,real128)
  u0=0;u1=0
  do i=1,n
   u0=u0+stock(i,s%water0(i),s%temperature0(i))
   u1=u1+stock(i,s%water1(i),out%observed_soil%temperature(i))
  enddo
  su0=-333580.0_real128*real(c%kg_m2_per_cm*phase%ice0_cm,real128)/10000
  su1=-333580.0_real128*real(c%kg_m2_per_cm*phase%ice1_cm,real128)/10000
  soil_external=real(s%heat_into(2),real128)
  if(s%contact(2)>0d0)soil_external=soil_external+real(s%contact(2),real128)* &
   (real(s%contact_t(2),real128)-real(out%observed_soil%temperature(n),real128))
  t=real(out%observed_soil%temperature(n),real128)
  if(s%water_face(n+1)<0d0)t=real(s%water_boundary_t(2),real128)
  soil_external=soil_external-cw*real(s%water_face(n+1),real128)*t
  t=real(out%observed_soil%temperature(n),real128)
  if(s%gas_face(n+1)<0d0)t=real(s%gas_boundary_t(2),real128)
  soil_external=soil_external-cg*real(s%gas_face(n+1),real128)*t
  do i=1,n
   t=real(out%observed_soil%temperature(i),real128)
   soil_external=soil_external-(cw*real(s%water_out(i),real128)+cg*real(s%gas_out(i),real128))*t
   ! Unavailable inactive donor values may be NaN. Do not evaluate 0*NaN.
   if(s%water_in(i)>0d0)soil_external=soil_external+cw*real(s%water_in(i),real128)*real(s%water_source_t(i),real128)
   if(s%gas_in(i)>0d0)soil_external=soil_external+cg*real(s%gas_in(i),real128)*real(s%gas_source_t(i),real128)
  enddo
  snow_external=real(c%external_heat_j_m2,real128)
  if(phase%snowfall_cm>0d0)snow_external=snow_external+real(c%kg_m2_per_cm*phase%snowfall_cm,real128)* &
   (-333580.0_real128+real(c%cp(3),real128)*real(c%snow_donor_temperature_c,real128))
  if(phase%rain_cm>0d0)snow_external=snow_external+real(c%kg_m2_per_cm*phase%rain_cm,real128)* &
   4180.0_real128*real(c%rain_donor_temperature_c,real128)
  snow_external=(snow_external-real(c%kg_m2_per_cm*phase%sublimation_cm,real128)*2501000.0_real128)/10000
  q=real(c%conduction_j_m2(2),real128)/10000-real(out%contact_into_soil,real128)
  residual=(u1-u0)+(su1-su0)-soil_external-snow_external
  out%soil_u0=real(u0,real64);out%soil_u1=real(u1,real64)
  out%snow_u0=real(su0,real64);out%snow_u1=real(su1,real64)
  out%soil_external=real(soil_external,real64);out%snow_external=real(snow_external,real64)
  out%contact_conversion_roundoff=real(q,real64);out%residual=real(residual,real64)
  out%evaluated=.true.;out%status=E27_ENERGY
  if(.not.ieee_is_finite(residual).or..not.ieee_is_finite(q))return
  if(any(.not.ieee_is_finite([out%soil_u0,out%soil_u1,out%snow_u0,out%snow_u1, &
    out%soil_external,out%snow_external,out%residual,out%contact_conversion_roundoff])))return
  if(abs(residual)>real(E08_ENERGY_LIMIT,real128).or.abs(q)>real(E08_ENERGY_LIMIT,real128))return
  out%candidate_snow=ss;out%candidate_temperature=out%observed_soil%temperature
  out%candidate_available=.true.;out%status=E27_OK
 contains
  real(real128) function stock(j,w,temp)result(v)
   integer,intent(in)::j
   real(real64),intent(in)::w,temp
   v=real(s%dz(j),real128)*(real(s%material(j)%solid_heat_capacity_j_cm3_k,real128)+ &
    cw*real(w,real128)+cg*(real(s%material(j)%theta_sat,real128)-real(w,real128)))*real(temp,real128)
  end function
 end subroutine

 logical function same_phase(a,b)result(ok)
  type(snow_phase_observation18_t),intent(in)::a,b
  ok=.false.
  if((a%available.neqv.b%available).or.(a%deficit_clipped.neqv.b%deficit_clipped).or. &
    (a%warm_soil_bypass.neqv.b%warm_soil_bypass).or.a%status/=b%status)return
  if(any([a%total0_cm,a%total1_cm,a%liquid0_cm,a%liquid1_cm,a%ice0_cm,a%ice1_cm, &
    a%ice_melt_cm,a%liquid_drainage_cm,a%liquid_export_cm,a%sublimation_cm,a%snowfall_cm,a%rain_cm, &
    a%degree_day_potential_melt_cm,a%rain_potential_melt_cm,a%original_isothermal_temperature_c]/= &
    [b%total0_cm,b%total1_cm,b%liquid0_cm,b%liquid1_cm,b%ice0_cm,b%ice1_cm, &
    b%ice_melt_cm,b%liquid_drainage_cm,b%liquid_export_cm,b%sublimation_cm,b%snowfall_cm,b%rain_cm, &
    b%degree_day_potential_melt_cm,b%rain_potential_melt_cm,b%original_isothermal_temperature_c]))return
  if(a%ice_mass_residual_cm/=b%ice_mass_residual_cm.or.a%liquid_mass_residual_cm/=b%liquid_mass_residual_cm)return
  ok=.true.
 end function
end module mod_soil_snow_energy27
