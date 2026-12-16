! B2 opt-in steady positive-upward half-cell capacity, homogeneous dry MvG.
! Uses the existing native conductivity routine; not global SWKMEAN=7.
module mod_b2_darcian_surface_capacity_provider
 use iso_fortran_env, only: real64
 use ieee_arithmetic, only: ieee_is_finite
 use mod_soil_water_solver_contract, only: soil_water_parameter_set_t,soil_water_physical_state_t
 use mod_b110_default_mvg_provider, only: b110_default_mvg_parameters_t,evaluate_b110_default_mvg_conductivity
 use mod_surface_evaporation_capacity_contract
 implicit none
 private
 integer,parameter::ng=64
 type,extends(surface_evaporation_capacity_provider_t),public::b2_darcian_surface_capacity_provider_t
   private
   type(soil_water_parameter_set_t),pointer::geometry=>null()
   type(b110_default_mvg_parameters_t),pointer::hydraulics=>null()
   real(real64)::surface_head=0
 contains
   procedure::evaluate=>evaluate_darcian
 end type
 public::bind_b2_darcian_surface_capacity_provider
contains
 subroutine bind_b2_darcian_surface_capacity_provider(provider,geometry,hydraulics,surface_head,frost_active,macropore_active,ok)
   type(b2_darcian_surface_capacity_provider_t),intent(out)::provider
   type(soil_water_parameter_set_t),target,intent(in)::geometry
   type(b110_default_mvg_parameters_t),target,intent(in)::hydraulics
   real(real64),intent(in)::surface_head
   logical,intent(in)::frost_active,macropore_active
   logical,intent(out)::ok
   ok=.false.
   if(frost_active.or.macropore_active)return
   if(geometry%active_nodes<=0.or.geometry%active_nodes/=hydraulics%active_nodes)return
   if(.not.allocated(geometry%node_distance).or..not.allocated(hydraulics%cofgen))return
   if(size(geometry%node_distance)/=geometry%active_nodes)return
   if(.not.ieee_is_finite(surface_head).or.surface_head>=0)return
   if(hydraulics%ksatexm_extension_enabled.or.hydraulics%elastic_storage_active.or. &
      hydraulics%conductivity_power_tail_enabled)return
   provider%geometry=>geometry;provider%hydraulics=>hydraulics;provider%surface_head=surface_head
   ok=.true.
 end subroutine
 subroutine evaluate_darcian(self,base_state,result)
   class(b2_darcian_surface_capacity_provider_t),intent(in)::self
   type(soil_water_physical_state_t),intent(in)::base_state
   type(surface_evaporation_capacity_result_t),intent(out)::result
   real(real64)::hn,hs,d,a,b,z,zold,p1,p2,p3,pp,xi,weights(ng),ks(ng),qlo,qhi,q,depth,q0,kn,k0
   integer::i,j,l
   logical::ok
   result=surface_evaporation_capacity_result_t()
   result%status=SURFACE_EVAP_CAPACITY_INVALID_INPUT
   if(.not.associated(self%geometry).or..not.associated(self%hydraulics))return
   if(base_state%active_nodes/=self%geometry%active_nodes.or..not.allocated(base_state%pressure_head))return
   if(size(base_state%pressure_head)/=base_state%active_nodes)return
   hn=base_state%pressure_head(1);hs=self%surface_head;d=self%geometry%node_distance(1)
   if(.not.all(ieee_is_finite([hn,hs,d,base_state%ponding_depth])).or.d<=0)return
   if(hn>=0.or.base_state%ponding_depth>1d-10)then
     result%status=SURFACE_EVAP_CAPACITY_UNSUPPORTED_CONFIGURATION;result%route='ponded-or-nondry';return
   end if
   if(hn-hs<=d)then
     result%status=SURFACE_EVAP_CAPACITY_AVAILABLE;result%route='darcian-no-positive-cap';return
   end if
   ! Log-suction Gauss-Legendre integral: d=integral_hs^hn K/(K+q) dh.
   a=log(-hn);b=log(-hs)
   do i=1,ng/2
     z=cos(acos(-1d0)*(i-.25d0)/(ng+.5d0))
     do l=1,20
       p1=1;p2=0
       do j=1,ng
         p3=p2;p2=p1;p1=((2*j-1)*z*p2-(j-1)*p3)/j
       end do
       pp=ng*(z*p1-p2)/(z*z-1)
       zold=z;z=zold-p1/pp
       if(abs(z-zold)<1d-15)exit
     end do
     if(l>20)return
     xi=exp((a+b)/2-(b-a)*z/2)
     weights(i)=(b-a)*xi/((1-z*z)*pp*pp)
     call evaluate_b110_default_mvg_conductivity(self%hydraulics,1,-xi,ks(i),ok)
     if(.not.ok)return
     xi=exp((a+b)/2+(b-a)*z/2)
     weights(ng+1-i)=(b-a)*xi/((1-z*z)*pp*pp)
     call evaluate_b110_default_mvg_conductivity(self%hydraulics,1,-xi,ks(ng+1-i),ok)
     if(.not.ok)return
   end do
   if(minval(ks)<=0.or..not.all(ieee_is_finite(ks)))return
   call evaluate_b110_default_mvg_conductivity(self%hydraulics,1,hn,kn,ok)
   if(.not.ok)return
   call evaluate_b110_default_mvg_conductivity(self%hydraulics,1,hs,k0,ok)
   if(.not.ok)return
   ! Bound positive q by matric flux potential / distance.
   q0=sum(weights*ks)/d
   qlo=0;qhi=q0
   if(qhi<=0.or..not.ieee_is_finite(qhi))return
   do j=1,75
     q=qlo+(qhi-qlo)/2
     depth=sum(weights*ks/(ks+q))
     if(depth>d)then
       qlo=q
     else
       qhi=q
     end if
     if(qhi-qlo<=1d-12*max(qhi,1d-15))exit
   end do
   if(abs(depth-d)>1d-8*d)return
   result%evaporation_capacity=q
   result%status=SURFACE_EVAP_CAPACITY_AVAILABLE
   result%route='b2-darcian-steady-dry'
 end subroutine
end module
