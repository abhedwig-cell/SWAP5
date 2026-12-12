! Opt-in fixed-ice hydraulic substep. The original MvG provider owns liquid laws.
! Total water is liquid plus the immutable ice snapshot; no default B1 activation.
module mod_frozen_liquid_hydraulics75
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_water_solver_contract,only:constitutive_hydraulics_provider_t,CONSTITUTIVE_DEMAND_WATER_CONTENT, &
  CONSTITUTIVE_DEMAND_CONDUCTIVITY,CONSTITUTIVE_DEMAND_DKDH
 use mod_b110_default_mvg_provider,only:b110_default_mvg_parameters_t,b110_default_mvg_provider_t, &
  bind_b110_default_mvg_provider,evaluate_b110_default_mvg_conductivity
 implicit none
 private
 integer,parameter,public::FH75_OK=0,FH75_INPUT=7501,FH75_DOMAIN=7502,FH75_NUMERIC=7503
 type,extends(constitutive_hydraulics_provider_t),public::frozen_liquid75_provider_t
  private
  logical::ready=.false.
  type(b110_default_mvg_provider_t)::liquid
  real(real64),allocatable::ice(:),impedance(:)
  real(real64)::omega=0
 contains
  procedure::evaluate=>evaluate75
  procedure::evaluate_demand=>demand75
  procedure::evaluate_water_content_increment=>increment75
  procedure::supports_point_conductivity=>supports_point75
  procedure::evaluate_point_conductivity=>point75
 end type
 public::bind_frozen_liquid75,inspect_frozen_liquid75,invert_liquid_content75
 public::inspect_frozen_binding75
