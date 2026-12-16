program zero_end_throughflow_driver
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_surface_phase_pool
 use mod_b2_zero_end_phase_throughflow
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base,changed_base
 type(b2_phase_pool_forcing_t)::f,direct_f,changed_f
 type(b2_zero_end_throughflow_t)::out,repeated,rejected
 type(b2_phase_pool_result_t)::direct
 real(real64)::t,small,max_mass,max_energy
 real(real128)::incoming_h,outgoing_h,mass,energy_defect
 integer::i
 p%phase%available=.true.;p%phase%owner='native-zero-end-throughflow-contract'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 base%water%temperature=8.1757158451509753d0
 small=nearest(0d0,1d0);max_mass=0;max_energy=0
 do i=1,4
  f=b2_phase_pool_forcing_t()
  select case(i)
  case(1)
   ! Bounded typed Catgrass source scales, not a crop/C1 reconstruction.
   f%rain=4.23d-6;f%rain_c=0;f%material_ice_in=5.4d-10;f%material_ice_c=0;t=8.19866093416d0
  case(2)
   f%snow=1;f%snow_c=-10;f%rain=.2d0;f%rain_c=5;t=3
  case(3)
   f%rain=.3d0;f%rain_c=12;f%snow=.1d0;f%snow_c=-4
   f%material_liquid_in=.2d0;f%material_liquid_c=7
   f%material_ice_in=.4d0;f%material_ice_c=-2;t=.2d0
  case(4)
   f%rain=.4d0;f%rain_c=12;t=6
  end select
  call trial_b2_zero_end_phase_throughflow(p,base,f,t,0d0,0d0,out)
  if(.not.out%available)then
   print *,'THROUGHFLOW_REFUSAL',i,out%status,out%native%status,out%native%native_status
   error stop 'native conditional throughflow unavailable'
  endif
  mass=real(f%rain,real128)+f%snow+f%material_liquid_in+f%material_ice_in
  incoming_h=real(f%rain,real128)*4180*f%rain_c+real(f%material_liquid_in,real128)*4180*f%material_liquid_c &
   +real(f%snow,real128)*(2100*f%snow_c-333580d0) &
   +real(f%material_ice_in,real128)*(2100*f%material_ice_c-333580d0)
  outgoing_h=real(out%liquid_out_mm,real128)*4180*out%temperature_c
  energy_defect=real(out%required_heat_j_m2,real128)+incoming_h-outgoing_h
  max_mass=max(max_mass,real(abs(mass-out%liquid_out_mm),real64))
  max_energy=max(max_energy,real(abs(energy_defect),real64))
  if(abs(mass-out%liquid_out_mm)>1d-14.or.abs(energy_defect)>1d-7)error stop 'independent material closure'
  if(abs(incoming_h-out%incoming_enthalpy_j_m2)>1d-8.or. &
   abs(outgoing_h-out%outgoing_enthalpy_j_m2)>1d-8)error stop 'native source/outflow enthalpy observer mismatch'
  if(out%ice_converted_mm/=f%snow+f%material_ice_in)error stop 'incoming ice conversion omitted'
  if(out%snow_melted_mm/=f%snow.or.out%native%candidate%snow_ice/=0)error stop 'snow origin omitted'
  if(any(out%native%caloric%m1/=0).or.out%native%runoff/=0)error stop 'not actual zero-end internal flow'
  if(out%native%caloric%source_out(1,1)/=out%liquid_out_mm)error stop 'native liquid outflow missing'
  direct_f=f;direct_f%heat_j_m2=out%required_heat_j_m2;direct_f%infiltration=out%liquid_out_mm
  call trial_b2_surface_phase_pool(p,base,direct_f,direct)
  if(.not.direct%produced)error stop 'direct native reference unavailable'
  if(any(direct%caloric%m1/=out%native%caloric%m1).or.any(direct%caloric%source_in/=out%native%caloric%source_in) &
   .or.any(direct%caloric%source_out/=out%native%caloric%source_out) &
   .or.any(direct%caloric%source_t/=out%native%caloric%source_t) &
   .or.any(direct%caloric%transfer/=out%native%caloric%transfer) &
   .or.any(direct%ledger%u1/=out%native%ledger%u1))error stop 'native direct receipt changed'
  call trial_b2_zero_end_phase_throughflow(p,base,f,t,0d0,0d0,repeated)
  if(.not.repeated%available.or.repeated%required_heat_j_m2/=out%required_heat_j_m2)error stop 'repeat changed'
  if(any(repeated%native%caloric%transfer/=out%native%caloric%transfer))error stop 'repeat native phase changed'
 enddo
 changed_base=base;changed_base%water%ice=small
 call trial_b2_zero_end_phase_throughflow(p,changed_base,f,t,0d0,0d0,rejected)
 if(rejected%available)error stop 'smallest prior ice erased'
 changed_base=base;changed_base%water%liquid=small
 call trial_b2_zero_end_phase_throughflow(p,changed_base,f,t,0d0,0d0,rejected)
 if(rejected%available)error stop 'smallest prior liquid erased'
 call trial_b2_zero_end_phase_throughflow(p,base,f,t,small,0d0,rejected)
 if(rejected%available)error stop 'accepted pond ignored'
 call trial_b2_zero_end_phase_throughflow(p,base,f,t,0d0,small,rejected)
 if(rejected%available)error stop 'actual trial pond ignored'
 changed_f=f;changed_f%vapor_export=small
 call trial_b2_zero_end_phase_throughflow(p,base,changed_f,t,0d0,0d0,rejected)
 if(rejected%available)error stop 'soil vapor double ownership'
 changed_f=f;changed_f%heat_j_m2=small
 call trial_b2_zero_end_phase_throughflow(p,base,changed_f,t,0d0,0d0,rejected)
 if(rejected%available)error stop 'external heat mistaken for material map'
 call trial_b2_zero_end_phase_throughflow(p,base,f,0d0,0d0,0d0,rejected)
 if(rejected%available)error stop 'mixed endpoint misclassified warm throughflow'
 call trial_b2_zero_end_phase_throughflow(p,base,f,-1d0,0d0,0d0,rejected)
 if(rejected%available)error stop 'cold retained ice erased'
 changed_f=f;changed_f%rain=ieee_value(0d0,ieee_quiet_nan)
 call trial_b2_zero_end_phase_throughflow(p,base,changed_f,t,0d0,0d0,rejected)
 if(rejected%available)error stop 'NaN admitted'
 changed_f=b2_phase_pool_forcing_t();changed_f%material_ice_in=small
 call trial_b2_zero_end_phase_throughflow(p,base,changed_f,t,0d0,0d0,rejected)
 if(rejected%available)then
  if(rejected%ice_converted_mm/=small.or.rejected%liquid_out_mm/=small)error stop 'subnormal incoming ice erased'
  if(rejected%native%caloric%source_in(3,1)/=small)error stop 'subnormal incoming phase channel erased'
 endif
 call trial_b2_zero_end_phase_throughflow(p,base,f,t,0d0,0d0,repeated)
 if(.not.repeated%available.or.base%water%ice/=0.or.base%water%liquid/=0.or.f%vapor_export/=0)error stop 'rejected trials mutated base'
 print *,'B2_ZERO_END_PHASE_THROUGHFLOW=PASS',max_mass,max_energy
end program
