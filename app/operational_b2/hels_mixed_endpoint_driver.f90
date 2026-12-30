program captured_hels_ground_chart
 use iso_fortran_env,only:real64,real128,int64
 use mod_b2_surface_phase_pool
 use mod_b2_phase_coordinate
 use mod_b2_air_condensate_export
 use mod_operational_b2_ground_pond,only:bound_ground_pond_phase_parameters
 implicit none
 type(b2_phase_pool_parameters_t)::p,effective
 type(b2_phase_pool_state_t)::base
 type(b2_phase_pool_forcing_t)::forcing,trial_forcing
 type(b2_phase_coordinate_t)::c
 type(b2_phase_pool_result_t)::result
 real(real64),parameter::seconds=144.00000013411045d0
 real(real64),parameter::eta=-39.901913875598083d0
 real(real64),parameter::captured_q=-2.4240145241980035d-8
 real(real64),parameter::captured_r=1131.4125381524336d0
 real(real64)::heat(5),fraction(5),t,h,lo,hi,q,point(5)
 real(real128)::common,residual(5)
 integer::i,status
 logical::available
 p%phase%available=.true.;p%phase%owner='OPERATIONAL_B2_DECLARED_PW31'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 base%water%temperature=12.375251080575028d0
 forcing%rain_c=18.450614325139838d0
 forcing%soil_donor_c=12.625382300747248d0
 forcing%vapor_export=-9.0080151404544644d-15
 forcing%vapor_donor_c=12.733912151930012d0
 call bound_ground_pond_phase_parameters(p,base,forcing,effective,status)
 if(status/=0)error stop 'captured native bound'
 point=[eta,eta+1d-4,eta-1d-4,0d0,0d0]
 common=real(captured_r,real128)+real(captured_q,real128)/real(seconds,real128)
 open(91,file='physical.dat',access='stream',form='unformatted',status='replace')
 do i=1,5
  c=b2_phase_coordinate_t();c%temperature_mode=.false.;c%temperature=0
  if(i<=3)then
   call decode_b2_condensate_coordinate(p,point(i),t,fraction(i),h,status)
   if(status/=0.or.t/=0)error stop 'captured native mixed decode'
  else
   fraction(i)=real(i-4,real64)
  endif
  c%ice_fraction=fraction(i)
  call materialize_b2_phase_coordinate(effective,base,forcing,c,q,available)
  if(.not.available)error stop 'native phase materialization'
  trial_forcing=forcing;trial_forcing%heat_j_m2=q
  call trial_b2_surface_phase_pool(effective,base,trial_forcing,result)
  if(.not.result%produced.or..not.result%ledger%admissible)error stop 'FULL native PW31 E13'
  if(result%infiltration/=0.or.result%runoff/=0)error stop 'unexpected gross outflow'
  if(result%caloric%source_in(2,1)/=-forcing%vapor_export)error stop 'deposition source lost'
  if(sum(result%caloric%m1)<=0)error stop 'positive actual inventory lost'
  heat(i)=q;residual(i)=common-real(q,real128)/real(seconds,real128)
  print *, 'NATIVE_ENDPOINT',i,fraction(i),q,result%candidate%water%liquid, &
   result%candidate%water%ice,result%candidate%water%temperature,result%produced,result%ledger%admissible
  print *, 'NATIVE_GROSS',result%caloric%source_in,result%caloric%source_out,result%infiltration,result%runoff
  print *, 'FIXED_CURRENT_GROUND_ROW',i,real(residual(i),real64)
  write(91)fraction(i),q,result%candidate%water%liquid,result%candidate%water%ice, &
   result%candidate%water%temperature,result%caloric%m1,result%caloric%source_in,result%caloric%source_out
 enddo
 close(91)
 if(transfer(heat(1),0_int64)/=transfer(captured_q,0_int64))error stop 'captured half-ice heat word differs'
 if(.not.all(residual>0))error stop 'unexpected mixed-chart root bracket'
 if(heat(4)<=heat(5))error stop 'native latent endpoint ordering'
 if(real(residual(2),real64)/=real(residual(3),real64))error stop 'expected represented FD cancellation absent'
 print *, 'MIXED_CHART_HEAT_SPAN_J',heat(4)-heat(5)
 print *, 'MIXED_CHART_ROW_SPAN_W',real(abs(residual(4)-residual(5)),real64)
 print *, 'CENTRAL_FD_STORED_ROW_DERIVATIVE', &
  (real(residual(2),real64)-real(residual(3),real64))/2d-4
 print *, 'PASS FULL positive deposition retained; only this fixed mixed chart has no ground-energy root'
end program
