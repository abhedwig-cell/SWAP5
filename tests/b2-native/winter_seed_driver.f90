program winter_seed_driver
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_winter_heat
 use mod_b110_default_mvg_provider
 use mod_soil_water_solver_contract
 use mod_soil_energy08
 use mod_linear_mixture_sensible_storage
 implicit none
 type(soil_water_parameter_set_t)::g
 type(b110_default_mvg_parameters_t)::hp
 type(soil_energy08_request_t)::r,changed
 type(b2_winter_heat_result_t)::reference,seeded,previous,bad
 type(b2_ground_heat_probe_t)::probe,warm_reference
 type(b2_winter_heat_origin_t)::origin,empty
 real(real64)::cof(24,2),hint(2),maximum_t_difference,total0(2)
 integer::i,status,j,reference_iterations,seeded_iterations,fallbacks
 logical::ready
 g%active_nodes=2;g%dz=[10d0,10d0];g%z=[-5d0,-15d0];g%node_distance=[5d0,10d0]
 cof=0
 do i=1,2
  cof(1,i)=.032d0;cof(2,i)=.423d0;cof(3,i)=4.75d0;cof(4,i)=.0135d0
  cof(5,i)=.365d0;cof(6,i)=1.455d0;cof(7,i)=1-1/cof(6,i);cof(8,i)=cof(4,i)
  cof(10,i)=cof(3,i);cof(11,i)=.999d0;cof(12,i)=.99d0*cof(3,i);cof(22,i)=-1d6;cof(23,i)=1d-12
 enddo
 call initialize_b110_default_mvg_parameters(hp,cof)
 allocate(r%material(2))
 do i=1,2
  call initialize_linear_mixture_sensible_storage_parameters(.423d0,1.2d0,4.18d0,.001212d0,0d0,r%material(i),status)
  if(status/=0)stop 10
 enddo
 r%dz=g%dz;r%water0=[.3d0,.3d0];r%water1=r%water0;r%temperature0=[.1d0,.1d0]
 r%conductance=[.0675d0];r%water_face=[0d0,0d0,0d0];r%gas_face=r%water_face
 r%water_in=[0d0,0d0];r%water_out=r%water_in;r%gas_in=r%water_in;r%gas_out=r%water_in
 r%water_source_t=[0d0,0d0];r%gas_source_t=r%water_source_t
 r%water_source_available=[.false.,.false.];r%gas_source_available=r%water_source_available
 r%heat_available=.true.;r%heat_into=[-10d0,0d0];r%phase_change_active=.true.


 maximum_t_difference=0;reference_iterations=0;seeded_iterations=0;fallbacks=0
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),previous,origin_cache=origin);call valid(previous)
 do j=1,5
  r%heat_into(1)=-10d0+j*.1d0;r%conductance=.0675d0+j*.0001d0
  call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),reference,origin_cache=origin);call valid(reference)
  call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),seeded,origin_cache=origin,initial_temperature_c=previous%temperature_c)
  call valid(seeded)
  if(.not.seeded%initial_temperature_attempted)error stop 'eligible previous T1 hint ignored'
  if(.not.seeded%initial_temperature_accepted)fallbacks=fallbacks+1
  call same_physics(reference,seeded)
  reference_iterations=reference_iterations+reference%iterations;seeded_iterations=seeded_iterations+seeded%iterations
  previous=seeded
 enddo
 ! Shape/nonfinite/out-of-domain hints are numerical failures only: use T0.
 do j=1,3
  if(j==1)then
   call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),seeded,origin_cache=origin,initial_temperature_c=[0d0])
  else
   hint=1000
   if(j==2)hint(1)=ieee_value(0d0,ieee_quiet_nan)
   call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),seeded,origin_cache=origin,initial_temperature_c=hint)
  endif
  call valid(seeded)
  if(seeded%initial_temperature_attempted)error stop 'invalid hint attempted'
  if(any(seeded%temperature_c/=reference%temperature_c))error stop 'invalid hint changed original path'
 enddo
 ! Bad but in-domain guesses exercise safeguarded original-T0 fallback when
 ! needed. They never alter any original mass/caloric/reference inventory.
 do j=1,4
  select case(j)
  case(1);hint=-20
  case(2);hint=20
  case(3);hint=[-20d0,20d0]
  case(4);hint=[20d0,-20d0]
  end select
  call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),seeded,origin_cache=origin,initial_temperature_c=hint)
  call valid(seeded);call same_physics(reference,seeded)
  if(.not.seeded%initial_temperature_accepted)fallbacks=fallbacks+1
 enddo
 ! A stale or physically invalid request must not populate/mutate cache.
 changed=r;changed%water_face(1)=.1d0
 call trial_b2_winter_heat(g,hp,changed,900d0,repeat('a',64),bad,origin_cache=empty,initial_temperature_c=previous%temperature_c)
 if(bad%produced)error stop 'bad forcing accepted through hint'
 call inspect_b2_winter_heat_origin(empty,ready)
 if(ready)error stop 'failed request populated cache'
 changed=r;changed%temperature0(1)=changed%temperature0(1)+.01d0
 call trial_b2_winter_heat(g,hp,changed,900d0,repeat('a',64),bad,origin_cache=origin,initial_temperature_c=previous%temperature_c)
 if(bad%produced.or.bad%initial_temperature_attempted)error stop 'stale origin bypassed by hint'
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),seeded,origin_cache=origin)
 call valid(seeded)
 if(any(seeded%temperature_c/=reference%temperature_c))error stop 'rejected request mutated old cache'
 ! Probe forwards hint only to the actual cold owner; analytic E08 is unchanged.
 changed=r;changed%contact=[1d0,0d0];changed%contact_available=[.true.,.false.]
 call probe_b2_ground_heat(g,hp,changed,900d0,repeat('a',64),-2d0,probe,origin_cache=origin,initial_temperature_c=previous%temperature_c)
 if(.not.probe%produced.or..not.probe%frozen%initial_temperature_attempted)error stop 'cold probe did not forward hint'
 changed%temperature0=[35d0,30d0];changed%heat_into=0
 call probe_b2_ground_heat(g,hp,changed,900d0,repeat('a',64),40d0,warm_reference)
 call probe_b2_ground_heat(g,hp,changed,900d0,repeat('a',64),40d0,probe,initial_temperature_c=[35d0,30d0])
 if(.not.probe%produced.or.probe%phase_active.or.probe%frozen%initial_temperature_attempted)error stop 'warm analytic path changed'
 if(any(probe%temperature_c/=warm_reference%temperature_c))error stop 'warm hint changed analytic result'
 print '(a,3i8,es24.15)','B2_NATIVE_PREVIOUS_HEAT_T1=PASS ',reference_iterations,seeded_iterations,fallbacks,maximum_t_difference
