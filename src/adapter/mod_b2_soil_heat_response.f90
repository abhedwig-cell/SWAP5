! EXPERIMENTAL_NOT_QUALIFIED. Native E08 affine top-contact elimination.
! The response is trial scratch, not additional persistent physical state.
module mod_b2_soil_heat_response
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_energy08,only:soil_energy08_request_t,soil_energy08_result_t,trial_soil_energy08,E08_OK
 implicit none
 private
 integer,parameter,public::B2_HEAT_OK=0,B2_HEAT_INPUT=1,B2_HEAT_NATIVE=2,B2_HEAT_RESPONSE=3
 type,public::b2_soil_heat_response_t
  integer::status=B2_HEAT_INPUT,native_status=0
  logical::ready=.false.
  real(real64)::conductance_w_m2_k=0,intercept_c=0
  real(real64)::top_liquid_slope_w_m2_k=0,top_liquid_intercept_w_m2=0
  logical,private::skin_liquid_donor=.false.
  real(real64),private::seconds=0
  type(soil_energy08_request_t),private::base
 end type
 public::prepare_b2_soil_heat_response,trial_b2_soil_heat_response
contains
 subroutine prepare_b2_soil_heat_response(request,duration_s,response,skin_liquid_donor)
  type(soil_energy08_request_t),intent(in)::request
  real(real64),intent(in)::duration_s
  type(b2_soil_heat_response_t),intent(out)::response
  logical,intent(in),optional::skin_liquid_donor
  type(soil_energy08_request_t)::probe
  type(soil_energy08_result_t)::a,b
  real(real64)::g0,g1,slope
  response=b2_soil_heat_response_t()
  if(present(skin_liquid_donor))response%skin_liquid_donor=skin_liquid_donor
  if(.not.ieee_is_finite(duration_s).or.duration_s<=0)return
  if(.not.ieee_is_finite(request%contact(1)).or.request%contact(1)<=0)return
  probe=request;probe%contact_t(1)=0
  if(response%skin_liquid_donor)probe%water_boundary_t(1)=0
  call trial_soil_energy08(probe,a)
  response%native_status=a%status;response%status=B2_HEAT_NATIVE
  if(.not.a%produced.or.a%status/=E08_OK)return
  probe%contact_t(1)=1
  if(response%skin_liquid_donor)probe%water_boundary_t(1)=1
  call trial_soil_energy08(probe,b)
  response%native_status=b%status
  if(.not.b%produced.or.b%status/=E08_OK)return
  g0=a%conductive_energy(1)*1d4/duration_s
  g1=b%conductive_energy(1)*1d4/duration_s
  slope=g1-g0
  response%status=B2_HEAT_RESPONSE
  if(.not.all(ieee_is_finite([g0,g1,slope])).or.slope<=0)return
  response%intercept_c=-g0/slope
  if(.not.ieee_is_finite(response%intercept_c))return
  response%conductance_w_m2_k=slope
  response%top_liquid_intercept_w_m2=a%water_energy(1)*1d4/duration_s
  response%top_liquid_slope_w_m2_k=(b%water_energy(1)-a%water_energy(1))*1d4/duration_s
  if(.not.all(ieee_is_finite([response%top_liquid_intercept_w_m2,response%top_liquid_slope_w_m2_k])))return
  response%base=request;response%seconds=duration_s
  response%status=B2_HEAT_OK;response%ready=.true.
 end subroutine

 subroutine trial_b2_soil_heat_response(response,skin_c,result,g_w_m2,top_liquid_w_m2)
  type(b2_soil_heat_response_t),intent(in)::response
  real(real64),intent(in)::skin_c
  type(soil_energy08_result_t),intent(out)::result
  real(real64),intent(out)::g_w_m2
  real(real64),intent(out),optional::top_liquid_w_m2
  type(soil_energy08_request_t)::request
  result=soil_energy08_result_t();g_w_m2=0
  if(present(top_liquid_w_m2))top_liquid_w_m2=0
  if(.not.response%ready.or.response%status/=B2_HEAT_OK)return
  if(.not.ieee_is_finite(skin_c).or.skin_c<0)return
  request=response%base;request%contact_t(1)=skin_c
  if(response%skin_liquid_donor)request%water_boundary_t(1)=skin_c
  call trial_soil_energy08(request,result)
  if(.not.result%produced.or.result%status/=E08_OK)return
  g_w_m2=result%conductive_energy(1)*1d4/response%seconds
  if(present(top_liquid_w_m2))top_liquid_w_m2=result%water_energy(1)*1d4/response%seconds
 end subroutine
end module
