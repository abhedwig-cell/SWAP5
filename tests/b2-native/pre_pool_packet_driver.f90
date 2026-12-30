program pre_pool_packet_driver
 use iso_fortran_env,only:real64,real128
 use mod_b2_surface_phase_pool
 use mod_b2_phase_trial_bounds
 use mod_phase_energy13
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base
 type(b2_phase_pool_forcing_t)::f,saved
 type(b2_phase_pool_result_t)::failed,stale,current,repeated
 real(real64)::lo,hi,q
 real(real128)::stock,exterior,h,water_error
 integer::status
 logical::available
 p%phase%available=.true.;p%phase%owner='actual-mass-packet-native-control'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 base%water%temperature=8.2359446878536104d0
 ! Actual old135 Catgrass March9 outer3 mass/Q packet. Thermal donors below
 ! retain valid observed phases; this is not a reconstructed52-node restart.
 f%rain=1.2414034844999680d-6;f%rain_c=0
 f%material_ice_in=1.5745580285924894d-11;f%material_ice_c=0
 f%exfiltration=2.2774471492163005d-8;f%soil_donor_c=8.3739563484237873d0
 f%vapor_export=1.2768140764286929d-6;f%vapor_donor_c=.053387973547914178d0
 f%heat_j_m2=-241.59668277648080d0;saved=f
 call trial_b2_surface_phase_pool(p,base,f,failed)
 if(failed%produced.or.failed%status/=B2_POOL_SUPPLY)error stop 'native actual supply packet not refused'
 if(f%vapor_export/=saved%vapor_export.or.f%material_ice_in/=saved%material_ice_in)error stop 'failed packet mutated'
 f%vapor_export=0
 call trial_b2_surface_phase_pool(p,base,f,stale)
 if(stale%produced)error stop 'stale heat unexpectedly valid after changed numerical demand'
 call bound_b2_phase_trial_heat(p,base,f,lo,hi,available,8.3106812956196183d0,q)
 if(.not.available)error stop 'native target rematerialization refused'
 f%heat_j_m2=q
 call trial_b2_surface_phase_pool(p,base,f,current)
 if(.not.current%produced)error stop 'native recovered mass packet refused'
 if(.not.current%ledger%admissible)error stop 'native caloric packet refused'
 if(current%caloric%source_in(3,1)/=saved%material_ice_in)error stop 'actual tiny ice input erased'
 if(current%caloric%transfer(3,1,1)/=saved%material_ice_in)error stop 'actual native ice melt missing'
 if(current%candidate%water%liquid<=0.or.current%candidate%water%ice/=0)error stop 'native warm material state'
 call observe_specific_enthalpy_phase_energy13(current%caloric,1,current%candidate%water%temperature,.true.,h,status)
 if(status/=PE_OK)error stop 'native stock observer'
 stock=real(current%candidate%water%liquid,real128)*h
 call observe_exterior_phase_energy13(current%caloric,exterior,status)
 if(status/=PE_OK.or.abs(stock-exterior)>PE_ENERGY_LIMIT)error stop 'independent material energy'
 water_error=real(current%candidate%water%liquid,real128)-real(f%rain,real128)- &
  real(f%exfiltration,real128)-real(f%material_ice_in,real128)
 if(abs(water_error)>PE_MASS_LIMIT)error stop 'independent material water'
 call trial_b2_surface_phase_pool(p,base,f,repeated)
 if(.not.repeated%produced)error stop 'discarded packet retry'
 if(any(current%caloric%m1/=repeated%caloric%m1).or.any(current%caloric%t1/=repeated%caloric%t1))error stop 'native repeated words'
 if(base%water%liquid/=0.or.base%water%ice/=0)error stop 'original base mutated'
 print *,'ACTUAL_PRE_POOL_PACKET=PASS',failed%status,stale%status,water_error,stock-exterior, &
  current%caloric%source_in(3,1),current%caloric%transfer(3,1,1),current%candidate%water%temperature
end program
