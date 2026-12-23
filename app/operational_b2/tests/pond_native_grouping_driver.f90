program captured_wet_fd
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic
 use mod_b2_surface_phase_pool
 use mod_operational_b2_wet_callback
 use mod_operational_b2_ground_callback
 use mod_restricted_surface_evaporation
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
 type(boesten_evaporation_parameters_t)::bp
 type(boesten_evaporation_state_t)::bs
 type(ground_pond_native_ports_t)::ports
 type(ground_pond_trial_t)::trial
 type(b2_phase_pool_forcing_t)::raw,f
 type(b2_phase_pool_parameters_t)::effective
 type(b2_phase_pool_result_t)::direct
 real(real64),parameter::tf(1)=[.0029758875133738538d0]
 real(real64),parameter::pot(1)=[-.0016370939365350145d0]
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
 incoming%infiltration=0
 bp%cofred=.54d0
 call prepare_operational_ground_context(p,g,incoming,.53555537869537662d0,575.99999886006117d0, &
  39872.887900477515d0,4.8931764188776459d0,bp,bs,ground,status, &
  pond_cm=0d0,combined_pond=.true.,origin=snapshot,actual_water_ports=.false.)
 if(status/=0)error stop 'native captured actual ground context'
 call select_operational_ground_mode(ground,1)
 do i=1,1
  ! Recover only missing wet-demand scalar from the captured native overflow.
  ! Bounded neighboring words; no model parameter fitting or fake produced flag.
  baseew=caught%rain-tf(i);found=.false.
  do j=-8,8
   guess=baseew
   do k=1,abs(j)
    guess=nearest(guess,real(sign(1,j),real64))
   enddo
   call trial_operational_wet_callback(wet,6.2796707026012593d0,guess,0d0,0d0,0d0, &
    6.5039947370405988d0,6.5007552050521680d0,wr)
   if(.not.wr%available)cycle
   if(wr%canopy%liquid_throughfall==tf(i))then
    found=.true.;exit
   endif
  enddo
  if(.not.found)error stop 'captured native TF word not recovered'
  call trial_operational_ground_callback(ground,5.2064539803428733d0,wr%canopy,pot(i),6.5007552050521680d0,gr)
  print *, 'CAPTURED_WET05_FD',i,wr%canopy%liquid_throughfall,gr%available,gr%phase%status, &
   gr%observed_vapor_mismatch,gr%requested_soil_vapor_mm,gr%requested_surface_liquid_vapor_mm
  if(.not.gr%available.or..not.gr%phase%produced.or..not.gr%phase%ledger%admissible)error stop 'native NEXT must produce'
  print *, 'NEXT_PROVIDER Q vapor inf runoff Pond M1',gr%heat_j_m2,gr%vapor_mm,gr%phase%infiltration,gr%phase%runoff, &
   gr%phase%pond_liquid,gr%phase%caloric%m1
  raw=gr%forcing;raw%infiltration=0;raw%exfiltration=0;raw%vapor_export=0
  ports=ground_pond_native_ports_t();ports%observed=.true.;ports%seconds=575.99999886006117d0
  ports%qtop_mm=gr%forcing%exfiltration-gr%forcing%infiltration
  ports%pond_begin_cm=0;ports%pond_end_cm=gr%phase%pond_liquid/10
  ports%soil_donor_c=4.8931764188776459d0
  ports%native_liquid_input_mm=raw%rain+raw%material_liquid_in
  ports%reva_mm=gr%soil_vapor_mm;ports%epd_mm=gr%surface_liquid_vapor_mm;ports%pack_vapor_mm=gr%pool_vapor_mm
  call trial_ground_pond(snapshot,p,raw,ports,trial,status)
  print *, 'CANONICAL_NEXT_STATUS',status,ports%qtop_mm,ports%reva_mm,ports%epd_mm
  if(status/=0)error stop 'canonical NEXT must pass'
  f=raw;f%exfiltration=max(0d0,ports%qtop_mm);f%infiltration=max(0d0,-ports%qtop_mm)+ports%runoff_mm
  f%soil_donor_c=ports%soil_donor_c;f%vapor_export=ports%reva_mm+ports%epd_mm+ports%pack_vapor_mm
  call bound_ground_pond_phase_parameters(p,g,f,effective,status)
  if(status/=0)error stop 'native bound'
  call trial_b2_surface_phase_pool(effective,g,f,direct)
  print *, 'DIRECT_NATIVE_SUBCONDITIONS produced status native E13 runoff inf requested',direct%produced,direct%status, &
   direct%native_status,direct%ledger%admissible,direct%runoff,direct%infiltration,f%infiltration
  if(.not.direct%produced.or..not.direct%ledger%admissible.or.direct%runoff/=0.or.direct%infiltration/=0)error stop 'exact native proof'
  print *, 'DIRECT_Q M1 SOURCEIN SOURCEOUT',direct%caloric%heat,direct%caloric%m1,direct%caloric%source_in,direct%caloric%source_out
  print *, 'FORCING_NATIVE_WORDS',raw%rain,raw%material_liquid_in,raw%heat_j_m2,f%vapor_export,f%vapor_donor_c,effective%pond_capacity
 enddo