contains
 subroutine valid(y)
  type(b2_winter_heat_result_t),intent(in)::y
  if(.not.y%produced)then
   print *,y%status,y%native_status,y%initial_temperature_attempted;error stop 'native heat trial failed'
  endif
  if(.not.y%ledger%admissible)error stop 'native E13 certificate missing'
  if(any(y%caloric%t0/=r%temperature0))error stop 'physical T0 replaced by numerical hint'
 end subroutine
 subroutine same_physics(a,b)
  type(b2_winter_heat_result_t),intent(in)::a,b
  if(any(a%caloric%m0/=b%caloric%m0).or.any(a%ledger%u0/=b%ledger%u0))error stop 'original inventory changed'
  if(any(a%caloric%cp/=b%caloric%cp).or.any(a%caloric%href/=b%caloric%href))error stop 'native caloric law changed'
  maximum_t_difference=max(maximum_t_difference,maxval(abs(a%temperature_c-b%temperature_c)))
  if(maxval(abs(a%temperature_c-b%temperature_c))>1d-9)error stop 'different native heat root'
  if(maxval(abs(a%liquid_theta-b%liquid_theta))>1d-12.or.maxval(abs(a%ice_theta-b%ice_theta))>1d-12) &
   error stop 'different native phase partition'
 end subroutine
end program
