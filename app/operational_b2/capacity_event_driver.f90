program capacity_event_driver
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_surface_phase_pool
 use mod_operational_b2_capacity_event
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::cw,g,c0,g0,bad
 type(operational_capacity_event_t)::r,again
 real(real64)::capacity
 integer::i
 p%phase%available=.true.;p%phase%owner='CONTROLLED-NATIVE-CAPACITY-EVENT'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.2d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 do i=1,5
  cw=b2_phase_pool_state_t();g=b2_phase_pool_state_t();capacity=.2d0
  select case(i)
  case(1)
   cw%water%liquid=.6d0;cw%water%temperature=8
  case(2)
   cw%water%ice=.6d0;cw%snow_ice=.4d0;cw%water%temperature=-12
  case(3)
   cw%water%liquid=.2d0;cw%water%ice=.4d0;cw%snow_ice=.3d0;capacity=.21d0
   g%water%liquid=.1d0;g%water%ice=.3d0;g%snow_ice=.2d0
  case(4)
   cw%water%liquid=.1d0;cw%water%temperature=4
   g%water%liquid=.1d0;g%water%ice=.2d0;g%snow_ice=.1d0
  case(5)
   cw%water%liquid=.6d0;cw%water%temperature=20;capacity=0
   g%water%ice=1;g%snow_ice=1;g%water%temperature=-10
  end select
  c0=cw;g0=g
  call trial_operational_capacity_event(p,cw,g,capacity,r)
  if(.not.r%produced)then
   print *,'CAPACITY_EVENT_REFUSED',i,r%status
   stop 1
  endif
  if(.not.same(cw,c0).or..not.same(g,g0))stop 2
  if(i==4)then
   if(r%changed.or.r%ground%produced.or..not.same(r%ground%candidate,g))stop 3
   if(.not.same(r%release%candidate,cw).or.r%Pond_add_mm/=0)stop 4
  else
   if(.not.r%changed.or..not.r%release%ledger%admissible.or..not.r%ground%ledger%admissible)stop 5
   if(r%ground_forcing%material_liquid_c/=cw%water%temperature.or. &
      r%ground_forcing%material_ice_c/=cw%water%temperature.or. &
      r%ground_forcing%snow_c/=cw%water%temperature)stop 6
   if(r%ground%candidate%snow_ice>r%ground%candidate%water%ice)stop 7
   if(r%ground_forcing%snow/=r%release%snow_ice_mm)stop 8
  endif
  call trial_operational_capacity_event(p,cw,g,capacity,again)
  if(.not.again%produced.or.again%Pond_add_mm/=r%Pond_add_mm.or. &
     .not.same(again%ground%candidate,r%ground%candidate))stop 9
  print '(i0,8(1x,es25.17e3))',i,r%Pond_add_mm,r%mass_defect_mm,r%energy_defect_j_m2, &
    r%release%liquid_mm,r%release%ice_mm,r%ground%candidate%water%liquid, &
    r%ground%candidate%water%ice,r%ground%candidate%snow_ice
 enddo
 call trial_operational_capacity_event(p,cw,g,-1d0,r)
 if(r%produced.or.r%changed.or.r%Pond_add_mm/=0)stop 10
 bad=g;bad%snow_ice=bad%water%ice+1
 call trial_operational_capacity_event(p,cw,bad,capacity,r)
 if(r%produced)stop 11
 call trial_operational_capacity_event(p,cw,g,ieee_value(0d0,ieee_quiet_nan),r)
 if(r%produced)stop 12
 print '(a)','PASS native capacity+PW31 Q0; whole CW+ground+internal pond mass/energy; no-op; refusals'
 contains
 logical function same(a,b)
  type(b2_phase_pool_state_t),intent(in)::a,b
  same=a%water%liquid==b%water%liquid.and.a%water%ice==b%water%ice.and. &
       a%water%temperature==b%water%temperature.and.a%snow_ice==b%snow_ice
 end function
end program
