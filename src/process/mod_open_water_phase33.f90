! Explicit staged OPEN pure-water volume. Original B1/Snow are unchanged.
module mod_open_water_phase33
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_pure_water_phase31
 use mod_phase_energy13
 implicit none
 private
 integer,parameter,public::OW33_OK=0,OW33_INPUT=3301,OW33_PRIOR=3302,OW33_DONOR=3303
 integer,parameter,public::OW33_MIX=3304,OW33_SUBL=3305,OW33_THERMAL=3306,OW33_DRAIN=3307,OW33_FULL=3308
 type,public::open_water33_forcing_t
  real(real64)::snow=0,rain=0,snow_t=0,rain_t=0,heat=0,sublimation=0,retention=0
  logical::available=.false.,snow_t_known=.false.,rain_t_known=.false.
  character(128)::owner=''
 end type
 type,public::open_water33_state_t
  type(pure_water31_state_t)::water
  logical::temperature_available=.false.
 end type
 type,public::open_water33_result_t
  integer::status=OW33_INPUT,parent_status=-1,completed_stages=0
  logical::candidate_available=.false.,export_available=.false.
  type(open_water33_state_t)::candidate
  type(pure_water31_state_t)::mixed,after_sublimation,heated
  real(real64)::liquid_export=0,liquid_export_t=0,vapor_export=0,vapor_export_t=0
  real(real64)::full_mass_residual=0,full_energy_residual=0
  real(real64)::allocated_sublimation_heat=0,remaining_heat=0,mix_reference_mass=0,mix_reference_heat=0
  type(phase_energy13_request_t)::mix_request,sublimation_request,drain_request
  type(phase_energy13_result_t)::mix_ledger,sublimation_ledger,drain_ledger
  type(pure_water31_result_t)::mix_inverse,thermal_inverse
 end type
 public::trial_open_water33
 contains
 pure function inventory(s,cp) result(u)
  type(pure_water31_state_t),intent(in)::s
  real(real64),intent(in)::cp
  real(real128)::u
  u=real(s%liquid,real128)*4180*real(s%temperature,real128) &
   +real(s%ice,real128)*(-333580+real(cp,real128)*real(s%temperature,real128))
 end function
 subroutine packet(p,a,b,r)
  type(pure_water31_properties_t),intent(in)::p
  type(pure_water31_state_t),intent(in)::a,b
  type(phase_energy13_request_t),intent(out)::r
  r%phase=[PE_LIQUID,PE_VAPOR,PE_ICE];r%cp=[4180d0,1819d0,p%ice_cp]
  r%href=[0d0,2501000d0,-333580d0];r%tref=0;r%tmin=p%tmin;r%tmax=p%tmax
  r%properties_available=.true.;r%phase_owner='open-water33/'//trim(p%owner)
  r%conduction_role=PE_PURE_CONDUCTION;r%conduction_owner='explicit-zero-conduction'
  r%solid_role=PE_SENSIBLE_SOLID;r%solid=[0d0];r%t0=[a%temperature];r%t1=[b%temperature]
  allocate(r%m0(3,1),r%m1(3,1),r%face(3,2),r%source_in(3,1),r%source_out(3,1))
  allocate(r%source_t(3,1),r%boundary_t(3,2),r%transfer(3,3,1))
  allocate(r%inventory_known(3,2),r%source_t_known(3,1),r%boundary_t_known(3,2))
  r%m0(:,1)=[a%liquid,0d0,a%ice];r%m1(:,1)=[b%liquid,0d0,b%ice]
  r%face=0;r%source_in=0;r%source_out=0;r%source_t=0;r%boundary_t=0;r%transfer=0
  r%conduction=[0d0,0d0];r%heat=[0d0]
  r%inventory_known=.true.;r%source_t_known=.true.;r%boundary_t_known=.true.
  r%solid_known=[.true.];r%conduction_known=[.true.,.true.];r%heat_known=[.true.];r%transfer_known=[.true.]
 end subroutine
 subroutine trial_open_water33(p,prior,f,out)
  type(pure_water31_properties_t),intent(in)::p
  type(open_water33_state_t),intent(in)::prior
  type(open_water33_forcing_t),intent(in)::f
  type(open_water33_result_t),intent(out)::out
  type(pure_water31_result_t)::valid
  type(pure_water31_state_t)::reference,mix,sub,hot,drained
  real(real128)::mass,energy,incoming,change,qs,remaining,drain,fullmass,fullenergy,vaporh,liquidh
  real(real64)::drain64
  ! Validate the actual parent properties even for an empty initial volume.
  call trial_pure_water31(p,pure_water31_state_t(1d0,0d0,0d0),0d0,.true.,valid)
  out%parent_status=valid%status
  if(valid%status/=PW31_OK)return
  if(.not.f%available.or.len_trim(f%owner)==0)return
  if(any(.not.ieee_is_finite([f%snow,f%rain,f%heat,f%sublimation,f%retention])))return
  if(min(f%snow,f%rain,f%sublimation,f%retention)<0d0.or.f%retention>1d0)return
  out%status=OW33_PRIOR
  if(any(.not.ieee_is_finite([prior%water%liquid,prior%water%ice,prior%water%temperature])))return
  if(min(prior%water%liquid,prior%water%ice)<0d0)return
  if(prior%water%liquid==0d0.and.prior%water%ice==0d0)then
   if(prior%temperature_available.or.prior%water%temperature/=0d0)return
  else
   if(.not.prior%temperature_available)return
   call trial_pure_water31(p,prior%water,0d0,.true.,valid)
   out%parent_status=valid%status
   if(valid%status/=PW31_OK)return
  endif
  out%status=OW33_DONOR
  incoming=0
  if(f%snow>0d0)then
   if(.not.f%snow_t_known)return
   if(.not.ieee_is_finite(f%snow_t))return
   if(f%snow_t<p%tmin.or.f%snow_t>0d0)return
   incoming=incoming+real(f%snow,real128)*(-333580+real(p%ice_cp,real128)*real(f%snow_t,real128))
  endif
  if(f%rain>0d0)then
   if(.not.f%rain_t_known)return
   if(.not.ieee_is_finite(f%rain_t))return
   if(f%rain_t<0d0.or.f%rain_t>p%tmax)return
   incoming=incoming+real(f%rain,real128)*4180*real(f%rain_t,real128)
  endif
  mass=real(prior%water%liquid,real128)+real(prior%water%ice,real128)+real(f%snow,real128)+real(f%rain,real128)
  energy=inventory(prior%water,p%ice_cp)+incoming
  out%status=OW33_MIX
  if(.not.ieee_is_finite(mass).or..not.ieee_is_finite(energy))return
  if(max(mass,abs(energy))>real(huge(1d0),real128))return
  mix=pure_water31_state_t()
  if(mass>0)then
   reference=pure_water31_state_t(real(mass,real64),0d0,0d0)
   out%mix_reference_mass=reference%liquid;out%mix_reference_heat=real(energy,real64)
   call trial_pure_water31(p,reference,out%mix_reference_heat,.true.,out%mix_inverse)
   out%parent_status=out%mix_inverse%status
   if(out%parent_status/=PW31_OK)return
   mix=out%mix_inverse%candidate
  endif
  call packet(p,prior%water,mix,out%mix_request)
  out%mix_request%source_in(:,1)=[f%rain,0d0,f%snow]
  if(f%rain>0d0)out%mix_request%source_t(1,1)=f%rain_t
  if(f%snow>0d0)out%mix_request%source_t(3,1)=f%snow_t
  change=real(mix%liquid,real128)-real(prior%water%liquid,real128)-real(f%rain,real128)
  if(change>=0)then
   out%mix_request%transfer(3,1,1)=real(change,real64)
  else
   out%mix_request%transfer(1,3,1)=real(-change,real64)
  endif
  call evaluate_phase_energy13(out%mix_request,out%mix_ledger)
  out%parent_status=out%mix_ledger%status
  if(.not.out%mix_ledger%admissible)return
  out%mixed=mix;out%completed_stages=1
  out%status=OW33_SUBL
  if(f%sublimation>mix%ice)return
  sub=mix;sub%ice=mix%ice-f%sublimation;qs=0;vaporh=0
  if(f%sublimation>0d0)then
   vaporh=2501000+1819*real(mix%temperature,real128)
   qs=real(f%sublimation,real128)*(vaporh+333580-real(p%ice_cp,real128)*real(mix%temperature,real128))
   if(.not.ieee_is_finite(qs).or.qs<0.or.qs>real(f%heat,real128))return
   if(qs>real(huge(1d0),real128))return
  endif
  out%allocated_sublimation_heat=real(qs,real64)
  call packet(p,mix,sub,out%sublimation_request)
  out%sublimation_request%transfer(3,2,1)=f%sublimation
  out%sublimation_request%source_out(2,1)=f%sublimation
  out%sublimation_request%heat=[out%allocated_sublimation_heat]
  call evaluate_phase_energy13(out%sublimation_request,out%sublimation_ledger)
  out%parent_status=out%sublimation_ledger%status
  if(.not.out%sublimation_ledger%admissible)return
  out%after_sublimation=sub;out%completed_stages=2
  remaining=real(f%heat,real128)-real(out%allocated_sublimation_heat,real128)
  out%status=OW33_THERMAL
  if(.not.ieee_is_finite(remaining).or.abs(remaining)>real(huge(1d0),real128))return
  out%remaining_heat=real(remaining,real64)
  hot=pure_water31_state_t()
  if(sub%liquid==0d0.and.sub%ice==0d0)then
   if(remaining/=0)return
  else
   call trial_pure_water31(p,sub,out%remaining_heat,.true.,out%thermal_inverse)
   out%parent_status=out%thermal_inverse%status
   if(out%parent_status/=PW31_OK)return
   hot=out%thermal_inverse%candidate
  endif
  out%heated=hot;out%completed_stages=3;out%status=OW33_DRAIN
  drain=max(0.0_real128,real(hot%liquid,real128)-real(f%retention,real128)*real(hot%ice,real128))
  drain64=real(drain,real64);drained=hot;drained%liquid=hot%liquid-drain64
  call packet(p,hot,drained,out%drain_request)
  out%drain_request%source_out(1,1)=drain64
  call evaluate_phase_energy13(out%drain_request,out%drain_ledger)
  out%parent_status=out%drain_ledger%status
  if(.not.out%drain_ledger%admissible)return
  out%completed_stages=4;out%status=OW33_FULL
  fullmass=real(drained%liquid,real128)+real(drained%ice,real128)+real(drain64,real128)+real(f%sublimation,real128)-mass
  liquidh=4180*real(hot%temperature,real128)
  fullenergy=inventory(drained,p%ice_cp)-inventory(prior%water,p%ice_cp)-incoming-real(f%heat,real128) &
   +real(f%sublimation,real128)*vaporh+real(drain64,real128)*liquidh
  if(any(.not.ieee_is_finite([fullmass,fullenergy])))return
  if(abs(fullmass)>real(PE_MASS_LIMIT,real128).or.abs(fullenergy)>real(PE_ENERGY_LIMIT,real128))return
  out%full_mass_residual=real(fullmass,real64);out%full_energy_residual=real(fullenergy,real64)
  out%candidate%water=drained
  out%candidate%temperature_available=drained%liquid>0d0.or.drained%ice>0d0
  if(.not.out%candidate%temperature_available)out%candidate%water%temperature=0d0
  out%liquid_export=drain64;out%liquid_export_t=hot%temperature
  out%vapor_export=f%sublimation;out%vapor_export_t=mix%temperature
  out%candidate_available=.true.;out%export_available=.true.;out%status=OW33_OK
 end subroutine
end module
