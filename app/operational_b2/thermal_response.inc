type,public :: original_temperature_response_t
  private
  logical :: ready=.false.
  integer :: n=0
  real(8) :: contact=0d0, slope_w_m2_k=0d0, intercept_w_m2=0d0
  real(8) :: top_scale=1d0,top_offset=0d0
  real(8),allocatable :: a(:),pivot(:),gam(:),rhs0(:),reference(:),sensitivity(:)
end type
! Public procedures: prepare_original_temperature_response, trial_original_temperature_response

subroutine prepare_original_temperature_response(step,theta0,theta1,t0, &
    bottom_kind,bottom_temperature,top_scale,top_offset,response,status)
  use MOD_grid,only:numnod,dz,disnod
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  implicit none
  real(8),intent(in)::step,theta0(:),theta1(:),t0(:),bottom_temperature,top_scale,top_offset
  integer,intent(in)::bottom_kind
  type(original_temperature_response_t),intent(out)::response
  integer,intent(out)::status
  real(8)::capacity(numnod),node_k(numnod),face_k(numnod),average_theta(numnod)
  real(8)::b(numnod),c(numnod),rhs_slope(numnod)
  integer::ierr,n
  status=1
  n=numnod
  if(n<2.or.size(theta0)/=n.or.size(theta1)/=n.or.size(t0)/=n)return
  if(.not.ieee_is_finite(step).or.step<=0d0)return
  if(.not.all(ieee_is_finite(theta0)).or..not.all(ieee_is_finite(theta1)))return
  if(.not.all(ieee_is_finite(t0)).or..not.ieee_is_finite(bottom_temperature))return
  if(bottom_kind/=1.and.bottom_kind/=2)return
  if(.not.ieee_is_finite(top_scale).or..not.ieee_is_finite(top_offset))return
  if(top_scale<0d0.or.top_scale>1d0)return
  ! Native input owner still validates original material and geometry parameters.
  average_theta=.5d0*(theta1+theta0)
  call prepare_temperature_numeric_coefficients(n,average_theta,capacity,node_k,face_k)
  if(.not.all(ieee_is_finite(capacity)).or..not.all(ieee_is_finite(face_k)))return
  if(any(capacity<=0d0).or.any(dz(1:n)<=0d0).or.any(disnod(1:n)<=0d0))return
  if(face_k(1)<=0d0)return
  response%n=n
  response%top_scale=top_scale
  response%top_offset=top_offset
  allocate(response%a(n),response%pivot(n),response%gam(n),response%rhs0(n), &
           response%reference(n),response%sensitivity(n))
  call assemble_temperature_numeric_system(n,step,dz,disnod,capacity,face_k,node_k,t0, &
       2,bottom_kind,0d0,0d0,bottom_temperature,response%a,b,c,response%rhs0)
  call tridag_prepare_response(n,response%a,b,c,response%pivot,response%gam,ierr)
  if(ierr/=0)return
  call tridag_apply_response(n,response%a,response%pivot,response%gam, &
       response%rhs0,response%reference)
  rhs_slope=0d0
  rhs_slope(1)=-response%a(1)
  call tridag_apply_response(n,response%a,response%pivot,response%gam, &
       rhs_slope,response%sensitivity)
  response%contact=face_k(1)/disnod(1)
  response%slope_w_m2_k=response%contact*(1d0-response%sensitivity(1))*top_scale/8.64d0
  response%intercept_w_m2=response%contact*((1d0-response%sensitivity(1))*top_offset &
       -response%reference(1))/8.64d0
  if(.not.ieee_is_finite(response%slope_w_m2_k).or. &
     .not.ieee_is_finite(response%intercept_w_m2))return
  response%ready=.true.
  status=0
end subroutine

subroutine trial_original_temperature_response(response,surface_c,t1,g_w_m2,interface_c,status)
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  implicit none
  type(original_temperature_response_t),intent(in)::response
  real(8),intent(in)::surface_c
  real(8),intent(out)::t1(:),g_w_m2,interface_c
  integer,intent(out)::status
  real(8)::rhs(size(t1))
  status=1
  if(.not.response%ready.or.size(t1)/=response%n)return
  if(.not.ieee_is_finite(surface_c))return
  interface_c=response%top_offset+response%top_scale*surface_c
  rhs=response%rhs0
  ! Final solve, not interpolated profile; preserve native RHS operation order.
  rhs(1)=response%rhs0(1)-response%a(1)*interface_c
  call tridag_apply_response(response%n,response%a,response%pivot,response%gam,rhs,t1)
  g_w_m2=response%contact*(interface_c-t1(1))/8.64d0
  if(.not.all(ieee_is_finite(t1)).or..not.ieee_is_finite(g_w_m2))return
  status=0
end subroutine

subroutine query_original_temperature_response(response,surface_c,g_w_m2,status,slope,intercept)
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  implicit none
  type(original_temperature_response_t),intent(in)::response
  real(8),intent(in)::surface_c
  real(8),intent(out)::g_w_m2
  integer,intent(out)::status
  real(8),optional,intent(out)::slope,intercept
  status=1
  if(.not.response%ready.or..not.ieee_is_finite(surface_c))return
  g_w_m2=response%slope_w_m2_k*surface_c+response%intercept_w_m2
  if(present(slope))slope=response%slope_w_m2_k
  if(present(intercept))intercept=response%intercept_w_m2
  if(.not.ieee_is_finite(g_w_m2))return
  status=0
end subroutine
