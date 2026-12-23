program canopy_capacity_driver
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_surface_phase_pool
 use mod_b2_canopy_capacity_release
 use mod_phase_energy13
 implicit none
 type(b2_phase_pool_parameters_t)::p,badp
 type(b2_phase_pool_state_t)::base,before,ground
 type(b2_canopy_capacity_release_t)::release,again,refused
 type(b2_phase_pool_forcing_t)::forcing
 type(b2_phase_pool_result_t)::receive
 real(real64)::tiny_mass,capacity,expected,max_energy=0,max_mass=0
 real(real128)::hl,hi,exterior,ground_exterior,error
 integer::i,status
 p%phase%available=.true.;p%phase%owner='CAPACITY-FOCUSED-NATIVE-PW31'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.2d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 do i=1,11
  base=b2_phase_pool_state_t()
  select case(i)
  case(1) ! Observed Helsinki stock magnitude; controlled warm donor T.
   base%water%liquid=.45043435249771158d0;base%water%temperature=8.25d0;capacity=.44d0
  case(2)
   base%water%ice=.6d0;base%snow_ice=.4d0;base%water%temperature=-12;capacity=.2d0
  case(3)
   base%water%liquid=.2d0;base%water%ice=.4d0;base%snow_ice=.3d0;capacity=.21d0
  case(4)
   base%water%liquid=.2d0;base%water%ice=.4d0;base%snow_ice=.4d0;capacity=0
  case(5)
   base%water%liquid=.1d0;base%water%temperature=4;capacity=.2d0
  case(6)
   base%water%temperature=-20;capacity=0
  case(7)
   tiny_mass=nearest(0d0,1d0);base%water%liquid=tiny_mass;base%water%temperature=5;capacity=0
  case(8)
   tiny_mass=nearest(0d0,1d0);base%water%ice=tiny_mass;base%snow_ice=tiny_mass
   base%water%temperature=-5;capacity=0
  case(9)
   tiny_mass=nearest(0d0,1d0);base%water%ice=tiny_mass;base%snow_ice=tiny_mass
   base%water%temperature=-5;capacity=tiny_mass
  case(10)
   tiny_mass=nearest(0d0,1d0);base%water%liquid=tiny_mass;base%water%ice=.21d0
   base%snow_ice=.21d0;capacity=nearest(.21d0,-1d0)
  case(11)
   tiny_mass=nearest(0d0,1d0);base%water%ice=tiny_mass;base%water%liquid=.21d0
   base%snow_ice=tiny_mass;capacity=nearest(.21d0,-1d0)
  end select
  before=base
  call trial_b2_canopy_capacity_release(p,base,capacity,release)
  if(.not.release%produced)then
   write(*,*)'RELEASE_FAILURE',i,release%status,release%native_status;error stop 'native release'
  endif
  if(base%water%liquid/=before%water%liquid.or.base%water%ice/=before%water%ice.or. &
   base%water%temperature/=before%water%temperature.or.base%snow_ice/=before%snow_ice)error stop 'trial mutated base'
  if(release%temperature_c/=base%water%temperature.or.release%candidate%water%temperature/=base%water%temperature) &
   error stop 'changed initial donor temperature'
  if(release%candidate%water%liquid+release%candidate%water%ice>capacity)error stop 'capacity violated'
  if(release%candidate%snow_ice>release%candidate%water%ice.or.release%snow_ice_mm>release%ice_mm)error stop 'tracer violated'
  call observe_specific_enthalpy_phase_energy13(release%caloric,1,base%water%temperature,.true.,hl,status)
  if(status/=PE_OK)error stop 'native h liquid'
  call observe_specific_enthalpy_phase_energy13(release%caloric,3,base%water%temperature,.true.,hi,status)
  if(status/=PE_OK)error stop 'native h ice'
  expected=real(real(release%liquid_mm,real128)*hl+real(release%ice_mm,real128)*hi,real64)
  if(release%enthalpy_out_j_m2/=expected)error stop 'wrong signed donor enthalpy'
  if(i==2.and.release%enthalpy_out_j_m2>=0)error stop 'cold ice sign'
  if(i==5.or.i==6.or.i==9)then
   if(release%released.or.release%liquid_mm/=0.or.release%ice_mm/=0.or.release%snow_ice_mm/=0)error stop 'spurious release'
   if(release%candidate%water%liquid/=base%water%liquid.or.release%candidate%water%ice/=base%water%ice) &
    error stop 'no-release words changed'
  endif
  if(i==7.and.release%liquid_mm/=tiny_mass)error stop 'lost subnormal liquid'
  if(i==8.and.(release%ice_mm/=tiny_mass.or.release%snow_ice_mm/=tiny_mass))error stop 'lost subnormal snow ice'
  if(i==10.and.release%candidate%water%liquid/=tiny_mass)error stop 'lost minor subnormal liquid'
  if(i==11.and.release%candidate%water%ice/=tiny_mass)error stop 'lost minor subnormal ice'
  ! Existing PW31 ground owner receives both true snow and non-snow ice at
  ! the actual INITIAL donor T. Its runoff (if any) remains an exterior term.
  ground=b2_phase_pool_state_t();ground%water%liquid=2;ground%water%temperature=3
  forcing=b2_phase_pool_forcing_t()
  forcing%material_liquid_in=release%liquid_mm;forcing%material_liquid_c=release%temperature_c
  forcing%snow=release%snow_ice_mm;forcing%snow_c=release%temperature_c
  forcing%material_ice_in=release%ice_mm-release%snow_ice_mm;forcing%material_ice_c=release%temperature_c
  call trial_b2_surface_phase_pool(p,ground,forcing,receive)
  if(.not.receive%produced)error stop 'native ground receive'
  call observe_exterior_phase_energy13(release%caloric,exterior,status)
  if(status/=PE_OK)error stop 'release exterior'
  call observe_exterior_phase_energy13(receive%caloric,ground_exterior,status)
  if(status/=PE_OK)error stop 'receive exterior'
  error=exterior+ground_exterior+real(receive%runoff,real128)*real(receive%liquid_specific_j_kg,real128)
  max_energy=max(max_energy,real(abs(error),real64))
  if(abs(error)>1d-7)error stop 'joint material enthalpy cancellation'
  max_mass=max(max_mass,abs(release%candidate%water%liquid+release%candidate%water%ice+ &
   receive%candidate%water%liquid+receive%candidate%water%ice+receive%runoff- &
   (base%water%liquid+base%water%ice+ground%water%liquid+ground%water%ice)))
  ! Same base/retry gives the same result, rejected calls publish nothing.
  call trial_b2_canopy_capacity_release(p,base,capacity,again)
  if(.not.again%produced.or.again%enthalpy_out_j_m2/=release%enthalpy_out_j_m2.or. &
   again%liquid_mm/=release%liquid_mm.or.again%ice_mm/=release%ice_mm)error stop 'retry differs'
  call trial_b2_canopy_capacity_release(p,base,-1d0,refused)
  if(refused%produced.or.refused%liquid_mm/=0.or.refused%ice_mm/=0)error stop 'failed trial published'
 enddo
 ! Capacity equal to the exact native represented phase sum never releases.
 do i=1,100
  base=b2_phase_pool_state_t();base%water%liquid=real(i,real64)/333;base%water%ice=.7d0-base%water%liquid
  call trial_b2_canopy_capacity_release(p,base,base%water%liquid+base%water%ice,release)
  if(.not.release%produced.or.release%released)error stop 'equal-capacity release'
 enddo
 base=b2_phase_pool_state_t();base%water%liquid=1;base%water%temperature=-1
 call trial_b2_canopy_capacity_release(p,base,.5d0,refused)
 if(refused%produced.or.refused%liquid_mm/=0)error stop 'non-equilibrium prior accepted'
 base%water%temperature=0;base%snow_ice=1
 call trial_b2_canopy_capacity_release(p,base,.5d0,refused)
 if(refused%produced)error stop 'invalid snow tracer accepted'
 badp=p;badp%phase%available=.false.;base=b2_phase_pool_state_t()
 call trial_b2_canopy_capacity_release(badp,base,0d0,refused)
 if(refused%produced)error stop 'unknown calorics accepted'
 call trial_b2_canopy_capacity_release(p,base,ieee_value(0d0,ieee_quiet_nan),refused)
 if(refused%produced)error stop 'nonfinite capacity accepted'
 write(*,*)'MAX_JOINT_ENERGY_J_M2',max_energy,'MAX_JOINT_MASS_MM',max_mass
 write(*,'(a)')'CANOPY_CAPACITY_RELEASE=PASS'
end program
