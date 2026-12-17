! Experimental rigid-pore extension of native fixed-ice75, not an FW75 change.
! Native liquid MvG is capped INSIDE the forward law at theta_s-fixed_ice.
! Liquid pressure may exceed the cap head at full pores; K stays at cap K and
! C/dKdh are zero there. This is a fixed-ice hydraulic substep, not frost heave.
module mod_b2_frozen_pore_hydraulics
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_frozen_liquid_hydraulics75
 implicit none
 private
 integer,parameter,public::B2_FP_OK=0,B2_FP_INPUT=1,B2_FP_INVERSE=2
 type,extends(constitutive_hydraulics_provider_t),public::b2_frozen_pore_provider_t
  private
  logical::ready=.false.
  type(frozen_liquid75_provider_t)::native
  real(real64),allocatable::cap_head(:),theta_sat(:)
 contains
  procedure::evaluate=>evaluate_pore
  procedure::evaluate_water_content_increment=>increment_pore
  procedure::supports_point_conductivity=>supports_pore
  procedure::evaluate_point_conductivity=>point_pore
 end type
 public::bind_b2_frozen_pore,invert_b2_liquid_content,inspect_b2_frozen_pore
contains
 subroutine invert_b2_liquid_content(hp,dt,target,head,status)
  type(b110_default_mvg_parameters_t),target,intent(in)::hp
  real(real64),intent(in)::dt,target(:)
  real(real64),intent(out)::head(:)
  integer,intent(out)::status
  type(b110_default_mvg_provider_t)::native
  real(real64)::lo(size(target)),hi(size(target)),mid(size(target)),theta(size(target)), &
   k(size(target)),cap(size(target)),dk(size(target)),last(size(target)),lowtheta(size(target)),hightheta(size(target))
  integer::i,n
  status=B2_FP_INPUT;head=0;n=hp%active_nodes
  if(n<1.or.size(target)/=n.or.size(head)/=n.or..not.allocated(hp%cofgen))return
  if(.not.ieee_is_finite(dt).or.dt<=0.or.any(.not.ieee_is_finite(target)))return
  if(any(target<=hp%cofgen(1,:)).or.any(target>hp%cofgen(2,:)))return
  call bind_b110_default_mvg_provider(native,hp,dt)
  lo=-1d8;hi=0;last=huge(1d0)
  call native%evaluate_demand(lo,CONSTITUTIVE_DEMAND_WATER_CONTENT,lowtheta,k,cap,dk)
  if(any(target<lowtheta))return
  status=B2_FP_INVERSE
  do i=1,256
   mid=real((real(lo,real128)+real(hi,real128))/2,real64)
   call native%evaluate_demand(mid,CONSTITUTIVE_DEMAND_WATER_CONTENT,theta,k,cap,dk)
   if(any(.not.ieee_is_finite(theta)))return
   if(all(abs(theta-target)<=max(1d-14,8*spacing(target))))then
    head=mid;where(target==hp%cofgen(2,:))head=0
    status=B2_FP_OK;return
   endif
   where(theta<target)lo=mid
   where(theta>=target)hi=mid
   if(all(mid==last))exit
   last=mid
  enddo
  call native%evaluate_demand(lo,CONSTITUTIVE_DEMAND_WATER_CONTENT,lowtheta,k,cap,dk)
  call native%evaluate_demand(hi,CONSTITUTIVE_DEMAND_WATER_CONTENT,hightheta,k,cap,dk)
  head=hi
  where(abs(lowtheta-target)<abs(hightheta-target))head=lo
  where(target==hp%cofgen(2,:))head=0
  call native%evaluate_demand(head,CONSTITUTIVE_DEMAND_WATER_CONTENT,theta,k,cap,dk)
  ! A machine bracket can straddle a nonrepresentable target. Accept only the
  ! closest native-forward endpoint within an explicit volumetric roundoff bound.
  if(any(abs(theta-target)>max(1d-14,8*spacing(target))))return
  status=B2_FP_OK
 end subroutine
 subroutine bind_b2_frozen_pore(self,hp,dt,ice,omega,status)
  type(b2_frozen_pore_provider_t),intent(out)::self
  type(b110_default_mvg_parameters_t),target,intent(in)::hp
  real(real64),intent(in)::dt,ice(:),omega
  integer,intent(out)::status
  integer::native_status
  self%ready=.false.;status=B2_FP_INPUT
  call bind_frozen_liquid75(self%native,hp,dt,ice,omega,native_status)
  if(native_status/=FH75_OK)return
  allocate(self%cap_head(hp%active_nodes));self%theta_sat=hp%cofgen(2,:)
  call invert_b2_liquid_content(hp,dt,self%theta_sat-ice,self%cap_head,status)
  if(status/=B2_FP_OK)return
  self%ready=.true.
 end subroutine
 subroutine inspect_b2_frozen_pore(self,ready,cap_head)
  type(b2_frozen_pore_provider_t),intent(in)::self
  logical,intent(out)::ready
  real(real64),allocatable,intent(out)::cap_head(:)
  ready=self%ready
  if(ready)cap_head=self%cap_head
 end subroutine
 subroutine evaluate_pore(self,pressure_head,water_content,conductivity,capacity,dconductivity_dhead)
  class(b2_frozen_pore_provider_t),intent(in)::self
  real(real64),intent(in)::pressure_head(:)
  real(real64),intent(out)::water_content(:),conductivity(:),capacity(:),dconductivity_dhead(:)
  logical::saturated(size(pressure_head))
  if(.not.self%ready)error stop 'B2 frozen pore provider unbound'
  call self%native%evaluate(min(pressure_head,self%cap_head),water_content,conductivity,capacity,dconductivity_dhead)
  saturated=pressure_head>=self%cap_head.or.water_content>=self%theta_sat
  ! This IS the constitutive law used by residual and Jacobian, not a change to
  ! an accepted mass. Native PG62 still independently checks the actual inventory.
  where(saturated)
   water_content=self%theta_sat;capacity=0;dconductivity_dhead=0
  endwhere
 end subroutine
 subroutine increment_pore(self,pressure_head,previous_pressure_head,water_content,previous_water_content,increment)
  class(b2_frozen_pore_provider_t),intent(in)::self
  real(real64),intent(in)::pressure_head(:),previous_pressure_head(:),water_content(:),previous_water_content(:)
  real(real64),intent(out)::increment(:)
  logical::crossing(size(pressure_head))
  call self%native%evaluate_water_content_increment(min(pressure_head,self%cap_head),min(previous_pressure_head,self%cap_head), &
   water_content,previous_water_content,increment)
  crossing=pressure_head>=self%cap_head.or.previous_pressure_head>=self%cap_head
  where(crossing)increment=water_content-previous_water_content
 end subroutine
 logical function supports_pore(self)result(supported)
  class(b2_frozen_pore_provider_t),intent(in)::self
  supported=self%ready
 end function
 subroutine point_pore(self,node_index,pressure_head,water_content,conductivity,available)
  class(b2_frozen_pore_provider_t),intent(in)::self
  integer,intent(in)::node_index
  real(real64),intent(in)::pressure_head,water_content
  real(real64),intent(out)::conductivity
  logical,intent(out)::available
  conductivity=0;available=.false.
  if(.not.self%ready)return
  if(node_index<1.or.node_index>size(self%cap_head))return
  call self%native%evaluate_point_conductivity(node_index,min(pressure_head,self%cap_head(node_index)), &
   water_content,conductivity,available)
 end subroutine
end module
