program winter_kink_driver
 use iso_fortran_env,only:real64,real128
 use mod_profile_gas_soil_energy62
 use mod_phase_energy13
 use mod_soil_phase_inventory_binding56
 use mod_b2_newton_phase_heat
 implicit none
 type(profile_gas62_parameters_t)::p
 type(profile_gas62_initial_t)::initial
 type(profile_gas62_context_t)::c
 type(profile_gas62_state_t)::s
 type(profile_gas62_forcing_t)::f
 type(phase_energy13_request_t)::q
 type(phase_energy13_result_t)::ledger
 type(soil_phase_binding56_result_t)::binding
 type(b2_newton_heat_result_t)::aware,central,uncached
 real(real128),allocatable::r(:)
 real(real64)::lo,hi,t(2),target(2),guess(2)
 integer::i,k
 p%known=.true.;p%owner='NATIVE_ICE_ONSET_JACOBIAN_CONTROL';allocate(p%material(2))
 do i=1,2
  associate(m=>p%material(i),soil=>p%material(i)%soil)
   soil%known=.true.;soil%owner='NATIVE_SF57';soil%theta_r=.05d0;soil%theta_s=.45d0
   soil%alpha=2;soil%n=1.6d0;soil%m=1-1/soil%n;soil%rho=1000;soil%dz=.1d0
   soil%tm=273.15d0;soil%g=9.81d0;soil%latent=333580;soil%water_cp=4180;soil%ice_cp=2100
   soil%background_capacity=150000;soil%tmin=-20;soil%tmax=20
   m%gas_density=1.2d0;m%gas_cp=1005;m%saturated_reference_known=.true.
  end associate
 enddo
 initial%known=.true.;initial%owner='ACTUAL_INITIAL';initial%temperature=[.1d0,.1d0]
 initial%theta=[.3d0,.3d0];initial%water=100*initial%theta
 call create_profile_gas62(p,initial,repeat('a',64),c,k);call good(k)
 call seed_profile_gas62(c,s,k);call good(k)
 f%known=.true.;f%conductance_known=.true.;f%owner='NATIVE_CALORIC_TARGET';f%context=repeat('a',64);f%generation=1
 f%t1=60;f%water0=initial%water;f%water1=f%water0;f%theta0=initial%theta;f%theta1=f%theta0
 allocate(f%face(2,3),f%source_in(2,2),f%source_out(2,2),f%source_t(2,2),f%source_known(2,2))
 f%face=0;f%source_in=0;f%source_out=0;f%source_t=0;f%source_known=.true.
 f%conductance=[0d0];f%heat=[0d0,0d0];f%heat_known=[.true.,.true.];f%boundary_heat_known=.true.
 ! Discover the onset from actual native phase inventory; no freezing formula.
 lo=-1;hi=0
 do i=1,50
  t=(lo+hi)/2
  call evaluate_profile_gas62_temperature_trial(c,s,f,t,q,ledger,binding,r,k);call good(k)
  if(q%m1(2,1)>0)then
   lo=t(1)
  else
   hi=t(1)
  endif
 enddo
 target=hi+5d-5;guess=target-1d-5
 call evaluate_profile_gas62_temperature_trial(c,s,f,target,q,ledger,binding,r,k);call good(k)
 f%heat=ledger%u1-ledger%u0
 call trial_b2_newton_phase_heat(c,s,f,guess,-20d0,20d0,central,branch_aware=.false.)
 call trial_b2_newton_phase_heat(c,s,f,guess,-20d0,20d0,aware)
 call trial_b2_newton_phase_heat(c,s,f,guess,-20d0,20d0,uncached,prepared_enabled=.false.)
 if(central%produced.or.central%status/=B2_NH_LIMIT)error stop 'central negative control did not reproduce onset stagnation'
 if(.not.aware%produced.or..not.uncached%produced)error stop 'native branch-aware solution missing'
 if(.not.aware%ledger%admissible.or..not.aware%binding%admissible)error stop 'native admission missing'
 if(maxval(abs(aware%caloric%t1-target))>1d-12)error stop 'wrong native target'
 if(any(aware%caloric%t1/=uncached%caloric%t1).or.any(aware%ledger%u1/=uncached%ledger%u1))error stop 'cache changed physical words'
 print *,'B2_NATIVE_ONSET_JACOBIAN=PASS',hi,central%iterations,central%residual_history(25),aware%iterations,maxval(abs(aware%residual))
contains
 subroutine good(status)
  integer,intent(in)::status
  if(status/=PG62_OK)then
   print *,'NATIVE_STATUS',status
   error stop 'native evaluator failed'
  endif
 end subroutine
end program