call controls()
contains
 subroutine controls()
 type(b2_phase_pool_parameters_t)::e,op
 type(b2_phase_pool_state_t)::z
 type(b2_phase_pool_forcing_t)::v
 type(b2_phase_pool_result_t)::a,b
 real(real128)::bd
 real(real64)::u
 integer::st,n
 do n=1,4
 z=b2_phase_pool_state_t();z%water%temperature=5
 v=b2_phase_pool_forcing_t();v%rain_c=5;v%material_liquid_c=5;v%vapor_donor_c=5;v%soil_donor_c=5
 select case(n)
 case(1);v%rain=.125d0
 case(2);z%water%liquid=.25d0;v%rain=.125d0;v%exfiltration=.0625d0
 case(3);v%material_liquid_in=1d-310
 case(4);z%water%temperature=0;v%snow=.125d0;v%snow_c=0
 end select
 call bound_ground_pond_phase_parameters(p,z,v,e,st)
 if(st/=0)error stop 'normal bound'
 bd=real(z%water%liquid,real128)+z%water%ice+real(v%rain,real128)+v%snow+v%material_liquid_in+v%material_ice_in+v%exfiltration+max(0d0,-v%vapor_export)
 u=real(bd,real64);if(real(u,real128)<bd)u=nearest(u,1d0)
 if(transfer(e%pond_capacity,0_int64)/=transfer(u,0_int64))error stop 'ordinary bound words'
 op=p;op%pond_capacity=u
 call trial_b2_surface_phase_pool(op,z,v,a)
 call trial_b2_surface_phase_pool(e,z,v,b)
 if(.not.a%produced.or..not.b%produced.or..not.b%ledger%admissible)error stop 'normal native'
 if(any(transfer(a%caloric%m1,[0_int64],size(a%caloric%m1))/=transfer(b%caloric%m1,[0_int64],size(b%caloric%m1))))error stop 'normal M1 words'
 if(any(transfer(a%caloric%source_in,[0_int64],size(a%caloric%source_in))/=transfer(b%caloric%source_in,[0_int64],size(b%caloric%source_in))))error stop 'normal sources words'
 if(any(transfer(a%caloric%source_out,[0_int64],size(a%caloric%source_out))/=transfer(b%caloric%source_out,[0_int64],size(b%caloric%source_out))))error stop 'normal out words'
 if(any(transfer(a%caloric%transfer,[0_int64],size(a%caloric%transfer))/=transfer(b%caloric%transfer,[0_int64],size(b%caloric%transfer))))error stop 'normal transfer words'
 if(any(transfer(a%ledger%u1,[0_int64],size(a%ledger%u1))/=transfer(b%ledger%u1,[0_int64],size(b%ledger%u1))))error stop 'normal E13 words'
 if(n==3.and.(b%caloric%source_in(1,1)/=1d-310.or.b%candidate%water%liquid/=1d-310))error stop 'subnormal preserve'
 print *, 'NORMAL_WORDS',n,e%pond_capacity,b%caloric%m1,b%caloric%source_in,b%caloric%source_out,b%caloric%heat,b%runoff,b%infiltration
 enddo
 v=b2_phase_pool_forcing_t();v%rain=-1
 call bound_ground_pond_phase_parameters(p,z,v,e,st);if(st==0)error stop 'negative accepted'
 v%rain=ieee_value(0d0,ieee_quiet_nan)
 call bound_ground_pond_phase_parameters(p,z,v,e,st);if(st==0)error stop 'NaN accepted'
 v=b2_phase_pool_forcing_t();v%rain=huge(0d0);v%exfiltration=huge(0d0)
 call bound_ground_pond_phase_parameters(p,z,v,e,st);if(st==0)error stop 'overflow accepted'
 print *, 'INVALID_NEGATIVE_NAN_OVERFLOW_PASS'
 end subroutine
end program
