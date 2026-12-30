! Caller-local numerical memoization only; every miss uses the SAME native law.
module mod_operational_b2_transfer_cache
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_atmospheric_transfer,only:b2_transfer_parameters_t,b2_transfer_geometry_t,b2_transfer_result_t, &
   B2_TRANSFER_OK,trial_b2_atmospheric_transfer
 implicit none
 private
 integer,parameter::slots=8
 type,public::operational_transfer_cache_counts_t
  integer(int64)::requests=0,hits=0,native_calls=0,constructor_native_calls=0
 end type
 type,public::operational_transfer_cache_t
  private
  type(b2_transfer_parameters_t)::parameters
  type(b2_transfer_geometry_t)::geometry
  real(real64)::air_c=0,air_q=0
  logical::has_geometry=.false.,validated=.false.,present(slots)=.false.
  integer(int64)::key(2,slots)=0
  type(b2_transfer_result_t)::value(slots)
  integer::next_slot=1
  type(operational_transfer_cache_counts_t)::counts
 end type
 public::construct_operational_transfer_cache,query_operational_transfer_cache,observe_operational_transfer_cache
contains
 logical function full_success(y)
  type(b2_transfer_result_t),intent(in)::y
  full_success=.false.
  if(y%status/=B2_TRANSFER_OK.or..not.y%produced)return
  full_success=all(ieee_is_finite([y%ra,y%rb,y%rf,y%ustar,y%inv_obukhov_m,y%beta,y%displacement_m,y%schmidt, &
   y%source_height_m,y%reference_height_m,y%stability_residual,y%above_scalar_resistance,y%inside_scalar_resistance, &
   y%canopy_top_wind_m_s,y%reference_zeta,y%blh_m,y%beta_unbounded,y%ground_layer_height_m,y%ground_layer_wind_m_s, &
   y%ground_log_resistance,y%ground_canopy_resistance]))
 end function
 subroutine native_query(cache,node_c,node_q,y)
  type(operational_transfer_cache_t),intent(in)::cache
  real(real64),intent(in)::node_c,node_q
  type(b2_transfer_result_t),intent(out)::y
  if(cache%has_geometry)then
   call trial_b2_atmospheric_transfer(cache%parameters,cache%air_c,cache%air_q,node_c,node_q,y,cache%geometry)
  else
   call trial_b2_atmospheric_transfer(cache%parameters,cache%air_c,cache%air_q,node_c,node_q,y)
  endif
 end subroutine
 subroutine construct_operational_transfer_cache(p,air_c,air_q,cache,status,geometry)
  type(b2_transfer_parameters_t),intent(in)::p
  real(real64),intent(in)::air_c,air_q
  type(operational_transfer_cache_t),intent(out)::cache
  integer,intent(out)::status
  type(b2_transfer_geometry_t),optional,intent(in)::geometry
  type(b2_transfer_result_t)::probe
  cache=operational_transfer_cache_t()
  cache%parameters=p;cache%air_c=air_c;cache%air_q=air_q
  cache%has_geometry=present(geometry)
  if(present(geometry))cache%geometry=geometry
  ! Neutral native query owns ALL fixed-parameter/reference/geometry validation.
  ! A failed construction publishes no cache entry. Queries still call the
  ! native law and return its complete failure result, never an invented one.
  call native_query(cache,air_c,air_q,probe)
  cache%counts%constructor_native_calls=1;status=probe%status
  cache%validated=full_success(probe)
 end subroutine
 subroutine query_operational_transfer_cache(cache,node_c,node_q,y)
  type(operational_transfer_cache_t),intent(inout)::cache
  real(real64),intent(in)::node_c,node_q
  type(b2_transfer_result_t),intent(out)::y
  integer(int64)::key(2)
  integer::i
  logical::finite_key
  cache%counts%requests=cache%counts%requests+1
  finite_key=all(ieee_is_finite([node_c,node_q]))
  key=transfer([node_c,node_q],[0_int64],2)
  if(cache%validated.and.finite_key)then
   do i=1,slots
    if(.not.cache%present(i))cycle
    if(all(key==cache%key(:,i)))then
     y=cache%value(i);cache%counts%hits=cache%counts%hits+1;return
    endif
   enddo
  endif
  cache%counts%native_calls=cache%counts%native_calls+1
  call native_query(cache,node_c,node_q,y)
  if(.not.cache%validated.or..not.finite_key)return
  if(.not.full_success(y))return
  i=cache%next_slot;cache%key(:,i)=key;cache%value(i)=y;cache%present(i)=.true.
  cache%next_slot=mod(i,slots)+1
 end subroutine
 subroutine observe_operational_transfer_cache(cache,counts)
  type(operational_transfer_cache_t),intent(in)::cache
  type(operational_transfer_cache_counts_t),intent(out)::counts
  counts=cache%counts
 end subroutine
end module
