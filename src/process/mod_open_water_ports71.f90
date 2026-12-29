! Opt-in warm surface volume with externally owned actual water ports.
! Old open_water33 retention and original B1/Snow physics remain unchanged.
module mod_open_water_ports71
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_phase_energy13
 use mod_pure_water_phase31
 use mod_open_water_phase33,only:open_water33_state_t
 implicit none
 private
 integer,parameter,public::OW71_OK=0,OW71_INPUT=7101,OW71_PROPERTIES=7102,OW71_PRIOR=7103, &
  OW71_DONOR=7104,OW71_MASS=7105,OW71_RANGE=7106,OW71_LEDGER=7107
 type,public::open_water71_forcing_t
  logical::known=.false.,heat_known=.false.,liquid1_known=.false.,rain_temperature_known=.false.
  character(128)::owner=''
  real(real64)::rain=0,rain_temperature=0,heat=0,liquid_export=0,vapor_export=0,liquid1=0
 end type
 type,public::open_water71_result_t
  integer::status=OW71_INPUT,material_status=-1
  logical::candidate_available=.false.,export_temperature_available=.false.
  type(open_water33_state_t)::candidate
  real(real64)::export_temperature=0,liquid_export=0,vapor_export=0
  real(real128)::water_residual=0,energy_residual=0
  type(phase_energy13_request_t)::request
  type(phase_energy13_result_t)::ledger
 end type
 public::trial_open_water71
contains
 subroutine trial_open_water71(p,prior,f,out)
  type(pure_water31_properties_t),intent(in)::p
  type(open_water33_state_t),intent(in)::prior
  type(open_water71_forcing_t),intent(in)::f
  type(open_water71_result_t),intent(out)::out
  type(pure_water31_result_t)::material
  type(phase_energy13_request_t)::q
  real(real128),parameter::CW=4180._real128,CV=1819._real128,LV=2501000._real128
  real(real128)::m0,m1,rain,liquid,vapor,u0,incoming,rhs,capacity,t,limit,dm
  real(real64)::used,rain_t
  out=open_water71_result_t();out%status=OW71_PROPERTIES
  call trial_pure_water31(p,pure_water31_state_t(1d0,0d0,0d0),0d0,.true.,material)
  out%material_status=material%status
  if(material%status/=PW31_OK)return
  out%status=OW71_INPUT
  if(.not.f%known.or..not.f%heat_known.or..not.f%liquid1_known.or.len_trim(f%owner)==0)return
  if(any(.not.ieee_is_finite([f%rain,f%heat,f%liquid_export,f%vapor_export,f%liquid1])))return
  if(min(f%rain,f%liquid_export,f%vapor_export,f%liquid1)<0)return
  out%status=OW71_PRIOR
  if(any(.not.ieee_is_finite([prior%water%liquid,prior%water%ice,prior%water%temperature])))return
  if(prior%water%liquid<0.or.prior%water%ice/=0)return
  if(prior%water%liquid==0)then
   if(prior%temperature_available.or.prior%water%temperature/=0)return
  else
   if(.not.prior%temperature_available)return
   if(prior%water%temperature<=0.or.prior%water%temperature>p%tmax)return
  endif
  out%status=OW71_DONOR;rain_t=0
  if(f%rain>0)then
   if(.not.f%rain_temperature_known)return
   if(.not.ieee_is_finite(f%rain_temperature))return
   if(f%rain_temperature<=0.or.f%rain_temperature>p%tmax)return
   rain_t=f%rain_temperature
  endif
  m0=real(prior%water%liquid,real128);m1=real(f%liquid1,real128)
  rain=real(f%rain,real128);liquid=real(f%liquid_export,real128);vapor=real(f%vapor_export,real128)
  out%status=OW71_MASS
  dm=m1-m0-rain+liquid+vapor;out%water_residual=dm
  if(abs(dm)>real(PE_MASS_LIMIT,real128))return
  ! Endpoint mass is supplied by the actual water owner, never clipped here.
  ! Outgoing liquid and vapor use this volume's solved warm temperature.
  out%status=OW71_RANGE
  u0=m0*CW*real(prior%water%temperature,real128);incoming=rain*CW*real(rain_t,real128)
  rhs=u0+incoming+real(f%heat,real128)-vapor*LV
  capacity=(m1+liquid)*CW+vapor*CV;limit=real(huge(1d0),real128)
  if(any(.not.ieee_is_finite([u0,incoming,rhs,capacity])))return
  if(max(abs(u0),abs(incoming),abs(rhs),abs(capacity),m0+rain,m1+liquid+vapor)>limit)return
  used=0
  if(capacity==0)then
   if(rhs/=0)return
  else
   t=rhs/capacity
   if(.not.ieee_is_finite(t))return
   if(t<=0.or.t>real(p%tmax,real128))return
   used=real(t,real64)
   if(used<=0.or.used>p%tmax)return
   if(max(m1*CW*real(used,real128),liquid*CW*real(used,real128), &
      vapor*(LV+CV*real(used,real128)))>limit)return
  endif
  q%phase=[PE_LIQUID,PE_VAPOR];q%cp=[PW31_LIQUID_CP,1819d0];q%href=[0d0,2501000d0]
  q%tref=0;q%tmin=p%tmin;q%tmax=p%tmax;q%properties_available=.true.
  q%phase_owner='open-water-ports71/'//trim(p%owner)
  q%conduction_role=PE_PURE_CONDUCTION;q%conduction_owner='explicit-zero-surface-conduction'
  q%solid_role=PE_SENSIBLE_SOLID;q%solid=[0d0]
  q%t0=[prior%water%temperature];q%t1=[used]
  allocate(q%m0(2,1),q%m1(2,1),q%face(2,2),q%source_in(2,1),q%source_out(2,1))
  allocate(q%source_t(2,1),q%boundary_t(2,2),q%transfer(2,2,1))
  allocate(q%inventory_known(2,2),q%source_t_known(2,1),q%boundary_t_known(2,2))
  q%m0(:,1)=[prior%water%liquid,0d0];q%m1(:,1)=[f%liquid1,0d0]
  q%face=0;q%face(:,2)=[f%liquid_export,f%vapor_export]
  q%source_in=0;q%source_in(1,1)=f%rain;q%source_out=0
  q%source_t=0;q%source_t(1,1)=rain_t;q%source_t_known=.true.
  q%boundary_t=0;q%boundary_t_known=.true.
  q%transfer=0;q%transfer(1,2,1)=f%vapor_export
  q%inventory_known=.true.;q%transfer_known=[.true.]
  q%conduction=[0d0,0d0];q%heat=[f%heat]
  q%solid_known=[.true.];q%conduction_known=[.true.,.true.];q%heat_known=[.true.]
  out%request=q;call evaluate_phase_energy13(q,out%ledger)
  out%status=OW71_LEDGER
  if(.not.out%ledger%admissible.or.out%ledger%status/=PE_OK)return
  out%energy_residual=real(out%ledger%energy_column,real128)
  if(abs(out%energy_residual)>real(PE_ENERGY_LIMIT,real128))return
  out%candidate%water%liquid=f%liquid1
  if(f%liquid1>0)then
   out%candidate%water%temperature=used;out%candidate%temperature_available=.true.
  endif
  out%export_temperature=used;out%export_temperature_available=capacity>0
  out%liquid_export=f%liquid_export;out%vapor_export=f%vapor_export
  out%status=OW71_OK;out%candidate_available=.true.
 end subroutine
end module
