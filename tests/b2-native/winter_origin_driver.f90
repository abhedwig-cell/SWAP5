program winter_origin_driver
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

 ! A failed native forcing must not populate even a fresh numerical cache.
 changed=r;changed%water_face(1)=.1d0
 call trial_b2_winter_heat(g,hp,changed,900d0,repeat('a',64),bad,origin_cache=empty)
 call check(.not.bad%produced,'native invalid forcing refused')
 call inspect_b2_winter_heat_origin(empty,ready)
 call check(.not.ready,'rejected trial leaves fresh cache empty')
 do j=1,5
  r%heat_into(1)=-10d0+j*.1d0;r%conductance=.0675d0+j*.0001d0
  call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),reference)
  call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),cached,origin_cache=origin)
  call exact(reference,cached,'current forcing reference/cache parity')
  call inspect_b2_winter_heat_origin(origin,ready)
  call check(ready,'successful native origin available')
 enddo
 ! SF1 must be recomputed for the changed actual total water; replace void gas.
 changed=r;changed%water1=r%water0-1d-4;changed%water_out=1d-4*r%dz
 changed%gas_in=changed%water_out;changed%gas_source_available=.true.;changed%gas_source_t=r%temperature0
 call trial_b2_winter_heat(g,hp,changed,900d0,repeat('a',64),reference)
 call trial_b2_winter_heat(g,hp,changed,900d0,repeat('a',64),cached,origin_cache=origin)
 call exact(reference,cached,'changed SF1 and gas replacement')
 changed=r;changed%water0(1)=changed%water0(1)+1d-5
 call trial_b2_winter_heat(g,hp,changed,900d0,repeat('a',64),bad,origin_cache=origin)
 call check(.not.bad%produced.and.bad%status==B2_WH_INPUT,'stale theta0')
 changed=r;changed%temperature0(1)=changed%temperature0(1)+.01d0
 call trial_b2_winter_heat(g,hp,changed,900d0,repeat('a',64),bad,origin_cache=origin)
 call check(.not.bad%produced,'stale T0')
 changed_g=g;changed_g%parameter_set_id=1
 call trial_b2_winter_heat(changed_g,hp,r,900d0,repeat('a',64),bad,origin_cache=origin)
 call check(.not.bad%produced,'stale geometry identity')
 changed_hp=hp;changed_hp%cofgen(3,1)=changed_hp%cofgen(3,1)*1.01d0
 call trial_b2_winter_heat(g,changed_hp,r,900d0,repeat('a',64),bad,origin_cache=origin)
 call check(.not.bad%produced,'stale hydraulic binding')
 changed=r
 call initialize_linear_mixture_sensible_storage_parameters(.423d0,1.3d0,4.18d0,.001212d0,0d0,changed%material(1),status)
 call trial_b2_winter_heat(g,hp,changed,900d0,repeat('a',64),bad,origin_cache=origin)
 call check(.not.bad%produced,'stale caloric material')
 call trial_b2_winter_heat(g,hp,r,450d0,repeat('a',64),bad,origin_cache=origin)
 call check(.not.bad%produced,'stale duration')
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('b',64),bad,origin_cache=origin)
 call check(.not.bad%produced,'stale owner')
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),bad,soil_phase_domain_c=[-20d0,20d0],origin_cache=origin)
 call check(.not.bad%produced,'stale explicit factory mode')
 changed=r;changed%temperature0=[35d0,30d0];changed%heat_into=0;changed%contact=[1d0,0d0]
 changed%contact_available=[.true.,.false.]
 call probe_b2_ground_heat(g,hp,changed,900d0,repeat('a',64),40d0,probe,origin_cache=origin)
 call check(.not.probe%produced,'stale binding cannot bypass through warm E08')
 call probe_b2_ground_heat(g,hp,changed,900d0,repeat('a',64),40d0,probe,origin_cache=warm)
 call check(probe%produced.and..not.probe%phase_active,'fresh warm path unchanged')
 call inspect_b2_winter_heat_origin(warm,ready)
 call check(.not.ready,'warm E08 does not construct unused PG62')
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),reference)
 call trial_b2_winter_heat(g,hp,r,900d0,repeat('a',64),cached,origin_cache=origin)
 call exact(reference,cached,'valid retry after all stale/discarded requests')
 call clear_b2_winter_heat_origin(origin)
 call inspect_b2_winter_heat_origin(origin,ready)
 call check(.not.ready,'explicit caller lifecycle reset')
 print *,'B2_NATIVE_INTERVAL_HEAT_ORIGIN=PASS',cached%temperature_c,cached%ledger%energy_column
contains
 subroutine exact(a,b,label)
 type(b2_winter_heat_result_t),intent(in)::a,b
 character(*),intent(in)::label
 call check(a%produced.and.b%produced,label)
 call check(a%iterations==b%iterations.and.a%native_status==b%native_status,label)
 call check(all(a%temperature_c==b%temperature_c).and.all(a%ice_theta==b%ice_theta).and.all(a%liquid_theta==b%liquid_theta),label)
 call check(all(a%caloric%m0==b%caloric%m0).and.all(a%caloric%m1==b%caloric%m1),label)
 call check(all(a%ledger%u0==b%ledger%u0).and.all(a%ledger%u1==b%ledger%u1),label)
 call check(a%ledger%energy_column==b%ledger%energy_column.and.a%ledger%water_column==b%ledger%water_column,label)
 end subroutine
 subroutine check(ok,label)
 logical,intent(in)::ok
 character(*),intent(in)::label
 if(.not.ok)then
  print *,'FAILED ',label,reference%status,reference%native_status,cached%status,cached%native_status,bad%status,bad%native_status
  error stop 1
 endif
 end subroutine
end program
