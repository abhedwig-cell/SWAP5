program canopy_dry_seed_contract
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_canopy_dry_material_seed
 use mod_b2_canopy_interval
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_b2_phase_trial_bounds
 implicit none
 type(b2_canopy_dry_seed_t)::seed,repeat
 type(b2_canopy_interval_result_t)::old,new
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base
 type(b2_phase_pool_forcing_t)::f
 type(b2_phase_canopy_result_t)::bad,good,identity
 real(real64)::s,c,ew,ewnew,ec,dry_c,lo,hi,q,nan,d0
 logical::ok
 ! Actual Brat May20 allocation counterexample. Retained actual donor values
 ! close a component caloric fixture; the unprinted failing outer5 donors are
 ! not represented as a serialized full physical request or admission proof.
 s=.11228853169974340d0;c=.38454934666789703d0
 ew=3.6240809238878997d-5+(-9.9054820195795183d-7)
 ewnew=3.6156780827847222d-5;ec=-5.6330714664975183d-6
 dry_c=17.372794739041041d0
 call trial_b2_canopy_signed_interval(s,0d0,ew,ec,c,old)
 call trial_b2_canopy_signed_interval(s,0d0,ewnew,ec,c,new)
 if(old%status/=0.or.new%status/=0)error stop 'native allocation'
 if(abs(new%dry_condensation_mm-old%dry_condensation_mm)<=1d-12)error stop 'authentic guard counterexample absent'
 call trial_b2_canopy_dry_material_seed(s,0d0,ew,ewnew,ec,c,old%dry_condensation_mm,0d0,dry_c,seed)
 if(.not.seed%available.or..not.seed%repacked)error stop 'Brat numerical packing'
 if(seed%liquid_mm/=new%dry_condensation_mm.or.seed%ice_mm/=0)error stop 'native amount not retained'
 if(.not.same(seed%dry_c,dry_c))error stop 'donor altered'
 p%phase%available=.true.;p%phase%owner='COMPONENT_ONLY_BRAT_ALLOCATION'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 base%water%liquid=s;base%water%temperature=18.000027638536558d0
 f%vapor_donor_c=17.684095914797446d0;f%vapor_export=new%wet_vapor_mm
 f%material_liquid_in=seed%liquid_mm;f%material_liquid_c=dry_c
 call bound_b2_phase_trial_heat(p,base,f,lo,hi,ok,17.883326772446964d0,q)
 if(.not.ok)error stop 'native caloric coordinate'
 call trial_b2_phase_canopy(p,base,c,0d0,0d0,0d0,0d0,f%vapor_donor_c,ewnew,q,bad,ec,old%dry_condensation_mm,0d0,dry_c)
 if(bad%produced.or.bad%status/=1)error stop 'unrepacked guard must refuse'
 call trial_b2_phase_canopy(p,base,c,0d0,0d0,0d0,0d0,f%vapor_donor_c,ewnew,q,good,ec,seed%liquid_mm,seed%ice_mm,seed%dry_c)
 if(.not.good%produced.or..not.good%phase%ledger%admissible)error stop 'real PW31 E13 packed call'
 print *,'BRAT_DRY_MATERIAL_DIFFERENCE_MM',new%dry_condensation_mm-old%dry_condensation_mm
 print *,'BRAT_NATIVE_PHASE_E13',bad%status,good%status,maxval(abs(good%phase%ledger%energy_residual))
 call trial_b2_canopy_dry_material_seed(s,0d0,ewnew,ewnew,ec,c,seed%liquid_mm,seed%ice_mm,dry_c,repeat)
 if(.not.repeat%available.or.repeat%repacked)error stop 'unchanged demand no-op'
 if(.not.same(repeat%liquid_mm,seed%liquid_mm).or..not.same(repeat%ice_mm,seed%ice_mm).or..not.same(repeat%dry_c,dry_c))error stop 'identity words'
 call trial_b2_phase_canopy(p,base,c,0d0,0d0,0d0,0d0,f%vapor_donor_c,ewnew,q,identity,ec,repeat%liquid_mm,repeat%ice_mm,repeat%dry_c)
 if(.not.identity%produced.or.any(identity%phase%caloric%m1/=good%phase%caloric%m1))error stop 'identity native end phase'
 if(any(identity%phase%ledger%u1/=good%phase%ledger%u1))error stop 'identity native energy'
 ! Mixed donor phase is preserved; native allocation, not an assumed liquid
 ! dew law, supplies the new amount.
 call trial_b2_canopy_signed_interval(.5d0,0d0,.2d0,-.01d0,1d0,old)
 d0=old%dry_condensation_mm
 call trial_b2_canopy_dry_material_seed(.5d0,0d0,.2d0,.4d0,-.01d0,1d0,.3d0*d0,.7d0*d0,0d0,seed)
 if(.not.seed%available)error stop 'mixed packing'
 if(abs(seed%liquid_mm/seed%allocation_dry_mm-.3d0)>4*epsilon(1d0))error stop 'mixed phase fraction'
 if(seed%liquid_mm+seed%ice_mm/=seed%allocation_dry_mm)error stop 'mixed native total'
 call trial_b2_canopy_dry_material_seed(1d0,0d0,-.1d0,.1d0,-.01d0,1d0,0d0,0d0,0d0,seed)
 if(seed%available.or.seed%status/=B2_DRY_SEED_UNKNOWN_PHASE)error stop 'unidentified phase admitted'
 call trial_b2_canopy_dry_material_seed(.5d0,0d0,.1d0,.2d0,0d0,1d0,0d0,0d0,-2d0,seed)
 if(.not.seed%available.or.seed%liquid_mm/=0.or.seed%ice_mm/=0)error stop 'zero native dry input'
 nan=ieee_value(0d0,ieee_quiet_nan)
 call trial_b2_canopy_dry_material_seed(s,0d0,ew,ewnew,ec,c,0d0,0d0,nan,seed)
 if(seed%available)error stop 'invalid donor accepted'
 call trial_b2_canopy_dry_material_seed(s,0d0,ew,ewnew,ec,c,-1d0,0d0,dry_c,seed)
 if(seed%available)error stop 'negative input accepted'
 call trial_b2_canopy_dry_material_seed(s,0d0,ew,ewnew,ec,c,new%dry_condensation_mm,0d0,dry_c,seed)
 call trial_b2_canopy_dry_material_seed(s,0d0,ew,ewnew,ec,c,new%dry_condensation_mm,0d0,dry_c,repeat)
 if(.not.seed%available.or..not.same(seed%liquid_mm,repeat%liquid_mm))error stop 'discard repeat'
 print *,'CANOPY_DRY_MATERIAL_SEED=PASS'
contains
 logical function same(a,b)
  real(real64),intent(in)::a,b
  same=transfer(a,0_int64)==transfer(b,0_int64)
 end function
end program
