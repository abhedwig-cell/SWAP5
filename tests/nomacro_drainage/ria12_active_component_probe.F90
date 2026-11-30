! Component-only source intervention: no model timestep or runtime admission.
program ria12_active_constitutive_component
 use MOD_RIA,only:RIA_Reader,RIAjunctionDerivedPars,SingleKcomponents,WCRIA,RIAderivative,TempDependentTerms
#ifdef ACTIVE_DERIVATIVE
 use MOD_RIA,only:RIA12ActiveDerivative,RIA12SignedPressureConductivity
#endif
 use DoublePrec,only:dp
 use SHPvariables,only:nLayer,iLayer,UHCCpars,SWRCpars,UHCChj,SWRChj,hdTarget,HeatOn,SpecificStorage
 use KVapor,only:VaporCond,Temp,KvapV
 use MOD_swap_base,only:unit_log
 use,intrinsic::ieee_arithmetic,only:ieee_is_finite
 implicit none
 character(len=2048)::input
 integer::heat,vapor,temperature_index,sample,side,queries,compared
 real(dp)::temperature,h,ha,hj,hd,hs,hjs,k,kl,kv,theta,capacity
 real(dp)::delta,km,kp,km2,kp2,d,fd,relative_error,maximum
 real(dp),parameter::temperatures(4)=[-15.0_dp,0.0_dp,20.0_dp,45.0_dp]
 queries=0;compared=0;maximum=0.0_dp
 call get_command_argument(1,input)
 if(len_trim(input)==0)error stop 'Missing actual original RIA input'
 unit_log=6
 call rdinit(31,6,trim(input))
 call RIA_Reader()
 do heat=0,1
  do vapor=0,1
   HeatOn=heat==1;VaporCond=vapor==1
   do temperature_index=1,size(temperatures)
    temperature=temperatures(temperature_index);Temp=temperature
    ! Reinitialize exactly as the unchanged original RIA reader's final loop.
    do iLayer=1,nLayer
     call RIAjunctionDerivedPars()
    end do
    do iLayer=1,nLayer
     ha=-abs(UHCCpars(iLayer,1));hj=-abs(UHCChj(iLayer));hd=-abs(hdTarget(iLayer))
     hs=-abs(SWRCpars(iLayer,2));hjs=-abs(SWRChj(iLayer))
     do sample=1,99
      call query(-exp(log(abs(ha))+(log(abs(hj))-log(abs(ha)))*real(sample,dp)/100.0_dp))
      call query(-exp(log(abs(hj))+(log(abs(hd))-log(abs(hj)))*real(sample,dp)/100.0_dp))
     end do
     do side=-1,1
      call query(ha*(1.0_dp+real(side,dp)*1.0e-4_dp))
      call query(hj*(1.0_dp+real(side,dp)*1.0e-4_dp))
      call query(hd*(1.0_dp+real(side,dp)*1.0e-4_dp))
      call query(hs*(1.0_dp+real(side,dp)*1.0e-4_dp))
      call query(hjs*(1.0_dp+real(side,dp)*1.0e-4_dp))
     end do
     call query(0.0_dp);call query(1.0_dp);call query(-ha*2.0_dp)
     call query(-hj*2.0_dp);call query(-hd*2.0_dp);call query(hd*2.0_dp)
    end do
   end do
  end do
 end do
#ifdef ACTIVE_DERIVATIVE
 if(compared<5000)error stop 'Insufficient original active derivative interior comparisons'
 write(*,'(a,2(1x,i0),1x,es43.33e4)')'ACTIVE_RIA_DERIVATIVE_COMPONENT_PASS_NOT_RUNTIME_ADMITTED',queries,compared,maximum
#else
 write(*,'(a,1x,i0)')'UNCHANGED_ORIGINAL_RIA_REFERENCE_COMPONENT',queries
#endif
contains
 subroutine context_k(x,t,k,kl,kv)
  real(dp),intent(in)::x,t
  real(dp),intent(out)::k
  real(dp),intent(out),optional::kl,kv
#ifdef ACTIVE_DERIVATIVE
  call RIA12SignedPressureConductivity(x,t,k,kl,kv)
#else
  call SingleKcomponents(x,t,k,kl,kv)
#endif
 end subroutine
 integer function signature(x)result(b)
  real(dp),intent(in)::x
  real(dp)::hh,kk,kll,kvv
  call context_k(x,temperature,kk,kll,kvv)
  hh=-abs(x);b=0
  if(x<=UHCCpars(iLayer,1).and.hh>=hd.and.hh<ha.and.kll/=0.0_dp)then
   b=1
   if(hh<hj)b=2
  end if
  if(hh<=SWRCpars(iLayer,2))then
   if(abs(hh)>=abs(hd))then
    b=b+30
   else if(abs(hh)>=abs(hjs))then
    b=b+20
   else
    b=b+10
   end if
  end if
  if(kvv/=0.0_dp)b=b+100
  if(x>0.0_dp)b=b+1000
 end function
 subroutine query(x)
  real(dp),intent(in)::x
  real(dp)::original_cache(4),after_cache(4)
  queries=queries+1;h=x
  call context_k(h,temperature,k,kl,kv)
  theta=WCRIA(h);capacity=RIAderivative(h)
  if(VaporCond)original_cache=[KvapV%WaterDensity,KvapV%T,KvapV%SaturatedVaporDensity,KvapV%Diffusivity]
  write(*,'(a,5(1x,i0),7(1x,es43.33e4))')'UNCHANGED_ORIGINAL_RIA_VALUE',heat,vapor,temperature_index,iLayer,queries,h,k,kl,kv,theta,capacity,temperature
#ifdef ACTIVE_DERIVATIVE
  d=RIA12ActiveDerivative(h,temperature)
  if(h>0.0_dp)then
   if(kv/=0.0_dp.or.k/=kl.or.d/=0.0_dp.or.theta/=SWRCpars(iLayer,1)) &
    error stop 'Positive physical pressure must have zero air-filled vapor and constant liquid K'
  end if
  if(VaporCond)then
   after_cache=[KvapV%WaterDensity,KvapV%T,KvapV%SaturatedVaporDensity,KvapV%Diffusivity]
   if(any(after_cache/=original_cache))error stop 'Derivative changes original temperature cache'
  end if
  delta=max(1.0_dp,abs(h))*1.0e-6_dp
  call context_k(h-delta,temperature,km)
  call context_k(h+delta,temperature,kp)
  call context_k(h-delta/10.0_dp,temperature,km2)
  call context_k(h+delta/10.0_dp,temperature,kp2)
  fd=(kp-km)/(2.0_dp*delta);fd=(kp2-km2)/(delta/5.0_dp)
  relative_error=-1.0_dp
  if(.not.all(ieee_is_finite([k,d,fd])))error stop 'Nonfinite original active derivative component'
  if(signature(h)==signature(h-delta).and.signature(h)==signature(h+delta).and. &
     signature(h)==signature(h-delta/10.0_dp).and.signature(h)==signature(h+delta/10.0_dp))then
   relative_error=abs(d-fd)/max(abs(d),abs(fd),1.0e-70_dp)
   maximum=max(maximum,relative_error);compared=compared+1
   if(relative_error>2.0e-9_dp)error stop 'Active RIA derivative finite difference mismatch'
  end if
  write(*,'(a,1x,i0,5(1x,es43.33e4))')'ACTIVE_RIA_DERIVATIVE_VALUE',queries,h,d,fd,relative_error,maximum
#endif
 end subroutine
end program
