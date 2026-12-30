program winter_heat_driver
 use iso_fortran_env,only:real64,int64
 use mod_b2_winter_heat
 use mod_b110_default_mvg_provider
 use mod_soil_water_solver_contract
 use mod_soil_energy08
 use mod_linear_mixture_sensible_storage
 use mod_b2_winter_state
 use mod_b2_surface_phase_pool
 implicit none
 type(soil_water_parameter_set_t)::g
 type(b110_default_mvg_parameters_t)::hp
 type(soil_energy08_request_t)::r
 type(b2_winter_heat_result_t)::a,b,c,reference
 type(b2_ground_heat_probe_t)::probe
 type(b2_winter_state_t)::base,staged,loaded
 type(b2_phase_pool_parameters_t)::poolp
 type(b2_phase_pool_forcing_t)::poolf
 type(b2_phase_pool_result_t)::pool
 integer(int64)::clock,stamp
 character(96)::checkpoint
 integer::unit
 real(real64)::cof(24,2),heat0
 integer::i,status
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
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),a)
 if(.not.a%produced)then
  print *, 'WINTER_HEAT_FAILURE',a%status,a%native_status,a%iterations
  stop 11
 endif
 if(maxval(a%ice_theta)<=0.or.minval(a%temperature_c)>=0)stop 12
 if(maxval(abs(a%liquid_theta+a%ice_theta-r%water1))>1d-12)stop 13
 if(abs(sum(a%ledger%u1-a%ledger%u0)+1d5)>1d-5)stop 14
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),b,prepared_enabled=.false.)
 if(.not.b%produced)stop 31
 if(any(a%temperature_c/=b%temperature_c).or.any(a%ice_theta/=b%ice_theta))stop 32
 if(any(a%ledger%u1/=b%ledger%u1).or.any(a%ledger%u0/=b%ledger%u0))stop 33
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),reference,.true.)
 if(.not.reference%produced)stop 28
 if(maxval(abs(reference%temperature_c-a%temperature_c))>1d-10)stop 29
 if(maxval(abs(reference%ice_theta-a%ice_theta))>1d-12)stop 30
 poolp%phase%available=.true.;poolp%phase%owner='actual-soil-and-surface-winter-state'
 poolp%phase%ice_cp=2100;poolp%phase%tmin=-50;poolp%phase%tmax=50
 poolp%retention=.05d0;poolp%pond_capacity=2
 poolp%snow_density=200;poolp%ice_density=917;poolp%water_density=1000
 poolp%snow_k=.2d0;poolp%ice_k=2.2d0;poolp%water_k=.6d0
 base%identity=repeat('a',64);base%liquid_theta=r%water0;base%ice_theta=[0d0,0d0]
 base%surface%water%ice=10;base%surface%water%temperature=-2;base%surface%snow_ice=10
 poolf%heat_j_m2=2d5
 call trial_b2_surface_phase_pool(poolp,base%surface,poolf,pool)
 if(.not.pool%produced)stop 21
 stamp=b2_winter_fingerprint(base)
 call stage_b2_winter_candidate(base,a,pool,900d0,staged,status)
 if(status/=0.or.b2_winter_fingerprint(base)/=stamp)stop 22
 call accept_b2_winter_candidate(staged,base,status)
 if(status/=0)stop 23
 call accept_b2_winter_candidate(staged,base,status)
 if(status/=B2_WS_STALE)stop 24
 call system_clock(clock);write(checkpoint,'(a,i0,a)')'winter-component-',clock,'.b2state'
 call write_b2_winter_restart(trim(checkpoint),base,status)
 if(status/=0)stop 25
 call read_b2_winter_restart(trim(checkpoint),base%identity,loaded,status)
 if(status/=0.or.b2_winter_fingerprint(base)/=b2_winter_fingerprint(loaded))stop 26
 stamp=b2_winter_fingerprint(loaded)
 open(newunit=unit,file=trim(checkpoint),access='stream',form='unformatted',position='append')
 write(unit)1;close(unit)
 call read_b2_winter_restart(trim(checkpoint),base%identity,loaded,status)
 if(status/=B2_WS_FORMAT.or.b2_winter_fingerprint(loaded)/=stamp)stop 27
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),b)
 if(.not.b%produced.or.any(a%temperature_c/=b%temperature_c))stop 15
 r%temperature0=a%temperature_c;r%heat_into=[20d0,0d0]
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),c)
 if(.not.c%produced)then
  print *, 'THAW_FAILURE',c%status,c%native_status,c%iterations
  stop 16
 endif
 if(sum(c%ice_theta)>=sum(a%ice_theta))stop 17
 if(abs(sum(c%ledger%u1-c%ledger%u0)-2d5)>1d-5)stop 18
 r%temperature0=[35d0,30d0];r%heat_into=0;r%contact=[1d0,0d0];r%contact_available=[.true.,.false.]
 call probe_b2_ground_heat(g,hp,r,900d0,repeat('a',64),40d0,probe)
 if(.not.probe%produced.or.probe%phase_active.or.minval(probe%temperature_c)<20)stop 19
 if(probe%g_down_j_m2<=0.or.any(probe%ice_theta/=0))stop 20
 print *, 'B2_NATIVE_FREEZE_THAW_PHASE_BRIDGE=PASS',a%temperature_c,a%ice_theta,c%temperature_c,c%ice_theta
end program
