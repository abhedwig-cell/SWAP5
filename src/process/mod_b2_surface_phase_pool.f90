! Experimental surface control volume. SI step amounts, one equilibrium bulk T.
! Native PW31 owns phase inversion; E13 owns all specific enthalpies and ledger.
! Snow ice is an explicit origin tracer; refrozen liquid becomes pond ice.
module mod_b2_surface_phase_pool
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_pure_water_phase31
 use mod_phase_energy13
 implicit none
 private
 integer,parameter,public::B2_POOL_OK=0,B2_POOL_INPUT=1,B2_POOL_RANGE=2,B2_POOL_SUPPLY=3,B2_POOL_ENERGY=4
 type,public::b2_phase_pool_parameters_t
  type(pure_water31_properties_t)::phase
  real(real64)::retention=0,pond_capacity=0
  real(real64)::snow_density=0,ice_density=0,water_density=0
  real(real64)::snow_k=0,ice_k=0,water_k=0
 end type
 type,public::b2_phase_pool_state_t
  type(pure_water31_state_t)::water
  real(real64)::snow_ice=0
 end type
 type,public::b2_phase_pool_forcing_t
  real(real64)::rain=0,snow=0,rain_c=0,snow_c=0
  ! Already condensed material; ice input has no snow-origin identity.
  real(real64)::material_liquid_in=0,material_ice_in=0,material_liquid_c=0,material_ice_c=0
  real(real64)::infiltration=0,exfiltration=0,soil_donor_c=0
  real(real64)::vapor_export=0,vapor_donor_c=0,heat_j_m2=0
 end type
 type,public::b2_phase_pool_result_t
  integer::status=B2_POOL_INPUT,native_status=0
  logical::produced=.false.
  logical::empty_endpoint=.false.
  type(b2_phase_pool_state_t)::candidate
  type(phase_energy13_request_t)::caloric
  type(phase_energy13_result_t)::ledger
  real(real64)::runoff=0,infiltration=0,pond_liquid=0,swe=0,resistance_m2_k_w=0
  real(real64)::liquid_specific_j_kg=0,vapor_specific_j_kg=0,ice_vapor_export=0
 end type
 public::trial_b2_surface_phase_pool,initialize_b2_pool_caloric,remaining_b2_pool_mass
