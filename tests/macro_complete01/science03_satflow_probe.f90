program science03_satflow_probe
 use MOD_arrays
 use MOD_grid
 use variables
 implicit none
 integer::i,j,sgn
 real(8)::eps,level,ref,fi(macp),fit(madm),fo(madm,macp),fot(madm)
 do i=1,numnod
  z(i)=-(i-.5d0)*2d0
 end do
 do j=3,11,2
  eps=10d0**(-j)
  do sgn=-1,1,2
   level=-3d0+sgn*eps;h(1:numnod)=level-z(1:numnod);ref=0d0
   call rates()
   write(*,'(A,1X,ES24.16,1X,I3,2(1X,ES24.16))')'FACE',eps,sgn,fi(2),fo(2,2)
  end do
 end do
 level=-2.5d0;h(1:numnod)=level-z(1:numnod);ref=0d0
 call rates()
 write(*,'(A,2(1X,ES24.16))')'PARTIAL_OUT',fi(2),fo(2,2)
 ref=-2.75d0
 call rates()
 write(*,'(A,2(1X,ES24.16))')'PARTIAL_IN',fi(2),fo(2,2)
 ref=-4d0
 call rates()
 write(*,'(A,2(1X,ES24.16))')'SEEPAGE',fi(2),fo(2,2)
contains
 subroutine rates()
  fi=0d0;fit=0d0;fo=0d0;fot=0d0
  call SATFLOW(0,2,3,2,level,1,1d0,ref,fi,fit,fo,fot)
  call SATFLOW(1,2,3,2,level,1,1d0,ref,fi,fit,fo,fot)
  call SATFLOW(2,2,3,2,level,1,1d0,ref,fi,fit,fo,fot)
 end subroutine
end program
