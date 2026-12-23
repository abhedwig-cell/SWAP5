program captured_wet_fd
 use iso_fortran_env,only:real64
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_operational_b2_wet_callback
 use mod_operational_b2_ground_callback
 use mod_operational_b2_ground_pond
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::cw,g
 type(b2_phase_pool_forcing_t)::caught,incoming
 type(operational_wet_context_t)::wet
 type(operational_ground_context_t)::ground
 type(operational_wet_receipt_t)::wr
 type(operational_ground_receipt_t)::gr
 type(ground_pond_owner_t)::owner
 type(ground_pond_snapshot_t)::snapshot
 type(ground_pond_projection_t)::projection
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::v(3),bad
 type(operational_surface_probe_t)::ghost
 real(real64),parameter::tf(3)=[.0029798883617573324d0,.0029844698072540865d0,.0029753069162606893d0]
 real(real64),parameter::pot(3)=[-.0016378032283093486d0,-.0016383361768650734d0,-.0016372702797536282d0]
 real(real64)::ew,guess,baseew,col(5)
 integer::i,j,k,status
 logical::found
 p%phase%available=.true.;p%phase%owner='CAPTURED_WET05_FD_PORT_COMPONENT_NOT_FULL_REQUEST'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 cw%water%liquid=.85212550000022058d0;cw%water%temperature=6.1484173169992991d0
 caught%rain=.0085688860421676821d0;caught%rain_c=6.9887472112451974d0
 call prepare_operational_wet_context(p,cw,cw%water%liquid,caught,wet,status)
 if(status/=0)error stop 'native captured wet origin'
 call select_operational_wet_mode(wet,1)
 call initialize_empty_ground_pond(owner,p,repeat('f',64),1,0d0,0d0,0d0,status,empty_temperature_c=5.0438755273148237d0)
 call observe_ground_pond(owner,0d0,0d0,0d0,snapshot,projection,status)
 call ground_pond_snapshot_state(snapshot,g,projection,status)
 if(status/=0)error stop 'native captured ground origin'
 incoming%rain=.015999999968335031d0;incoming%rain_c=6.9887472112451974d0
 incoming%infiltration=.012044365435281788d0
 r%boesten_parameters%cofred=.54d0
 call prepare_operational_ground_context(p,g,incoming,.53555537869537662d0,575.99999886006117d0, &
  39872.887900477515d0,4.8931764188776459d0,r%boesten_parameters,r%boesten_state,ground,status, &
  pond_cm=0d0,combined_pond=.true.,origin=snapshot,actual_water_ports=.true., &
  observed_vapor_mm=[0d0,-.0016373277060393384d0])
 if(status/=0)error stop 'native captured actual ground context'
 call select_operational_ground_mode(ground,1)
 r%storage_mm=cw%water%liquid;r%canopy_capacity_mm=cw%water%liquid
 r%cover=.53555537869537662d0;r%lai=1.7042510000004412d0;r%seconds=575.99999886006117d0
 r%operational_wet_context=wet;r%operational_ground_context=ground
 do i=1,3
  ! Recover only missing wet-demand scalar from the captured native overflow.
  ! Bounded neighboring words; no model parameter fitting or fake produced flag.
  baseew=caught%rain-tf(i);found=.false.
  do j=-8,8
   guess=baseew
   do k=1,abs(j)
    guess=nearest(guess,real(sign(1,j),real64))
   enddo
   call trial_operational_wet_callback(wet,6.2796156954064912d0,guess,0d0,0d0,0d0, &
    6.5037603331325435d0,6.5004520604877971d0,wr)
   if(.not.wr%available)cycle
   if(wr%canopy%liquid_throughfall==tf(i))then
    found=.true.;exit
   endif
  enddo
  if(.not.found)error stop 'captured native TF word not recovered'
  call trial_operational_ground_callback(ground,5.2062460283312406d0,wr%canopy,pot(i),6.5004520604877971d0,gr)
  print *, 'CAPTURED_WET05_FD',i,wr%canopy%liquid_throughfall,gr%available,gr%phase%status, &
   gr%observed_vapor_mismatch,gr%requested_soil_vapor_mm,gr%requested_surface_liquid_vapor_mm
  v(i)%operational_wet=wr;v(i)%operational_ground=gr
  v(i)%mean_wet_fraction=wr%canopy%allocation%mean_wet_fraction
  v(i)%dew_mm=max(0d0,-gr%vapor_mm)
  v(i)%status=B2_ENERGY_DOMAIN
  if(gr%available)v(i)%status=B2_ENERGY_OK
 enddo
 if(.not.v(1)%operational_ground%available.or..not.v(2)%operational_ground%available)error stop 'valid captured side lost'
 if(v(3)%operational_ground%available.or.v(3)%operational_ground%phase%status/=3)error stop 'native SUPPLY must refuse'
 if(v(3)%operational_ground%observed_vapor_mismatch)error stop 'wrong PE mismatch diagnosis'
 if(operational_full_fd_same_graph(r,v(1),ghost,v(2),ghost))error stop 'default false changed'
 r%operational_one_sided_fd=.true.
 if(.not.operational_full_fd_same_graph(r,v(1),ghost,v(2),ghost))error stop 'same FULL plus side rejected'
 if(operational_full_fd_same_graph(r,v(1),ghost,v(3),ghost))error stop 'SUPPLY side accepted'
 ghost%numerical_available=.true.
 if(operational_full_fd_same_graph(r,v(1),ghost,v(2),ghost))error stop 'numerical-only packet accepted'
 ghost=operational_surface_probe_t();bad=v(2);bad%operational_ground%coordinate_mode=2
 if(operational_full_fd_same_graph(r,v(1),ghost,bad,ghost))error stop 'changed chart accepted'
 bad=v(2);bad%air_phase_class=1
 if(operational_full_fd_same_graph(r,v(1),ghost,bad,ghost))error stop 'changed air phase accepted'
 bad=v(2);bad%operational_ground%phase%ledger%admissible=.false.
 if(operational_full_fd_same_graph(r,v(1),ghost,bad,ghost))error stop 'failed FULL E13 accepted'
 ! Captured true physical residuals. Use the existing literal forward formula.
 v(1)%residual=[-.002748786204126219d0,.0000047009349142257406d0,.017508794381080328d0, &
  .0089033028580409734d0,-.028202893250255049d0]
 v(2)%residual=[.017025987941433840d0,-.000022801950041007046d0,.019849356039986610d0, &
  -.028628179944995225d0,-.064799148717121433d0]
 col=(v(2)%residual-v(1)%residual)/1d-4
 print *, 'CAPTURED_FULL_ONE_SIDED_Q_COLUMN',col
 if(any(col/=col))error stop 'nonfinite derivative'
 print *, 'PASS captured native SUPPLY refusal, FULL same-chart one-sided eligibility, default and negatives'
end program
