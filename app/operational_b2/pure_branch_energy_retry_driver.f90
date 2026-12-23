program pure_branch_energy_retry_component
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic
 use mod_b2_surface_phase_pool
 use mod_operational_b2_wet_callback
 use mod_phase_energy13
 implicit none
 type(b2_phase_pool_parameters_t)::p,on,pp
 type(b2_phase_pool_state_t)::base
 type(b2_phase_pool_forcing_t)::caught,f,bad
 type(operational_wet_context_t)::old_context,new_context
 type(operational_wet_receipt_t)::old,new
 type(b2_phase_pool_result_t)::a,b
 real(real64),parameter::demand(2)=[.11930052468302821d0,.11930760667974298d0]
 real(real64)::heat_before
 integer::i,status
 p%phase%available=.true.;p%phase%owner='OPERATIONAL_B2_DECLARED_PW31'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 base%water%liquid=6.8993203714567389d-4;base%water%temperature=14.756672812409430d0
 on=p;on%numerical_pure_branch_retry=.true.
 call prepare_operational_wet_context(p,base,.004858128178295844d0,caught,old_context,status)
 if(status/=0)error stop 'old context'
 call prepare_operational_wet_context(on,base,.004858128178295844d0,caught,new_context,status)
 if(status/=0)error stop 'new context'
 do i=1,2
  call trial_operational_wet_callback(old_context,14.676391612576928d0,demand(i),0d0,0d0,0d0, &
   21.091851762868394d0,19.847753728609945d0,old)
  if(old%available.or.old%canopy%phase%status/=B2_POOL_ENERGY.or.old%canopy%phase%native_status/=0)error stop 'actual old refusal'
  if(.not.old%canopy%phase%ledger%evaluated.or.old%canopy%phase%ledger%status/=PE_ENERGY)error stop 'actual E13 witness'
  ! Compare the SAME pre-drain pool stage, before successful canopy ownership
  ! assigns its already-computed analytic retained stock representation.
  pp=p;pp%retention=0;pp%pond_capacity=huge(1d0)/100
  f=b2_phase_pool_forcing_t();f%vapor_export=old%canopy%allocation%wet_vapor_mm
  f%heat_j_m2=old%heat_j_m2;f%vapor_donor_c=19.847753728609945d0
  call trial_b2_surface_phase_pool(pp,base,f,a)
  pp%numerical_pure_branch_retry=.true.;call trial_b2_surface_phase_pool(pp,base,f,b)
  if(a%produced.or..not.b%produced)error stop 'pool transaction not reproduced'
  if(a%candidate%water%liquid/=b%candidate%water%liquid.or.a%candidate%water%ice/=b%candidate%water%ice) &
   error stop 'pre-drain pool amount changed'
  if(any(a%caloric%m0/=b%caloric%m0).or.any(a%caloric%m1/=b%caloric%m1).or. &
   any(a%caloric%source_in/=b%caloric%source_in).or.any(a%caloric%source_out/=b%caloric%source_out).or. &
   any(a%caloric%source_t/=b%caloric%source_t).or.any(a%caloric%transfer/=b%caloric%transfer).or. &
   any(a%caloric%heat/=b%caloric%heat))error stop 'native pool gross ledger changed'
  call trial_operational_wet_callback(new_context,14.676391612576928d0,demand(i),0d0,0d0,0d0, &
   21.091851762868394d0,19.847753728609945d0,new)
  if(.not.new%available.or..not.new%canopy%phase%produced.or..not.new%canopy%phase%ledger%admissible)error stop 'retry FULL refusal'
  if(new%heat_j_m2/=old%heat_j_m2)error stop 'external Q changed'
  if(new%canopy%allocation%wet_vapor_mm/=old%canopy%allocation%wet_vapor_mm)error stop 'vapor changed'
  if(new%canopy%phase%candidate%water%liquid/=old%canopy%allocation%storage_end_mm)error stop 'canonical native retained stock changed'
  if(new%canopy%phase%candidate%water%liquid<=0.or.new%canopy%phase%candidate%water%ice/=0)error stop 'stock erased'
  if(any(new%canopy%phase%caloric%source_in/=old%canopy%phase%caloric%source_in).or. &
     any(new%canopy%phase%caloric%source_out/=old%canopy%phase%caloric%source_out))error stop 'sources changed'
  print *,'CAPTURED_Q5_SIDE',i,'OLD_E',old%canopy%phase%ledger%energy_column,'NEW_E',new%canopy%phase%ledger%energy_column
  print *,'CAPTURED_NATIVE',new%canopy%phase%native_status,new%canopy%phase%candidate%water,new%heat_j_m2
 enddo
 ! Ordinary valid FULL cases must remain on the original transaction wordwise.
 do i=1,5
  f=b2_phase_pool_forcing_t();base=b2_phase_pool_state_t()
  base%water%liquid=.2d0;base%water%temperature=10
  select case(i)
  case(1);f%heat_j_m2=10
  case(2);base%water%liquid=0;base%water%ice=.2d0;base%water%temperature=-5;f%heat_j_m2=-10
  case(3);base%water%liquid=.1d0;base%water%ice=.1d0;base%water%temperature=0
  case(4);base%water%liquid=0;base%water%temperature=0
  case(5);base%water%liquid=1d-310;base%water%temperature=0
  end select
  call trial_b2_surface_phase_pool(p,base,f,a)
  call trial_b2_surface_phase_pool(on,base,f,b)
  call same(a,b)
  if(.not.a%produced)error stop 'normal fixture refused'
 enddo
 ! Invalid and actual oversupply remain identical failures, not retry candidates.
 f=b2_phase_pool_forcing_t();base=b2_phase_pool_state_t();base%water%liquid=.1d0
 f%infiltration=1;call trial_b2_surface_phase_pool(p,base,f,a);call trial_b2_surface_phase_pool(on,base,f,b)
 call same(a,b);if(b%produced)error stop 'oversupply accepted'
 f=b2_phase_pool_forcing_t();f%heat_j_m2=ieee_value(0d0,ieee_quiet_nan)
 call trial_b2_surface_phase_pool(p,base,f,a);call trial_b2_surface_phase_pool(on,base,f,b)
 call same(a,b);if(b%produced)error stop 'NaN accepted'
 f=b2_phase_pool_forcing_t();f%heat_j_m2=1d8
 call trial_b2_surface_phase_pool(p,base,f,a);call trial_b2_surface_phase_pool(on,base,f,b)
 call same(a,b);if(b%produced)error stop 'real energy domain accepted'
 print *,'PURE_BRANCH_RETRY_COMPONENT_PASS'
contains
 subroutine same(a,b)
  type(b2_phase_pool_result_t),intent(in)::a,b
  if(a%produced.neqv.b%produced)error stop 'produced changed'
  if(a%status/=b%status.or.a%native_status/=b%native_status)error stop 'status changed'
  if(any(transfer([a%candidate%water%liquid,a%candidate%water%ice,a%candidate%water%temperature, &
   a%runoff,a%infiltration,a%pond_liquid,a%swe,a%ledger%water_column,a%ledger%energy_column],[0_int64],9)/= &
   transfer([b%candidate%water%liquid,b%candidate%water%ice,b%candidate%water%temperature, &
   b%runoff,b%infiltration,b%pond_liquid,b%swe,b%ledger%water_column,b%ledger%energy_column],[0_int64],9)))error stop 'words changed'
 end subroutine
end program
