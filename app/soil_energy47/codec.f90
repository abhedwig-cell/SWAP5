! File-independent native word codec; no model, original globals or SAVE state.
module mod_actual_water_thermal47_codec
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_actual_water_thermal47
 use mod_soil_energy08
 use mod_bare_surface_energy15
 use mod_bare_atmosphere_soil45
 implicit none
 private
 integer,parameter,public::C47_OK=0,C47_FORMAT=4710,C47_CONTEXT=4711,C47_STATE=4712
 public::encode_thermal47,decode_thermal47
contains
 logical function vector_valid(a,n)result(ok)
  real(real64),allocatable,intent(in)::a(:)
  integer,intent(in)::n
  ok=.false.;if(.not.allocated(a))return
  if(size(a)/=n)return
  ok=all(ieee_is_finite(a))
 end function
 subroutine validate(c,s,status)
  type(thermal47_context_t),intent(in)::c
  type(thermal47_state_t),intent(in)::s
  integer,intent(out)::status
  type(soil_energy08_request_t)::r
  type(bare_atmosphere45_result_t)::empty
  real(real128)::stock,water
  integer::n
  status=C47_CONTEXT
  if(.not.c%ready.or..not.s%ready.or.s%context_identity/=c%identity)return
  if(.not.allocated(c%dz).or..not.allocated(c%material))return
  n=size(c%dz);if(n<1.or.n>1000.or.size(c%material)/=n)return
  status=C47_STATE
  if(.not.vector_valid(s%water,n).or..not.vector_valid(s%temperature,n))return
  if(.not.ieee_is_finite(s%clock).or.s%steps<0)return
  if(any(.not.ieee_is_finite([s%energy_origin,s%energy_exterior,s%water_origin,s%water_exterior,s%vapor_export])))return
  if(s%vapor_export<0.or.any(s%temperature<0d0).or.any(s%temperature>50d0))return
  if(any(s%water<0d0).or.any(s%water>c%material%theta_sat))return
  r%dz=c%dz;r%material=c%material;stock=thermal47_stock(r,s%water,s%temperature)
  water=sum(real(c%dz,real128)*real(s%water,real128))-s%water_origin-s%water_exterior
  if(abs(stock-s%energy_origin-s%energy_exterior)>1.e-9_real128.or.abs(10*water)>1.e-12_real128)return
  if(s%steps==0)then
   if(any(capture(s%last)/=capture(empty)))return
  else
   if(s%last%status/=B45_OK.or..not.s%last%produced.or.s%last%whole_swap_energy_qualified)return
   if(s%last%parent_calls<1.or.s%last%last_parent_status/=0.or.s%last%iterations<0)return
   if(s%last%bare%status/=0.or..not.s%last%bare%produced.or..not.s%last%bare%complete_for_bare_soil_contract.or.s%last%bare%full_swap_energy_complete)return
   if(s%last%bare%soil%status/=0.or..not.s%last%bare%soil%produced.or..not.s%last%bare%soil%complete_for_soil_contract.or.s%last%bare%soil%full_swap_energy_complete)return
   if(.not.vector_valid(s%last%bare%soil%temperature,n))return
   if(any(s%last%bare%soil%temperature/=s%temperature))return
   if(.not.vector_valid(s%last%bare%soil%conductive_energy,n+1).or..not.vector_valid(s%last%bare%soil%water_energy,n+1))return
   if(.not.vector_valid(s%last%bare%soil%gas_energy,n+1).or..not.vector_valid(s%last%bare%soil%cell_storage_change,n))return
   if(.not.vector_valid(s%last%bare%soil%cell_external_energy,n).or..not.vector_valid(s%last%bare%soil%cell_residual,n))return
   if(any(.not.ieee_is_finite([s%last%trial_skin_c,s%last%optical_used_j_m2,s%last%optical_actual_j_m2, &
    s%last%optical_law_residual_j_m2,s%last%absorbed_shortwave_j_m2,s%last%absorbed_longwave_j_m2, &
    s%last%outgoing_longwave_j_m2,s%last%sensible_air_j_m2,s%last%soil_stock_change_j_cm2,s%last%external_soil_j_cm2, &
    s%last%skin_residual_j_cm2,s%last%combined_residual_j_cm2,s%last%bare%surface_temperature,s%last%bare%air_energy, &
    s%last%bare%rain_energy,s%last%bare%vapor_energy,s%last%bare%runoff_energy,s%last%bare%surface_mass_residual, &
    s%last%bare%surface_energy_residual,s%last%bare%combined_energy_residual,s%last%bare%soil%top_reaction_energy, &
    s%last%bare%soil%storage_change,s%last%bare%soil%external_energy,s%last%bare%soil%residual])))return
   if(min(s%last%trial_skin_c,s%last%bare%surface_temperature)<0d0.or.max(s%last%trial_skin_c,s%last%bare%surface_temperature)>50d0)return
   if(abs(s%last%optical_law_residual_j_m2)>1d-5.or.abs(s%last%skin_residual_j_cm2)>1d-9.or.abs(s%last%combined_residual_j_cm2)>1d-9)return
   if(maxval(abs(s%last%bare%soil%cell_residual))>1d-9.or.abs(s%last%bare%soil%residual)>1d-9)return
  endif
  status=C47_OK
 end subroutine
 subroutine encode_thermal47(c,s,words,status)
  type(thermal47_context_t),intent(in)::c
  type(thermal47_state_t),intent(in)::s
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  integer(int64)::quad(10)
  allocate(words(0));call validate(c,s,status);if(status/=C47_OK)return
  quad=transfer([s%energy_origin,s%energy_exterior,s%water_origin,s%water_exterior,s%vapor_export],quad)
  words=[transfer('S5TW4701',0_int64),1_int64,int(size(c%dz),int64),1_int64,int(s%steps,int64), &
   transfer(s%clock,0_int64),transfer(s%context_identity,[0_int64],8),quad]
  call append(words,s%water);call append(words,s%temperature);words=[words,capture(s%last)]
 end subroutine
 subroutine decode_thermal47(c,words,expected_clock,s,status)
  type(thermal47_context_t),intent(in)::c
  integer(int64),intent(in)::words(:)
  real(real64),intent(in)::expected_clock
  type(thermal47_state_t),intent(out)::s
  integer,intent(out)::status
  type(thermal47_state_t)::candidate
  integer(int64),allocatable::canonical(:)
  real(real64)::v(12)
  integer::pos,n,code
  logical::ok
  s=thermal47_state_t();status=C47_FORMAT;pos=1;ok=.true.
  if(get_word()/=transfer('S5TW4701',0_int64))return
  if(get_word()/=1_int64)return
  n=get_int();if(.not.ok)return
  status=C47_CONTEXT
  if(.not.c%ready.or..not.allocated(c%dz).or..not.ieee_is_finite(expected_clock))return
  if(n/=size(c%dz).or.n<1.or.n>1000)return
  status=C47_FORMAT
  candidate%ready=get_bool();candidate%steps=get_int();candidate%clock=get_real()
  if(.not.need(8))return
  candidate%context_identity=transfer(words(pos:pos+7),candidate%context_identity);pos=pos+8
  status=C47_CONTEXT
  if(candidate%context_identity/=c%identity.or.candidate%clock/=expected_clock)return
  status=C47_FORMAT
  candidate%energy_origin=get_quad();candidate%energy_exterior=get_quad();candidate%water_origin=get_quad()
  candidate%water_exterior=get_quad();candidate%vapor_export=get_quad()
  call get_array(candidate%water,n);call get_array(candidate%temperature,n)
  candidate%last%status=get_int();candidate%last%parent_calls=get_int();candidate%last%last_parent_status=get_int();candidate%last%iterations=get_int()
  candidate%last%produced=get_bool();candidate%last%whole_swap_energy_qualified=get_bool()
  candidate%last%bare%status=get_int();candidate%last%bare%produced=get_bool()
  candidate%last%bare%complete_for_bare_soil_contract=get_bool();candidate%last%bare%full_swap_energy_complete=get_bool()
  candidate%last%bare%soil%status=get_int();candidate%last%bare%soil%produced=get_bool()
  candidate%last%bare%soil%complete_for_soil_contract=get_bool();candidate%last%bare%soil%full_swap_energy_complete=get_bool()
  candidate%last%bare%soil%top_temperature_constrained=get_bool()
  call get_reals(v(:4));candidate%last%bare%soil%top_reaction_energy=v(1);candidate%last%bare%soil%storage_change=v(2)
  candidate%last%bare%soil%external_energy=v(3);candidate%last%bare%soil%residual=v(4)
  call get_array(candidate%last%bare%soil%temperature,n);call get_array(candidate%last%bare%soil%conductive_energy,n+1)
  call get_array(candidate%last%bare%soil%water_energy,n+1);call get_array(candidate%last%bare%soil%gas_energy,n+1)
  call get_array(candidate%last%bare%soil%cell_storage_change,n);call get_array(candidate%last%bare%soil%cell_external_energy,n)
  call get_array(candidate%last%bare%soil%cell_residual,n)
  call get_reals(v(:8));candidate%last%bare%surface_temperature=v(1);candidate%last%bare%air_energy=v(2)
  candidate%last%bare%rain_energy=v(3);candidate%last%bare%vapor_energy=v(4);candidate%last%bare%runoff_energy=v(5)
  candidate%last%bare%surface_mass_residual=v(6);candidate%last%bare%surface_energy_residual=v(7);candidate%last%bare%combined_energy_residual=v(8)
  call get_reals(v);candidate%last%trial_skin_c=v(1);candidate%last%optical_used_j_m2=v(2);candidate%last%optical_actual_j_m2=v(3)
  candidate%last%optical_law_residual_j_m2=v(4);candidate%last%absorbed_shortwave_j_m2=v(5);candidate%last%absorbed_longwave_j_m2=v(6)
  candidate%last%outgoing_longwave_j_m2=v(7);candidate%last%sensible_air_j_m2=v(8);candidate%last%soil_stock_change_j_cm2=v(9)
  candidate%last%external_soil_j_cm2=v(10);candidate%last%skin_residual_j_cm2=v(11);candidate%last%combined_residual_j_cm2=v(12)
  if(.not.ok.or.pos/=size(words)+1)return
  call encode_thermal47(c,candidate,canonical,code)
  if(code/=C47_OK)then
   status=code;return
  endif
  if(size(canonical)/=size(words))return
  if(any(canonical/=words))return
  s=candidate;status=C47_OK
 contains
  logical function need(count)result(valid)
   integer,intent(in)::count
   valid=.false.;if(.not.ok)return
   if(count<0.or.pos<1.or.pos>size(words)+1)return
   if(count>size(words)-pos+1)then
    ok=.false.;return
   endif
   valid=.true.
  end function
  integer(int64) function get_word()result(value)
   value=0;if(.not.need(1))return
   value=words(pos);pos=pos+1
  end function
  integer function get_int()result(value)
   integer(int64)::w
   value=0;w=get_word();if(.not.ok)return
   if(w>int(huge(value),int64).or.w< -int(huge(value),int64))then
    ok=.false.;return
   endif
   value=int(w)
  end function
  logical function get_bool()result(value)
   integer(int64)::w
   value=.false.;w=get_word();if(.not.ok)return
   if(w/=0.and.w/=1)then
    ok=.false.;return
   endif
   value=w==1
  end function
  real(real64) function get_real()result(value)
   integer(int64)::w
   w=get_word();value=transfer(w,0d0)
  end function
  real(real128) function get_quad()result(value)
   value=0;if(.not.need(2))return
   value=transfer(words(pos:pos+1),0._real128);pos=pos+2
  end function
  subroutine get_reals(values)
   real(real64),intent(out)::values(:)
   values=0;if(.not.need(size(values)))return
   values=transfer(words(pos:pos+size(values)-1),values);pos=pos+size(values)
  end subroutine
  subroutine get_array(values,expected)
   real(real64),allocatable,intent(out)::values(:)
   integer,intent(in)::expected
   integer::count
   logical::exists
   exists=get_bool();if(.not.ok.or..not.exists)return
   count=get_int();if(.not.ok)return
   if(count/=expected.or.count<1.or.count>1001)then
    ok=.false.;return
   endif
   if(.not.need(count))return
   allocate(values(count));call get_reals(values)
  end subroutine
 end subroutine
 ! BEGIN_LITERAL_E46_RESULT_BIT_ENCODERS
