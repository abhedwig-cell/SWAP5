program native_zero_end_comparison
 use iso_fortran_env,only:real64
 use mod_b2_surface_phase_pool
 use mod_phase_energy13,only:PE_MASS_LIMIT,PE_ENERGY_LIMIT
 use mod_operational_b2_zero_end_comparison
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base
 type(b2_phase_pool_forcing_t)::f
 type(b2_phase_pool_result_t)::owner,provider,other,bad
 real(real64)::m,e,q,actual,declared
 logical::compatible
 integer::u
 p%phase%available=.true.;p%phase%owner='OPERATIONAL_B2_DECLARED_PW31'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 base%water%temperature=6.0595183573913234d0
 actual=1.9193374574573216d-4;declared=1.9193374527763649d-4;q=477.04859131920352d0
 f%exfiltration=actual;f%soil_donor_c=6.2511751750882851d0
 f%vapor_donor_c=-2.9950326290365776d0;f%heat_j_m2=q;f%vapor_export=declared
 call trial_b2_surface_phase_pool(p,base,f,provider)
 if(.not.provider%produced.or..not.provider%ledger%admissible)error stop 'actual Cat provider packet'
 f%vapor_export=actual
 call trial_b2_surface_phase_pool(p,base,f,owner)
 if(.not.owner%produced.or..not.owner%ledger%admissible)error stop 'actual Cat owner packet'
 if(any(owner%caloric%m1/=0).or.provider%candidate%water%liquid<=0)error stop 'actual exact-zero/positive endpoints absent'
 if(abs(owner%candidate%water%temperature-provider%candidate%water%temperature)<=1d-8)error stop 'actual old T rejection absent'
 call compatible_exact_zero_end_phase(owner,provider,compatible,m,e)
 if(.not.compatible.or.m>PE_MASS_LIMIT.or.e>PE_ENERGY_LIMIT)error stop 'actual native gross zero-end comparison'
 open(newunit=u,file='words.dat',access='stream',form='unformatted',status='new')
 write(u)owner%candidate%water%temperature,provider%candidate%water%temperature,provider%candidate%water%liquid,m,e
 print *, 'ACTUAL_CAT_EXACT_ZERO_GROSS_PASS',owner%candidate%water%temperature,provider%candidate%water%temperature,m,e
 ! Every positive-positive endpoint retains the old absolute-T authority.
 f%vapor_export=declared-5d-14
 call trial_b2_surface_phase_pool(p,base,f,other)
 if(.not.other%produced.or.other%candidate%water%liquid<=0)error stop 'positive endpoint control'
 if(abs(other%candidate%water%temperature-provider%candidate%water%temperature)<=1d-8)error stop 'positive T mismatch absent'
 call compatible_exact_zero_end_phase(provider,other,compatible,m,e)
 if(compatible)error stop 'two positive stocks received exact-zero exception'
 ! A different ACTUAL admitted heat remains a gross enthalpy mismatch.
 f%vapor_export=actual;f%heat_j_m2=q+.001d0
 call trial_b2_surface_phase_pool(p,base,f,other)
 if(.not.other%produced.or..not.other%ledger%admissible)error stop 'independent heat negative not native admitted'
 call compatible_exact_zero_end_phase(owner,other,compatible,m,e)
 if(compatible)error stop 'gross enthalpy disagreement admitted'
 ! A stale cached admissible bit cannot replace native FULL re-evaluation.
 bad=owner;bad%caloric%source_out(2,1)=bad%caloric%source_out(2,1)+1d-5
 if(.not.bad%ledger%admissible)error stop 'negative stale-bit setup'
 call compatible_exact_zero_end_phase(owner,bad,compatible,m,e)
 if(compatible)error stop 'invalid actual ledger admitted from cached flag'
 bad=owner;bad%produced=.false.
 call compatible_exact_zero_end_phase(owner,bad,compatible,m,e)
 if(compatible)error stop 'unproduced endpoint admitted'
 close(u)
 print *, 'ZERO_END_NATIVE_GROSS_NEGATIVES_PASS'
end program
