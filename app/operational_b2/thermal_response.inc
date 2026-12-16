type,public :: original_temperature_response_t
  private
  logical :: ready=.false.
  integer :: n=0,bottom_cursor=0
  logical :: current_origin=.false.,snow_mapping=.false.
  real(8) :: bottom_temperature=0d0,snow_apar=0d0,snow_old_top=0d0
  real(8) :: contact=0d0, slope_w_m2_k=0d0, intercept_w_m2=0d0
  real(8) :: top_scale=1d0,top_offset=0d0
  real(8),allocatable :: a(:),pivot(:),gam(:),rhs0(:),reference(:),sensitivity(:)
  real(8),allocatable :: capacity(:),face_k(:),origin_key(:)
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
  response%capacity=capacity
  response%face_k=face_k
  response%bottom_temperature=bottom_temperature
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
  if(response%snow_mapping)interface_c=(response%snow_old_top+response%snow_apar*surface_c)/(1d0+response%snow_apar)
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

function current_original_temperature_key() result(key)
  use MOD_grid,only:numnod,dz,disnod,numlay,layer
  use variables,only:theta,thetm1,thetas,dt,t1900
  use MOD_snow,only:ssnow
  implicit none
  real(8),allocatable::key(:)
  ! Exact immutable native state/geometry/material/boundary dependencies.
  key=[dt,t1900,real(numnod,8),real(numlay,8),dz(1:numnod),disnod(1:numnod), &
       real(layer(1:numnod),8),theta(1:numnod),thetm1(1:numnod),thetas(1:numnod), &
       tsoil(1:numnod),heacap(1:numnod),heacon(1:numnod),fquartz(1:numlay), &
       fclay(1:numlay),forg(1:numlay),real(swtopbhea,8),real(swbotbhea,8), &
       real(ntembottab,8),tembottab(1:2*ntembottab),tebot,tetop,ssnow]
end function

subroutine prepare_current_original_temperature_response(step,theta0,theta1,t0,response,status)
  use MOD_grid,only:numnod,dz
  use variables,only:theta,thetm1,dt,t1900
  use MOD_snow,only:ssnow
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  implicit none
  real(8),intent(in)::step,theta0(:),theta1(:),t0(:)
  type(original_temperature_response_t),intent(out)::response
  integer,intent(out)::status
  real(8)::bottom,scale,offset,apar,old_heat(1)
  integer::cursor
  status=1
  if(size(theta0)/=numnod.or.size(theta1)/=numnod.or.size(t0)/=numnod)return
  if(.not.ieee_is_finite(step).or..not.all(ieee_is_finite(t0)))return
  if(.not.all(ieee_is_finite(theta0)).or..not.all(ieee_is_finite(theta1)))return
  if(step/=dt.or.any(theta0/=thetm1(1:numnod)).or.any(theta1/=theta(1:numnod)))return
  if(any(t0/=tsoil(1:numnod)))return
  ! Original prescribed top heat/temperature boundaries are not overridden.
  if(swtopbhea/=1)return
  cursor=ipos_tebot
  if(swbotbhea==1)then
    bottom=t0(numnod)
  elseif(swbotbhea==2)then
    call afgen_2(tembottab,2*ntembottab,t1900+step,bottom,cursor)
  else
    return
  endif
  scale=1d0
  offset=0d0
  apar=0d0
  if(dabs(ssnow)>1d-10)then
    ! Exact original native snow resistance, with its ORIGINAL old-K fallback.
    ! Copy only: speculative preparation never mutates native heacon.
    old_heat(1)=heacon(1)
    call prepare_original_snow_contact(ssnow,dz,old_heat,apar)
    scale=apar/(1d0+apar)
    offset=t0(1)/(1d0+apar)
  endif
  call prepare_original_temperature_response(step,theta0,theta1,t0, &
       swbotbhea,bottom,scale,offset,response,status)
  if(status/=0)return
  response%current_origin=.true.
  response%origin_key=current_original_temperature_key()
  response%bottom_cursor=cursor
  response%snow_mapping=dabs(ssnow)>1d-10
  response%snow_apar=apar
  response%snow_old_top=t0(1)
end subroutine

subroutine commit_original_temperature_response(response,surface_c,status)
  use MOD_grid,only:numnod
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  implicit none
  type(original_temperature_response_t),intent(in)::response
  real(8),intent(in)::surface_c
  integer,intent(out)::status
  real(8),allocatable::key(:)
  real(8)::candidate(numnod),g,interface_c
  status=1
  if(.not.response%ready.or..not.response%current_origin)return
  key=current_original_temperature_key()
  if(size(key)/=size(response%origin_key))return
  if(.not.all(ieee_is_finite(key)))return
  if(any(key/=response%origin_key))return
  call trial_original_temperature_response(response,surface_c,candidate,g,interface_c,status)
  if(status/=0)return
  ! All validations precede mutation; accepted native temperature updated once.
  tsoil(1:numnod)=candidate
  heacap(1:numnod)=response%capacity
  heacon(1:numnod)=response%face_k
  tetop=interface_c
  tebot=response%bottom_temperature
  ipos_tebot=response%bottom_cursor
end subroutine