contains
 pure real(real128) function remaining_b2_pool_mass(total,vapor_out)result(mass)
  real(real128),intent(in)::total
  real(real64),intent(in)::vapor_out
  real(real64)::represented
  real(real128)::ulp
  mass=total-real(vapor_out,real128)
  ! SPACING clamps its result at TINY: it is not the distance between
  ! adjacent IEEE values near underflow. Never erase genuine subnormal
  ! inventory. Only normalize an actual normal-range exhaust cancellation.
  if(vapor_out>0.and.total>=real(tiny(1d0),real128).and.total<real(huge(1d0),real128))then
   represented=real(total,real64)
   ulp=real(nearest(represented,1d0),real128)-real(represented,real128)
   if(abs(mass)<=8*ulp)mass=0
  endif
 end function
 subroutine trial_b2_surface_phase_pool(p,s,f,o)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_phase_pool_state_t),intent(in)::s
  type(b2_phase_pool_forcing_t),intent(in)::f
  type(b2_phase_pool_result_t),intent(out)::o
  type(phase_energy13_request_t)::r
  type(pure_water31_state_t)::reference
  type(pure_water31_result_t)::native
  real(real128)::target,mass,energy,left,right,middle,zeroice,zeroliquid,hv,hl,hi,value,el,er,total
  real(real64)::t,ev,dep,lin,lout,v_ice,v_liq,delta,retained,ice_before,snow_before,melt
  integer::i,st
  o=b2_phase_pool_result_t()
  if(.not.p%phase%available.or.len_trim(p%phase%owner)==0)return
  if(.not.all(ieee_is_finite([p%phase%ice_cp,p%phase%tmin,p%phase%tmax])))return
  if(p%phase%ice_cp<=0.or.p%phase%tmin>=0.or.p%phase%tmax<=0)return
  if(any(.not.ieee_is_finite([p%retention,p%pond_capacity,p%snow_density,p%ice_density,p%water_density, &
   p%snow_k,p%ice_k,p%water_k,s%water%liquid,s%water%ice,s%water%temperature,s%snow_ice, &
   f%rain,f%snow,f%rain_c,f%snow_c,f%infiltration,f%exfiltration,f%soil_donor_c, &
   f%vapor_export,f%vapor_donor_c,f%heat_j_m2,f%material_liquid_in,f%material_ice_in, &
   f%material_liquid_c,f%material_ice_c])))return
  if(p%retention<0.or.p%pond_capacity<0.or.min(p%snow_density,p%ice_density,p%water_density, &
   p%snow_k,p%ice_k,p%water_k)<=0)return
  if(min(s%water%liquid,s%water%ice,s%snow_ice,f%rain,f%snow,f%infiltration,f%exfiltration,f%material_liquid_in,f%material_ice_in)<0)return
  if(s%snow_ice>s%water%ice)return
  if(s%water%temperature<0.and.s%water%liquid/=0)return
  if(s%water%temperature>0.and.s%water%ice/=0)return
  call initialize_b2_pool_caloric(r,p)
  call evaluate_phase_energy13(r,o%ledger)
  if(.not.o%ledger%admissible)return
  if(min(s%water%temperature,f%rain_c,f%snow_c,f%soil_donor_c,f%vapor_donor_c)<p%phase%tmin)return
  if(max(s%water%temperature,f%rain_c,f%snow_c,f%soil_donor_c,f%vapor_donor_c)>p%phase%tmax)return
  if(f%material_liquid_in>0.and.(f%material_liquid_c<p%phase%tmin.or.f%material_liquid_c>p%phase%tmax))return
  if(f%material_ice_in>0.and.(f%material_ice_c<p%phase%tmin.or.f%material_ice_c>p%phase%tmax))return
  ev=max(0d0,f%vapor_export);dep=max(0d0,-f%vapor_export);lin=f%rain+f%exfiltration
  if(f%material_liquid_in>0)lin=lin+f%material_liquid_in
  total=real(s%water%liquid,real128)+s%water%ice+lin+f%snow+dep
  if(f%material_ice_in>0)total=total+f%material_ice_in
  mass=remaining_b2_pool_mass(total,ev)
  ! Canonical zero at an exhaust event, within floating representation only.
  ! This is an eight-ULP normalization, not a physical water/Cp floor.
  o%status=B2_POOL_SUPPLY
  if(mass<0)return
  target=real(s%water%liquid,real128)*h(1,s%water%temperature)+ &
   real(s%water%ice,real128)*h(3,s%water%temperature)+real(f%heat_j_m2,real128)+ &
   real(f%rain,real128)*h(1,f%rain_c)+real(f%snow,real128)*h(3,f%snow_c)+ &
   real(f%exfiltration,real128)*h(1,f%soil_donor_c)+real(dep,real128)*h(2,f%vapor_donor_c)
  if(f%material_liquid_in>0)target=target+real(f%material_liquid_in,real128)*h(1,f%material_liquid_c)
  if(f%material_ice_in>0)target=target+real(f%material_ice_in,real128)*h(3,f%material_ice_c)
  zeroice=mass*h(3,0d0)+real(ev,real128)*h(2,0d0)
  zeroliquid=mass*h(1,0d0)+real(ev,real128)*h(2,0d0)
  t=0
  if(mass==0.and.ev==0)t=s%water%temperature
  if(target<zeroice.or.target>zeroliquid)then
   left=p%phase%tmin;right=p%phase%tmax
   if(target<zeroice)right=0
   if(target>zeroliquid)left=0
   i=merge(3,1,target<zeroice)
   o%status=B2_POOL_RANGE
   el=mass*h(i,real(left,real64))+real(ev,real128)*h(2,real(left,real64))
   er=mass*h(i,real(right,real64))+real(ev,real128)*h(2,real(right,real64))
   if(target<el.or.target>er)return
   ! E13 is exactly linear within each pure phase branch. Interpolate actual
   ! native endpoint enthalpies, then retain PW31 inversion and E13 validation.
   t=real(left+(right-left)*(target-el)/(er-el),real64)
  endif
  hv=h(2,t);energy=target-real(ev,real128)*hv
  o%status=B2_POOL_ENERGY
  if(mass>0)then
   reference=pure_water31_state_t(real(mass,real64),0d0,0d0)
   call trial_pure_water31(p%phase,reference,real(energy,real64),.true.,native)
   o%native_status=native%status
   if(.not.native%candidate_available)return
  else
   ! Empty final volume has no invented equilibrium inventory or heat capacity.
   ! Its actual exported vapour enthalpy still determines the boundary T above;
   ! native E13 below is the complete zero-inventory endpoint authority.
   native%candidate=pure_water31_state_t(0d0,0d0,t);native%candidate_available=.true.
   o%empty_endpoint=.true.
  endif
  o%candidate%water=native%candidate;t=native%candidate%temperature
  v_ice=0
  if(t<=0)v_ice=min(ev,s%water%ice+f%snow+f%material_ice_in+dep)
  v_liq=ev-v_ice;o%ice_vapor_export=v_ice
  ice_before=s%water%ice+f%snow+f%material_ice_in+merge(dep,0d0,t<=0)-v_ice
  delta=o%candidate%water%ice-ice_before
  snow_before=max(0d0,s%snow_ice+f%snow+merge(dep,0d0,t<=0.and.s%snow_ice+f%snow>0)-v_ice)
  melt=max(0d0,-delta)
  o%candidate%snow_ice=min(o%candidate%water%ice,max(0d0,snow_before-melt))
  retained=min(native%candidate%liquid,p%retention*o%candidate%snow_ice)
  o%status=B2_POOL_SUPPLY
  if(f%infiltration>native%candidate%liquid-retained+1d-12)return
  o%infiltration=f%infiltration
  o%runoff=max(0d0,native%candidate%liquid-retained-f%infiltration-p%pond_capacity)
  lout=o%infiltration+o%runoff
  o%candidate%water%liquid=max(0d0,native%candidate%liquid-lout)
  retained=min(o%candidate%water%liquid,p%retention*o%candidate%snow_ice)
  o%swe=o%candidate%snow_ice+retained
  o%pond_liquid=o%candidate%water%liquid-retained
  o%resistance_m2_k_w=o%candidate%snow_ice/p%snow_density/p%snow_k+ &
   (o%candidate%water%ice-o%candidate%snow_ice)/p%ice_density/p%ice_k+o%pond_liquid/p%water_density/p%water_k
  hl=h(1,t);hi=h(3,t);hv=h(2,t)
  o%liquid_specific_j_kg=real(hl,real64);o%vapor_specific_j_kg=real(hv,real64)
  r%t0=[s%water%temperature];r%t1=[t]
  r%m0(:,1)=[s%water%liquid,0d0,s%water%ice]
  r%m1(:,1)=[o%candidate%water%liquid,0d0,o%candidate%water%ice]
  r%source_in(:,1)=[lin,dep,f%snow];r%source_out(:,1)=[lout,ev,0d0]
  if(lin>0)r%source_t(1,1)=(f%rain*f%rain_c+f%exfiltration*f%soil_donor_c)/lin
  if(f%material_liquid_in>0)r%source_t(1,1)= &
   (f%rain*f%rain_c+f%exfiltration*f%soil_donor_c+f%material_liquid_in*f%material_liquid_c)/lin
  r%source_t(2,1)=f%vapor_donor_c;r%source_t(3,1)=f%snow_c
  if(f%material_ice_in>0)then
   r%source_in(3,1)=f%snow+f%material_ice_in
   r%source_t(3,1)=(f%snow*f%snow_c+f%material_ice_in*f%material_ice_c)/r%source_in(3,1)
  endif
  r%transfer(3,2,1)=v_ice;r%transfer(1,2,1)=v_liq
  if(t<=0)then
   r%transfer(2,3,1)=dep
  else
   r%transfer(2,1,1)=dep
  endif
  if(delta>=0)then
   r%transfer(1,3,1)=delta
  else
   r%transfer(3,1,1)=-delta
  endif
  r%heat=[f%heat_j_m2]
  call evaluate_phase_energy13(r,o%ledger)
  o%caloric=r;o%status=B2_POOL_ENERGY
  if(.not.o%ledger%admissible)return
  o%status=B2_POOL_OK;o%produced=.true.
 contains
  real(real128) function h(phase,temperature)result(value)
   integer,intent(in)::phase
   real(real64),intent(in)::temperature
   integer::status
   call observe_specific_enthalpy_phase_energy13(r,phase,temperature,.true.,value,status)
   if(status/=PE_OK)value=huge(1.0_real128)
  end function
 end subroutine
 subroutine initialize_b2_pool_caloric(r,p)
  type(phase_energy13_request_t),intent(out)::r
  type(b2_phase_pool_parameters_t),intent(in)::p
  r%phase=[PE_LIQUID,PE_VAPOR,PE_ICE];r%cp=[PW31_LIQUID_CP,1819d0,p%phase%ice_cp]
  r%href=[0d0,2501000d0,-PW31_FUSION];r%tref=0;r%tmin=p%phase%tmin;r%tmax=p%phase%tmax
  r%properties_available=p%phase%available;r%phase_owner='B2-native-PW31-surface-pool/'//trim(p%phase%owner)
  r%conduction_role=PE_PURE_CONDUCTION;r%conduction_owner='explicit-surface-net-heat'
  r%solid_role=PE_SENSIBLE_SOLID;r%solid=[0d0];r%t0=[0d0];r%t1=[0d0]
  allocate(r%m0(3,1),r%m1(3,1),r%face(3,2),r%source_in(3,1),r%source_out(3,1),r%source_t(3,1))
  allocate(r%boundary_t(3,2),r%transfer(3,3,1),r%inventory_known(3,2),r%source_t_known(3,1),r%boundary_t_known(3,2))
  r%m0=0;r%m1=0;r%face=0;r%source_in=0;r%source_out=0;r%source_t=0;r%boundary_t=0;r%transfer=0
  r%conduction=[0d0,0d0];r%heat=[0d0];r%inventory_known=.true.;r%source_t_known=.true.;r%boundary_t_known=.true.
  r%solid_known=[.true.];r%conduction_known=[.true.,.true.];r%heat_known=[.true.];r%transfer_known=[.true.]
 end subroutine
end module
