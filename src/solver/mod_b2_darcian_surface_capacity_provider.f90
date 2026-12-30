! Experimental stateless positive-upward cap, not a signed rain boundary flux.
module mod_b2_darcian_surface_capacity_provider
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_water_solver_contract,only:soil_water_parameter_set_t,soil_water_physical_state_t
 use mod_surface_evaporation_capacity_contract
 use mod_b110_default_mvg_provider,only:b110_default_mvg_parameters_t,evaluate_b110_default_mvg_conductivity
 use mod_b110_surface_evaporation_capacity_provider,only:B110_SURFACE_ATMOSPHERIC_HEAD_CM
 implicit none
 private
 integer,parameter::nquad=64
 type,extends(surface_evaporation_capacity_provider_t),public::b2_darcian_surface_capacity_provider_t
  private
  type(soil_water_parameter_set_t),pointer::geometry=>null()
  type(b110_default_mvg_parameters_t),pointer::hydraulics=>null()
  real(real64)::x(nquad)=0,w(nquad)=0
  logical::bound=.false.,unsupported=.false.
 contains
  procedure::evaluate=>evaluate_capacity
 end type
 public::bind_b2_darcian_surface_capacity_provider,evaluate_b2_darcian_face
contains
 subroutine bind_b2_darcian_surface_capacity_provider(provider,geometry,hydraulics,frost,macropore,ok)
  type(b2_darcian_surface_capacity_provider_t),intent(out)::provider
  type(soil_water_parameter_set_t),target,intent(in)::geometry
  type(b110_default_mvg_parameters_t),target,intent(in)::hydraulics
  logical,intent(in)::frost,macropore
  logical,intent(out)::ok
  ok=.false.
  if(geometry%active_nodes<1.or.hydraulics%active_nodes/=geometry%active_nodes)return
  if(.not.allocated(geometry%dz).or..not.allocated(geometry%node_distance))return
  if(size(geometry%dz)/=geometry%active_nodes.or.size(geometry%node_distance)/=geometry%active_nodes)return
  if(.not.allocated(hydraulics%cofgen))return
  if(size(hydraulics%cofgen,1)<42.or.size(hydraulics%cofgen,2)/=geometry%active_nodes)return
  provider%geometry=>geometry;provider%hydraulics=>hydraulics
  provider%unsupported=frost.or.macropore.or.hydraulics%ksatexm_extension_enabled.or. &
   hydraulics%conductivity_power_tail_enabled.or.hydraulics%elastic_storage_active
  ! Only standard homogeneous main-drying MvG in the top half cell.
  if(hydraulics%cofgen(9,1)/=0.or.hydraulics%cofgen(8,1)/=hydraulics%cofgen(4,1))provider%unsupported=.true.
  call gauss_rule(provider%x,provider%w)
  provider%bound=.true.;ok=.true.
 end subroutine

 subroutine evaluate_capacity(self,base_state,result)
  class(b2_darcian_surface_capacity_provider_t),intent(in)::self
  type(soil_water_physical_state_t),intent(in)::base_state
  type(surface_evaporation_capacity_result_t),intent(out)::result
  real(real64)::q,tangent,residual
  logical::ok
  result=surface_evaporation_capacity_result_t();result%status=SURFACE_EVAP_CAPACITY_INVALID_INPUT
  result%route='b2-darcian-invalid'
  if(.not.self%bound)return
  if(self%unsupported)then
   result%status=SURFACE_EVAP_CAPACITY_UNSUPPORTED_CONFIGURATION;result%route='b2-darcian-configuration-refused';return
  endif
  if(base_state%active_nodes/=self%geometry%active_nodes)return
  if(.not.allocated(base_state%pressure_head))return
  if(size(base_state%pressure_head)/=base_state%active_nodes)return
  if(.not.ieee_is_finite(base_state%ponding_depth))return
  if(base_state%ponding_depth/=0)then
   result%status=SURFACE_EVAP_CAPACITY_UNSUPPORTED_CONFIGURATION;result%route='b2-darcian-ponding-refused';return
  endif
  call integrate_face(self%hydraulics,base_state%pressure_head(1),B110_SURFACE_ATMOSPHERIC_HEAD_CM, &
   self%geometry%node_distance(1),self%x,self%w,q,tangent,residual,ok)
  if(.not.ok)return
  result%evaporation_capacity=q;result%status=SURFACE_EVAP_CAPACITY_AVAILABLE
  result%route='b2-darcian-positive-upward-cap'
 end subroutine

 subroutine evaluate_b2_darcian_face(hydraulics,hn,hs,d,q,tangent,residual,ok)
  type(b110_default_mvg_parameters_t),intent(in)::hydraulics
  real(real64),intent(in)::hn,hs,d
  real(real64),intent(out)::q,tangent,residual
  logical,intent(out)::ok
  real(real64)::x(nquad),w(nquad)
  call gauss_rule(x,w)
  call integrate_face(hydraulics,hn,hs,d,x,w,q,tangent,residual,ok)
 end subroutine

 subroutine integrate_face(hp,hn,hs,d,x,w,q,tangent,residual,ok)
  type(b110_default_mvg_parameters_t),intent(in)::hp
  real(real64),intent(in)::hn,hs,d,x(nquad),w(nquad)
  real(real64),intent(out)::q,tangent,residual
  logical,intent(out)::ok
  real(real64)::span,s,kk(nquad),weights(nquad),q0,lo,hi,mid,integral,kn,ka,denom
  logical::good
  integer::i,j
  q=0;tangent=0;residual=0;ok=.false.
  if(.not.all(ieee_is_finite([hn,hs,d])))return
  if(hn>-.01d0.or.hs>-.01d0.or.d<=0)return
  if(hp%active_nodes<1.or..not.allocated(hp%cofgen))return
  if(size(hp%cofgen,1)<42.or.size(hp%cofgen,2)<1)return
  if(hp%ksatexm_extension_enabled.or.hp%conductivity_power_tail_enabled.or.hp%elastic_storage_active)return
  if(hp%cofgen(9,1)/=0.or.hp%cofgen(8,1)/=hp%cofgen(4,1))return
  if(hn-hs<=d)then
   ! Positive upward capacity only; this does not assert zero signed Darcy flow.
   ok=.true.;return
  endif
  span=log((-hs)/(-hn))
  do i=1,nquad
   s=(-hn)*exp(.5d0*span*(x(i)+1));weights(i)=.5d0*span*w(i)*s
   call evaluate_b110_default_mvg_conductivity(hp,1,-s,kk(i),good)
   if(.not.good.or.kk(i)<=0)return
  enddo
  call evaluate_b110_default_mvg_conductivity(hp,1,hn,kn,good)
  if(.not.good.or.kn<=0)return
  call evaluate_b110_default_mvg_conductivity(hp,1,hs,ka,good)
  if(.not.good.or.ka<=0)return
  q0=sum(weights*kk)/d
  if(.not.ieee_is_finite(q0).or.q0<=0)return
  ! Dimensionless bisection bracket [0,q0]; no capacity floor or fallback.
  lo=0;hi=1
  do j=1,64
   mid=(lo+hi)/2
   integral=sum(weights*kk/(kk+mid*q0))
   if(integral>d)then
    lo=mid
   else
    hi=mid
   endif
  enddo
  q=(lo+hi)*.5d0*q0
  residual=sum(weights*kk/(kk+q))-d
  denom=sum(weights*kk/(kk+q)**2)
  if(.not.ieee_is_finite(denom).or.denom<=0)return
  tangent=(kn/(kn+q))/denom
  if(q<max(0d0,q0-kn)-1d-9*max(1d0,q0).or.q>q0-ka+1d-9*max(1d0,q0))return
  ok=all(ieee_is_finite([q,tangent,residual])).and.abs(residual)<=1d-8*max(1d0,d)
 end subroutine

 subroutine gauss_rule(x,w)
  real(real64),intent(out)::x(nquad),w(nquad)
  real(real64)::z,old,p1,p2,p3,dp
  integer::i,j,it
  do i=1,nquad/2
   z=cos(acos(-1d0)*(i-.25d0)/(nquad+.5d0))
   do it=1,20
    p1=1;p2=0
    do j=1,nquad
     p3=p2;p2=p1;p1=((2*j-1)*z*p2-(j-1)*p3)/j
    enddo
    dp=nquad*(z*p1-p2)/(z*z-1);old=z;z=old-p1/dp
    if(abs(z-old)<=2d-16)exit
   enddo
   x(i)=-z;x(nquad+1-i)=z;w(i)=2/((1-z*z)*dp*dp);w(nquad+1-i)=w(i)
  enddo
 end subroutine
end module
