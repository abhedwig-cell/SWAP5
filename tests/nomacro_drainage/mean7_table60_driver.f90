! Small driver of the actual original MOD_grid/MOD_Kavg_Szym/hcomean closure.
! Input and output floating values are echoed as exact binary64 bit patterns.
program mean7_table60_driver
use iso_fortran_env,only:int64
use MOD_grid,only:numnod,numlay,layer,dz
use MOD_Kavg_Szym,only:sub_Kavg_Szym
implicit none
integer::ib,ios
real(8)::top,bottom,k,unused
real(8),external::hcomean
numnod=2;numlay=2;layer(1:2)=[1,2];dz(1:2)=[5d0,15d0]
call sub_Kavg_Szym(1,0,0d0,0d0,unused)
do
 read(*,*,iostat=ios)ib,top,bottom
 if(ios<0)exit
 if(ios/=0.or.ib<0.or.ib>numnod)error stop 'Invalid mean7 driver query'
 ! Distinct unused mean1..6 parameters expose accidental branch fallback.
 k=hcomean(7,91d0,173d0,5d0,15d0,ib,top,bottom)
 write(*,'(I0,1X,Z16.16,1X,Z16.16,1X,Z16.16)')ib,transfer(top,0_int64),transfer(bottom,0_int64),transfer(k,0_int64)
end do
end program

subroutine swap_error(routine,message)
! Reporting-only closure for valid numeric A tests. Any invocation aborts.
! Original error-formatting and full application refusal are not qualified here.
implicit none
character(*),intent(in)::routine,message
write(*,'(A)')routine//': '//message
error stop 'Unexpected original mean7 input error in small numeric driver'
end subroutine
