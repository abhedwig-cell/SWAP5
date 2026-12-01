! Independently written auditor query driver, not the developer test routine.
program audit_ria
 use MOD_RIA, only: RIA_Reader,RIAjunctionDerivedPars,SingleKcomponents,WCRIA,RIAderivative
#ifdef CORRECTED
 use MOD_RIA, only: RIA12ActiveDerivative,RIA12SignedPressureConductivity
#endif
 use DoublePrec,only:dp
 use SHPvariables,only:nLayer,iLayer,HeatOn,UHCCpars,SWRCpars,UHCChj,UHCCGhae,UHCCExpo,JU3,JU4,mu,hdTarget
 use KVapor,only:VaporCond,Temp
 use MOD_swap_base,only:unit_log
 implicit none
 integer::j,v,it
 character(2048)::input
 real(dp)::h,k,kl,kv,t,c,d,fd,km2,km1,kp1,kp2,dh
 real(dp),parameter::heads(15)=[-1.0e8_dp,-1.0e6_dp,-1.0e4_dp,-1000.0_dp,-300.0_dp,-100.0_dp,-50.0_dp, &
  -10.0_dp,-3.0_dp,-1.0_dp,-0.1_dp,0.0_dp,1.0_dp,100.0_dp,10000.0_dp]
 real(dp),parameter::temps(3)=[-10.0_dp,20.0_dp,45.0_dp]
 call get_command_argument(1,input);unit_log=6
 call rdinit(31,6,trim(input));call RIA_Reader()
 do v=0,1
  VaporCond=v==1;HeatOn=.true.
  do it=1,3
   Temp=temps(it)
   do iLayer=1,nLayer
    call RIAjunctionDerivedPars()
    write(*,'(a,3(1x,i0),12(1x,es43.33e4))')'PARAM',v,it,iLayer,UHCCpars(iLayer,:),UHCChj(iLayer), &
     UHCCGhae(iLayer),UHCCExpo(iLayer),JU3(iLayer),JU4(iLayer),mu
    do j=1,size(heads)
     h=heads(j);call cond(h,k,kl,kv);t=WCRIA(h);c=RIAderivative(h)
     d=0.0_dp;fd=0.0_dp
#ifdef CORRECTED
     d=RIA12ActiveDerivative(h,Temp)
#endif
     dh=max(1.0_dp,abs(h))*1.0e-5_dp
     call cond(h-2*dh,km2);call cond(h-dh,km1);call cond(h+dh,kp1);call cond(h+2*dh,kp2)
     fd=(km2-8*km1+8*kp1-kp2)/(12*dh)
     write(*,'(a,4(1x,i0),3(1x,es43.33e4))')'SIDES',v,it,iLayer,j,h, &
       (3*k-4*km1+km2)/(2*dh),(-3*k+4*kp1-kp2)/(2*dh)
     write(*,'(a,4(1x,i0),9(1x,es43.33e4))')'ROW',v,it,iLayer,j,h,k,kl,kv,t,c,d,fd,SWRCpars(iLayer,1)
    end do
   end do
  end do
 end do
contains
 subroutine cond(x,y,l,vv)
  real(dp),intent(in)::x
  real(dp),intent(out)::y
  real(dp),intent(out),optional::l,vv
#ifdef CORRECTED
  call RIA12SignedPressureConductivity(x,Temp,y,l,vv)
#else
  call SingleKcomponents(x,Temp,y,l,vv)
#endif
 end subroutine
end program