contains
 subroutine inspect_frozen_binding75(self,ready,parameters,dt)
  type(frozen_liquid75_provider_t),intent(in)::self
  logical,intent(out)::ready
  type(b110_default_mvg_parameters_t),intent(out)::parameters
  real(real64),intent(out)::dt
  ready=.false.;dt=0
  if(.not.self%ready.or..not.associated(self%liquid%parameters))return
  parameters=self%liquid%parameters;dt=self%liquid%step_duration;ready=.true.
 end subroutine
 subroutine bind_frozen_liquid75(self,parameters,dt,ice,omega,status)
  type(frozen_liquid75_provider_t),intent(out)::self
  type(b110_default_mvg_parameters_t),target,intent(in)::parameters
  real(real64),intent(in)::dt,ice(:),omega
  integer,intent(out)::status
  integer::n
  self%ready=.false.;status=FH75_INPUT;n=parameters%active_nodes
  if(n<1.or.n>256.or..not.allocated(parameters%cofgen))return
  if(size(parameters%cofgen,1)<42.or.size(parameters%cofgen,2)/=n.or.size(ice)/=n)return
  if(parameters%elastic_storage_active.or.parameters%ksatexm_extension_enabled.or. &
   parameters%conductivity_power_tail_enabled.or.parameters%continuous_saturation_conductivity)return
  if(.not.ieee_is_finite(dt).or..not.ieee_is_finite(omega))return
  if(dt<=0.or.omega<0.or.omega>20.or.any(.not.ieee_is_finite(ice)))return
  if(any(.not.ieee_is_finite(parameters%cofgen)))return
  if(any(parameters%cofgen(1,:)<0).or.any(parameters%cofgen(2,:)>1).or. &
   any(parameters%cofgen(2,:)<=parameters%cofgen(1,:)))return
  if(any(parameters%cofgen(4,:)<=0).or.any(parameters%cofgen(6,:)<=1).or. &
   any(parameters%cofgen(7,:)<=0).or.any(parameters%cofgen(7,:)>1))return
  status=FH75_DOMAIN
  if(any(ice<0).or.any(ice>=parameters%cofgen(2,:)-parameters%cofgen(1,:)))return
  self%ice=ice;self%omega=omega;allocate(self%impedance(n));self%impedance=1
  where(ice>0)self%impedance=10d0**(-omega*ice/(parameters%cofgen(2,:)-parameters%cofgen(1,:)))
  status=FH75_NUMERIC
  if(any(.not.ieee_is_finite(self%impedance)).or.any(self%impedance<=0).or.any(self%impedance>1))return
  call bind_b110_default_mvg_provider(self%liquid,parameters,dt)
  self%ready=.true.;status=FH75_OK
 end subroutine
 subroutine inspect_frozen_liquid75(self,ready,ice,impedance,omega)
  type(frozen_liquid75_provider_t),intent(in)::self
  logical,intent(out)::ready
  real(real64),allocatable,intent(out)::ice(:),impedance(:)
  real(real64),intent(out)::omega
  ready=self%ready;omega=self%omega
  if(.not.ready)return
  ice=self%ice;impedance=self%impedance
 end subroutine
 subroutine evaluate75(self,pressure_head,water_content,conductivity,capacity,dconductivity_dhead)
  class(frozen_liquid75_provider_t),intent(in)::self
  real(real64),intent(in)::pressure_head(:)
  real(real64),intent(out)::water_content(:),conductivity(:),capacity(:),dconductivity_dhead(:)
  if(.not.self%ready)error stop 'frozen75 provider not bound'
  call self%liquid%evaluate(pressure_head,water_content,conductivity,capacity,dconductivity_dhead)
  where(self%ice>0)
   water_content=water_content+self%ice
   conductivity=conductivity*self%impedance
   dconductivity_dhead=dconductivity_dhead*self%impedance
  endwhere
 end subroutine
 subroutine demand75(self,pressure_head,demand_mask,water_content,conductivity,capacity,dconductivity_dhead)
  class(frozen_liquid75_provider_t),intent(in)::self
  real(real64),intent(in)::pressure_head(:)
  integer,intent(in)::demand_mask
  real(real64),intent(out)::water_content(:),conductivity(:),capacity(:),dconductivity_dhead(:)
  if(.not.self%ready)error stop 'frozen75 provider not bound'
  call self%liquid%evaluate_demand(pressure_head,demand_mask,water_content,conductivity,capacity,dconductivity_dhead)
  if(iand(demand_mask,CONSTITUTIVE_DEMAND_WATER_CONTENT)/=0)then
   where(self%ice>0)water_content=water_content+self%ice
  endif
  ! Unrequested INTENT(OUT) arrays are deliberately undefined in the parent.
  ! Never read or scale such slots when forwarding a partial demand.
  if(iand(demand_mask,CONSTITUTIVE_DEMAND_CONDUCTIVITY)/=0)then
   where(self%ice>0)conductivity=conductivity*self%impedance
  endif
  if(iand(demand_mask,CONSTITUTIVE_DEMAND_DKDH)/=0)then
   where(self%ice>0)dconductivity_dhead=dconductivity_dhead*self%impedance
  endif
 end subroutine
 subroutine increment75(self,pressure_head,previous_pressure_head,water_content,previous_water_content,increment)
  class(frozen_liquid75_provider_t),intent(in)::self
  real(real64),intent(in)::pressure_head(:),previous_pressure_head(:),water_content(:),previous_water_content(:)
  real(real64),intent(out)::increment(:)
  real(real64)::new_liquid(size(pressure_head)),old_liquid(size(pressure_head)), &
   a(size(pressure_head)),b(size(pressure_head)),c(size(pressure_head)),d(size(pressure_head))
  if(.not.self%ready)error stop 'frozen75 provider not bound'
  if(any(self%ice>0))then
   call self%liquid%evaluate_demand(pressure_head,CONSTITUTIVE_DEMAND_WATER_CONTENT,new_liquid,a,b,c)
   call self%liquid%evaluate_demand(previous_pressure_head,CONSTITUTIVE_DEMAND_WATER_CONTENT,old_liquid,a,b,d)
   where(self%ice==0)
    new_liquid=water_content
    old_liquid=previous_water_content
   endwhere
  else
   new_liquid=water_content;old_liquid=previous_water_content
  endif
  call self%liquid%evaluate_water_content_increment(pressure_head,previous_pressure_head,new_liquid,old_liquid,increment)
 end subroutine
 logical function supports_point75(self)result(supported)
  class(frozen_liquid75_provider_t),intent(in)::self
  supported=.false.;if(.not.self%ready)return
  supported=self%liquid%supports_point_conductivity()
 end function
 subroutine point75(self,node_index,pressure_head,water_content,conductivity,available)
  class(frozen_liquid75_provider_t),intent(in)::self
  integer,intent(in)::node_index
  real(real64),intent(in)::pressure_head,water_content
  real(real64),intent(out)::conductivity
  logical,intent(out)::available
  conductivity=0;available=.false.
  if(.not.self%ready)return
  if(node_index<1.or.node_index>size(self%ice).or..not.ieee_is_finite(water_content))return
  call evaluate_b110_default_mvg_conductivity(self%liquid%parameters,node_index,pressure_head,conductivity,available)
  if(.not.available)return
  if(self%ice(node_index)>0)conductivity=conductivity*self%impedance(node_index)
 end subroutine
 subroutine invert_liquid_content75(parameters,dt,target,head,status)
  type(b110_default_mvg_parameters_t),target,intent(in)::parameters
  real(real64),intent(in)::dt,target(:)
  real(real64),intent(out)::head(:)
  integer,intent(out)::status
  type(b110_default_mvg_provider_t)::base
  real(real64)::lo(size(target)),hi(size(target)),theta(size(target)),k(size(target)),cap(size(target)),dk(size(target))
  integer::j
  status=FH75_INPUT;head=0
  if(parameters%active_nodes<1.or..not.allocated(parameters%cofgen))return
  if(size(parameters%cofgen,1)<42.or.parameters%active_nodes/=size(target).or.size(head)/=size(target))return
  if(size(parameters%cofgen,2)/=size(target))return
  if(any(.not.ieee_is_finite(parameters%cofgen)))return
  if(any(parameters%cofgen(1,:)<0).or.any(parameters%cofgen(2,:)>1).or. &
   any(parameters%cofgen(2,:)<=parameters%cofgen(1,:)))return
  if(any(parameters%cofgen(4,:)<=0).or.any(parameters%cofgen(6,:)<=1).or. &
   any(parameters%cofgen(7,:)<=0).or.any(parameters%cofgen(7,:)>1))return
  if(any(.not.ieee_is_finite(target)).or..not.ieee_is_finite(dt).or.dt<=0)return
  if(parameters%elastic_storage_active.or.parameters%ksatexm_extension_enabled.or. &
   parameters%conductivity_power_tail_enabled.or.parameters%continuous_saturation_conductivity)return
  status=FH75_DOMAIN
  ! Saturated total water does not identify a positive pressure head. This
  ! initial inverse is strictly unsaturated; it never chooses/clamps a head0.
  if(any(target<=parameters%cofgen(1,:)).or.any(target>=parameters%cofgen(2,:)))return
  call bind_b110_default_mvg_provider(base,parameters,dt)
  lo=-1d8;hi=0
  call base%evaluate_demand(lo,CONSTITUTIVE_DEMAND_WATER_CONTENT,theta,k,cap,dk)
  if(any(target<theta))return
  status=FH75_NUMERIC
  do j=1,256
   head=real((real(lo,real128)+real(hi,real128))/2,real64)
   call base%evaluate_demand(head,CONSTITUTIVE_DEMAND_WATER_CONTENT,theta,k,cap,dk)
   if(any(.not.ieee_is_finite(theta)))return
   if(all(abs(real(theta,real128)-real(target,real128))<=1e-16_real128))then
    status=FH75_OK;return
   endif
   where(theta<target)lo=head
   where(theta>=target)hi=head
  enddo
 end subroutine
end module
