program absent_canopy_jacobian_contract
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_operational_b2_ground_closure
 implicit none
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::y,previous,origin
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::g,c
 type(b2_phase_pool_forcing_t)::incoming
 type(b2_phase_pool_result_t)::ground
 type(b2_phase_canopy_result_t)::canopy
 type(operational_ground_closure_info_t)::info
 real(real64)::drain
 logical::ok,enabled
 integer::i,j
 character(32)::mode
 call get_command_argument(1,mode);enabled=trim(mode)/='off'
 open(91,file='physical.dat',access='stream',form='unformatted',status='replace')
 open(92,file='numeric.txt',status='replace')
 p%phase%available=.true.;p%phase%owner='absent-canopy-native-component'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.07d0;p%pond_capacity=0;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.3d0;p%ice_k=2.2d0;p%water_k=.6d0
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%operational_constitutive_probes=.true.
 r%operational_chord_newton=.true.;r%operational_previous_jacobian=.true.
 r%operational_absent_canopy_jacobian=.true.
 if(.not.operational_chord_canopy_absent(r))error stop 'exact absent origin not eligible'
 r%lai=nearest(0d0,1d0)
 if(operational_chord_canopy_absent(r))error stop 'positive tiny LAI eligible'
 r%lai=0;r%cover=nearest(0d0,1d0)
 if(operational_chord_canopy_absent(r))error stop 'positive tiny cover eligible'
 r%cover=0;r%canopy_capacity_mm=nearest(0d0,1d0)
 if(operational_chord_canopy_absent(r))error stop 'positive tiny capacity eligible'
 r%canopy_capacity_mm=0;r%storage_mm=nearest(0d0,1d0)
 if(operational_chord_canopy_absent(r))error stop 'positive tiny storage eligible'
 r%storage_mm=0;r%canopy_phase_precip_mm=nearest(0d0,1d0)
 if(operational_chord_canopy_absent(r))error stop 'positive tiny precipitation eligible'
 r%canopy_phase_precip_mm=0
 allocate(r%operational_wet_context)
 if(operational_chord_canopy_absent(r))error stop 'allocated wet context eligible'
 deallocate(r%operational_wet_context)
 r%operational_absent_canopy_jacobian=.false.
 if(operational_chord_canopy_absent(r))error stop 'disabled route eligible'
 r%operational_absent_canopy_jacobian=enabled
 r%seconds=900;r%air_c=15;r%air_q=.005d0;r%sw_down=300;r%lw_down=340
 r%dynamic_transfer=.true.;r%transfer_parameters%canopy_active=.false.
 r%transfer_parameters%reference_height_m=31;r%transfer_parameters%wind_m_s=2
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-500d0];r%hydraulic%water_content=[.3d0]
 r%root_donor_c=[10d0];r%heat_conductance=12;r%heat_intercept_c=8;r%hydraulic_capacity_mm=.5d0
 r%boesten_parameters%cofred=.54d0
 do i=1,3
  if(i==2)then
   incoming%rain=.2d0;incoming%rain_c=15;incoming%soil_donor_c=10
   r%rain_mm=.2d0;r%rain_temperature_c=15
  elseif(i==3)then
   r%rain_mm=0;r%rain_temperature_c=0;incoming=b2_phase_pool_forcing_t()
   r%air_c=-3;r%air_q=.0015d0;r%sw_down=0;r%lw_down=250
   r%heat_conductance=6;r%heat_intercept_c=-1;r%root_donor_c=-2
   g%water%ice=10;g%water%temperature=-5;g%snow_ice=10
  endif
  call trial_operational_ground_one_newton(p,g,c,r,y,ground,canopy,drain,ok,incoming,info)
  call capture()
  previous=y;origin=y
  if(enabled.and..not.previous%operational_jacobian_available)error stop 'bare J not published'
  r%seconds=450
  if(i<3)r%sw_down=r%sw_down+1
  do j=1,4
   y=origin
   if(j==2)y%operational_jacobian_key(10)=999
   if(j==3)y%operational_jacobian=0
   if(j==4)y%operational_jacobian=-y%operational_jacobian
   call trial_operational_ground_one_newton(p,g,c,r,previous,ground,canopy,drain,ok,incoming,info,previous_surface=y)
   y=previous
   call capture()
  enddo
  r%seconds=900
 enddo
 if(enabled.and.test_absent_work(2)==0)error stop 'J reuse not exercised'
 if(enabled.and.test_absent_work(4)==0)error stop 'FD fallback not exercised'
 print *, 'ABSENT_WORK',test_absent_work
 close(91);close(92)
contains
 subroutine capture()
  if(.not.ok.or..not.y%produced)error stop 'bare local solve refused'
  if(.not.ground%ledger%admissible.or..not.canopy%phase%ledger%admissible)error stop 'FULL E13 absent'
  if(r%lai/=0.or.r%cover/=0.or.r%storage_mm/=0.or.c%water%liquid/=0)error stop 'mutated absent origin'
  if(enabled.and.y%operational_jacobian_available)then
   if(y%operational_jacobian_key(9)/=-1.or.y%operational_jacobian_key(13)/=2)error stop 'absence key missing'
  endif
  write(91)y%temperature,y%node_q,y%residual,y%soil_mm,y%interception_mm,y%dew_mm, &
   y%g,y%rn,y%h,y%le,y%boesten_candidate%spev,y%boesten_candidate%saev
  write(91)ground%candidate%water%liquid,ground%candidate%water%ice,ground%candidate%water%temperature, &
   ground%runoff,ground%infiltration,ground%caloric%m0,ground%caloric%m1, &
   ground%caloric%source_in,ground%caloric%source_out,ground%caloric%source_t,ground%caloric%heat
  write(92,*)y%temperature,y%node_q,y%residual,y%soil_mm,y%g,y%rn,y%h,y%le
  write(92,*)ground%candidate%water%liquid,ground%candidate%water%ice,ground%candidate%water%temperature, &
   ground%runoff,ground%infiltration,ground%caloric%m0,ground%caloric%m1, &
   ground%caloric%source_in,ground%caloric%source_out,ground%caloric%source_t,ground%caloric%heat
 end subroutine
end program
