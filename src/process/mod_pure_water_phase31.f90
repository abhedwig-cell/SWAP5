! Explicit closed bulk PURE WATER equilibrium model; never a soil freezing law.
! Original Snow/FrozenCond and B1/default interfaces remain unchanged.
module mod_pure_water_phase31
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_phase_energy13
 implicit none
 private
 integer,parameter,public::PW31_OK=0,PW31_PROPERTIES=3101,PW31_PRIOR=3102,PW31_HEAT=3103
 integer,parameter,public::PW31_NUMERIC=3104,PW31_RANGE=3105,PW31_CALORIC=3106
 real(real64),parameter,public::PW31_LIQUID_CP=4180d0,PW31_FUSION=333580d0
 type,public::pure_water31_properties_t
  real(real64)::ice_cp=0,tmin=0,tmax=0
  logical::available=.false.
  character(128)::owner=''
 end type
 type,public::pure_water31_state_t
  real(real64)::liquid=0,ice=0,temperature=0
 end type
 type,public::pure_water31_result_t
  integer::status=PW31_PROPERTIES
  logical::evaluated=.false.,candidate_available=.false.
  logical::soil_freezing_curve_qualified=.false.,whole_swap_energy_qualified=.false.
  type(pure_water31_state_t)::candidate
  type(phase_energy13_result_t)::ledger
 end type
 public::trial_pure_water31
 contains
 subroutine trial_pure_water31(properties,prior,heat,heat_known,out)
  type(pure_water31_properties_t),intent(in)::properties
  type(pure_water31_state_t),intent(in)::prior
  real(real64),intent(in)::heat
  logical,intent(in)::heat_known
  type(pure_water31_result_t),intent(out)::out
  type(pure_water31_state_t)::candidate
  type(phase_energy13_request_t)::r
  real(real128)::mass,enthalpy,latent,cpw,cpi,temp,mi,ml,change
  out=pure_water31_result_t()
  if(.not.properties%available.or.len_trim(properties%owner)==0)return
  if(any(.not.ieee_is_finite([properties%ice_cp,properties%tmin,properties%tmax])))return
  if(properties%ice_cp<=0d0.or.properties%tmin>=0d0.or.properties%tmax<=0d0)return
  latent=real(PW31_FUSION,real128);cpw=real(PW31_LIQUID_CP,real128);cpi=real(properties%ice_cp,real128)
  ! Same positive phase-enthalpy contrast as E13 across the declared domain.
  if(min(latent+(cpw-cpi)*real(properties%tmin,real128), &
         latent+(cpw-cpi)*real(properties%tmax,real128))<=0)return
  out%status=PW31_PRIOR
  if(any(.not.ieee_is_finite([prior%liquid,prior%ice,prior%temperature])))return
  if(min(prior%liquid,prior%ice)<0d0)return
  if(prior%temperature<properties%tmin.or.prior%temperature>properties%tmax)return
  if(prior%temperature<0d0.and.prior%liquid/=0d0)return
  if(prior%temperature>0d0.and.prior%ice/=0d0)return
  mass=real(prior%liquid,real128)+real(prior%ice,real128)
  if(mass<=0)return
  out%status=PW31_HEAT
  if(.not.heat_known.or..not.ieee_is_finite(heat))return
  enthalpy=real(prior%liquid,real128)*cpw*real(prior%temperature,real128) &
   +real(prior%ice,real128)*(-latent+cpi*real(prior%temperature,real128))+real(heat,real128)
  out%status=PW31_NUMERIC
  if(.not.ieee_is_finite(enthalpy).or..not.ieee_is_finite(mass))return
  if(enthalpy < -latent*mass)then
   mi=mass;ml=0;temp=(enthalpy+latent*mass)/(mass*cpi)
  else if(enthalpy<=0)then
   temp=0;mi=-enthalpy/latent;ml=mass-mi
  else
   mi=0;ml=mass;temp=enthalpy/(mass*cpw)
  endif
  if(any(.not.ieee_is_finite([temp,mi,ml])))return
  if(max(abs(temp),mi,ml)>real(huge(1d0),real128))return
  out%status=PW31_RANGE
  if(temp<real(properties%tmin,real128).or.temp>real(properties%tmax,real128))return
  candidate=pure_water31_state_t(real(ml,real64),real(mi,real64),real(temp,real64))
  out%evaluated=.true.;out%status=PW31_CALORIC
  ! Actual retained production caloric component checks the rounded candidate.
  ! Internal conversion changes phase inventories; it supplies no extra heat.
  r%phase=[PE_LIQUID,PE_ICE];r%cp=[PW31_LIQUID_CP,properties%ice_cp]
  r%href=[0d0,-PW31_FUSION];r%tref=0;r%tmin=properties%tmin;r%tmax=properties%tmax
  r%properties_available=.true.;r%phase_owner='pure-water31/'//trim(properties%owner)
  r%conduction_role=PE_PURE_CONDUCTION;r%conduction_owner='explicit-closed-volume-zero-conduction'
  r%solid_role=PE_SENSIBLE_SOLID;r%solid=[0d0]
  r%t0=[prior%temperature];r%t1=[candidate%temperature]
  allocate(r%m0(2,1),r%m1(2,1),r%face(2,2),r%source_in(2,1),r%source_out(2,1))
  allocate(r%source_t(2,1),r%boundary_t(2,2),r%transfer(2,2,1))
  allocate(r%inventory_known(2,2),r%source_t_known(2,1),r%boundary_t_known(2,2))
  r%m0(:,1)=[prior%liquid,prior%ice];r%m1(:,1)=[candidate%liquid,candidate%ice]
  r%face=0;r%source_in=0;r%source_out=0;r%source_t=0;r%boundary_t=0;r%transfer=0
  change=real(candidate%liquid,real128)-real(prior%liquid,real128)
  if(change>=0)then
   r%transfer(2,1,1)=real(change,real64)
  else
   r%transfer(1,2,1)=real(-change,real64)
  endif
  r%conduction=[0d0,0d0];r%heat=[heat]
  r%inventory_known=.true.;r%source_t_known=.true.;r%boundary_t_known=.true.
  r%solid_known=[.true.];r%conduction_known=[.true.,.true.];r%heat_known=[.true.];r%transfer_known=[.true.]
  call evaluate_phase_energy13(r,out%ledger)
  if(.not.out%ledger%admissible)return
  out%candidate=candidate;out%candidate_available=.true.;out%status=PW31_OK
 end subroutine
end module
