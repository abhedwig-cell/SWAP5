program winter_extended_driver
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_closed_soil_freezing57
 use mod_profile_gas_soil_energy62
 use mod_b2_winter_heat
 use mod_b110_default_mvg_provider
 use mod_soil_water_solver_contract
 use mod_soil_energy08
 use mod_linear_mixture_sensible_storage
 use mod_phase_energy13
 use mod_soil_phase_inventory_binding56
 implicit none
 type(soil_freezing57_parameters_t)::p
 type(soil_freezing57_initial_t)::initial57
 type(soil_freezing57_context_t)::old57,extended57
 type(profile_gas62_parameters_t)::pp
 type(profile_gas62_initial_t)::initial62
 type(profile_gas62_context_t)::a62,b62
 type(profile_gas62_state_t)::sa,sb
 type(profile_gas62_forcing_t)::f
 type(profile_gas62_prepared_t)::prepared
 type(phase_energy13_request_t)::q
 type(phase_energy13_result_t)::ledger
 type(soil_phase_binding56_result_t)::binding
 real(real128),allocatable::residual(:)
 type(soil_water_parameter_set_t)::g
 type(b110_default_mvg_parameters_t)::hp
 type(soil_energy08_request_t)::r
 type(b2_winter_heat_result_t)::x,y,reference
 type(b2_ground_heat_probe_t)::probe
 real(real64)::temperatures(5)=[-19d0,-2d0,0d0,10d0,19d0],la,ia,ma,lb,ib,mb,cof(24,2),nan
 real(real128)::ta,tb
 integer::i,k
 p%known=.true.;p%owner='NATIVE_EXTENDED_DOMAIN_CONTROL'
 p%theta_r=.032d0;p%theta_s=.423d0;p%alpha=1.35d0;p%n=1.455d0;p%m=1-1/p%n;p%psi0=-.75d0
 p%rho=1000;p%dz=.1d0;p%tm=273.15d0;p%g=9.81d0;p%latent=333580
 p%water_cp=4180;p%ice_cp=2100;p%background_capacity=120000;p%tmin=-20;p%tmax=20
 initial57%known=.true.;initial57%owner='ORIGINAL_FACTORY_PARITY';initial57%temperature=-2
 call create_soil_freezing57(p,initial57,repeat('a',64),old57,k);call good57(k)
 call create_extended_soil_freezing57(p,initial57,repeat('a',64),extended57,k);call good57(k)
 do i=1,size(temperatures)
  call partition_soil_freezing57(old57,temperatures(i),la,ia,ma,ta,k);call good57(k)
  call partition_soil_freezing57(extended57,temperatures(i),lb,ib,mb,tb,k);call good57(k)
  if(any([la,ia,ma]/=[lb,ib,mb]).or.ta/=tb)error stop 'original partition words changed'
 enddo
 p%tmin=-50;p%tmax=50;initial57%temperature=-21.1d0
 call create_soil_freezing57(p,initial57,repeat('a',64),old57,k)
 if(k/=SF57_INPUT)error stop 'original factory range was relaxed'
 call create_extended_soil_freezing57(p,initial57,repeat('a',64),extended57,k);call good57(k)
 call partition_soil_freezing57(extended57,-21.1d0,la,ia,ma,ta,k);call good57(k)
 if(ia<=0.or.la<=0.or.abs(la+ia-ma)>1d-12)error stop 'extended native phase inventory'
 call partition_soil_freezing57(extended57,-50.001d0,la,ia,ma,ta,k)
 if(k/=SF57_DOMAIN)error stop 'extended native boundary missing'
 p%tmin=-50.001d0
 call create_extended_soil_freezing57(p,initial57,repeat('a',64),extended57,k)
 if(k/=SF57_INPUT)error stop 'unbounded cold extension'
 p%tmin=-50;p%tmax=65.001d0
 call create_extended_soil_freezing57(p,initial57,repeat('a',64),extended57,k)
 if(k/=SF57_INPUT)error stop 'unbounded hot extension'
 ! Actual production bridge with a frozen cell below -20 and warm cell >20.
 g%active_nodes=2;g%dz=[10d0,10d0];g%z=[-5d0,-15d0];g%node_distance=[5d0,10d0];cof=0
 do i=1,2
  cof(1,i)=.032d0;cof(2,i)=.423d0;cof(3,i)=4.75d0;cof(4,i)=.0135d0
  cof(5,i)=.365d0;cof(6,i)=1.455d0;cof(7,i)=1-1/cof(6,i);cof(8,i)=cof(4,i)
  cof(10,i)=cof(3,i);cof(11,i)=.999d0;cof(12,i)=.99d0*cof(3,i);cof(22,i)=-1d6;cof(23,i)=1d-12
 enddo
 call initialize_b110_default_mvg_parameters(hp,cof);allocate(r%material(2))
 do i=1,2
  call initialize_linear_mixture_sensible_storage_parameters(.423d0,1.2d0,4.18d0,.001212d0,0d0,r%material(i),k)
  if(k/=0)error stop 'native sensible material'
 enddo
 r%dz=g%dz;r%water0=[.3d0,.3d0];r%water1=r%water0;r%temperature0=[-21.1d0,35d0]
 r%conductance=[.0675d0];r%water_face=[0d0,0d0,0d0];r%gas_face=r%water_face
 r%water_in=[0d0,0d0];r%water_out=r%water_in;r%gas_in=r%water_in;r%gas_out=r%water_in
 r%water_source_t=[0d0,0d0];r%gas_source_t=[-21.4d0,-21.4d0]
 r%water_source_available=[.false.,.false.];r%gas_source_available=[.true.,.true.]
 r%heat_available=.true.;r%heat_into=0;r%phase_change_active=.true.
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),x)
 if(x%produced)error stop 'default bridge range changed'
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),x,soil_phase_domain_c=[-50d0,50d0])
 if(.not.x%produced)then
  print *,'EXTENDED_FAILURE',x%status,x%native_status,x%solver_native_status
  error stop 'extended mixed profile failed'
 endif
 if(x%temperature_c(1)>=-20.or.x%temperature_c(2)<=20.or.x%ice_theta(1)<=0.or.x%ice_theta(2)/=0)error stop 'wrong mixed native state'
 if(.not.x%ledger%admissible)error stop 'native E13 not admitted'
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),y,soil_phase_domain_c=[-50d0,50d0])
 if(.not.y%produced.or.any(x%temperature_c/=y%temperature_c).or.any(x%ice_theta/=y%ice_theta))error stop 'extended repeat mutation'
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),reference,reference_iteration=.true.,soil_phase_domain_c=[-50d0,50d0])
 if(.not.reference%produced.or.maxval(abs(x%temperature_c-reference%temperature_c))>1d-9)error stop 'original native PG62 comparison'
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),y,soil_phase_domain_c=[-50d0])
 if(y%produced)error stop 'malformed domain admitted'
 nan=ieee_value(0d0,ieee_quiet_nan)
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),y,soil_phase_domain_c=[nan,50d0])
 if(y%produced)error stop 'NaN domain admitted'
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),y,soil_phase_domain_c=[-50d0,50d0])
 if(.not.y%produced.or.any(x%temperature_c/=y%temperature_c))error stop 'negative trial changed repeat'
 r%temperature0=[35d0,30d0];r%contact=[1d0,0d0];r%contact_available=[.true.,.false.]
 call probe_b2_ground_heat(g,hp,r,900d0,repeat('a',64),40d0,probe,soil_phase_domain_c=[-50d0,50d0])
 if(.not.probe%produced.or.probe%phase_active.or.minval(probe%temperature_c)<20)error stop 'warm E08 route changed'
 call probe_b2_ground_heat(g,hp,r,900d0,repeat('a',64),40d0,probe,soil_phase_domain_c=[-60d0,50d0])
 if(probe%produced)error stop 'invalid optional binding ignored by warm dispatch'
 ! Same numeric bounds but a different explicit factory mode must be stale.
 p%tmin=-20;p%tmax=20;p%psi0=0
 pp%known=.true.;pp%owner='DOMAIN_MODE_IMMUTABLE';allocate(pp%material(2))
 do i=1,2
  pp%material(i)%soil=p;pp%material(i)%gas_density=1.2d0;pp%material(i)%gas_cp=1010
  pp%material(i)%saturated_reference_known=.true.
 enddo
 initial62%known=.true.;initial62%owner='NATIVE_MODE_STALE';initial62%temperature=[2d0,-1d0]
 initial62%theta=[.3d0,.3d0];initial62%water=100*initial62%theta
 call create_profile_gas62(pp,initial62,repeat('a',64),a62,k);call good62(k)
 call seed_profile_gas62(a62,sa,k);call good62(k)
 pp%extended_phase_domain=.true.
 call create_profile_gas62(pp,initial62,repeat('a',64),b62,k);call good62(k)
 call seed_profile_gas62(b62,sb,k);call good62(k)
 f%known=.true.;f%conductance_known=.true.;f%owner='DOMAIN_STALE_FORCE';f%context=repeat('a',64);f%generation=1
 f%t1=60;f%water0=initial62%water;f%water1=f%water0;f%theta0=initial62%theta;f%theta1=f%theta0
 allocate(f%face(2,3),f%source_in(2,2),f%source_out(2,2),f%source_t(2,2),f%source_known(2,2))
 f%face=0;f%source_in=0;f%source_out=0;f%source_t=0;f%source_known=.true.
 f%conductance=[0d0];f%heat=[0d0,0d0];f%heat_known=[.true.,.true.];f%boundary_heat_known=.true.
 call prepare_profile_gas62_temperature_trial(a62,sa,f,prepared,k);call good62(k)
 call evaluate_profile_gas62_temperature_trial(b62,sb,f,initial62%temperature,q,ledger,binding,residual,k,prepared=prepared)
 if(k/=PG62_CONTEXT)error stop 'stale extended factory flag admitted'
 print *,'B2_NATIVE_EXTENDED_PHASE_DOMAIN=PASS',x%temperature_c,x%ice_theta,x%ledger%energy_column
contains
 subroutine good57(status)
  integer,intent(in)::status
  if(status/=SF57_OK)error stop 'native SF57 failure'
 end subroutine
 subroutine good62(status)
  integer,intent(in)::status
  if(status/=PG62_OK)then
   print *,'PG62_STATUS',status
   error stop 'native PG62 failure'
  endif
 end subroutine
end program
