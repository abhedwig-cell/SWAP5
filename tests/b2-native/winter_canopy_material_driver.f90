program winter_canopy_material_driver
 use iso_fortran_env,only:real64
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_b2_phase_trial_bounds
 use mod_b2_canopy_interval
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::s
 type(b2_phase_pool_forcing_t)::f
 type(b2_phase_canopy_result_t)::a,b,bad
 type(b2_canopy_interval_result_t)::alloc
 real(real64)::dry_t,chi,q,lo,hi,d,l,i
 integer::j
 logical::ok
 p%phase%available=.true.;p%phase%owner='native-material-dew-proof'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=2
 p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 do j=1,3
  dry_t=5;chi=0
  if(j==2)then
   dry_t=-10;chi=1
  endif
  if(j==3)then
   dry_t=0;chi=.35d0
  endif
  s=b2_phase_pool_state_t();s%water%liquid=.2d0
  call trial_b2_canopy_signed_interval(.2d0,0d0,.02d0,-.1d0,.5d0,alloc)
  d=alloc%dry_condensation_mm;l=(1-chi)*d;i=chi*d
  f=b2_phase_pool_forcing_t();f%vapor_export=alloc%wet_vapor_mm;f%vapor_donor_c=2
  f%material_liquid_in=l;f%material_ice_in=i;f%material_liquid_c=dry_t;f%material_ice_c=dry_t
  call bound_b2_phase_trial_heat(p,s,f,lo,hi,ok,0d0,q,.4d0)
  call check(ok,'native material enthalpy bound')
  call trial_b2_phase_canopy(p,s,.5d0,0d0,0d0,0d0,0d0,2d0,.02d0,q,a,-.1d0,l,i,dry_t)
  call check(a%produced,'native signed canopy material trial')
  call check(abs(a%phase%ledger%energy_column)<1d-7.and.abs(a%phase%ledger%water_column)<1d-12,'independent E13 certificate')
  call check(a%phase%candidate%snow_ice==0,'condensed ice is not snow')
  call check(abs(a%phase%candidate%water%liquid+a%phase%candidate%water%ice-alloc%storage_end_mm)<1d-14,'signed analytic retained mass')
  call trial_b2_phase_canopy(p,s,.5d0,0d0,0d0,0d0,0d0,2d0,.02d0,q,bad,-.1d0,l+.01d0,i,dry_t)
  call check(.not.bad%produced,'mismatched material rejected')
  call trial_b2_phase_canopy(p,s,.5d0,0d0,0d0,0d0,0d0,2d0,.02d0,q,b,-.1d0,l,i,dry_t)
  call check(a%phase%candidate%water%ice==b%phase%candidate%water%ice.and. &
   a%phase%candidate%water%liquid==b%phase%candidate%water%liquid,'discard/retry invariance')
  print *,j,d,a%phase%ledger%energy_column,a%phase%ledger%water_column
 enddo
 print *,'B2_CANOPY_MATERIAL_DEW=PASS'
contains
 subroutine check(ok,label)
 logical,intent(in)::ok
 character(*),intent(in)::label
 if(.not.ok)then
  print *,'FAILED ',label,a%status,a%phase%status
  error stop 1
 endif
 end subroutine
end program
