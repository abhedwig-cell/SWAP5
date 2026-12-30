program darcian_driver
 use iso_fortran_env,only:real64
 use mod_b110_default_mvg_provider
 use mod_b2_darcian_surface_capacity_provider
 use mod_b110_surface_evaporation_capacity_provider,only:B110_SURFACE_ATMOSPHERIC_HEAD_CM
 use mod_soil_water_solver_contract
 use mod_surface_evaporation_capacity_contract
 implicit none
 type(b110_default_mvg_parameters_t),target::hp
 type(soil_water_parameter_set_t),target::g
 type(soil_water_physical_state_t)::state
 type(b2_darcian_surface_capacity_provider_t)::provider
 type(surface_evaporation_capacity_result_t)::result
 real(real64)::cof(24,1),alpha,nn,lambda,ks,hn,hs,d,q,tangent,residual
 logical::ok
 integer::ios
 g%active_nodes=1;allocate(g%dz(1),g%node_distance(1))
 state%active_nodes=1;allocate(state%pressure_head(1))
 do
  read(*,*,iostat=ios)alpha,nn,lambda,ks,hn,hs,d
  if(ios<0)exit
  if(ios/=0)error stop 'input'
  cof=0;cof(1,1)=.05d0;cof(2,1)=.45d0;cof(3,1)=ks;cof(4,1)=alpha
  cof(5,1)=lambda;cof(6,1)=nn;cof(7,1)=1-1/nn;cof(8,1)=alpha
  cof(10,1)=ks;cof(11,1)=.999d0;cof(12,1)=.99d0*ks;cof(22,1)=-1d6;cof(23,1)=1d-12
  call initialize_b110_default_mvg_parameters(hp,cof)
  call evaluate_b2_darcian_face(hp,hn,hs,d,q,tangent,residual,ok)
  write(*,'(l1,3(1x,es25.16e3))')ok,q,tangent,residual
  g%dz=2*d;g%node_distance=d;state%pressure_head=hn;state%ponding_depth=0
  call bind_b2_darcian_surface_capacity_provider(provider,g,hp,.false.,.false.,ok)
  if(.not.ok)error stop 'bind'
  call provider%evaluate(state,result)
  if(hs==B110_SURFACE_ATMOSPHERIC_HEAD_CM.and.hn<=-.01d0)then
   if(result%status/=SURFACE_EVAP_CAPACITY_AVAILABLE)error stop 'provider unavailable'
   if(result%evaporation_capacity/=q)error stop 'helper/provider mismatch'
  endif
  call bind_b2_darcian_surface_capacity_provider(provider,g,hp,.true.,.false.,ok)
  call provider%evaluate(state,result)
  if(result%status/=SURFACE_EVAP_CAPACITY_UNSUPPORTED_CONFIGURATION)error stop 'frost admitted'
  call bind_b2_darcian_surface_capacity_provider(provider,g,hp,.false.,.true.,ok)
  call provider%evaluate(state,result)
  if(result%status/=SURFACE_EVAP_CAPACITY_UNSUPPORTED_CONFIGURATION)error stop 'macro admitted'
  call bind_b2_darcian_surface_capacity_provider(provider,g,hp,.false.,.false.,ok)
  state%ponding_depth=.01d0;call provider%evaluate(state,result)
  if(result%status/=SURFACE_EVAP_CAPACITY_UNSUPPORTED_CONFIGURATION)error stop 'ponding admitted'
 enddo
end program
