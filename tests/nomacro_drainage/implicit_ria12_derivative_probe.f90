! Calls the actual corrected RIA module and unchanged original constitutive K.
program implicit_ria12_derivative_probe
 use MOD_RIA,only:RIA_Reader,SingleKcomponents,RIA12LiquidDerivative
 use DoublePrec,only:dp
 use SHPvariables,only:nLayer,iLayer,UHCCpars,UHCChj,hdTarget,HeatOn
 use KVapor,only:VaporCond,DefaultTemperature
 use MOD_swap_base,only:unit_log
 use,intrinsic::ieee_arithmetic,only:ieee_is_finite
 implicit none
 character(len=2048)::input
 integer::sample,side,b0,bm,bp
 real(dp)::h,ha,hj,hd,k,d,km,kp,km2,kp2,delta,fd,fd2,err,maximum
 maximum=0.0_dp
 call get_command_argument(1,input)
 if(len_trim(input)==0)error stop 'Missing original RIA input'
 unit_log=6
 call rdinit(31,6,trim(input))
 call RIA_Reader()
 if(nLayer/=2.or.HeatOn.or.VaporCond)error stop 'Foreign RIA liquid domain'
 do iLayer=1,nLayer
   ha=-abs(UHCCpars(iLayer,1));hj=-abs(UHCChj(iLayer));hd=-abs(hdTarget(iLayer))
   write(*,'(a,1x,i0,3(1x,es43.33e4))')'ACTUAL_RIA12_KNOTS',iLayer,ha,hj,hd
   ! Logarithmically span each actual constitutive branch, plus constant regions.
   do sample=0,100
     call query(-exp(log(abs(ha))+(log(abs(hj))-log(abs(ha)))*real(sample,dp)/100.0_dp))
     call query(-exp(log(abs(hj))+(log(abs(hd))-log(abs(hj)))*real(sample,dp)/100.0_dp))
   end do
   do side=-1,1
     call query(ha*(1.0_dp+real(side,dp)*1.0e-5_dp))
     call query(hj*(1.0_dp+real(side,dp)*1.0e-5_dp))
     call query(hd*(1.0_dp+real(side,dp)*1.0e-5_dp))
   end do
   call query(0.0_dp);call query(1.0_dp);call query(ha/2.0_dp);call query(hd*2.0_dp)
 end do
 write(*,'(a,1x,es43.33e4)')'RIA12_ACTUAL_LIQUID_DERIVATIVE_COMPONENT_PASS',maximum
contains
 integer function branch(x) result(b)
   real(dp),intent(in)::x
   real(dp)::localh
   localh=-abs(x);b=0
   if(x>UHCCpars(iLayer,1))return
   if(localh < -abs(hdTarget(iLayer)))return
   if(localh >= -abs(UHCCpars(iLayer,1)))return
   b=2
   if(localh < -abs(UHCChj(iLayer)))b=1
 end function
 subroutine query(x)
   real(dp),intent(in)::x
   h=x;delta=max(1.0_dp,abs(h))*1.0e-6_dp
   call SingleKcomponents(h,DefaultTemperature,k)
   d=RIA12LiquidDerivative(h)
   call SingleKcomponents(h-delta,DefaultTemperature,km)
   call SingleKcomponents(h+delta,DefaultTemperature,kp)
   call SingleKcomponents(h-delta/10.0_dp,DefaultTemperature,km2)
   call SingleKcomponents(h+delta/10.0_dp,DefaultTemperature,kp2)
   fd=(kp-km)/(2.0_dp*delta);fd2=(kp2-km2)/(delta/5.0_dp)
   if(.not.all(ieee_is_finite([k,d,fd,fd2])))error stop 'Nonfinite original RIA derivative query'
   b0=branch(h);bm=branch(h-delta);bp=branch(h+delta)
   if(b0==0.and.d/=0.0_dp)error stop 'Nonzero derivative on original constant K branch'
   err=-1.0_dp
   if(b0==bm.and.b0==bp)then
     err=abs(d-fd2)/max(abs(d),abs(fd2),1.0e-70_dp)
     maximum=max(maximum,err)
     if(err>2.0e-9_dp)error stop 'RIA liquid derivative finite difference mismatch'
   end if
   write(*,'(a,4(1x,i0),8(1x,es43.33e4))')'ACTUAL_RIA12_DERIVATIVE',iLayer,b0,bm,bp,h,k,d,fd,fd2,delta,err,maximum
 end subroutine
end program