function bits(x)result(v)
 real(real64),intent(in)::x(:)
 integer(int64),allocatable::v(:)
 v=transfer(x,[0_int64],size(x))
end function
subroutine append(v,x)
 integer(int64),allocatable,intent(inout)::v(:)
 real(real64),allocatable,intent(in)::x(:)
 if(allocated(x))then
 v=[v,1_int64,int(size(x),int64),bits(x)]
 else
 v=[v,0_int64]
 endif
end subroutine

 function capture_soil(q)result(v)
  type(soil_energy08_result_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[int(q%status,int64),merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%complete_for_soil_contract), &
   merge(1_int64,0_int64,q%full_swap_energy_complete),merge(1_int64,0_int64,q%top_temperature_constrained), &
   bits([q%top_reaction_energy,q%storage_change,q%external_energy,q%residual])]
  call append(v,q%temperature);call append(v,q%conductive_energy);call append(v,q%water_energy);call append(v,q%gas_energy)
  call append(v,q%cell_storage_change);call append(v,q%cell_external_energy);call append(v,q%cell_residual)
 end function

function capture_bare(q)result(v)
 type(bare_surface15_result_t),intent(in)::q
 integer(int64),allocatable::v(:)
 v=[int(q%status,int64),merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%complete_for_bare_soil_contract),merge(1_int64,0_int64,q%full_swap_energy_complete),capture_soil(q%soil),bits([q%surface_temperature,q%air_energy,q%rain_energy,q%vapor_energy,q%runoff_energy,q%surface_mass_residual,q%surface_energy_residual,q%combined_energy_residual])]
end function
function capture(q)result(v)
 type(bare_atmosphere45_result_t),intent(in)::q
 integer(int64),allocatable::v(:)
 v=[int([q%status,q%parent_calls,q%last_parent_status,q%iterations],int64),merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%whole_swap_energy_qualified),capture_bare(q%bare),bits([q%trial_skin_c,q%optical_used_j_m2,q%optical_actual_j_m2,q%optical_law_residual_j_m2,q%absorbed_shortwave_j_m2,q%absorbed_longwave_j_m2,q%outgoing_longwave_j_m2,q%sensible_air_j_m2,q%soil_stock_change_j_cm2,q%external_soil_j_cm2,q%skin_residual_j_cm2,q%combined_residual_j_cm2])]
end function
 ! END_LITERAL_E46_RESULT_BIT_ENCODERS
end module
