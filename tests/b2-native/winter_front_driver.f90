program winter_front_driver
 use iso_fortran_env,only:real64,int64
 use mod_b2_winter_heat
 use mod_b110_default_mvg_provider
 use mod_soil_water_solver_contract
 use mod_soil_energy08
 use mod_linear_mixture_sensible_storage
 implicit none
 type(soil_water_parameter_set_t)::g,changed_g
 type(b110_default_mvg_parameters_t)::hp,changed_hp
 type(soil_energy08_request_t)::r,changed
 type(b2_winter_heat_result_t)::reference,cached,bad
 type(b2_ground_heat_probe_t)::probe
 type(b2_winter_heat_origin_t)::origin,empty,warm
 real(real64)::cof(24,2)
 integer::i,status,j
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

 ! A rigid saturated cell freezing immediately below native melting is a
 ! native-law counterexample to the old coarse within-ice FD derivative.
 r%water0=.423d0;r%water1=r%water0;r%temperature0=-1d-6
 r%conductance=0d0
 do j=1,6
  r%heat_into=[10d0**(-j-2),0d0]
  call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),bad,adaptive_fd=.false.)
  if(bad%produced.or.bad%native_status/=9005.or.bad%iterations/=24)stop 11
  call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),reference)
  if(.not.reference%produced.or..not.reference%ledger%admissible)stop 12
  if(maxval(abs(reference%liquid_theta+reference%ice_theta-r%water1))>1d-12)stop 13
  if(abs(sum(reference%ledger%u1-reference%ledger%u0)-1d4*sum(r%heat_into))>1d-6)stop 14
  call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),cached)
  if(.not.cached%produced)stop 15
  if(any(cached%temperature_c/=reference%temperature_c).or.any(cached%ice_theta/=reference%ice_theta))stop 16
  print *, 'NATIVE_FRONT',j,'OLD_LIMIT',bad%iterations,'NEW_ITER',reference%iterations, &
   reference%temperature_c,reference%energy_residual
 enddo
 ! Existing non-stagnating frozen case must keep every native physical word.
 r%water0=.3d0;r%water1=r%water0;r%temperature0=.1d0
 r%conductance=.0675d0;r%heat_into=[-10d0,0d0]
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),reference,adaptive_fd=.false.)
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),cached)
 if(.not.reference%produced.or..not.cached%produced)stop 17
 if(any(cached%temperature_c/=reference%temperature_c).or.any(cached%ice_theta/=reference%ice_theta))stop 18
 if(any(cached%ledger%u1/=reference%ledger%u1).or.any(cached%ledger%u0/=reference%ledger%u0))stop 19
 print *, 'B2_NATIVE_LOCAL_FD_FRONT=PASS'
end program
