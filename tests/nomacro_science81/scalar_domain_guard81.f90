program scalar_domain_guard81
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan,ieee_positive_inf,ieee_negative_inf
 use mod_pure_water_phase31
 use mod_open_water_phase33
 use mod_surface_port_energy71
 use mod_surface_water_observation71
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 implicit none
 type(pure_water31_properties_t)::p
 type(open_water33_state_t)::empty,prior
 type(open_water33_forcing_t)::zero
 type(open_water33_result_t)::seed
 type(surface_water71_t)::w
 type(atmosphere39_forcing_t)::a
 type(surface_port_energy71_result_t)::o,retry
 real(real64)::dt,negative(4)
 integer(int64)::before(3),after(3)
 integer::j
 p=pure_water31_properties_t(2100d0,-20d0,20d0,.true.,'EXPLICIT_SYNTHETIC_66_70_THERMAL_MATERIAL')
 zero%available=.true.;zero%owner='CALORIC_QUERY_MATERIAL';zero%retention=0
 call trial_open_water33(p,empty,zero,seed)
 if(.not.seed%candidate_available.or..not.seed%mix_ledger%admissible)error stop 'material'
 dt=1d-4;w%ready=.true.;w%nodes=2;w%dt_day=dt;w%pond0_kg_m2=1;w%pond1_kg_m2=1
 prior%water%liquid=1;prior%water%temperature=10;prior%temperature_available=.true.
 a%owner='DECLARED_SCALAR_DOMAIN_COMPONENT81';a%forcing_available=.true.;a%properties_available=.true.
 a%duration_seconds=dt*86400d0;a%emissivity=.95d0;a%albedo=.2d0;a%sigma_j_m2_s_K4=5.670374419d-8
 a%air_temperature_c=10;a%air_contact_j_m2_K=2*a%duration_seconds
 a%longwave_down_j_m2=a%sigma_j_m2_s_K4*(10d0+273.15d0)**4*a%duration_seconds
 before=transfer([prior%water%liquid,prior%water%ice,prior%water%temperature],before)
 call trial_surface_port_energy81(p,seed%mix_request,prior,w,a,2d0,real(dt,real128)*86400,-20d0,0d0,.false.,128,o)
 if(o%status/=SP71_OK.or..not.o%available.or.o%temperature<=0)error stop 'inclusive material minimum refused'
 negative=[nearest(-20d0,-1d0),ieee_value(0d0,ieee_quiet_nan), &
  ieee_value(0d0,ieee_positive_inf),ieee_value(0d0,ieee_negative_inf)]
 do j=1,4
  call trial_surface_port_energy81(p,seed%mix_request,prior,w,a,2d0,real(dt,real128)*86400,negative(j),0d0,.false.,128,retry)
  if(retry%available.or.retry%status/=SP71_INPUT)error stop 'cold domain invalid temperature accepted'
  write(*,'(a,2(1x,i0))')'DOMAIN_REFUSAL',j,retry%status
 enddo
 call trial_surface_port_energy71(p,seed%mix_request,prior,w,a,2d0,real(dt,real128)*86400,-20d0,0d0,.false.,128,retry)
 if(retry%available.or.retry%status/=SP71_INPUT)error stop 'old warm guard removed'
 call trial_surface_port_energy81(p,seed%mix_request,prior,w,a,2d0,real(dt,real128)*86400,-20d0,0d0,.false.,128,retry)
 if(retry%status/=SP71_OK.or..not.retry%available)error stop 'domain retry refused'
 if(transfer(o%temperature,0_int64)/=transfer(retry%temperature,0_int64))error stop 'domain retry changed'
 after=transfer([prior%water%liquid,prior%water%ice,prior%water%temperature],after)
 if(any(before/=after))error stop 'domain probe mutated prior'
 write(*,'(a,2(1x,i0),1x,z16.16)')'DOMAIN_COMPLETE',1,5,transfer(o%temperature,0_int64)
end program
