program actual_cold_canopy_oracle
 use iso_fortran_env,only:real64,real128
 use mod_b2_surface_phase_pool
 use mod_b2_canopy_interval
 use mod_b2_canopy_demand_comparison
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base
 type(b2_canopy_demand_comparison_t)::original,hybrid,selfmap
 type(b2_canopy_interval_result_t)::allocation
 real(real64)::ew,old_ew,dry,di,q,cap,node,dryc,maxerr,err,massdelta,energydelta
 real(real128)::aa,dd,phi,psi,mean,oracle
 integer::side,j,k
 integer,parameter::offsets(10)=[-16,-8,-4,-1,0,1,4,8,16,999]
 character(8)::argument
 logical::stable
 call get_command_argument(1,argument);stable=trim(argument)=='stable'
 p%phase%available=.true.;p%phase%owner='OPERATIONAL_B2_DECLARED_PW31'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
 base%water%ice=1.4177706960162831d-2;base%water%temperature=-1.4309057399453229d0
 cap=.2424d0;old_ew=-3.7738845488332028d-3;dry=-3.7245331294092918d-3
 q=-685.82919431051755d0;node=4.1306999476389467d-2;dryc=-.66540894654327232d0
 call trial_b2_canopy_signed_interval(base%water%ice,0d0,old_ew,dry,cap,allocation)
 call compare_b2_phase_canopy_demands(p,base,cap,0d0,0d0,3.7794868877131194d0,0d0,node,old_ew,old_ew,q,original,dry,0d0,allocation%dry_condensation_mm,dryc)
 if(.not.original%comparison_valid)error stop 'native original self'
 maxerr=0
 do j=1,10
  side=offsets(j);ew=old_ew
  if(side==999)then
   ew=-3.7738845488329681d-3
  else
   do k=1,abs(side)
    ew=nearest(ew,real(side,real64))
   enddo
  endif
  call trial_b2_canopy_signed_interval(base%water%ice,0d0,ew,dry,cap,allocation)
  if(allocation%status/=B2_CANOPY_OK)error stop 'allocation'
  di=allocation%dry_condensation_mm
  aa=-real(dry,real128);dd=-(real(ew,real128)-real(dry,real128))/real(cap,real128)
  phi=(exp(dd)-1)/dd;psi=(exp(dd)-1-dd)/(dd*dd)
  mean=real(base%water%ice,real128)*phi+aa*psi
  oracle=aa*(1-mean/real(cap,real128))
  err=real(abs(real(di,real128)-oracle),real64);maxerr=max(maxerr,err)
  call compare_b2_phase_canopy_demands(p,base,cap,0d0,0d0,3.7794868877131194d0,0d0,node,old_ew,ew,q,hybrid,dry,0d0,di,dryc)
  call compare_b2_phase_canopy_demands(p,base,cap,0d0,0d0,3.7794868877131194d0,0d0,node,ew,ew,q,selfmap,dry,0d0,di,dryc)
  if(.not.selfmap%comparison_valid)error stop 'actual native self refuses'
  massdelta=maxval(abs(selfmap%water_mm(:,2)-original%water_mm(:,2)))
  energydelta=real(maxval(abs(selfmap%energy_j_m2(:,2)-original%energy_j_m2(:,2))),real64)
  print *, 'ORACLE',side,ew,di,real(oracle,real64),err,hybrid%comparison_valid,selfmap%comparison_valid,massdelta,energydelta
  if(stable.and.err>16*epsilon(1d0)*abs(real(oracle,real64)))error stop 'quad oracle inaccurate'
 enddo
 print *, 'MAX_ORACLE_ERROR',maxerr
end program
