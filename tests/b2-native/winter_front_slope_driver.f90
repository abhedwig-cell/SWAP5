program winter_front_slope_driver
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
 g%active_nodes=2;g%dz=[5d0,5d0];g%z=[-2.5d0,-7.5d0];g%node_distance=[2.5d0,5d0]
 cof=0
 do i=1,2
  cof(1,i)=.1157901463039d0;cof(2,i)=.49344805164990002d0;cof(3,i)=28.9246132468d0;cof(4,i)=.007307414664194d0
  cof(5,i)=.365d0;cof(6,i)=1.3521077282259999d0;cof(7,i)=1-1/cof(6,i);cof(8,i)=cof(4,i)
  cof(10,i)=cof(3,i);cof(11,i)=.999d0;cof(12,i)=.99d0*cof(3,i);cof(22,i)=-1d6;cof(23,i)=1d-12
 enddo
 call initialize_b110_default_mvg_parameters(hp,cof)
 allocate(r%material(2))
 do i=1,2
  call initialize_linear_mixture_sensible_storage_parameters(.49344805164990002d0,1.1612413130639021d0,4.18d0,.001212d0,0d0,r%material(i),status)
  if(status/=0)stop 10
 enddo
 r%dz=g%dz;r%water0=[.3d0,.3d0];r%water1=r%water0;r%temperature0=[.1d0,.1d0]
 r%conductance=[.0675d0];r%water_face=[0d0,0d0,0d0];r%gas_face=r%water_face
 r%water_in=[0d0,0d0];r%water_out=r%water_in;r%gas_in=r%water_in;r%gas_out=r%water_in
 r%water_source_t=[0d0,0d0];r%gas_source_t=r%water_source_t
 r%water_source_available=[.false.,.false.];r%gas_source_available=r%water_source_available
 r%heat_available=.true.;r%heat_into=[-10d0,0d0];r%phase_change_active=.true.

 r%water0=.49344805164990002d0;r%water1=r%water0
 r%temperature0=-7.2104347792681686d-6;r%conductance=0
 do j=1,5
  r%heat_into=[-10d0**(-j-2),0d0]
  if(j==1)then
   call trial_b2_winter_heat(g,hp,r,10d0,repeat('a',64),bad,adaptive_fd=.false.)
   if(bad%produced.or.bad%native_status/=9005.or.bad%iterations/=24)error stop 'old native limit missing'
  endif
  call trial_b2_winter_heat(g,hp,r,10d0,repeat('a',64),reference)
  print *, 'ACTUAL_MATERIAL_SLOPE',j,reference%produced,reference%native_status,reference%iterations
  if(.not.reference%produced)then
   print *,reference%solver_history
   error stop 'native local slope not resolved'
  endif
  if(abs(sum(reference%ledger%u1-reference%ledger%u0)-1d4*sum(r%heat_into))>1d-6)error stop 'independent material energy'
  if(maxval(abs(reference%liquid_theta+reference%ice_theta-r%water1))>1d-12)error stop 'native phase water'
  call trial_b2_winter_heat(g,hp,r,10d0,repeat('a',64),cached)
  if(.not.cached%produced.or.any(reference%temperature_c/=cached%temperature_c))error stop 'discarded material repeat'
 enddo
 print *,'B2_NATIVE_ACTUAL_MATERIAL_LOCAL_SLOPE=PASS'
end program
